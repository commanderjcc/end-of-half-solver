"""Whole-game solver: solve both halves, draw what the tables look like, and test the game coach.

``Planner.whole`` solves each half over all 1,800 seconds (``end_of_half.whole``). This
script runs the three steps of one experiment, in order, into ``--output``:

1. ``solve``: both halves' tables (and the Q4 ``half`` tables used as a baseline), with
   timings and sizes in ``solve.json``.
2. ``maps``: win probability over the game against the nflverse leaf, fourth-down and
   tempo maps (``values.png``, ``fourth_down.png``, ``tempo.png``, ``maps.json``).
3. ``tournament``: the ``game`` coach against real behaviour (``empirical``) from the
   opening kickoff (start quarter 1) and from real 2024 second-half kickoffs (3), and
   against ``half`` and ``empirical`` from the late-Q4 starts of ``tournament.py`` (4).
   Every pairing plays each start from both seats with the same seed; scores are as in
   ``tournament.py`` with utility win 1, tie ½, loss 0 (``games.jsonl.gz``, ``summary.json``).

uv run python scripts/whole_game.py --workers 64 --scratch /dev/shm/whole
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import resource
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models
from football_transition.transition.clock import EmpiricalClockPolicy
from football_transition.transition.empirical_policy import EmpiricalPolicy

from end_of_half.coaches import EmpiricalCoach, GameCoach, Planner, SolverCoach
from end_of_half.matrix import solve_games
from end_of_half.play import HalfContext, play_game, play_half
from end_of_half.possession import GAME_TOLERANCE, HalfGame
from end_of_half.value import DEFAULT_PATH, WinProbability

sys.path.insert(0, str(Path(__file__).parent))
from tournament import scenarios, start_state, summarize

BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
GRAY, INK, INK2 = "#9c9c9c", "#191919", "#666666"
PERIOD = 900
SETS = {1: ("game|empirical",), 3: ("game|empirical",), 4: ("game|half", "game|empirical", "half|empirical")}
_W: dict = {}


def wtl(margin: int) -> float:
    return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0


# ------------------------------------------------------------------ solve

def solve(planner: Planner, out: Path) -> dict:
    info = {"margin_cap": planner.whole_cap, "workers": planner.solve_workers, "max_to_go": planner.max_to_go}
    for name, run in (("second_half", lambda: planner.whole(4)), ("first_half", lambda: planner.whole(2)),
                      ("half_q4", lambda: planner.half(4))):
        started = time.time()
        half = run()
        snaps = half.snaps.values()
        info[name] = {"seconds": round(time.time() - started), "tables": len(half.snaps),
                      "clock_seconds": half.horizon, "states_per_second": int(next(iter(snaps))[0].size),
                      "gigabytes_on_disk": round(sum(s.nbytes for s in snaps) / 1e9, 1)}
        print(name, info[name], flush=True)
    # Inside Q4's last 2:00 the second half is the end-of-half game; only the margin caps differ.
    second, late = planner.whole(4), planner.half(4)
    info["q4_last_120s_vs_half_max_abs_diff"] = {
        m: round(float(np.abs(np.asarray(second.snaps[(m, False)][:121], np.float32)
                              - np.asarray(late.snaps[(m, False)], np.float32)).max()), 4) for m in range(-8, 9)
        if (m, False) in second.snaps and (m, False) in late.snaps}
    (out / "solve.json").write_text(json.dumps(info, indent=1) + "\n")
    return info


def warm(half: HalfGame, margins: range) -> None:
    """Fill the possession-end tables the coach reads, once, so forked workers share them."""
    for r in ((False, True) if half.q == 2 else (False,)):
        c = half.continuation(r)
        for m in margins:
            c.touchdown(m), c.defense_touchdown(m), c.safety(m), c.turnover_on_downs(m), c.turnovers(m)
            c.field_goal(m), c.punt(m), c.kick_choice(m), c.try_values(m)


# ------------------------------------------------------------------ maps

def game_clock(half: int, t: np.ndarray) -> np.ndarray:
    """Game seconds left: the first half's clock counts down to 1,800."""
    return t + (PERIOD * 2 if half == 2 else 0)


def quarter_clock(half: int, t: int) -> tuple[int, int]:
    """(quarter, quarter seconds) for half-clock ``t``; ``half`` is 2 (first half) or 4."""
    return (half - 1, t - PERIOD) if t > PERIOD else (half, t)


def decisions(planner: Planner, half: int, margin: int, t: int, states: np.ndarray, a: int = 3, b: int = 3):
    """(n, 3) values of playing on, kicking a field goal and punting at snap clock ``t``."""
    game, tables = planner.tables("game", half, margin, False)
    ab = a * 4 + b
    payoff = game.cells(tables, t, states)[:, :, :, ab]
    special = game.specials(tables, t, states)[:, :, ab]
    value = solve_games(payoff, tolerance=GAME_TOLERANCE)[0]
    return np.stack([value, special[:, 2], special[:, 3]], axis=1)


def maps(planner: Planner, leaf, out: Path) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.titlecolor": INK, "pdf.fonttype": 42})
    summary: dict = {}
    first, second = planner.whole(2), planner.whole(4)
    own25 = first.games[(0, False)].index(75, 1, 10)

    # Win probability with the ball, 1st & 10 at the own 25, both teams at three timeouts.
    margins = (-7, -3, 0, 3, 7)
    colors = dict(zip(margins, (RED, ORANGE, GRAY, AQUA, BLUE)))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [2.2, 1]})
    t = np.arange(1, 2 * PERIOD + 1, 10)
    curves = {}
    for m in margins:
        solver, nflverse, clock = [], [], []
        for half, h in ((2, first), (4, second)):
            snap = h.snaps[h.key(m, False)]
            solver.append(np.asarray(snap[t, own25, 3, 3], float))
            q, s = zip(*(quarter_clock(half, int(x)) for x in t))
            nflverse.append(leaf(m, np.array(q), np.array(s), 75, 1, 10, 3, 3, 0))
            clock.append(game_clock(half, t))
        clock, solver, nflverse = (np.concatenate(x) for x in (clock, solver, nflverse))
        order = np.argsort(clock)
        ax.plot(clock[order] / 60, solver[order], color=colors[m], lw=2, label=f"{m:+d}" if m else "tied")
        ax.plot(clock[order] / 60, nflverse[order], color=colors[m], lw=1.2, ls=(0, (3, 2)))
        curves[m] = {"solver": solver[order][::-1].round(4).tolist()[::18],
                     "nflverse": nflverse[order][::-1].round(4).tolist()[::18]}
    ax.set(xlim=(60, 0), ylim=(0, 1), xlabel="Game minutes left", ylabel="Win probability with the ball")
    ax.set_xticks([60, 45, 30, 15, 0])
    for x in (45, 30, 15):
        ax.axvline(x, color="#dddddd", lw=1, zorder=0)
    ax.plot([], [], color=INK2, lw=2, label="solver")
    ax.plot([], [], color=INK2, lw=1.2, ls=(0, (3, 2)), label="nflverse leaf")
    ax.legend(title="Margin", frameon=False, fontsize=8, ncol=2, loc="lower left")
    ax.set_title("1st & 10 at own 25, three timeouts each", loc="left")

    # The second-half kickoff, valued by the solved second half and by the leaf.
    span = np.arange(-21, 22)
    cont = first.continuation(True)
    solved = np.array([cont.end(int(m)) for m in span])  # O receives the second-half kickoff
    nfl = np.array([float(leaf(int(m), 3, 900, 75, 1, 10, 3, 3, 0)) for m in span])
    bx.plot(span, solved, color=BLUE, lw=2, label="solver (kickoff)")
    bx.plot(span, nfl, color=INK2, lw=1.2, ls=(0, (3, 2)), label="leaf (1st & 10, own 25)")
    bx.set(xlabel="Receiving team's halftime margin", ylim=(0, 1), title="Value at halftime")
    bx.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(out / "values.png", dpi=180)
    plt.close(fig)
    summary["values"] = {"every_seconds": 180, "curves": curves,
                         "halftime_receiver": {int(m): round(float(v), 4) for m, v in zip(span, solved)},
                         "halftime_leaf": {int(m): round(float(v), 4) for m, v in zip(span, nfl)}}
    # The opening kicker receives the second half.
    summary["opening_kickoff_receiver"] = round(1 - float(first.continuation(True).kick(0)[2 * PERIOD, 3, 3]), 4)

    # Fourth down: play on, kick or punt, tied, three timeouts each.
    game = first.games[(0, False)]
    to_go = np.arange(1, 16)
    yards = np.arange(1, 100)
    y, k = np.meshgrid(yards, to_go, indexing="ij")
    ok = k <= y
    states = game.index(y[ok], 4, k[ok])
    moments = (("Q1 15:00", 2, 2 * PERIOD), ("Q3 7:30", 4, PERIOD + 450), ("Q4 5:00", 4, 300), ("Q4 0:30", 4, 30))
    fig, axes = plt.subplots(1, len(moments), figsize=(11, 3.2), sharey=True)
    cmap = ListedColormap([BLUE, AQUA, ORANGE, "#f2f2f2"])
    fourth = {}
    for ax, (label, half, clock) in zip(axes, moments):
        values = decisions(planner, half, 0, clock, states)
        choice = np.full(y.shape, 3)
        choice[ok] = np.argmax(values, axis=1)
        ax.imshow(choice.T, origin="lower", aspect="auto", cmap=cmap, vmin=0, vmax=3, interpolation="nearest",
                  extent=(0.5, 99.5, 0.5, 15.5))
        ax.invert_xaxis()  # own goal line on the left
        ax.set(title=label, xlabel="Yards to the end zone")
        on1 = yards[choice[:, 0] == 0]
        fourth[label] = {share: round(float((choice[ok] == i).mean()), 3)
                         for i, share in enumerate(("play_on", "field_goal", "punt"))}
        fourth[label]["plays_on_4th_and_1_from_yards"] = int(on1.max()) if on1.size else None
    axes[0].set_ylabel("Yards to go")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, AQUA, ORANGE)]
    fig.legend(handles, ["play on", "field goal", "punt"], loc="upper right", ncol=3, frameon=False)
    fig.suptitle("Fourth down, tied, three timeouts each", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(out / "fourth_down.png", dpi=180)
    plt.close(fig)
    summary["fourth_down"] = fourth

    # Tempo at a running-clock dead ball, 2nd & 6 at midfield, by margin and game clock.
    span = np.arange(-14, 15)
    t = np.arange(10, 2 * PERIOD + 1, 20)
    code = np.zeros((len(span), 2 * len(t)), int)
    for half, h in ((2, first), (4, second)):
        for i, m in enumerate(span):
            game, tables = planner.tables("game", half, int(m), False)
            for j, s in enumerate(t):
                c = game.clock_options(tables, int(s), 50, 2, 6, 3, 3)
                code[i, j + (0 if half == 2 else len(t))] = 3 if c.offense_calls_timeout else \
                    ("hurry", "normal", "drain").index(c.best_tempo)
    fig, ax = plt.subplots(figsize=(10, 3.4))
    clock = np.concatenate([game_clock(2, t), game_clock(4, t)])
    code = code[:, np.argsort(-clock)]  # left to right: kickoff to the end of the game
    ax.imshow(code, origin="lower", aspect="auto", interpolation="nearest",
              cmap=ListedColormap([ORANGE, "#dddddd", BLUE, VIOLET]), vmin=0, vmax=3,
              extent=(60, 0, span[0] - 0.5, span[-1] + 0.5))
    ax.set(xlabel="Game minutes left", ylabel="Offense margin", xlim=(60, 0))
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (ORANGE, "#dddddd", BLUE, VIOLET)]
    ax.legend(handles, ["hurry", "normal", "drain", "timeout"], loc="upper left", bbox_to_anchor=(1, 1),
              frameon=False)
    ax.set_title("Offense tempo, 2nd & 6 at midfield, three timeouts each", loc="left")
    fig.tight_layout()
    fig.savefig(out / "tempo.png", dpi=180)
    plt.close(fig)
    summary["tempo"] = {name: round(float((code == i).mean()), 3)
                        for i, name in enumerate(("hurry", "normal", "drain", "timeout"))}
    (out / "maps.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


# ------------------------------------------------------------------ tournament

def second_half_kickoffs(raw_root: Path, season: int) -> pd.DataFrame:
    """The second-half kickoff of each regular-season game (nflverse ``posteam`` receives a kickoff)."""
    pbp = pd.read_parquet(raw_root / f"play_by_play_{season}.parquet")
    rows = pbp[pbp.season_type.eq("REG") & pbp.qtr.eq(3) & pbp.play_type.eq("kickoff") & pbp.posteam.notna()]
    rows = rows.sort_values(["game_id", "order_sequence"]).groupby("game_id").head(1)
    rows = rows[rows.posteam_score.notna() & rows.defteam_score.notna()]
    return pd.DataFrame({"game_id": rows.game_id, "kicker": rows.defteam, "receiver": rows.posteam,
                         "kicker_score": rows.defteam_score.astype(int),
                         "receiver_score": rows.posteam_score.astype(int)}).reset_index(drop=True)


def _start(task: dict) -> tuple[GameState, HalfContext]:
    s = task["start"]
    if task["quarter"] == 4:
        return start_state(pd.Series(s)), HalfContext(4)
    if task["quarter"] == 3:
        state = GameState(s["kicker"], s["receiver"], 65.0, 1, 10.0, s["kicker_score"], s["receiver_score"], 3,
                          900.0, phase="kickoff")
        return state, HalfContext(3, s["receiver"])
    return GameState("A", "B", 65.0, 1, 10.0, 0, 0, 1, 900.0, phase="kickoff"), HalfContext(1, "A")


def _play(task: dict) -> dict:
    state, context = _start(task)
    a, b = state.offense, state.defense
    coaches = {a: _W["coaches"][task["a"]], b: _W["coaches"][task["b"]]}
    rng = np.random.default_rng(task["seed"])
    started = time.time()
    kw = {"kernel": _W["kernel"], "models": _W["models"], "rng": rng}
    if task["quarter"] == 4:
        result = play_half(state, a, coaches, context, end_value=wtl, **kw)
    else:
        result = play_game(state, a, coaches, context, **kw)
    actions = {f"{'A' if team == a else 'B'}:{name}": n for (team, name), n in result.actions.items()}
    start_margin = state.offense_score - state.defense_score
    return {**{k: task[k] for k in ("scenario_id", "pair", "seat", "rep", "seed", "a", "b", "quarter")},
            "start_margin": start_margin, "utility_a": result.utility, "final_margin_a": result.margin,
            "plays": result.plays, "status": result.status, "actions": actions, "seconds": time.time() - started}


def tournament(args, planner: Planner, kernel, models) -> list[dict]:
    late = scenarios(args.raw_root, args.season)
    late = late[late.qtr.eq(4)]
    late = late.sample(min(args.late_starts, len(late)), random_state=args.seed).reset_index(drop=True)
    kicks = second_half_kickoffs(args.raw_root, args.season).head(args.kickoff_limit)
    starts = {1: [{}] * args.opening_reps, 3: kicks.to_dict("records"), 4: late.to_dict("records")}
    reps = {1: 1, 3: args.reps, 4: args.reps}
    tasks = []
    for quarter, rows in starts.items():
        for pair in SETS[quarter]:
            x, y = pair.split("|")
            for i, row in enumerate(rows):
                for rep in range(reps[quarter]):
                    seed = int(np.random.default_rng([args.seed, quarter, i, rep]).integers(1 << 62))
                    for seat, (a, b) in enumerate(((x, y), (y, x))):
                        tasks.append({"start": row, "scenario_id": i, "pair": pair, "seat": seat, "rep": rep,
                                      "seed": seed, "a": a, "b": b, "quarter": quarter})
    policy = EmpiricalPolicy.from_files(args.dataset, args.raw_root, tuple(range(2021, args.season)))
    _W.update(kernel=kernel, models=models,
              coaches={"empirical": EmpiricalCoach(policy, EmpiricalClockPolicy(models.clock)),
                       "half": SolverCoach(planner, "half"), "game": GameCoach(planner)})
    started, records = time.time(), []
    with mp.get_context("fork").Pool(args.workers) as pool:
        for i, record in enumerate(pool.imap_unordered(_play, tasks, chunksize=4), 1):
            records.append(record)
            if i % 100 == 0:
                print(f"{i}/{len(tasks)} games, {time.time() - started:.0f}s", flush=True)
    frame = pd.DataFrame(records).sort_values(["quarter", "pair", "scenario_id", "rep", "seat"])
    frame.to_json(args.output / "games.jsonl.gz", orient="records", lines=True, compression="gzip")
    results = summarize(frame)
    for r in results:
        r["start"] = {1: "opening kickoff", 3: "second-half kickoff", 4: "late Q4"}[r.pop("quarter")]
    summary = {"season": args.season, "seed": args.seed, "late_q4_starts": len(late),
               "second_half_kickoffs": len(kicks), "opening_kickoff_games": args.opening_reps, "reps": args.reps,
               "empirical_seasons": list(range(2021, args.season)), "seconds": round(time.time() - started),
               "status": frame.status.value_counts().to_dict(),
               "mean_seconds_per_game": frame.groupby("quarter").seconds.mean().round(1).to_dict(),
               "results": results}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    for r in results:
        print(f"{r['start']:>20} {r['x']:>9} vs {r['y']:<9} score {r['x_score']:.3f} "
              f"[{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}] points {r['x_points']:+.2f} "
              f"[{r['points_ci95'][0]:+.2f}, {r['points_ci95'][1]:+.2f}] n={r['scenarios']}")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--dataset", type=Path, default=Path("data/dataset/scrimmage.parquet"))
    parser.add_argument("--kernel-dir", type=Path, default=Path("data/kernel"))
    parser.add_argument("--leaf", type=Path, default=DEFAULT_PATH)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/game/tables"))
    parser.add_argument("--output", type=Path, default=Path("reports/whole-game"))
    parser.add_argument("--scratch", type=Path, help="shared memory for solving (default $TMPDIR)")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--cap", type=int, default=Planner.WHOLE_CAP, help="largest margin with its own table")
    parser.add_argument("--season", type=int, default=2024)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--reps", type=int, default=4, help="repetitions per real start")
    parser.add_argument("--late-starts", type=int, default=193, help="late-Q4 starts (193 is the 2024 pool)")
    parser.add_argument("--opening-reps", type=int, default=400, help="games from the opening kickoff")
    parser.add_argument("--kickoff-limit", type=int, help="play only this many second-half kickoffs (smoke runs)")
    parser.add_argument("--max-to-go", type=int, default=20, help="largest yards to go planned (smoke runs: 2)")
    parser.add_argument("--steps", default="solve,maps,tournament")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    kernel, models = ScrimmageKernel.load(args.kernel_dir), Models.load()
    leaf = WinProbability.load(args.leaf)
    planner = Planner(kernel.params, models, leaf, horizon=120, cache_dir=args.cache_dir, leaf_path=args.leaf,
                      keep=8, max_to_go=args.max_to_go)
    planner.whole_cap, planner.solve_workers, planner.solve_scratch = args.cap, args.workers, args.scratch
    steps = args.steps.split(",")
    if "solve" in steps:
        solve(planner, args.output)
    if "maps" in steps:
        print(json.dumps(maps(planner, leaf, args.output))[:2000], flush=True)
    if "tournament" in steps:
        planner.half(4)
        warm(planner.whole(4), range(-args.cap - 8, args.cap + 9))
        warm(planner.whole(2), range(-args.cap - 8, args.cap + 9))
        warm(planner.half(4), range(-Planner.MARGIN_CAP[4] - 8, Planner.MARGIN_CAP[4] + 9))
        print(f"warm; max rss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB", flush=True)
        tournament(args, planner, kernel, models)


if __name__ == "__main__":
    main()
