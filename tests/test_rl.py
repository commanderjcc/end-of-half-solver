"""The RL coach: exploration rows, the Q fit and the conservative improvement step."""

import numpy as np
import pytest
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import ScrimmageKernel
from test_game import HALF_CAP, leaf, synthetic_params

from end_of_half.coaches import Planner, SolverCoach
from end_of_half.play import HalfContext, play_half
from end_of_half.possession import ACTIONS
from end_of_half.rl import FEATURES, ExploringCoach, QModel, RLCoach, fit_q

HORIZON = 3


@pytest.fixture(scope="module")
def setup():
    from football_transition.transition import Models
    p = Planner(synthetic_params(), Models.load(), leaf, horizon=HORIZON, margin_cap=HALF_CAP)
    return p, ScrimmageKernel({}, None, synthetic_params())


START = GameState("A", "B", 45, down=1, yards_to_go=10, offense_score=7, defense_score=10, quarter=4,
                  seconds_remaining=HORIZON, offense_timeouts=1, defense_timeouts=2)


def test_exploring_and_rl_coaches_finish_the_half(setup):
    p, kernel = setup
    half = SolverCoach(p, "half")
    rows, utilities = [], []
    for seed in range(12):
        explorer = ExploringCoach(half, "A", rate=1.0)
        result = play_half(START, "A", {"A": explorer, "B": half}, HalfContext(4), kernel=kernel,
                           models=p.models, rng=np.random.default_rng(seed),
                           end_value=lambda m: p.end_value(4, m, False))
        assert result.status == "complete"
        assert explorer.record is not None  # rate 1 explores at the first snap
        assert explorer.record["x"].shape == (len(FEATURES),)
        rows.append(explorer.record["x"])
        utilities.append(result.utility)
    x, u = np.array(rows), np.array(utilities)
    model = fit_q(x, u, bags=2, min_samples_leaf=5, max_iter=20)
    assert model.q(x).shape == (2, len(x))

    # A huge margin never deviates: the RL coach is exactly half.
    rl = RLCoach(half, QModel(model.models, margin=10.0))
    for seed in range(3):
        result = play_half(START, "A", {"A": rl, "B": half}, HalfContext(4), kernel=kernel, models=p.models,
                           rng=np.random.default_rng(seed), end_value=lambda m: p.end_value(4, m, False))
        assert result.status == "complete"
    assert rl.deviations == 0


def test_rl_coach_deviates_when_every_bag_agrees(setup):
    p, _ = setup
    half = SolverCoach(p, "half")

    class Prefers:
        def __init__(self, action):
            self.action = action

        def predict(self, x):
            return np.where(x[:, FEATURES.index("action")] == self.action, 0.5, 0.0) - x[:, FEATURES.index("q_plan")] * 0

    deep = ACTIONS.index("deep")
    rl = RLCoach(half, QModel([Prefers(deep), Prefers(deep)], margin=0.01))
    game, tables = half._lookup(HalfContext(4), START)
    decision = game.snap_decision(tables, HORIZON, 45, 1, 10, 1, 2)
    if decision.offense[deep] < 0.999:
        assert rl.improved(HalfContext(4), START, decision) == deep
    split = RLCoach(half, QModel([Prefers(deep), Prefers(ACTIONS.index("run"))], margin=0.01))
    assert split.improved(HalfContext(4), START, decision) is None
