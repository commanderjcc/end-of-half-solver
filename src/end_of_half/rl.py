"""Reinforcement learning over the end-of-half MDP: one step of approximate policy iteration.

With the opponent fixed (the replayed ``empirical`` coach), the end of a half is a
single-agent MDP whose transition is the full simulator: ``step`` with penalties,
the uncapped distance and margin, and ``BetweenPlayClock.advance``. The ``half``
coach plans with integrated laws that approximate it. This module improves on
``half`` against the true simulator, by Monte Carlo policy evaluation and a
greedy, conservative improvement step:

1. ``ExploringCoach`` plays ``half`` but, at one offensive snap per half, picks a
   uniformly random legal action. The final utility is then an unbiased sample of
   Q^half(s, a): take ``a`` at ``s``, then follow ``half``.
2. ``fit_q`` learns the residual U - Qplan(s, a) by gradient boosting, where
   Qplan is ``half``'s own planned value of the action (its payoff row against its
   equilibrium defense, or the special action's value). Starting from the plan
   keeps the estimate at the planner wherever the data say nothing.
3. ``RLCoach`` deviates from ``half``'s mixed strategy only where every model in a
   bagged ensemble agrees that the greedy action beats ``half``'s mixture by more
   than ``margin`` win probability; otherwise it plays ``half``.

The opponent is held fixed, so the learned coach is a best response to the
replayed real coaches, not an equilibrium strategy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np
from football_transition.core.rules import GameState
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

from .coaches import SolverCoach, kneel_out
from .play import HalfContext, Side
from .possession import ACTIONS, SnapDecision

FEATURES = ("quarter", "margin", "seconds", "yardline_100", "down", "yards_to_go", "own_timeouts", "opp_timeouts",
            "receives", "action", "q_plan", "v_plan", "q_plan_gap")


def plan_values(decision: SnapDecision) -> np.ndarray:
    """``half``'s planned win probability of each action in ACTIONS (-inf when unavailable)."""
    calls = decision.payoff @ decision.defense
    return np.concatenate([calls, decision.special])


def features(context: HalfContext, state: GameState, receives: bool, decision: SnapDecision) -> np.ndarray:
    """One row per action: (len(ACTIONS), len(FEATURES))."""
    q = plan_values(decision)
    finite = np.isfinite(q)
    q = np.where(finite, q, np.nan)
    base = [context.quarter, state.offense_score - state.defense_score, state.seconds_remaining,
            state.yardline_100, state.down, min(state.yards_to_go, 30), state.offense_timeouts,
            state.defense_timeouts, float(receives)]
    rows = np.empty((len(ACTIONS), len(FEATURES)))
    rows[:, :len(base)] = base
    rows[:, len(base)] = np.arange(len(ACTIONS))
    rows[:, len(base) + 1] = q
    rows[:, len(base) + 2] = decision.value
    rows[:, len(base) + 3] = q - decision.value
    return rows


def legal(state: GameState, decision: SnapDecision) -> np.ndarray:
    """Actions the coach may try: every call, and special actions the planner can value."""
    mask = np.isfinite(plan_values(decision))
    mask[:4] = True
    return mask


@dataclass
class ExploringCoach:
    """``half`` with one uniformly random offensive action per half for team ``team``."""

    base: SolverCoach
    team: str
    rate: float = 0.25  # chance of exploring at each eligible snap until the first exploration
    name: str = "explore"
    record: dict | None = None
    _receives: dict = field(default_factory=dict)

    def snap(self, context: HalfContext, state: GameState, side: Side, rng: np.random.Generator) -> str:
        if side != "offense" or self.record is not None or state.offense != self.team or kneel_out(state) \
                or rng.random() >= self.rate:
            return self.base.snap(context, state, side, rng)
        game, tables = self.base._lookup(context, state)
        decision = game.snap_decision(tables, self.base._t(state), state.yardline_100, state.down,
                                      state.yards_to_go, state.offense_timeouts, state.defense_timeouts)
        options = np.flatnonzero(legal(state, decision))
        action = int(rng.choice(options))
        receives = context.quarter == 2 and context.second_half_receiver == state.offense
        self.record = {"x": features(context, state, receives, decision)[action], "action": action,
                       "half_policy": decision.offense, "n_options": len(options)}
        return ACTIONS[action]

    def clock(self, context, state, side, rng):
        return self.base.clock(context, state, side, rng)

    def try_choice(self, context, state, rng):
        return self.base.try_choice(context, state, rng)

    def kickoff_choice(self, context, state, rng):
        return self.base.kickoff_choice(context, state, rng)


@dataclass
class QModel:
    models: list  # bagged residual regressors
    margin: float = 0.01

    def q(self, x: np.ndarray) -> np.ndarray:
        """(models, rows) estimates of Q^half."""
        with threadpool_limits(1, "openmp"):
            return np.stack([x[:, FEATURES.index("q_plan")] + m.predict(x) for m in self.models])

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"models": self.models, "margin": self.margin, "features": FEATURES}, path)

    @classmethod
    def load(cls, path: Path, margin: float | None = None) -> QModel:
        artifact = joblib.load(path)
        if tuple(artifact["features"]) != FEATURES:
            raise ValueError("Q-model artifact has different features; refit it")
        return cls(artifact["models"], artifact["margin"] if margin is None else margin)


def fit_q(x: np.ndarray, utility: np.ndarray, bags: int = 5, seed: int = 0, **params) -> QModel:
    """Bagged gradient boosting on the residual U - Qplan(s, a)."""
    rng = np.random.default_rng(seed)
    target = utility - x[:, FEATURES.index("q_plan")]
    settings = {"max_iter": 300, "learning_rate": 0.05, "max_leaf_nodes": 31, "min_samples_leaf": 400,
                "l2_regularization": 10.0, "categorical_features": [FEATURES.index("action")],
                "early_stopping": False, **params}
    models = []
    for b in range(bags):
        rows = rng.integers(len(target), size=len(target))
        model = HistGradientBoostingRegressor(random_state=seed + b, **settings)
        with threadpool_limits(1, "openmp"):
            model.fit(x[rows], target[rows])
        models.append(model)
    return QModel(models)


class RLCoach:
    """``half``, except where the learned Q confidently prefers another offensive action."""

    def __init__(self, base: SolverCoach, q: QModel, name: str = "rl"):
        self.base, self.qmodel, self.name = base, q, name
        self.deviations = 0

    def improved(self, context: HalfContext, state: GameState, decision: SnapDecision) -> int | None:
        """The greedy action when every bag beats ``half``'s mixture by ``margin``; else None."""
        receives = context.quarter == 2 and context.second_half_receiver == state.offense
        x = features(context, state, receives, decision)
        ok = legal(state, decision)
        q = self.qmodel.q(x)  # (bags, actions)
        q[:, ~ok] = -np.inf
        half = np.where(decision.offense > 0, q, 0.0) @ decision.offense
        mean = q.mean(axis=0)
        best = int(np.argmax(mean))
        if decision.offense[best] >= 0.999 or np.min(q[:, best] - half) <= self.qmodel.margin:
            return None
        return best

    def snap(self, context: HalfContext, state: GameState, side: Side, rng: np.random.Generator) -> str:
        if side != "offense" or kneel_out(state):
            return self.base.snap(context, state, side, rng)
        game, tables = self.base._lookup(context, state)
        decision = game.snap_decision(tables, self.base._t(state), state.yardline_100, state.down,
                                      state.yards_to_go, state.offense_timeouts, state.defense_timeouts)
        best = self.improved(context, state, decision)
        if best is None:
            return ACTIONS[int(rng.choice(len(ACTIONS), p=decision.offense))]
        self.deviations += 1
        return ACTIONS[best]

    def clock(self, context, state, side, rng):
        return self.base.clock(context, state, side, rng)

    def try_choice(self, context, state, rng):
        return self.base.try_choice(context, state, rng)

    def kickoff_choice(self, context, state, rng):
        return self.base.kickoff_choice(context, state, rng)
