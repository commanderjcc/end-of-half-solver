"""Fit the Q model for the ``rl`` coach from scripts/rl_collect.py shards, with a held-out check.

uv run python scripts/rl_train.py data/rl/*.npz --out data/rl/q.joblib

Start states are split by scenario: models fit on 80% are scored on the rest
(squared error against the plan shifted by its mean bias, and the bias per action),
then the final model is refit on everything.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from end_of_half.possession import ACTIONS
from end_of_half.rl import FEATURES, fit_q


def load(paths: list[Path]) -> dict[str, np.ndarray]:
    parts = [np.load(p) for p in paths]
    out = {k: np.concatenate([p[k] for p in parts]) for k in ("x", "u", "scenario")}
    seasons = [p.stem for p in paths]
    out["scenario"] = np.concatenate([np.char.add(f"{s}:", part["scenario"].astype(str))
                                      for s, part in zip(seasons, parts)])
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shards", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bags", type=int, default=5)
    parser.add_argument("--margin", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    data = load(args.shards)
    x, u = data["x"], data["u"]
    q_plan = x[:, FEATURES.index("q_plan")]
    print(f"{len(u)} samples; mean utility {u.mean():.3f}, mean planned value {np.nanmean(q_plan):.3f}")
    rng = np.random.default_rng(args.seed)
    keys = np.unique(data["scenario"])
    test = np.isin(data["scenario"], rng.choice(keys, size=len(keys) // 5, replace=False))
    model = fit_q(x[~test], u[~test], bags=args.bags, seed=args.seed)
    q = model.q(x[test]).mean(axis=0)
    resid = u[test] - q_plan[test]
    report = {"samples": len(u), "test_samples": int(test.sum()),
              "plan_mse": float(np.mean(resid ** 2)), "model_mse": float(np.mean((u[test] - q) ** 2)),
              "plan_bias": float(np.mean(resid))}
    # The fair baseline shifts the plan by its mean bias: a constant shift never changes a decision.
    report["debiased_plan_mse"] = float(np.var(resid))
    report["mse_reduction_vs_debiased_plan"] = 1 - report["model_mse"] / report["debiased_plan_mse"]
    action = x[:, FEATURES.index("action")].astype(int)
    report["by_action"] = {ACTIONS[a]: {"n": int((action[test] == a).sum()),
                                        "mean_u_minus_plan": float(np.mean(resid[action[test] == a])),
                                        "mean_model_minus_plan": float(np.mean(q[action[test] == a]
                                                                               - q_plan[test][action[test] == a]))}
                           for a in range(len(ACTIONS)) if (action[test] == a).any()}
    print(json.dumps(report, indent=1))
    final = fit_q(x, u, bags=args.bags, seed=args.seed)
    final.margin = args.margin
    final.save(args.out)
    args.out.with_suffix(".json").write_text(json.dumps(report, indent=1) + "\n")
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
