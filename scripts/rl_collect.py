"""Collect Monte Carlo samples of Q^half(s, a) against the replayed real coaches.

Each game starts from a real end-of-half situation in a training season (not the
tournament's held-out season). Team A, either seat, plays ``half`` with one random
offensive action per half (``ExploringCoach``); team B is ``empirical``. A game
where team A explored contributes one row: the features of (s, a) and team A's
final utility.

uv run python scripts/rl_collect.py --seasons 2021 2022 2023 --minutes 60 --workers 24 --out data/rl/shard0.npz
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import time
from pathlib import Path

import numpy as np
import pandas as pd
from tournament import _W, KEEP_TABLES, scenarios, start_state  # noqa: F401  (scripts/ is on sys.path)
from tournament import _init as tournament_init

from end_of_half.play import HalfContext, play_half
from end_of_half.rl import ExploringCoach

GAMES_PER_TASK = 24


def _play(task: dict) -> list[dict]:
    w = _W
    row = pd.Series(task["scenario"])
    context = HalfContext(int(row.qtr), row.second_half_receiver if row.qtr == 2 else None)
    rng = np.random.default_rng(task["seed"])
    out = []
    for g in range(GAMES_PER_TASK):
        a, b = (row.posteam, row.defteam) if g % 2 == 0 else (row.defteam, row.posteam)
        coach_a = ExploringCoach(w["coaches"]["half"], a, rate=task["rate"])
        receives_a = context.quarter == 2 and context.second_half_receiver == a
        result = play_half(start_state(row), a, {a: coach_a, b: w["coaches"]["empirical"]}, context,
                           kernel=w["kernel"], models=w["models"], rng=rng,
                           end_value=lambda m, r=receives_a: w["planner"].end_value(context.quarter, m, r))
        if result.status == "complete" and coach_a.record is not None:
            out.append({"x": coach_a.record["x"], "u": result.utility, "margin": result.margin,
                        "n_options": coach_a.record["n_options"], "scenario": task["key"]})
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--dataset", type=Path, default=Path("data/dataset/scrimmage.parquet"))
    parser.add_argument("--kernel-dir", type=Path, default=Path("data/kernel"))
    parser.add_argument("--leaf", type=Path, default=Path("data/game/win_probability.joblib"))
    parser.add_argument("--cache-dir", type=Path, default=Path("data/game/tables"))
    parser.add_argument("--season", type=int, default=2024, help="the tournament season: the opponent is fit before it")
    parser.add_argument("--seasons", type=int, nargs="+", default=[2021, 2022, 2023], help="start states")
    parser.add_argument("--max-to-go", type=int, default=20)
    parser.add_argument("--rate", type=float, default=0.25)
    parser.add_argument("--minutes", type=float, default=60)
    parser.add_argument("--rounds", type=int, default=40)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    pool = pd.concat([scenarios(args.raw_root, s).assign(season=s) for s in args.seasons], ignore_index=True)
    pool["key"] = np.arange(len(pool))
    rng = np.random.default_rng(args.seed)
    # Rounds over every start state, each sorted by planning key so workers reuse their tables.
    by_key = pool.sort_values(["qtr", "margin"]).key.to_numpy()
    tasks = [{"scenario": pool.iloc[i].to_dict(), "key": int(i), "seed": int(rng.integers(1 << 62)), "rate": args.rate}
             for _ in range(args.rounds) for i in by_key]
    init = {"kernel_dir": args.kernel_dir, "leaf": args.leaf, "cache_dir": args.cache_dir, "dataset": args.dataset,
            "raw_root": args.raw_root, "season": args.season, "no_prevent": False, "max_to_go": args.max_to_go,
            "empirical_seasons": tuple(range(2021, args.season)), "exploit_seasons": tuple(range(2021, args.season)),
            "prevent_shrink": 0.5, "mcts_simulations": 1, "mcts_depth": 1, "epa": False, "ep": None}
    started, rows, games = time.time(), [], 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    print(f"{len(pool)} start states from seasons {args.seasons}", flush=True)
    tournament_init(init)  # solve the half tables once, here, so workers only read them
    _warm(0)
    _W.clear()
    print(f"tables ready in {time.time() - started:.0f}s", flush=True)
    with mp.get_context("fork").Pool(args.workers, initializer=tournament_init, initargs=(init,)) as workers:
        for i, batch in enumerate(workers.imap_unordered(_play, tasks, chunksize=4), 1):
            rows += batch
            games += GAMES_PER_TASK
            if i % 200 == 0:
                print(f"{games} games, {len(rows)} samples, {time.time() - started:.0f}s", flush=True)
            if time.time() - started > 60 * args.minutes:
                workers.terminate()
                break
    np.savez_compressed(args.out, x=np.array([r["x"] for r in rows]), u=np.array([r["u"] for r in rows]),
                        margin=np.array([r["margin"] for r in rows]), scenario=np.array([r["scenario"] for r in rows]))
    print(f"saved {len(rows)} samples from {games} games in {time.time() - started:.0f}s", flush=True)


def _warm(_: int) -> None:
    for q in (2, 4):
        _W["planner"].half(q)


if __name__ == "__main__":
    main()
