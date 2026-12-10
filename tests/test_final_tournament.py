"""The final report rejects incomplete or mismatched paired tournament data."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("report_final_tournament", SCRIPTS / "report_final_tournament.py")
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


@pytest.fixture
def paired_run(tmp_path):
    draw = pd.DataFrame({"qtr": [2, 2, 4, 4], "scenario_id": [0, 1, 2, 3]})
    settings = {"season": 2024, "seed": 2026, "paired_seeds": True, "scenarios_per_quarter": 2,
                "max_to_go": 20, "solver_defense_calls": "all four", "mcts_simulations": 512, "mcts_depth": 80}
    rows = []
    for q, scenario_id in ((2, 0), (4, 2)):
        seed = int(np.random.default_rng([2026, scenario_id, 0]).integers(1 << 62))
        for seat in (0, 1):
            rows.append({"quarter": q, "scenario_id": scenario_id, "rep": 0, "seat": seat, "seed": seed,
                         "pair": "half|empirical", "status": "complete", "utility_a": 0.6 - 0.2 * seat,
                         "start_margin": 0, "final_margin_a": 3 - 6 * seat})
    games = pd.DataFrame(rows)
    summary = {**settings, "scenario_limit": 1, "reps": 1, "status": {"complete": 4},
               "results": report.summarize(games)}
    draw.groupby("qtr").head(1).to_csv(tmp_path / "scenarios.csv", index=False)
    games.to_json(tmp_path / "games.jsonl", orient="records", lines=True)
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    return tmp_path, draw, settings


def test_verify_subset_and_reverse_matchup(paired_run):
    path, draw, settings = paired_run
    summary = report.verify_run(path, draw, settings)
    results = report.matchups({"subset": summary})
    forward, reverse = results["half", "empirical", 2], results["empirical", "half", 2]
    assert forward["x_score"] == pytest.approx(0.6)
    assert reverse["x_score"] == pytest.approx(0.4)
    assert forward["x_points"] == 3
    assert reverse["x_points"] == -3
    assert reverse["ci95"] == pytest.approx([0.4, 0.4])


@pytest.mark.parametrize("corruption", ["seed", "seat", "status", "score", "scenario", "empirical"])
def test_verify_rejects_corrupted_run(paired_run, corruption):
    path, draw, settings = paired_run
    if corruption in ("score", "empirical"):
        summary = json.loads((path / "summary.json").read_text())
        if corruption == "score":
            summary["results"][0]["x_score"] = 0.9
        else:
            summary["empirical_seasons"] = [2024]
        (path / "summary.json").write_text(json.dumps(summary))
    elif corruption == "scenario":
        draw.iloc[[1, 3]].to_csv(path / "scenarios.csv", index=False)
    else:
        games = pd.read_json(path / "games.jsonl", lines=True)
        games.loc[0, corruption] = {"seed": 123, "seat": 1, "status": "unsupported"}[corruption]
        games.to_json(path / "games.jsonl", orient="records", lines=True)
    with pytest.raises(ValueError):
        report.verify_run(path, draw, settings)


def test_reject_duplicate_run_names_before_loading(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["report", "stage1/tournament", "stage2/tournament"])
    with pytest.raises(SystemExit) as error:
        report.main()
    assert error.value.code == 2


def test_exploit_training_window_must_match_empirical(paired_run):
    path, draw, settings = paired_run
    games = pd.read_json(path / "games.jsonl", lines=True)
    games["pair"] = "half_exploit|empirical"
    games.to_json(path / "games.jsonl", orient="records", lines=True)
    summary = json.loads((path / "summary.json").read_text())
    summary["results"] = report.summarize(games)
    summary["exploit_seasons"] = [2021, 2022, 2023]
    (path / "summary.json").write_text(json.dumps(summary))
    report.verify_run(path, draw, settings)
    summary["exploit_seasons"] = [2024]
    (path / "summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="exploit policy training window"):
        report.verify_run(path, draw, settings)
