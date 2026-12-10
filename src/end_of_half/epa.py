"""Coaches that maximize expected points added (EPA) instead of win probability.

EPA scores a play by how much it changes the possessing team's expected points
(EP): the expected net points of the next score in the half. An EPA coach
uses the same planning machinery as the win-probability coaches. Only the
value it puts on a state changes:

- O's value is ``margin + EP(state)`` points, and the opponent's is its negative,
  so the game stays zero-sum: the defense minimizes the offense's EPA.
- The half's end is worth its margin in Q4. In Q2 it is worth the margin plus
  the EP of the second-half kickoff.
- There is no kneel-out floor: EPA does not know that a leader can run out the clock.

``ExpectedPoints`` is fit to nflverse's ``ep`` column, the standard EP model,
so that it can be evaluated at any planning state. Points are mapped to
``0.5 + points / SCALE``. This linear map keeps the solver's ``1 - value``
complement exact and stays inside [0, 1] for any reachable margin. Values are
then linear in the margin, so the decisions do not depend on it. The planner
solves margin 0 only (``EPA_MARGIN_CAP``).

Two coaches use these values. ``epa`` is the one-snap lookahead: each snap's
matrix game is scored by EP at the next snap, so each call maximizes that
snap's EPA. ``epa-possession`` solves the possession by backward induction.
EPA telescopes, so this maximizes the possession's summed EPA.

Fit with ``uv run python scripts/fit_expected_points.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits

from .possession import NT, Continuation, PossessionGame
from .value import TRAIN_SEASONS

SCALE = 200.0  # points per unit of planning value
EPA_MARGIN_CAP = {2: 0, 4: 0}
FEATURES = ("half_seconds", "yardline_100", "down", "yards_to_go", "own_timeouts", "opp_timeouts")
MONOTONE = {"yardline_100": -1, "down": -1, "yards_to_go": -1}
DEFAULT_PATH = Path("data/game/expected_points.joblib")
COLUMNS = ["season", "season_type", "qtr", "down", "ydstogo", "yardline_100", "half_seconds_remaining",
           "posteam_timeouts_remaining", "defteam_timeouts_remaining", "ep", "posteam"]


def design(quarter, seconds, yardline_100, down, yards_to_go, own_timeouts, opp_timeouts) -> np.ndarray:
    arrays = np.broadcast_arrays(*(np.asarray(x, dtype=float) for x in (
        quarter, seconds, yardline_100, down, yards_to_go, own_timeouts, opp_timeouts)))
    quarter, seconds, yardline, down, togo, own, opp = (a.ravel() for a in arrays)
    half = np.where(quarter % 2 == 1, seconds + 900, seconds)
    return np.column_stack([half, yardline, down, np.minimum(togo, 30), own, opp])


def training_rows(pbp: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    rows = pbp[pbp.season_type.eq("REG") & pbp.qtr.isin([1, 2, 3, 4]) & pbp.down.isin([1, 2, 3, 4])
               & pbp.posteam.notna() & pbp.ep.notna() & pbp.yardline_100.between(1, 99)
               & pbp.half_seconds_remaining.notna() & pbp.posteam_timeouts_remaining.notna()]
    half = rows.half_seconds_remaining.to_numpy(float)
    x = np.column_stack([half, rows.yardline_100, rows.down, np.minimum(rows.ydstogo, 30),
                         rows.posteam_timeouts_remaining, rows.defteam_timeouts_remaining]).astype(float)
    return x, rows.ep.to_numpy(float)


@dataclass
class ExpectedPoints:
    """EP of the possessing team, a smooth fit to nflverse ``ep``."""

    model: HistGradientBoostingRegressor
    seasons: tuple[int, ...]

    @classmethod
    def fit(cls, pbp: pd.DataFrame, seasons: tuple[int, ...] = TRAIN_SEASONS) -> ExpectedPoints:
        x, y = training_rows(pbp[pbp.season.isin(seasons)])
        model = HistGradientBoostingRegressor(
            max_iter=300, learning_rate=0.1, max_leaf_nodes=31, min_samples_leaf=50, early_stopping=False,
            monotonic_cst=[MONOTONE.get(f, 0) for f in FEATURES], random_state=0)
        with threadpool_limits(1, "openmp"):
            model.fit(x, y)
        return cls(model, tuple(seasons))

    def save(self, path: Path = DEFAULT_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": self.model, "seasons": self.seasons, "features": FEATURES}, path)

    @classmethod
    def load(cls, path: Path = DEFAULT_PATH) -> ExpectedPoints:
        artifact = joblib.load(path)
        if tuple(artifact["features"]) != FEATURES:
            raise ValueError("Expected-points artifact has different features; refit it")
        return cls(artifact["model"], tuple(artifact["seasons"]))

    def __call__(self, quarter, seconds, yardline_100, down, yards_to_go, own_timeouts, opp_timeouts) -> np.ndarray:
        args = (quarter, seconds, yardline_100, down, yards_to_go, own_timeouts, opp_timeouts)
        shape = np.broadcast_shapes(*(np.shape(a) for a in args))
        with threadpool_limits(1, "openmp"):
            return self.model.predict(design(*args)).reshape(shape)

    def evaluate(self, pbp: pd.DataFrame) -> dict:
        x, y = training_rows(pbp)
        with threadpool_limits(1, "openmp"):
            p = self.model.predict(x)
        late = x[:, 0] <= 120
        out = {}
        for name, mask in (("all", np.ones(len(y), bool)), ("final_two_minutes", late)):
            err = p[mask] - y[mask]
            out[name] = {"rows": int(mask.sum()), "rmse": float(np.sqrt(np.mean(err ** 2))),
                         "r2": float(1 - np.mean(err ** 2) / np.var(y[mask]))}
        return out


class EPALeaf:
    """Leaf-protocol values: ``0.5 + (margin + EP) / SCALE`` for the possessing team."""

    def __init__(self, ep: ExpectedPoints):
        self.ep = ep

    def __call__(self, margin, quarter, seconds, yardline_100, down, yards_to_go, own_timeouts, opp_timeouts,
                 receives_second_half) -> np.ndarray:
        points = np.asarray(margin, dtype=float) + self.ep(quarter, seconds, yardline_100, down, yards_to_go,
                                                           own_timeouts, opp_timeouts)
        return 0.5 + points / SCALE


class EPAContinuation(Continuation):
    """Possession ends valued in points: no kneel-out floor, and Q4 ends at its margin."""

    def kneel_out(self) -> np.ndarray:
        return np.zeros((len(self.t), NT))

    def _end(self, margin: int) -> float:
        if self.q == 4:
            return 0.5 + margin / SCALE
        return super()._end(margin)


class EPAGame(PossessionGame):
    def __init__(self, laws, leaf, margin, receives_second_half=False, **kwargs):
        key = (id(laws), id(leaf), bool(receives_second_half))
        if key not in self._shared:
            self._shared[key] = EPAContinuation(laws, leaf, receives_second_half, kick_at_zero=True)
        super().__init__(laws, leaf, margin, receives_second_half, **kwargs)
