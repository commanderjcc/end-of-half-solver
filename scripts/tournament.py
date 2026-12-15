"""End-of-half AI-coach tournament in the full simulator (cf. Melville et al.'s AI World Series).

Each scenario is a real end-of-half situation: the first scrimmage snap with
two minutes or less left in Q2 or Q4 of a regular-season game. Every
pairing plays each scenario from both seats. With the same seed for both
seats, coach X's score is half of [U_A(X as A) + 1 - U_A(Y as A)], where
U_A is team A's win probability at the end of the half. A score above ½
means X outperformed Y from identical situations. ``x_points`` is the same
comparison in net points scored over the rest of the half:
½[Δ_A(X as A) - Δ_A(Y as A)], where Δ_A is the change in team A's margin.

Coaches: empirical, lindsey, possession, half, the expected-points coaches epa
and epa-possession (``end_of_half.epa``; fit their model with
``scripts/fit_expected_points.py``), and the tree-search coaches mcts and
mcts-epa (``end_of_half.mcts``).

uv run python scripts/tournament.py --season 2024 --scenarios 150 --reps 4 --workers 6

``--quick`` trades accuracy for iteration speed: 40 scenarios per quarter, 2 reps, yards to go
planned up to 10 instead of 20, and output to reports/tournament-quick. Explicit flags override it.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import time
from pathlib import Path

import numpy as np
import pandas as pd
from football_transition.core.dataset import DEFENSE
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models
from football_transition.transition.clock import EmpiricalClockPolicy
from football_transition.transition.empirical_policy import EmpiricalPolicy

from end_of_half.coaches import (
    KINDS,
    PLANNING_SOURCES,
    EmpiricalCoach,
    ExploitCoach,
    Planner,
    SolverCoach,
    shrink_prevent,
)
from end_of_half.epa import DEFAULT_PATH as EP_PATH
from end_of_half.epa import EPA_MARGIN_CAP, EPAGame, EPALeaf, ExpectedPoints
from end_of_half.mcts import EPAMCTSCoach, MCTSCoach
from end_of_half.play import HalfContext, play_half
from end_of_half.quarter_clock import fit_quarter_clocks
from end_of_half.rl import QModel, RLCoach
from end_of_half.value import DEFAULT_PATH, WinProbability, receives_second_half

QUICK = {"scenarios": 40, "reps": 2, "max_to_go": 10, "output": Path("reports/tournament-quick")}
FULL = {"scenarios": 150, "reps": 4, "max_to_go": 20, "output": Path("reports/tournament")}
PAIRS = (("possession", "empirical"), ("lindsey", "empirical"), ("possession", "lindsey"))
SNAPS = ("run", "pass", "punt", "field_goal", "qb_kneel", "qb_spike", "no_play")
MARGIN_LIMIT = {2: 14, 4: 16}
# Tables each worker keeps in memory (~120 MB each at max_to_go 20). A game needs one per
# solver kind and offense margin; with 2, workers rebuilt tables and games at most snaps.
KEEP_TABLES = 8
# Opt-in variants of the half solver: coach -> planners whose half tables it reads. Its defense and
# kickoffs use the first, its offense and tries the last. Planners: "base" (the --no-prevent setting),
# "no_prevent" (never plans for Prevent), "shrunk" (Prevent's laws shrunk toward the other calls).
HALF_PLANNERS = {"half": ("base",), "half_exploit": ("base",), "rl": ("base",), "half_no_prevent": ("no_prevent",),
                 "half_shrunk": ("shrunk",), "half_robust": ("base", "no_prevent"),
                 "half_quarter_clock": ("quarter_clock",)}
VARIANTS = {"half_no_prevent", "half_shrunk", "half_robust"}
SOLVERS = set(KINDS) | {"epa", "epa-possession"} | HALF_PLANNERS.keys()  # coaches that read pre-solved tables
COACHES = SOLVERS | {"empirical", "mcts", "mcts-epa"}
_W: dict = {}


def scenarios(raw_root: Path, season: int) -> pd.DataFrame:
    """First snap at or under 2:00 of each Q2 and Q4, with competitive margins."""
    pbp = pd.read_parquet(raw_root / f"play_by_play_{season}.parquet")
    rows = pbp[pbp.season_type.eq("REG") & pbp.qtr.isin([2, 4]) & pbp.down.isin([1, 2, 3, 4])
               & pbp.posteam.notna() & pbp.play_type.isin(SNAPS) & pbp.quarter_seconds_remaining.between(1, 120)
               & pbp.yardline_100.between(1, 99)]
    rows = rows.sort_values(["game_id", "order_sequence"]).groupby(["game_id", "qtr"]).head(1).copy()
    rows["margin"] = rows.posteam_score - rows.defteam_score
    rows = rows[np.abs(rows.margin) <= rows.qtr.map(MARGIN_LIMIT)]
    rows["receives"] = receives_second_half(rows)
    rows["second_half_receiver"] = np.where(rows.receives == 1, rows.posteam, rows.defteam)
    cols = ["game_id", "qtr", "posteam", "defteam", "yardline_100", "down", "ydstogo", "posteam_score",
            "defteam_score", "quarter_seconds_remaining", "posteam_timeouts_remaining",
            "defteam_timeouts_remaining", "margin", "second_half_receiver"]
    return rows[cols].reset_index(drop=True)


def seasons_arg(text: str) -> tuple[int, ...]:
    first, _, last = text.partition("-")
    return tuple(range(int(first), int(last or first) + 1))


def start_state(row) -> GameState:
    return GameState(row.posteam, row.defteam, float(row.yardline_100), int(row.down),
                     float(min(row.ydstogo, row.yardline_100)), int(row.posteam_score), int(row.defteam_score),
                     int(row.qtr), float(row.quarter_seconds_remaining),
                     offense_timeouts=int(row.posteam_timeouts_remaining),
                     defense_timeouts=int(row.defteam_timeouts_remaining))


def _init(args: dict) -> None:
    kernel = ScrimmageKernel.load(args["kernel_dir"])
    models = Models.load()
    leaf = WinProbability.load(args["leaf"])
    no_prevent = tuple(c for c in DEFENSE if c != "prevent")
    calls = no_prevent if args["no_prevent"] else DEFENSE
    setup = {"base": (kernel.params, calls), "no_prevent": (kernel.params, no_prevent),
             "shrunk": (shrink_prevent(kernel.params, args["prevent_shrink"]), DEFENSE)}
    planners = {name: Planner(params, models, leaf, horizon=120, cache_dir=args["cache_dir"], leaf_path=args["leaf"],
                              defense_calls=c, keep=KEEP_TABLES, max_to_go=args["max_to_go"])
                for name, (params, c) in setup.items()}
    planner = planners["base"]
    policy = EmpiricalPolicy.from_files(args["dataset"], args["raw_root"], args["empirical_seasons"])
    exploited = policy if args["exploit_seasons"] == args["empirical_seasons"] else \
        EmpiricalPolicy.from_files(args["dataset"], args["raw_root"], args["exploit_seasons"])
    coaches = {"empirical": EmpiricalCoach(policy, EmpiricalClockPolicy(models.clock)),
               **{kind: SolverCoach(planner, kind) for kind in KINDS},
               **{name: SolverCoach(planners[HALF_PLANNERS[name][0]], "half", name, planners[HALF_PLANNERS[name][-1]])
                  for name in VARIANTS},
               "half_exploit": ExploitCoach(planner, exploited),
               "mcts": MCTSCoach(planner, kernel, simulations=args["mcts_simulations"],
                                 max_depth=args["mcts_depth"])}
    if args["epa"]:
        epa_planner = Planner(kernel.params, models, EPALeaf(ExpectedPoints.load(args["ep"])), horizon=120,
                              cache_dir=args["cache_dir"], leaf_path=args["ep"], defense_calls=calls, keep=2,
                              margin_cap=EPA_MARGIN_CAP, game_class=EPAGame, max_to_go=args["max_to_go"],
                              sources=(*PLANNING_SOURCES, "epa.py"), disk_dtype=np.float32)
        coaches["epa"] = SolverCoach(epa_planner, "lindsey", "epa")
        coaches["epa-possession"] = SolverCoach(epa_planner, "possession", "epa-possession")
        coaches["mcts-epa"] = EPAMCTSCoach(epa_planner, kernel, simulations=args["mcts_simulations"],
                                           max_depth=args["mcts_depth"])
    if (rl_model := args.get("rl_model")) is not None:
        coaches["rl"] = RLCoach(coaches["half"], rl_model)
    if (quarter_params := args.get("quarter_params")) is not None:
        quarter_clock = Planner(kernel.params, models, leaf, cache_dir=args["cache_dir"], leaf_path=args["leaf"],
                                defense_calls=calls, keep=KEEP_TABLES, max_to_go=args["max_to_go"],
                                quarter_params=quarter_params)
        planners["quarter_clock"] = quarter_clock
        coaches["half_quarter_clock"] = SolverCoach(quarter_clock, "half", "half_quarter_clock")
    _W.update(kernel=kernel, models=models, planner=planner, planners=planners, coaches=coaches)


def _solve(key: tuple) -> tuple:
    started = time.time()
    if key[0] in _W["planners"]:  # a quarter of half tables
        _W["planners"][key[0]].tables("half", *key[1:])
        return key, time.time() - started
    coach = _W["coaches"][key[0]]
    coach.planner.tables(coach.kind, *key[1:])
    return key, time.time() - started


def planning_keys(caps: dict[str, dict[int, int]]) -> list[tuple]:
    """Every (coach, quarter, margin, receives) key to pre-solve, clamped to the coach's cap.

    One key per half planner and quarter solves all of that quarter's margins together; those go first.
    """
    planners = sorted({p for k in caps if k in HALF_PLANNERS for p in HALF_PLANNERS[k]})
    halves = [(p, q, 0, False) for p in planners for q in (2, 4)]
    caps = {k: cap for k, cap in caps.items() if k in SOLVERS and k not in HALF_PLANNERS}
    keys = [(k, 4, m, False) for k, cap in sorted(caps.items()) for m in range(-cap[4], cap[4] + 1)]
    keys += [(k, 2, m, r) for k, cap in sorted(caps.items()) for m in range(-cap[2], cap[2] + 1)
             for r in (False, True)]
    return halves + sorted(keys, key=lambda key: (abs(key[2]), key))


def _play(task: dict) -> dict:
    w = _W
    row = pd.Series(task["scenario"])
    state = start_state(row)
    context = HalfContext(int(row.qtr), row.second_half_receiver if row.qtr == 2 else None)
    a, b = row.posteam, row.defteam
    coach_a, coach_b = w["coaches"][task["a"]], w["coaches"][task["b"]]
    planner: Planner = w["planner"]
    receives_a = context.quarter == 2 and context.second_half_receiver == a
    started = time.time()
    rl = next((c for c in (coach_a, coach_b) if isinstance(c, RLCoach)), None)
    deviations = rl.deviations if rl else 0
    result = play_half(state, a, {a: coach_a, b: coach_b}, context, kernel=w["kernel"], models=w["models"],
                       rng=np.random.default_rng(task["seed"]),
                       end_value=lambda m: planner.end_value(context.quarter, m, receives_a))
    actions = {f"{'A' if team == a else 'B'}:{name}": n for (team, name), n in result.actions.items()}
    record = {**{k: task[k] for k in ("scenario_id", "pair", "seat", "rep", "seed", "a", "b")},
              "quarter": int(row.qtr), "start_margin": int(row.margin), "utility_a": result.utility,
              "final_margin_a": result.margin, "plays": result.plays, "status": result.status, "actions": actions,
              "seconds": time.time() - started}
    if "rl" in w["coaches"]:
        record["rl_deviations"] = rl.deviations - deviations if rl else 0
    return record


def summarize(records: pd.DataFrame, n_boot: int = 2000, seed: int = 0) -> list[dict]:
    rng = np.random.default_rng(seed)
    out = []
    for (pair, quarter), group in records.groupby(["pair", "quarter"]):
        x, y = pair.split("|")
        ok = group.groupby(["scenario_id", "rep"]).status.transform(lambda s: (s == "complete").all())
        group = group[ok]
        first = group[group.seat == 0].set_index(["scenario_id", "rep"]).utility_a
        second = group[group.seat == 1].set_index(["scenario_id", "rep"]).utility_a
        score = (0.5 * (first + 1 - second.reindex(first.index))).groupby(level=0).mean()
        gain = (group.final_margin_a - group.start_margin).to_numpy()
        gain = pd.Series(np.where(group.seat == 0, gain, -gain), index=[group.scenario_id, group.rep])
        points = (0.5 * gain.groupby(level=[0, 1]).sum()).groupby(level=0).mean()
        draws = [rng.choice(score.size, score.size) for _ in range(n_boot)]
        lo, hi = np.percentile([score.to_numpy()[d].mean() for d in draws], [2.5, 97.5])
        plo, phi = np.percentile([points.reindex(score.index).to_numpy()[d].mean() for d in draws], [2.5, 97.5])
        out.append({"pair": pair, "x": x, "y": y, "quarter": int(quarter), "scenarios": int(score.size),
                    "games": len(group), "x_score": float(score.mean()), "ci95": [float(lo), float(hi)],
                    "x_points": float(points.mean()), "points_ci95": [float(plo), float(phi)],
                    "dropped_games": int((~ok).sum())})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--dataset", type=Path, default=Path("data/dataset/scrimmage.parquet"))
    parser.add_argument("--kernel-dir", type=Path, default=Path("data/kernel"))
    parser.add_argument("--leaf", type=Path, default=DEFAULT_PATH)
    parser.add_argument("--ep", type=Path, default=EP_PATH, help="expected-points model for the EPA coaches")
    parser.add_argument("--cache-dir", type=Path, default=Path("data/game/tables"))
    parser.add_argument("--season", type=int, default=2024)
    parser.add_argument("--scenarios", type=int, help="per quarter (default 150, quick 40)")
    parser.add_argument("--scenario-limit", type=int, help="play this many of the drawn scenarios per quarter")
    parser.add_argument("--reps", type=int, help="default 4, quick 2")
    parser.add_argument("--max-to-go", type=int, help="largest yards to go the solvers plan for (default 20, quick 10)")
    parser.add_argument("--quick", action="store_true", help="fewer games and a coarser plan, for fast iteration")
    parser.add_argument("--pairs", default=",".join(f"{x}|{y}" for x, y in PAIRS))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--paired-seeds", action="store_true", help="reuse scenario/repetition seeds across pairings")
    parser.add_argument("--no-prevent", action="store_true", help="solver coaches never call or plan for Prevent")
    parser.add_argument("--mcts-simulations", type=int, default=512, help="trajectories per MCTS decision")
    parser.add_argument("--mcts-depth", type=int, default=80, help="simulator transitions per trajectory")
    parser.add_argument("--prevent-shrink", type=float, default=0.5,
                        help="weight half_shrunk moves Prevent's laws toward the other calls' mean (default 0.5)")
    parser.add_argument("--empirical-seasons", type=seasons_arg,
                        help="seasons the empirical coach is fit on, e.g. 2021-2023 (default 2021 to season - 1)")
    parser.add_argument("--exploit-seasons", type=seasons_arg,
                        help="seasons whose empirical call mix half_exploit best-responds to (default: the empirical "
                             "coach's)")
    parser.add_argument("--output", type=Path, help="default reports/tournament, quick reports/tournament-quick")
    parser.add_argument("--rl-model", type=Path, help="Q model from scripts/rl_train.py; adds the `rl` coach")
    parser.add_argument("--rl-margin", type=float, help="override the model's deviation margin")
    args = parser.parse_args()
    for name, value in (QUICK if args.quick else FULL).items():
        if getattr(args, name) is None:
            setattr(args, name, value)
    if args.mcts_simulations < 1 or args.mcts_depth < 1:
        parser.error("MCTS simulations and depth must be positive")
    if args.scenario_limit is not None and not 1 <= args.scenario_limit <= args.scenarios:
        parser.error("--scenario-limit must be between 1 and --scenarios")
    names = {name for pair in args.pairs.split(",") for name in pair.split("|")}
    if names - COACHES:
        parser.error("unknown coach in --pairs")
    args.empirical_seasons = args.empirical_seasons or tuple(range(2021, args.season))
    args.exploit_seasons = args.exploit_seasons or args.empirical_seasons
    if not 0.0 <= args.prevent_shrink <= 1.0:
        parser.error("--prevent-shrink must lie in [0, 1]")
    if args.no_prevent and names & VARIANTS:
        parser.error("--no-prevent changes what the half_* variants mean; run them without it")
    rl_model = None
    if "rl" in names:
        if args.rl_model is None:
            parser.error("the rl coach needs --rl-model (fit it with scripts/rl_train.py)")
        try:
            rl_model = QModel.load(args.rl_model, args.rl_margin)
        except OSError as error:
            parser.error(f"cannot read --rl-model {args.rl_model}: {error.strerror}")
    quarter_params = None
    if "half_quarter_clock" in names:
        if any(year >= args.season for year in args.empirical_seasons):
            parser.error("half_quarter_clock needs --empirical-seasons earlier than --season")
        try:
            quarter_params = fit_quarter_clocks(ScrimmageKernel.load(args.kernel_dir).params,
                                                args.dataset, args.empirical_seasons)
        except ValueError as error:
            parser.error(str(error))

    pool = scenarios(args.raw_root, args.season)
    rng = np.random.default_rng(args.seed)
    chosen = pd.concat([g.sample(min(args.scenarios, len(g)), random_state=int(rng.integers(1 << 31)))
                        for _, g in pool.groupby("qtr")]).reset_index(drop=True)
    chosen["scenario_id"] = np.arange(len(chosen))
    if args.scenario_limit is not None:
        chosen = chosen.groupby("qtr").head(args.scenario_limit)
    tasks = []
    for pair in args.pairs.split(","):
        x, y = pair.split("|")
        for row in chosen.itertuples(index=False):
            for rep in range(args.reps):
                if args.paired_seeds:
                    game_rng = np.random.default_rng([args.seed, row.scenario_id, rep])
                    seed = int(game_rng.integers(1 << 62))
                else:
                    seed = int(rng.integers(1 << 62))
                for seat, (a, b) in enumerate(((x, y), (y, x))):
                    tasks.append({"scenario": row._asdict(), "scenario_id": row.scenario_id, "pair": pair,
                                  "seat": seat, "rep": rep, "seed": seed, "a": a, "b": b})
    # Group work by planning key so each worker's table cache is reused.
    tasks.sort(key=lambda t: (t["scenario"]["qtr"], t["scenario"]["margin"], t["pair"], t["scenario_id"]))
    kinds = names - {"empirical"}
    epa = any("epa" in k for k in kinds)
    if epa and not args.ep.exists():
        parser.error(f"{args.ep} is missing; fit it with scripts/fit_expected_points.py")
    init = {k: getattr(args, k) for k in ("kernel_dir", "leaf", "ep", "cache_dir", "dataset", "raw_root", "season",
                                          "no_prevent", "max_to_go", "mcts_simulations", "mcts_depth", "prevent_shrink",
                                          "empirical_seasons", "exploit_seasons")} | {
        "epa": epa, "rl_model": rl_model, "quarter_params": quarter_params,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    started = time.time()
    records = []
    with mp.get_context("fork").Pool(args.workers, initializer=_init, initargs=(init,)) as workers:
        # Solve every planning key once, spread across workers, before any game needs it.
        caps = {k: EPA_MARGIN_CAP if k.startswith("epa") else Planner.MARGIN_CAP for k in kinds}
        keys = planning_keys(caps)
        for i, (key, seconds) in enumerate(workers.imap_unordered(_solve, keys), 1):
            print(f"solved {i}/{len(keys)} {key} in {seconds:.0f}s", flush=True)
        # Contiguous blocks (about four per worker) keep each worker on few margins; small chunks
        # spread every worker over all margins, and rebuilding games and tables dominated.
        chunk = max(8, -(-len(tasks) // (4 * args.workers)))
        for i, record in enumerate(workers.imap(_play, tasks, chunksize=chunk), 1):
            records.append(record)
            if i % 200 == 0:
                print(f"{i}/{len(tasks)} games, {time.time() - started:.0f}s", flush=True)
    frame = pd.DataFrame(records)
    frame.to_json(args.output / "games.jsonl", orient="records", lines=True)
    chosen.to_csv(args.output / "scenarios.csv", index=False)
    summary = {"season": args.season, "scenarios_per_quarter": args.scenarios, "reps": args.reps,
               "max_to_go": args.max_to_go, "seconds": round(time.time() - started),
               "solver_defense_calls": "no Prevent" if args.no_prevent else "all four",
               "mcts_simulations": args.mcts_simulations, "mcts_depth": args.mcts_depth,
               "prevent_shrink": args.prevent_shrink, "empirical_seasons": list(args.empirical_seasons),
               "exploit_seasons": list(args.exploit_seasons),
               "seed": args.seed, "scenario_pool": {int(q): int(n) for q, n in pool.qtr.value_counts().items()},
               "status": frame.status.value_counts().to_dict(), "results": summarize(frame)}
    if args.scenario_limit is not None:
        summary["scenario_limit"] = args.scenario_limit
    if args.paired_seeds:
        summary["paired_seeds"] = True
    (args.output / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    for r in summary["results"]:
        print(f"Q{r['quarter']} {r['x']:>14} vs {r['y']:<14} score {r['x_score']:.3f} "
              f"[{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}] points {r['x_points']:+.2f} "
              f"[{r['points_ci95'][0]:+.2f}, {r['points_ci95'][1]:+.2f}] n={r['scenarios']}")


if __name__ == "__main__":
    main()
