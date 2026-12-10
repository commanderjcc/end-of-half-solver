"""Verify the full 2024 confirmatory array and compare it with the earlier reports."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from report_final_tournament import SETTINGS, plot, verify_run

COACHES = ("half", "possession", "epa-possession", "half_exploit", "half_no_prevent", "rl")
PAIRS = [(coach, "empirical") for coach in COACHES] + [
    (coach, "half") for coach in ("possession", "half_exploit", "half_no_prevent", "rl")
]
BASELINE_REPORTS = {
    "final": "tournament-final/summary.json",
    "variants": "tournament-variants/summary.json",
    "rl": "rl/margin-0.01/summary.json",
}


def verdict(bounds: list[float]) -> str:
    lo, hi = bounds
    if lo > 0.5:
        return "Win"
    if hi < 0.5:
        return "Loss"
    return "Tie"


def previous_results(reports: Path) -> dict[tuple, dict]:
    previous = {}
    for source, basename in BASELINE_REPORTS.items():
        summary = json.loads((reports / basename).read_text())
        runs = summary["runs"].values() if source == "final" else [summary]
        for run in runs:
            for row in run["results"]:
                key = (row["x"], row["y"], row["quarter"])
                # Use the matched variant/RL evaluation only for coaches absent from PR #21.
                previous.setdefault(key, row | {"report": basename})
    return previous


def table(rows: list[dict]) -> str:
    lines = [
        "| Matchup | Quarter | Score [95% CI] | Net points [95% CI] | Earlier → confirmatory |",
        "| --- | :---: | ---: | ---: | --- |",
    ]
    for row in rows:
        lo, hi = row["ci95"]
        plo, phi = row["points_ci95"]
        old, new = row["earlier"]["verdict"], row["verdict"]
        change = "holds" if old == new else "resolves" if old == "Tie" else "changes"
        lines.append(
            f"| `{row['x']}` vs `{row['y']}` | Q{row['quarter']} "
            f"| {row['x_score']:.5f} [{lo:.5f}, {hi:.5f}] "
            f"| {row['x_points']:+.3f} [{plo:+.3f}, {phi:+.3f}] | {old} → {new} ({change}) |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, help="output root passed to tournament_large.sbatch")
    parser.add_argument("--reports", type=Path, default=Path("reports"), help="directory with the earlier reports")
    parser.add_argument("--output", type=Path, default=Path("reports/tournament-large"))
    args = parser.parse_args()

    first = args.runs / "half-vs-empirical"
    draw = pd.read_csv(first / "scenarios.csv")
    first_summary = json.loads((first / "summary.json").read_text())
    settings = {key: first_summary[key] for key in SETTINGS}
    settings["empirical_seasons"] = first_summary["empirical_seasons"]
    pool = {int(q): n for q, n in first_summary["scenario_pool"].items()}
    reps = first_summary["reps"]
    if (draw.groupby("qtr").size().to_dict() != pool or set(pool) != {2, 4}
            or draw.duplicated(["game_id", "qtr"]).any() or not draw.scenario_id.is_unique):
        raise ValueError("Expected the full 2024 candidate pool with unique scenario IDs")
    if (settings["season"] != 2024 or settings["seed"] == 2026 or not settings["paired_seeds"]
            or settings["max_to_go"] != 20 or settings["solver_defense_calls"] != "all four"
            or settings["empirical_seasons"] != [2021, 2022, 2023] or reps <= 4):
        raise ValueError("Array settings do not match the confirmatory protocol")

    prior = previous_results(args.reports)
    results = {}
    total = 0
    for x, y in PAIRS:
        run = args.runs / f"{x}-vs-{y}"
        summary = verify_run(run, draw, settings)
        actual = [(r["x"], r["y"], r["quarter"]) for r in summary["results"]]
        if (sorted(actual) != [(x, y, 2), (x, y, 4)] or summary["reps"] != reps
                or "scenario_limit" in summary or summary["scenario_pool"] != first_summary["scenario_pool"]):
            raise ValueError(f"{run} has different pairings, repetitions or scenario pool")
        for row in summary["results"]:
            key = (x, y, row["quarter"])
            earlier = prior[key]
            results[key] = row | {
                "verdict": verdict(row["ci95"]),
                "earlier": {field: earlier[field] for field in ("x_score", "ci95", "report")}
                | {"verdict": verdict(earlier["ci95"])},
            }
        total += summary["status"]["complete"]

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "scenarios.csv").write_bytes((first / "scenarios.csv").read_bytes())
    (args.output / "table.md").write_text(table(list(results.values())))
    summary = {
        "settings": settings | {"reps": reps, "scenario_pool": pool, "bootstrap_draws": 2000, "bootstrap_seed": 0},
        "status": {"complete": total, "unsupported": 0, "failed": 0},
        "results": list(results.values()),
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    samples = f"Q2: {pool[2]} scenarios  •  Q4: {pool[4]} scenarios  •  {reps} repetitions, both seats"
    plot(results, list(COACHES), args.output / "forest.png", settings["season"], samples)


if __name__ == "__main__":
    main()
