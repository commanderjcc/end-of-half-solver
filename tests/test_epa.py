"""EPA coaches: the possession solver planning with expected points instead of win probability.

Synthetic kernel and a closed-form expected-points curve, so CI needs no local data.
"""

import numpy as np
import pandas as pd
import pytest
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models
from test_game import HORIZON, leaf, synthetic_params

from end_of_half.coaches import Planner, SolverCoach
from end_of_half.epa import EPA_MARGIN_CAP, SCALE, EPAGame, EPALeaf, ExpectedPoints
from end_of_half.play import HalfContext, play_half
from end_of_half.possession import ACTIONS, NT


def expected_points(quarter, seconds, yardline_100, down, yards_to_go, own_timeouts, opp_timeouts):
    return (6 * (1 - np.asarray(yardline_100, float) / 100) - 1.5 - 0.4 * (np.asarray(down) - 1)
            - 0.05 * np.asarray(yards_to_go) + 0 * np.asarray(seconds) + 0 * np.asarray(own_timeouts))


@pytest.fixture(scope="module")
def epa_planner() -> Planner:
    return Planner(synthetic_params(), Models.load(), EPALeaf(expected_points), horizon=HORIZON,
                   margin_cap={2: 16, 4: 16}, game_class=EPAGame)


def test_epa_values_are_linear_in_the_margin(epa_planner):
    """Points add, so the margin shifts every value by margin / SCALE and changes no decision."""
    (low, a), (high, b) = (epa_planner.tables("possession", 4, m, False) for m in (-3, 4))
    np.testing.assert_allclose(b.snap - a.snap, 7 / SCALE, atol=1e-5)
    for args in ((HORIZON, 40, 2, 7, 1, 2), (6, 20, 3, 4, 0, 3), (3, 8, 4, 5, 0, 0)):
        x, y = low.snap_decision(a, *args), high.snap_decision(b, *args)
        np.testing.assert_allclose(x.offense, y.offense, atol=1e-3)  # float32 tables
        np.testing.assert_allclose(x.defense, y.defense, atol=1e-3)


def test_epa_leader_plays_on_where_the_win_probability_leader_kneels(epa_planner):
    wp = Planner(synthetic_params(), Models.load(), leaf, horizon=HORIZON)
    game, tables = wp.tables("possession", 4, 1, False)
    assert game.snap_decision(tables, 10, 70, 1, 10, 3, 0).offense[ACTIONS.index("kneel")] == 1.0
    game, tables = epa_planner.tables("possession", 4, 1, False)
    decision = game.snap_decision(tables, 10, 70, 1, 10, 3, 0)
    assert decision.offense[ACTIONS.index("kneel")] == 0.0
    assert (decision.value - 0.5) * SCALE > 1  # one point for the lead plus the possession's expected points


def test_epa_values_stay_inside_the_unit_interval(epa_planner):
    for margin in (-16, 16):
        snap = epa_planner.tables("possession", 4, margin, False)[1].snap
        assert np.isfinite(snap).all() and 0 < snap.min() and snap.max() < 1


@pytest.mark.parametrize("kind", ["lindsey", "possession"])
def test_epa_coaches_finish_the_half(kind):
    horizon = 3
    planner = Planner(synthetic_params(), Models.load(), EPALeaf(expected_points), horizon=horizon,
                      margin_cap=EPA_MARGIN_CAP, game_class=EPAGame)
    coach = SolverCoach(planner, kind, "epa")
    kernel = ScrimmageKernel({}, None, synthetic_params())
    start = GameState("A", "B", 45, down=1, yards_to_go=10, offense_score=13, defense_score=10, quarter=4,
                      seconds_remaining=horizon, offense_timeouts=1, defense_timeouts=NT - 1)
    for seed in range(3):
        result = play_half(start, "A", {"A": coach, "B": coach}, HalfContext(4), kernel=kernel,
                           models=planner.models, rng=np.random.default_rng(seed), end_value=float)
        assert result.status == "complete"


def test_expected_points_fit_is_monotone_in_field_position():
    rng = np.random.default_rng(0)
    n = 4000
    frame = pd.DataFrame({"season": 2021, "season_type": "REG", "qtr": rng.integers(1, 5, n),
                          "down": rng.integers(1, 5, n), "ydstogo": rng.integers(1, 20, n),
                          "yardline_100": rng.integers(1, 100, n), "half_seconds_remaining": rng.uniform(0, 1800, n),
                          "posteam_timeouts_remaining": rng.integers(0, 4, n),
                          "defteam_timeouts_remaining": rng.integers(0, 4, n), "posteam": "A"})
    frame["ep"] = expected_points(0, 0, frame.yardline_100, frame.down, frame.ydstogo, 0, 0) + rng.normal(0, 0.3, n)
    model = ExpectedPoints.fit(frame, (2021,))
    ep = model(4, 60, np.arange(1, 100), 1, 10, 2, 2)
    assert (np.diff(ep) <= 1e-9).all()
    assert model.evaluate(frame)["all"]["r2"] > 0.9
