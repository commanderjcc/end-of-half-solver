"""Verify the final tournament batches and render their table and forest plot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from tournament import summarize

BASELINES = ("empirical", "half")
COACH_ORDER = ("empirical", "lindsey", "possession", "half", "half_exploit", "rl",
               "epa", "epa-possession", "mcts", "mcts-epa")
SETTINGS = ("season", "seed", "paired_seeds", "scenarios_per_quarter", "max_to_go", "solver_defense_calls",
            "mcts_simulations", "mcts_depth")


def verify_run(run: Path, draw: pd.DataFrame, settings: dict) -> dict:
    summary = json.loads((run / "summary.json").read_text())
    if any(summary[k] != settings[k] for k in SETTINGS):
        raise ValueError(f"{run} has different tournament settings")

    empirical_seasons = settings.get("empirical_seasons", list(range(2021, settings["season"])))
    if summary.get("empirical_seasons", empirical_seasons) != empirical_seasons:
        raise ValueError(f"{run} has a different empirical policy training window")
    if any("half_exploit" in (r["x"], r["y"]) for r in summary["results"]) \
            and summary.get("exploit_seasons", empirical_seasons) != empirical_seasons:
        raise ValueError(f"{run} has a different exploit policy training window")

    n = summary.get("scenario_limit", settings["scenarios_per_quarter"])
    selected = draw.groupby("qtr").head(n)
    scenarios = pd.read_csv(run / "scenarios.csv")
    if not scenarios.equals(selected.reset_index(drop=True)):
        raise ValueError(f"{run} has different scenarios")

    games = pd.read_json(run / "games.jsonl", lines=True)
    status = games.status.value_counts().to_dict()
    if status != summary["status"] or set(status) != {"complete"}:
        raise ValueError(f"{run} has unexpected game status counts: {status}")
    if set(games.quarter) != {2, 4}:
        raise ValueError(f"{run} has unexpected quarters")

    repetitions = range(summary["reps"])
    for quarter in (2, 4):
        ids = selected.loc[selected.qtr == quarter, "scenario_id"]
        index = pd.MultiIndex.from_product([ids, repetitions, (0, 1)], names=["scenario_id", "rep", "seat"])
        expected_seeds = pd.Series([
            np.random.default_rng([settings["seed"], scenario_id, rep]).integers(1 << 62)
            for scenario_id, rep, _ in index
        ], index=index, name="seed")
        rows = [r for r in summary["results"] if r["quarter"] == quarter]
        quarter_games = games[games.quarter == quarter]
        if set(quarter_games.pair) != {r["pair"] for r in rows}:
            raise ValueError(f"{run} Q{quarter} pairings differ from its summary")
        for row in rows:
            pair = row["pair"]
            seeds = quarter_games[quarter_games.pair == pair].set_index(index.names).seed.sort_index()
            if row["dropped_games"] or row["games"] != len(index) or row["scenarios"] != len(ids):
                raise ValueError(f"{run} Q{quarter} {pair} has unexpected game or scenario counts")
            if not seeds.equals(expected_seeds):
                raise ValueError(f"{run} Q{quarter} {pair} has different game seeds or seats")
    reproduced = {(r["pair"], r["quarter"]): r for r in summarize(games)}
    for row in summary["results"]:
        expected = reproduced[row["pair"], row["quarter"]]
        for field in ("x_score", "ci95", "x_points", "points_ci95"):
            if not np.allclose(row[field], expected[field], rtol=0, atol=1e-9):
                raise ValueError(f"{run} has a different {field} for Q{row['quarter']} {row['pair']}")
    return summary


def matchups(summaries: dict[str, dict]) -> dict[tuple, dict]:
    results = {}
    for summary in summaries.values():
        for row in summary["results"]:
            x, y, quarter = row["x"], row["y"], row["quarter"]
            key = (x, y, quarter)
            if key in results:
                raise ValueError(f"Duplicate matchup: {key}")
            results[key] = row
            if x == "half" and y == "empirical":
                results[y, x, quarter] = {
                    **row, "x": y, "y": x, "pair": f"{y}|{x}", "x_score": 1 - row["x_score"],
                    "ci95": [1 - upper for upper in reversed(row["ci95"])],
                    "x_points": -row["x_points"],
                    "points_ci95": [-upper for upper in reversed(row["points_ci95"])],
                }
    return results


def table(results: dict[tuple, dict], coaches: list[str]) -> str:
    lines = [
        "| Coach | Q2 vs empirical | Q4 vs empirical | Q2 vs half | Q4 vs half |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for coach in coaches:
        cells = [coach]
        for opponent in BASELINES:
            for quarter in (2, 4):
                row = results[coach, opponent, quarter]
                lo, hi = row["ci95"]
                cells.append(f"{row['x_score']:.3f} [{lo:.3f}, {hi:.3f}] · {row['x_points']:+.2f} pt")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def plot(results: dict[tuple, dict], coaches: list[str], output: Path, season: int, samples: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator

    fig, axes = plt.subplots(2, 2, figsize=(10.7, 7.4), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.17, right=0.96, bottom=0.15, top=0.86, wspace=0.09, hspace=0.25)
    fig.text(0.17, 0.954, "The two-minute coaching tournament", fontsize=21, color="#142532", weight="bold")
    fig.text(0.17, 0.916, f"{season} scenarios  •  Means and 95% paired bootstrap intervals", fontsize=11, color="#435461")
    lower = min(0.48, *(r["ci95"][0] for r in results.values()))
    upper = max(0.52, *(r["ci95"][1] for r in results.values()))

    for column, (opponent, color) in enumerate(zip(BASELINES, ("#146b83", "#8e412c"), strict=True)):
        for row, quarter in enumerate((2, 4)):
            ax = axes[row, column]
            ax.set_title(f"Q{quarter} vs {opponent}", loc="left", color="#142532", fontsize=11.5, weight="bold")
            ax.axvline(0.5, color="#63707b", linestyle="--", linewidth=1, zorder=1)
            ax.grid(axis="x", color="#e8edf0", linewidth=0.85)
            ax.set_axisbelow(True)
            for position, coach in enumerate(coaches):
                result = results.get((coach, opponent, quarter))
                if result is None:
                    continue
                mean = result["x_score"]
                lo, hi = result["ci95"]
                ink = "#697781" if coach == opponent else color
                ax.hlines(position, lo, hi, color=ink, linewidth=2)
                face = "white" if coach in ("mcts", "mcts-epa") else ink
                ax.scatter(mean, position, s=34, edgecolor=ink, facecolor=face, zorder=3)
            ax.set_yticks(range(len(coaches)), labels=coaches)
            ax.set_ylim(len(coaches) - 0.5, -0.5)
            ax.set_xlim(lower - 0.011, upper + 0.011)
            ax.xaxis.set_major_locator(MultipleLocator(0.05))
            ax.xaxis.set_major_formatter("{x:.2f}")
            ax.tick_params(axis="both", length=0, pad=5, labelcolor="#334754", labelsize=10)
            ax.spines[["top", "right", "left", "bottom"]].set_visible(False)

    fig.supxlabel("Paired win-probability score", x=0.565, y=0.088, fontsize=11, color="#334754")
    fig.text(0.17, 0.035, samples,
             fontsize=9.5, color="#435461")
    fig.savefig(output, dpi=180, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, nargs="+", help="full scenario run first")
    parser.add_argument("--output", type=Path, default=Path("reports/tournament-final"))
    args = parser.parse_args()
    if len({run.name for run in args.runs}) != len(args.runs):
        parser.error("run directory basenames must be unique")

    first = args.runs[0]
    draw_file = first / "scenarios.csv"
    draw = pd.read_csv(draw_file)
    first_summary = json.loads((first / "summary.json").read_text())
    settings = {key: first_summary[key] for key in SETTINGS}
    settings["empirical_seasons"] = first_summary.get("empirical_seasons", list(range(2021, settings["season"])))
    if not settings["paired_seeds"] or draw.groupby("qtr").size().to_dict() != {
        q: settings["scenarios_per_quarter"] for q in (2, 4)
    }:
        raise ValueError("The first run must contain the full paired-seed draw")

    summaries = {run.name: verify_run(run, draw, settings) for run in args.runs}
    results = matchups(summaries)
    observed = {coach for coach, _, _ in results}
    coaches = [coach for coach in COACH_ORDER if coach in observed] + sorted(observed - set(COACH_ORDER))
    markdown = table(results, coaches)

    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "table.md").write_text(markdown + "\n")
    (args.output / "scenarios.csv").write_bytes(draw_file.read_bytes())
    status = {"complete": sum(run["status"]["complete"] for run in summaries.values()),
              "unsupported": 0, "failed": 0}
    (args.output / "summary.json").write_text(json.dumps({"status": status, "runs": summaries}, indent=2) + "\n")
    sizes = sorted({(s.get("scenario_limit", s["scenarios_per_quarter"]), s["reps"])
                    for s in summaries.values()})
    samples = "Per quarter: " + "; ".join(f"{n} scenarios × {r} reps" for n, r in sizes)
    if any(c in coaches for c in ("mcts", "mcts-epa")):
        samples += ". Open markers: MCTS coaches."
    plot(results, coaches, args.output / "forest.png", settings["season"], samples)
    print(markdown)


if __name__ == "__main__":
    main()
