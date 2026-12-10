"""Do the headline results survive when the true scrimmage kernel is another posterior draw?

The shipped simulator and every planner use the posterior mean of football-mdp's hierarchical
Bayesian kernel (``data/kernel/cells.npz`` holds 4,000 NUTS draws). Here each of K posterior draws
plays the role of the true world. Slot 0 is the posterior mean itself (a control that must reproduce
the final tournament and the insights report); slots 1..K are draws chosen with ``--draw-seed``.

For each slot:

- ``half`` planned on the fitted (mean) kernel plays ``empirical`` in a simulator that uses the draw,
  with the final tournament's protocol: the same 2024 scenario draw (seed 2026, 100 per quarter),
  4 repetitions, both seats, and paired game seeds from (2026, scenario, repetition).
- ``half_oracle``, planned on the draw itself, plays the same games: the cost of misspecification is
  the paired difference between the two.
- The insights report's Prevent numbers are recomputed with the draw's own equilibrium: Prevent's
  selected share on 2025 states, and its value to the defense (current snap and whole half).

Opt-in and ORC-sized; see ``scripts/kernel_uncertainty.sbatch`` and reports/kernel-uncertainty/README.md.

  # 1. solve the half tables (one CPU per slot x quarter x defense set; slot 0 is the fitted kernel,
  #    which every slot's `half` plans on, so a cold cache must solve it before any play job starts)
  python scripts/kernel_uncertainty.py solve --slot 3 --quarter 2 --calls full
  # 2. play and recompute the insights for one slot
  python scripts/kernel_uncertainty.py play --slot 3 --workers 24
  # 3. pool every slot into the report
  python scripts/kernel_uncertainty.py report
"""
from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import time
from pathlib import Path

import numpy as np
import pandas as pd
from football_transition.core.dataset import DEFENSE
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models
from football_transition.transition.clock import EmpiricalClockPolicy
from football_transition.transition.empirical_policy import EmpiricalPolicy
from tournament import scenarios, start_state  # scripts/ is on sys.path

from end_of_half.coaches import EmpiricalCoach, Planner, SolverCoach
from end_of_half.play import HalfContext, play_half
from end_of_half.value import DEFAULT_PATH, WinProbability

SEED = 2026  # the final tournament's scenario and game seed
SCENARIOS, REPS = 100, 4
EMPIRICAL_SEASONS = (2021, 2022, 2023)
NO_PREVENT = tuple(c for c in DEFENSE if c != "prevent")
CALLS = {"full": DEFENSE, "no_prevent": NO_PREVENT}
PAIRS = (("half", "empirical"), ("half_oracle", "empirical"))
KEEP = 4
OUT = Path("reports/kernel-uncertainty")
_W: dict = {}


def draw_indices(k: int, seed: int, n_draws: int) -> list[int]:
    """Posterior draw indices for slots 1..k; the first k of one permutation, so a larger K nests a smaller."""
    if not 1 <= k <= n_draws:
        raise ValueError(f"K must lie in 1..{n_draws}, got {k}")
    return [int(i) for i in np.random.default_rng(seed).permutation(n_draws)[:k]]


def true_kernel(kernel: ScrimmageKernel, slot: int, k: int, seed: int) -> tuple[ScrimmageKernel, int | None]:
    """Slot 0 is the fitted posterior mean; slot s >= 1 fixes one joint posterior draw."""
    if slot == 0:
        return kernel, None
    index = draw_indices(k, seed, kernel.n_draws)[slot - 1]
    # cells come from the saved NUTS draw; the conjugate parts (OOB, live time, turnovers) are drawn here.
    return kernel.draw(index, np.random.default_rng([seed, index])), index


def _planner(args, params, calls) -> Planner:
    leaf = WinProbability.load(args.leaf)
    return Planner(params, Models.load(), leaf, cache_dir=args.cache_dir, leaf_path=args.leaf, defense_calls=calls,
                   keep=KEEP)


def solve(args) -> None:
    kernel = ScrimmageKernel.load(args.kernel_dir)
    truth, index = true_kernel(kernel, args.slot, args.k, args.draw_seed)
    started = time.time()
    _planner(args, truth.params, CALLS[args.calls]).half(args.quarter)
    print(f"slot {args.slot} (draw {index}) Q{args.quarter} {args.calls}: {time.time() - started:.0f}s", flush=True)


def _init(args) -> None:
    kernel = ScrimmageKernel.load(args.kernel_dir)
    truth, _ = true_kernel(kernel, args.slot, args.k, args.draw_seed)
    models = Models.load()
    fitted = _planner(args, kernel.params, DEFENSE)
    oracle = _planner(args, truth.params, DEFENSE)
    policy = EmpiricalPolicy.from_files(args.dataset, args.raw_root, EMPIRICAL_SEASONS)
    coaches = {"empirical": EmpiricalCoach(policy, EmpiricalClockPolicy(models.clock)),
               "half": SolverCoach(fitted, "half"), "half_oracle": SolverCoach(oracle, "half", "half_oracle")}
    _W.update(truth=truth, models=models, fitted=fitted, coaches=coaches)


def _play(task: dict) -> dict:
    row = pd.Series(task["scenario"])
    context = HalfContext(int(row.qtr), row.second_half_receiver if row.qtr == 2 else None)
    a, b = row.posteam, row.defteam
    receives_a = context.quarter == 2 and context.second_half_receiver == a
    # Utility is the leaf at the end of the half; it does not depend on the kernel.
    result = play_half(start_state(row), a, {a: _W["coaches"][task["a"]], b: _W["coaches"][task["b"]]}, context,
                       kernel=_W["truth"], models=_W["models"], rng=np.random.default_rng(task["seed"]),
                       end_value=lambda m: _W["fitted"].end_value(context.quarter, m, receives_a))
    return {**{k: task[k] for k in ("scenario_id", "pair", "seat", "rep", "seed")}, "quarter": int(row.qtr),
            "start_margin": int(row.margin), "utility_a": result.utility, "final_margin_a": result.margin,
            "status": result.status}


def tournament_draw(raw_root: Path) -> pd.DataFrame:
    """The final tournament's 100-per-quarter 2024 scenario draw (``tournament.py`` with seed 2026)."""
    pool = scenarios(raw_root, 2024)
    rng = np.random.default_rng(SEED)
    chosen = pd.concat([g.sample(min(SCENARIOS, len(g)), random_state=int(rng.integers(1 << 31)))
                        for _, g in pool.groupby("qtr")]).reset_index(drop=True)
    chosen["scenario_id"] = np.arange(len(chosen))
    return chosen


def _insights(job: tuple) -> tuple[int, dict]:
    """The insights report's Prevent summary for one quarter, with the slot's own equilibrium."""
    import insights

    args, quarter = job
    kernel = ScrimmageKernel.load(args.kernel_dir)
    truth, _ = true_kernel(kernel, args.slot, args.k, args.draw_seed)
    states = insights.observed_states(pd.read_parquet(args.dataset), args.raw_root)
    rows = insights.snap_rows(states[states.quarter.eq(quarter)], _planner(args, truth.params, DEFENSE),
                              _planner(args, truth.params, NO_PREVENT))
    return quarter, {"all": insights.summary(rows),
                     "margin_bin": {m: insights.summary(rows[rows.margin_bin.eq(m)]) for m in insights.MARGIN}}


def play(args) -> None:
    kernel = ScrimmageKernel.load(args.kernel_dir)
    _, index = true_kernel(kernel, args.slot, args.k, args.draw_seed)
    chosen = tournament_draw(args.raw_root)
    # Slot 0's oracle is the fitted planner, so its games would repeat half's.
    pairs = PAIRS[:1] if args.slot == 0 else PAIRS
    tasks = []
    for x, y in pairs:
        for row in chosen.itertuples(index=False):
            for rep in range(REPS):
                seed = int(np.random.default_rng([SEED, row.scenario_id, rep]).integers(1 << 62))
                for seat, (a, b) in enumerate(((x, y), (y, x))):
                    tasks.append({"scenario": row._asdict(), "scenario_id": row.scenario_id, "pair": f"{x}|{y}",
                                  "seat": seat, "rep": rep, "seed": seed, "a": a, "b": b})
    tasks.sort(key=lambda t: (t["scenario"]["qtr"], t["scenario"]["margin"], t["pair"], t["scenario_id"]))
    started = time.time()
    chunk = max(8, -(-len(tasks) // (4 * args.workers)))
    with mp.get_context("fork").Pool(args.workers, initializer=_init, initargs=(args,)) as pool:
        games = pd.DataFrame(pool.imap(_play, tasks, chunksize=chunk))
    print(f"{len(games)} games in {time.time() - started:.0f}s; {games.status.value_counts().to_dict()}", flush=True)
    with mp.get_context("fork").Pool(2) as pool:
        prevent = dict(pool.map(_insights, [(args, 2), (args, 4)]))
    print(f"insights done at {time.time() - started:.0f}s", flush=True)
    out = args.output / "slots"
    out.mkdir(parents=True, exist_ok=True)
    games.to_csv(out / f"games_{args.slot:02d}.csv.gz", index=False)
    meta = {"slot": args.slot, "draw_index": index, "k": args.k, "draw_seed": args.draw_seed,
            "status": games.status.value_counts().to_dict(), "seconds": round(time.time() - started),
            "prevent": {f"Q{q}": v for q, v in prevent.items()}}
    (out / f"slot_{args.slot:02d}.json").write_text(json.dumps(meta, indent=1, allow_nan=False) + "\n")


# ---------- report ----------

def scenario_scores(games: pd.DataFrame) -> pd.DataFrame:
    """Per (pair, quarter, scenario) paired score ½[U_A(X as A) + 1 − U_A(Y as A)], averaged over reps."""
    if set(games.status) != {"complete"}:
        raise ValueError("incomplete games; the paired score needs every seat")
    idx = ["pair", "quarter", "scenario_id", "rep"]
    first = games[games.seat == 0].set_index(idx).utility_a
    second = games[games.seat == 1].set_index(idx).utility_a.reindex(first.index)
    if second.isna().any():
        raise ValueError("unpaired seats")
    return (0.5 * (first + 1 - second)).groupby(level=[0, 1, 2]).mean().rename("score").reset_index()


def bootstrap(matrix: np.ndarray, rng: np.random.Generator, n_boot: int = 2000, mode: str = "scenarios") -> list[float]:
    """95% percentile interval from a (slot x scenario) matrix, always resampling scenarios.

    ``scenarios`` keeps every slot; ``crossed`` also resamples slots (the posterior-averaged score: it shrinks
    toward the average over worlds as K grows); ``mixture`` picks one slot per replicate (the score in one
    unknown world drawn from the posterior, with scenario noise).
    """
    n_slot, n_scen = matrix.shape
    means = np.empty(n_boot)
    for b in range(n_boot):
        rows = {"scenarios": np.arange(n_slot), "crossed": rng.integers(n_slot, size=n_slot),
                "mixture": rng.integers(n_slot, size=1)}[mode]
        means[b] = matrix[np.ix_(rows, rng.integers(n_scen, size=n_scen))].mean()
    return [float(x) for x in np.percentile(means, [2.5, 97.5])]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def validate(metas: dict, games: dict, args, n_draws: int) -> None:
    """Refuse to pool stale or partial slots: the slot set, draw indices and every paired game must match."""
    if sorted(metas) != list(range(args.k + 1)):
        raise ValueError(f"expected slots 0..{args.k}, found {sorted(metas)}")
    indices = draw_indices(args.k, args.draw_seed, n_draws)
    for s, meta in metas.items():
        if meta["k"] != args.k or meta["draw_seed"] != args.draw_seed:
            raise ValueError(f"slot {s} was run with K={meta['k']}, seed {meta['draw_seed']}")
        if meta["draw_index"] != (None if s == 0 else indices[s - 1]):
            raise ValueError(f"slot {s} has draw {meta['draw_index']}, expected {indices[s - 1]}")
        g = games[s]
        pairs = [f"{x}|{y}" for x, y in (PAIRS[:1] if s == 0 else PAIRS)]
        expected = pd.MultiIndex.from_product([pairs, range(2 * SCENARIOS), range(REPS), (0, 1)])
        got = pd.MultiIndex.from_frame(g[["pair", "scenario_id", "rep", "seat"]])
        if got.has_duplicates or not got.sort_values().equals(expected.sort_values()):
            raise ValueError(f"slot {s} lacks the complete pair x scenario x rep x seat grid")
        if not g.quarter.eq(np.where(g.scenario_id < SCENARIOS, 2, 4)).all():
            raise ValueError(f"slot {s} has scenarios in the wrong quarter")
        seeds = [int(np.random.default_rng([SEED, i, r]).integers(1 << 62)) for i, r in zip(g.scenario_id, g.rep)]
        if not np.array_equal(g.seed.to_numpy(dtype=np.int64), np.array(seeds, dtype=np.int64)):
            raise ValueError(f"slot {s} games do not use the tournament's paired seeds")


def report(args) -> None:
    src = args.output / "slots"
    metas = {m["slot"]: m for m in (json.loads(p.read_text()) for p in sorted(src.glob("slot_*.json")))}
    games = {s: pd.read_csv(src / f"games_{s:02d}.csv.gz") for s in metas}
    with np.load(args.kernel_dir / "cells.npz") as cells:
        n_draws = len(cells["mech"])
    validate(metas, games, args, n_draws)
    scores = pd.concat([scenario_scores(g).assign(slot=s) for s, g in games.items()])
    rng = np.random.default_rng(0)
    draws = sorted(s for s in metas if s > 0)
    per_slot, pooled = [], {}
    for (pair, q, slot), g in scores.groupby(["pair", "quarter", "slot"]):
        v = g.sort_values("scenario_id").score.to_numpy()
        per_slot.append({"slot": int(slot), "draw_index": metas[slot]["draw_index"], "pair": pair, "quarter": int(q),
                         "score": float(v.mean()), "ci95": bootstrap(v[None], rng)})
    wide = scores[scores.slot.isin(draws)].pivot_table(index=["pair", "quarter", "slot"], columns="scenario_id",
                                                        values="score")
    for (pair, q), g in wide.groupby(level=[0, 1]):
        m = g.dropna(axis=1).to_numpy()
        slot_means = m.mean(1)
        pooled[f"{pair} Q{q}"] = {"score": float(m.mean()), "ci95_scenarios": bootstrap(m, rng),
                                  "ci95_draws_and_scenarios": bootstrap(m, rng, mode="crossed"),
                                  "ci95_one_world_mixture": bootstrap(m, rng, mode="mixture"),
                                  "draw_min": float(slot_means.min()), "draw_max": float(slot_means.max()),
                                  "draws_above_half": int((slot_means > 0.5).sum()),
                                  "draws_ci_above_half": None, "k": int(m.shape[0])}
    for key, p in pooled.items():
        pair, q = key.rsplit(" Q", 1)
        rows = [r for r in per_slot if r["pair"] == pair and r["quarter"] == int(q) and r["slot"] in draws]
        p["draws_ci_above_half"] = sum(r["ci95"][0] > 0.5 for r in rows)
    # Misspecification cost: oracle minus fitted half, paired by draw and scenario.
    cost = {}
    for q in (2, 4):
        diff = (wide.loc[("half_oracle|empirical", q)] - wide.loc[("half|empirical", q)]).dropna(axis=1).to_numpy()
        cost[f"Q{q}"] = {"oracle_minus_fitted": float(diff.mean()),
                         "ci95_draws_and_scenarios": bootstrap(diff, rng, mode="crossed"),
                         "ci95_one_world_mixture": bootstrap(diff, rng, mode="mixture"),
                         "per_draw": [float(x) for x in diff.mean(1)]}
    prevent = {}
    for q in ("Q2", "Q4"):
        rows = {s: metas[s]["prevent"][q]["all"] for s in metas}
        keys = ("half_prevent", "matched_observed_prevent", "whole_half_defense_wp_gain",
                "current_snap_defense_wp_gain", "current_snap_gain_at_least_0_1pp_share")
        prevent[q] = {k: {"fitted": rows[0][k], "draws": [rows[s][k] for s in draws]} for k in keys}
        prevent[q]["whole_half_defense_gain_quantiles"] = {
            "fitted": rows[0]["whole_half_defense_gain_quantiles"],
            "draws": [rows[s]["whole_half_defense_gain_quantiles"] for s in draws]}
        prevent[q]["down_4_8_whole_half_defense_wp_gain"] = {
            "fitted": metas[0]["prevent"][q]["margin_bin"]["Down 4–8"]["whole_half_defense_wp_gain"],
            "draws": [metas[s]["prevent"][q]["margin_bin"]["Down 4–8"]["whole_half_defense_wp_gain"] for s in draws]}
    inputs = {name: _sha256(path) for name, path in (("cells.npz", args.kernel_dir / "cells.npz"),
                                                      ("conjugate.npz", args.kernel_dir / "conjugate.npz"),
                                                      ("leaf", args.leaf))}
    summary = {"k": len(draws), "draw_seed": args.draw_seed, "posterior_draws": n_draws, "inputs_sha256": inputs,
               "draw_indices": [metas[s]["draw_index"] for s in draws],
               "per_slot": per_slot, "pooled": pooled, "misspecification": cost, "prevent": prevent}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=1, allow_nan=False) + "\n")
    figure(summary, args.output / "kernel_uncertainty.png")
    print(json.dumps({k: summary[k] for k in ("pooled", "misspecification")}, indent=1))


def figure(summary: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    ink, muted, grid = "#191919", "#666666", "#e6e6e6"
    fitted_c, oracle_c, base_c = "#257de0", "#f47230", "#191919"
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": muted, "axes.labelcolor": ink, "xtick.color": muted,
                         "ytick.color": muted})
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.0), layout="constrained",
                             gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    rows = summary["per_slot"]
    for i, q in enumerate((2, 4)):
        for pair, color, dx, label in (("half|empirical", fitted_c, -0.12, "half planned on fitted kernel"),
                                       ("half_oracle|empirical", oracle_c, 0.12, "half planned on the draw")):
            pts = [r for r in rows if r["pair"] == pair and r["quarter"] == q and r["slot"] > 0]
            y = np.array([r["score"] for r in pts])
            jitter = np.linspace(-0.07, 0.07, len(y))
            ax.scatter(i + dx + jitter, y, s=22, color=color, alpha=0.85, label=label if i == 0 else None,
                       zorder=3, linewidths=0)
        base = next(r for r in rows if r["pair"] == "half|empirical" and r["quarter"] == q and r["slot"] == 0)
        ax.hlines(base["score"], i - 0.3, i + 0.3, color=base_c, linewidth=1.6, zorder=4,
                  label="fitted kernel is the truth" if i == 0 else None)
    ax.axhline(0.5, color=muted, linewidth=0.8, linestyle=(0, (3, 3)))
    ax.set_xticks([0, 1], ["Q2", "Q4"])
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylabel("Score vs empirical (0.5 = even)")
    ax.set_title("half beats the NFL policy in every draw", loc="left", fontsize=12, color=ink)
    ax.grid(axis="y", color=grid, linewidth=0.6)
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0, -0.1), ncol=2)

    ax = axes[1]
    for i, q in enumerate(("Q2", "Q4")):
        p = summary["prevent"][q]
        y = np.array(p["half_prevent"]["draws"])
        ax.scatter(i + np.linspace(-0.08, 0.08, len(y)), y, s=22, color=fitted_c, alpha=0.85, linewidths=0,
                   zorder=3, label="equilibrium, each draw" if i == 0 else None)
        if p["half_prevent"]["fitted"] is not None:
            ax.hlines(p["half_prevent"]["fitted"], i - 0.25, i + 0.25, color=base_c, linewidth=1.6, zorder=4,
                      label="equilibrium, fitted kernel" if i == 0 else None)
        ax.hlines(p["matched_observed_prevent"]["draws"][0], i - 0.25, i + 0.25, color=muted, linewidth=1.6,
                  linestyle=(0, (2, 2)), label="NFL labels" if i == 0 else None)
    ax.set_xticks([0, 1], ["Q2", "Q4"])
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylabel("Prevent share of defensive calls")
    ax.set_title("Prevent usage depends on the draw", loc="left", fontsize=12, color=ink)
    ax.grid(axis="y", color=grid, linewidth=0.6)
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0, -0.1), ncol=2)
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("solve", "play", "report"))
    parser.add_argument("--slot", type=int, default=0, help="0 = posterior mean (control), 1..K = posterior draws")
    parser.add_argument("--k", type=int, default=16, help="number of posterior draws")
    parser.add_argument("--draw-seed", type=int, default=SEED)
    parser.add_argument("--quarter", type=int, choices=(2, 4))
    parser.add_argument("--calls", choices=tuple(CALLS), default="full")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--kernel-dir", type=Path, default=Path("data/kernel"))
    parser.add_argument("--dataset", type=Path, default=Path("data/dataset/scrimmage.parquet"))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--leaf", type=Path, default=DEFAULT_PATH)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/game/tables"))
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    if args.k < 1:
        parser.error("--k must be at least 1 (it may not exceed the posterior draw count)")
    if not 0 <= args.slot <= args.k:
        parser.error("--slot must lie in 0..K")
    if args.command == "solve" and args.quarter is None:
        parser.error("solve needs --quarter")
    {"solve": solve, "play": play, "report": report}[args.command](args)


if __name__ == "__main__":
    main()
