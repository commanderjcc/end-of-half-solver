"""Paired gain of coach X over coach Y against a common opponent, with a bootstrap over scenarios.

Both pairs must come from one tournament run (same scenarios). For each scenario, the gain is
X's score against the opponent minus Y's, each averaged over reps and both seats.

uv run python scripts/paired_gain.py "half_exploit|empirical" "half|empirical" reports/tournament-exploit/games.jsonl.gz
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd


def scores(games: pd.DataFrame, pair: str) -> pd.Series:
    g = games[games.pair == pair]
    first = g[g.seat == 0].set_index(["quarter", "scenario_id", "rep"]).utility_a
    second = g[g.seat == 1].set_index(["quarter", "scenario_id", "rep"]).utility_a
    return (0.5 * (first + 1 - second.reindex(first.index))).groupby(level=[0, 1]).mean()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("x_pair")
    parser.add_argument("y_pair")
    parser.add_argument("games")
    parser.add_argument("--boot", type=int, default=4000)
    args = parser.parse_args()
    games = pd.read_json(args.games, lines=True)
    games = games[games.groupby(["pair", "scenario_id", "rep"]).status.transform(lambda s: (s == "complete").all())]
    gain = (scores(games, args.x_pair) - scores(games, args.y_pair)).dropna()
    rng = np.random.default_rng(0)
    out = []
    for quarter, g in gain.groupby(level=0):
        boot = [g.sample(len(g), replace=True, random_state=int(rng.integers(1 << 31))).mean() for _ in range(args.boot)]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        out.append({"quarter": int(quarter), "gain": float(g.mean()), "ci95": [float(lo), float(hi)], "scenarios": len(g)})
        print(f"Q{quarter} {args.x_pair} minus {args.y_pair}: {g.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] n={len(g)}")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
