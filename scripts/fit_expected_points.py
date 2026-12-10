"""Fit the EPA coaches' expected-points model to nflverse ``ep`` and score it on a held-out season.

uv run python scripts/fit_expected_points.py
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from end_of_half.epa import COLUMNS, DEFAULT_PATH, ExpectedPoints
from end_of_half.value import TRAIN_SEASONS


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--holdout", type=int, default=2025)
    parser.add_argument("--output", type=Path, default=DEFAULT_PATH)
    parser.add_argument("--report", type=Path, default=Path("reports/expected_points.json"))
    args = parser.parse_args()
    pbp = pd.concat([pd.read_parquet(args.raw_root / f"play_by_play_{s}.parquet", columns=COLUMNS)
                     for s in (*TRAIN_SEASONS, args.holdout)], ignore_index=True)
    model = ExpectedPoints.fit(pbp, TRAIN_SEASONS)
    model.save(args.output)
    report = {"target": "nflverse ep", "train_seasons": list(TRAIN_SEASONS), "holdout_season": args.holdout,
              "train": model.evaluate(pbp[pbp.season.isin(TRAIN_SEASONS)]),
              "holdout": model.evaluate(pbp[pbp.season.eq(args.holdout)])}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=1) + "\n")
    for split in ("train", "holdout"):
        for subset, s in report[split].items():
            print(f"{split:8s} {subset:18s} rows={s['rows']:7d} rmse={s['rmse']:.4f} r2={s['r2']:.4f}")


if __name__ == "__main__":
    main()
