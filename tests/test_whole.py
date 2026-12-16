"""Whole-game tables: quarter breaks, ready-restart clocks, halftime handoff and parallel solving.

Synthetic kernel and leaf as in ``test_game.py``. ``period`` stands in for the
900-second quarter so the tables stay small.
"""

import numpy as np
import pytest
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models
from test_game import leaf, synthetic_params

from end_of_half.coaches import GameCoach, Planner
from end_of_half.laws import PlanningLaws
from end_of_half.play import HalfContext, play_game
from end_of_half.possession import AB, NT, HalfGame, PossessionGame, Tables
from end_of_half.whole import solve_half

PERIOD = 5
CAP = 1


@pytest.fixture(scope="module")
def models():
    return Models.load()


@pytest.fixture(scope="module")
def planner(models, tmp_path_factory):
    p = Planner(synthetic_params(), models, leaf, horizon=PERIOD, max_to_go=2, cache_dir=tmp_path_factory.mktemp("t"))
    p.whole_cap, p.whole_period, p.solve_workers = CAP, PERIOD, 2
    return p


def test_whole_half_matches_the_end_of_half_game_before_the_break(planner):
    # Inside one quarter (and inside the protected window) the whole half is the end-of-half game.
    whole = planner.whole(4)
    late = HalfGame(PlanningLaws.build(planner.params, planner.models, 4, PERIOD), leaf, CAP, max_to_go=2)
    late.solve()
    for key, snap in late.snaps.items():
        np.testing.assert_allclose(np.asarray(whole.snaps[key][:PERIOD + 1], float), snap, atol=2e-3)  # float16


def test_plays_and_runoffs_stop_at_the_quarter_break(planner):
    laws = planner.whole_laws(4)
    game = planner.whole(4).games[(0, False)]
    t = PERIOD + 2
    w = game._time_weights(0, t)
    assert w.shape[1] == t - PERIOD + 1 and np.allclose(w.sum(axis=1), 1.0)  # longer plays end at the break
    assert game._stopped(t, PERIOD) and not game._stopped(t, PERIOD + 1)
    assert not game._stopped(PERIOD, 0) and laws.boundary(PERIOD) == 0
    # A kneel from one second before the break: the next quarter starts with the clock stopped.
    tables = Tables(planner.whole(4).snaps[(0, False)], None, None, solved=True)
    s = np.array([game.index(50, 1, 2)])
    kneel = game.specials(tables, PERIOD + 1, s)[0, 0]
    np.testing.assert_array_equal(kneel, np.asarray(tables.snap[PERIOD, game._kneel_row[s] - game.RUN][0],
                                                    np.float32).reshape(AB))


def test_kicks_stop_at_the_quarter_break(planner):
    cont = planner.whole(4).continuation(False)
    ts = np.array([PERIOD - 1, PERIOD, PERIOD + 1, PERIOD + 3])
    after = cont._after(ts, np.array([0, 2, 7]))
    np.testing.assert_array_equal(after, [[4, 2, 0], [5, 3, 0], [6, 5, 5], [8, 6, 5]])


def test_out_of_bounds_restarts_on_the_ready_signal_before_the_protected_window(models):
    laws = PlanningLaws.build(synthetic_params(), models, 2, 130, whole_half=True, period=65)
    assert laws.protected == 120 and laws.ready_runoff[("normal", "early")].argmax() > 5
    game = PossessionGame(laws, leaf, 0, max_to_go=1)
    assert game.ready and game.R == game.READY + game.np
    snap = np.random.default_rng(0).uniform(0.2, 0.8, (131, game.np, NT, NT)).astype(np.float32)
    assert game._ready_value(snap, 120) is None
    ready = game._ready_value(snap, 125)
    assert not np.allclose(ready, snap[125])  # the clock runs after going out of bounds
    rows = game._rows(125, snap[125], snap[125], ready)
    np.testing.assert_array_equal(rows[game.READY:], ready.reshape(game.np, AB).astype(np.float32))
    with pytest.raises(ValueError):
        PlanningLaws.build(synthetic_params(), models, 2, 130)  # end-of-half laws assume out of bounds stops it


def test_first_half_ends_at_the_solved_second_half_kickoff(planner):
    first = planner.whole(2)
    for receives in (False, True):
        cont = first.continuation(receives)
        ends = [cont.end(m) for m in range(-3, 4)]
        assert np.all(np.diff(ends) >= -1e-9) and 0 < ends[3] < 1
        second = planner.whole(4).continuation(False)
        table = second.receive(0) if receives else second.kick(0)
        assert ends[3] == pytest.approx(table[2 * PERIOD, 3, 3])
    assert first.continuation(True).end(0) != pytest.approx(leaf(0, 3, 900, 75, 1, 10, 3, 3, 0))


def test_parallel_solve_matches_the_serial_solve(planner, tmp_path):
    laws = planner.whole_laws(4)
    paths = {w: {(m, False): tmp_path / f"w{w}_m{m}.npy" for m in range(-CAP, CAP + 1)} for w in (1, 3)}
    for w, p in paths.items():
        solve_half(laws, leaf, CAP, p, max_to_go=2, workers=w, scratch=tmp_path)
    for key in paths[1]:
        np.testing.assert_array_equal(np.load(paths[1][key]), np.load(paths[3][key]))
    assert not list(tmp_path.glob("whole-*"))  # the shared scratch is removed


def test_game_coach_plays_through_the_breaks_and_halftime(planner, models):
    kernel = ScrimmageKernel({}, None, planner.params)
    coach = GameCoach(planner)
    start = GameState("A", "B", 75.0, 1, 10.0, 0, 0, quarter=1, seconds_remaining=3.0)
    result = play_game(start, "A", {"A": coach, "B": coach}, HalfContext(1, "B"), kernel=kernel, models=models,
                       rng=np.random.default_rng(1))
    assert result.status == "complete" and result.utility in (0.0, 0.5, 1.0)
    assert result.plays > 40  # Q2, Q3 and Q4 were played
    assert result.actions[("A", "kickoff")] + result.actions[("A", "onside_kick")] >= 1  # A kicks off the second half


def test_a_killed_worker_stops_the_solve(planner, tmp_path, monkeypatch):
    import os
    import signal
    solve = HalfGame.solve

    def die_in_one_worker(self, keys=None, barrier=None, out=None):
        if keys is not None and (0, False) in keys:
            os.kill(os.getpid(), signal.SIGKILL)  # no chance to release the barrier
        return solve(self, keys, barrier, out)

    monkeypatch.setattr(HalfGame, "solve", die_in_one_worker)
    paths = {(m, False): tmp_path / f"m{m}.npy" for m in range(-CAP, CAP + 1)}
    with pytest.raises(RuntimeError, match="exit code -9"):
        solve_half(planner.whole_laws(4), leaf, CAP, paths, max_to_go=2, workers=3, scratch=tmp_path)
    assert not list(tmp_path.glob("whole-*"))
    assert not list(tmp_path.glob("*.tmp.npy"))


def test_game_clock_keeps_live_early_quarters_before_the_break(planner):
    coach = GameCoach(planner)
    at = lambda q, s: coach._t(GameState("A", "B", 50.0, quarter=q, seconds_remaining=s))
    assert round(at(1, 0.25)) == PERIOD + 1 and at(1, 0.0) == PERIOD and at(2, PERIOD) == PERIOD
    assert at(3, 2.0) == PERIOD + 2 and at(4, 0.25) == 0.25


def test_a_worker_killed_mid_save_leaves_no_partial_tables(planner, tmp_path, monkeypatch):
    import os
    import signal

    from end_of_half import whole
    save = whole._save

    def die_mid_save(path, snap, token):
        if path.name == "m0.npy":
            whole._tmp(path, token, os.getpid()).write_bytes(b"partial")
            os.kill(os.getpid(), signal.SIGKILL)
        save(path, snap, token)

    monkeypatch.setattr(whole, "_save", die_mid_save)
    paths = {(m, False): tmp_path / f"m{m}.npy" for m in range(-CAP, CAP + 1)}
    with pytest.raises(RuntimeError):
        solve_half(planner.whole_laws(4), leaf, CAP, paths, max_to_go=2, workers=3, scratch=tmp_path)
    assert not list(tmp_path.glob("*.tmp.npy")) and not paths[(0, False)].exists()
