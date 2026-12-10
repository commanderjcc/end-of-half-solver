"""Search correctness against known games and the actual transition simulator."""
from dataclasses import replace

import numpy as np
import pytest
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models
from test_game import leaf, synthetic_params

from end_of_half.coaches import Planner
from end_of_half.epa import SCALE
from end_of_half.laws import KickAtoms
from end_of_half.mcts import _UCB, EPAMCTSCoach, MCTSCoach, SearchResult, _Bandit
from end_of_half.play import HalfContext, play_half


@pytest.fixture(scope="module")
def coach():
    params = synthetic_params()
    planner = Planner(params, Models.load(), leaf, defense_calls=("balanced_zone",))
    return MCTSCoach(planner, ScrimmageKernel({}, None, params), simulations=1024)


def state(**kwargs):
    return GameState("A", "B", 8, down=4, yards_to_go=5, offense_score=0, defense_score=2,
                     quarter=4, seconds_remaining=1, offense_timeouts=0, defense_timeouts=0, **kwargs)


def test_simultaneous_bandits_learn_mixed_matching_pennies():
    row = _Bandit(("heads", "tails"), 0.2)
    col = _Bandit(("heads", "tails"), 0.2)
    rng = np.random.default_rng(42)
    for _ in range(20000):
        i, pi = row.draw(rng)
        j, pj = col.draw(rng)
        row.update(i, pi, float(i == j))
        col.update(j, pj, float(i != j))
    np.testing.assert_allclose(row.strategy, [0.5, 0.5], atol=0.08)
    np.testing.assert_allclose(col.strategy, [0.5, 0.5], atol=0.08)


def test_winning_field_goal_with_no_table_solves(coach, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Q4 search must not build possession tables or planning laws")

    monkeypatch.setattr(coach.planner, "tables", forbidden)
    monkeypatch.setattr(coach.planner, "game", forbidden)
    result = coach.search(HalfContext(4), state(), np.random.default_rng(0))
    fg = result.offense_actions.index("field_goal")
    assert result.offense[fg] > 0.65
    assert result.value > 0.6
    assert result.simulations == 1024
    assert 1 <= result.nodes <= result.simulations
    np.testing.assert_allclose(result.offense.sum(), 1)
    np.testing.assert_allclose(result.defense.sum(), 1)


def test_seed_reproduces_search(coach):
    a = coach.search(HalfContext(4), state(), np.random.default_rng(7))
    b = coach.search(HalfContext(4), state(), np.random.default_rng(7))
    np.testing.assert_array_equal(a.offense, b.offense)
    assert a.value == b.value


def test_sides_share_one_search_but_repeated_games_do_not(coach, monkeypatch):
    calls = []

    def search(*args, **kwargs):
        calls.append(1)
        return SearchResult(("kneel",), ("balanced_zone",), np.ones(1), np.ones(1), 0.5, 1, 1)

    monkeypatch.setattr(coach, "search", search)
    rng = np.random.default_rng(3)
    for _ in range(2):
        start = state()
        coach.snap(HalfContext(4), start, "offense", rng)
        coach.snap(HalfContext(4), start, "defense", rng)
    assert len(calls) == 2


@pytest.mark.parametrize("same_state", [False, True])
def test_offense_only_game_does_not_supply_next_games_defense_search(coach, monkeypatch, same_state):
    calls = []

    def search(*args, **kwargs):
        calls.append(1)
        return SearchResult(("kneel",), ("balanced_zone",), np.ones(1), np.ones(1), 0.5, 1, 1)

    monkeypatch.setattr(coach, "search", search)
    start, rng = state(), np.random.default_rng(3)
    coach.snap(HalfContext(4), start, "offense", rng)
    coach.snap(HalfContext(4), start if same_state else replace(start), "defense",
               np.random.default_rng(3) if same_state else rng)
    assert len(calls) == 2


@pytest.mark.parametrize("yardlines", [(47.4, 47), (29.6, 30)])
def test_pooled_states_preserve_action_availability(coach, monkeypatch, yardlines):
    small = MCTSCoach(coach.planner, coach.kernel, simulations=256, max_depth=2)
    starts = []

    def advance(current, stage, offense, defense, rng):
        if current.seconds_remaining == 10:
            y = yardlines[len(starts) % 2]
            starts.append(y)
            return replace(current, seconds_remaining=9, yardline_100=y), "play"
        assert offense in small._actions(current, stage)[0]
        return replace(current, seconds_remaining=0, phase="period_end"), "play"

    monkeypatch.setattr(small, "_advance", advance)
    small.search(HalfContext(4), replace(state(), seconds_remaining=10), np.random.default_rng(0))


def test_cutoff_values_an_untimed_try_exactly(coach, monkeypatch):
    # A TD at 0:00 leaves A down one: XP ties; a successful two-point try wins.
    pending = replace(state(), offense_score=6, defense_score=7, phase="try", seconds_remaining=0)
    probabilities = {"extra_point": 0.9, "two_point": 0.6}
    monkeypatch.setattr(coach.planner.models, "try_probabilities", probabilities)
    assert coach._value(HalfContext(4), pending, "A") == pytest.approx(0.6)
    assert coach._value(HalfContext(4), pending, "B") == pytest.approx(0.4)
    small = MCTSCoach(coach.planner, coach.kernel, simulations=1, max_depth=1)
    monkeypatch.setattr(small, "_advance", lambda *args: (pending, "play"))
    result = small.search(HalfContext(4), state(), np.random.default_rng(0))
    assert result.value == pytest.approx(0.6)


def test_kickoff_cutoff_evaluates_the_next_possession(coach, monkeypatch):
    # Forbid feeding the kicking team's kickoff state to the scrimmage leaf.
    def snap_leaf(margin, quarter, seconds, yardline, down, togo, *args):
        assert np.asarray(quarter).min() == 3 or np.asarray(yardline).min() != 65
        assert np.asarray(down).max() == 1
        return np.full(np.broadcast_shapes(np.shape(seconds), np.shape(yardline)), 0.25)

    planner = Planner(coach.planner.params, coach.planner.models, snap_leaf, horizon=12)
    small = MCTSCoach(planner, coach.kernel, simulations=1)
    monkeypatch.setattr(planner, "game", lambda *args: pytest.fail("cutoffs must not build possession games"))
    pending = replace(state(), phase="kickoff", seconds_remaining=12, yardline_100=65, down=4)
    value = small._value(HalfContext(4), pending, "A")
    assert 0 <= value <= 1


def test_clock_timeout_priority_and_team_utility(coach):
    dead = replace(state(), seconds_remaining=20, clock_restart="running",
                   offense_timeouts=1, defense_timeouts=1)
    after, stage = coach._advance(dead, "clock", "timeout", "timeout", np.random.default_rng(2))
    assert (after.offense_timeouts, after.defense_timeouts, stage) == (0, 1, "play")
    assert after.seconds_remaining > 0 and after.clock_restart == "snap"
    # The opponent now leads: utility follows named teams, not possession.
    terminal = replace(state(), offense="B", defense="A", offense_score=2, defense_score=0,
                       phase="period_end", seconds_remaining=0)
    assert coach._value(HalfContext(4), terminal, "A") == 0
    assert coach._value(HalfContext(4), terminal, "B") == 1


def test_search_continues_across_turnover(coach):
    # A fourth-down spike changes possession. Search must reach the opponent's snap.
    after, stage = coach._advance(replace(state(), seconds_remaining=30), "play", "spike",
                                 "balanced_zone", np.random.default_rng(0))
    assert after.offense == "B" and stage == "play"
    result = coach.search(HalfContext(4), after, np.random.default_rng(4))
    assert 0 <= result.value <= 1
    assert result.nodes > 1


@pytest.mark.parametrize("quarter", [2, 4])
def test_mcts_coach_completes_half(coach, quarter, monkeypatch):
    monkeypatch.setattr(coach.planner, "game", lambda *args: pytest.fail("MCTS must not build possession games"))
    small = MCTSCoach(coach.planner, coach.kernel, simulations=16)
    start = replace(state(), quarter=quarter, seconds_remaining=8)
    context = HalfContext(quarter, "B" if quarter == 2 else None)
    result = play_half(start, "A", {"A": small, "B": small}, context, kernel=coach.kernel,
                       models=coach.planner.models, rng=np.random.default_rng(8),
                       end_value=lambda m: float(m > 0))
    assert result.status == "complete"
    assert 0 <= result.utility <= 1


def test_search_budget_and_clock_stage_validation(coach):
    with pytest.raises(ValueError, match="positive"):
        MCTSCoach(coach.planner, coach.kernel, simulations=0)
    with pytest.raises(ValueError, match="running/ready"):
        coach.search(HalfContext(4), state(), np.random.default_rng(0), stage="clock")


@pytest.fixture(scope="module")
def epa_coach():
    from test_epa import expected_points

    from end_of_half.epa import EPAGame, EPALeaf

    params = synthetic_params()
    planner = Planner(params, Models.load(), EPALeaf(expected_points), defense_calls=("balanced_zone",),
                      game_class=EPAGame)
    return EPAMCTSCoach(planner, ScrimmageKernel({}, None, params), simulations=1024)


@pytest.mark.slow
def test_rounded_zero_preserves_scoring_kick_outcomes(coach, epa_coach, monkeypatch):
    # A live free kick with a positive clock can round to index zero during search.
    safety = KickAtoms(receiving=np.array([True]), yardline=np.array([0]), points=np.array([-2]),
                       seconds=np.array([1]), probability=np.array([1.0]), blocked=np.array([False]))
    context = HalfContext(4)
    start = replace(state(), phase="free_kick", offense_score=2, seconds_remaining=0.25)
    for template, expected in ((coach, 0.0), (epa_coach, 0.5 - 2 / SCALE)):
        laws = template.planner.laws(4)
        laws = replace(laws, kickoffs={**laws.kickoffs, "safety": safety})
        monkeypatch.setattr(template.planner, "laws", lambda quarter, laws=laws: laws)
        search = type(template)(template.planner, template.kernel)
        assert search._value(context, start, start.offense) == pytest.approx(expected)
    assert epa_coach.planner.game(4, 0, False).cont.free_kick(0)[0, 0, 0] == pytest.approx(0.5 - 2 / SCALE)


def test_epa_search_scores_new_nodes_without_rollouts(epa_coach, monkeypatch):
    monkeypatch.setattr(epa_coach, "_rollout_actions", lambda *a: pytest.fail("EPA search must not roll out"))
    result = epa_coach.search(HalfContext(4), state(), np.random.default_rng(0))
    fg = result.offense_actions.index("field_goal")
    assert result.offense[fg] > 0.8  # three points beats every other 4th-and-5 call with one second left
    assert 0.5 < result.value < 0.5 + 3 / 28 + 0.01  # reward: points gained over the root, 14 points to 1
    assert result.nodes <= result.simulations
    np.testing.assert_allclose(result.offense.sum(), 1)


def test_epa_search_never_scores_a_running_clock_as_a_snap(epa_coach, monkeypatch):
    scored = []
    value = epa_coach._value

    def record(context, state, team):
        scored.append(state)
        return value(context, state, team)

    monkeypatch.setattr(epa_coach, "_value", record)
    start = replace(state(), seconds_remaining=30.0, offense_timeouts=1, defense_timeouts=1, down=1,
                    yardline_100=60.0, yards_to_go=10.0)
    epa_coach.search(HalfContext(4), start, np.random.default_rng(0))
    running = [s for s in scored if s.phase == "scrimmage" and s.clock_restart != "snap"]
    assert len(scored) == 1024 and not running


def test_ucb_prefers_the_higher_mean_despite_noise():
    bandit = _UCB(("low", "high"), 0.05)
    rng = np.random.default_rng(0)
    for _ in range(2000):
        i, _ = bandit.draw(rng)
        bandit.update(i, 1.0, 0.5 + 0.03 * i + rng.normal(0, 0.1))
    assert bandit.strategy[1] > 0.8


def test_epa_rewards_are_points_gained_and_zero_sum(epa_coach):
    start = state()  # offense down 2
    assert epa_coach._reward(0.5 + -2 / SCALE, start) == pytest.approx(0.5)
    assert epa_coach._reward(0.5 + 1 / SCALE, start) == pytest.approx(0.5 + 3 / 28)
    assert epa_coach._reward(0.5 + 40 / SCALE, start) == 1.0
    for points in (-9.0, 1.5, 30.0):
        up = epa_coach._reward(0.5 + points / SCALE, start)
        flipped = replace(start, offense="B", defense="A", offense_score=2, defense_score=0)
        assert epa_coach._reward(0.5 - points / SCALE, flipped) == pytest.approx(1 - up)
    # Q4 ends at the final margin in points, not a win.
    assert epa_coach._end(4, 3, False) == pytest.approx(0.5 + 3 / SCALE)


def test_epa_search_plays_a_complete_half(epa_coach):
    small = EPAMCTSCoach(epa_coach.planner, epa_coach.kernel, simulations=16, max_depth=20)
    start = GameState("A", "B", 45, down=1, yards_to_go=10, offense_score=13, defense_score=10, quarter=4,
                      seconds_remaining=40, offense_timeouts=1, defense_timeouts=1)
    result = play_half(start, "A", {"A": small, "B": small}, HalfContext(4), kernel=small.kernel,
                       models=small.planner.models, rng=np.random.default_rng(1), end_value=float)
    assert result.status == "complete"
