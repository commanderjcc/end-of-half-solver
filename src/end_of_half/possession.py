"""Exact backward induction over one possession: the end-of-half analogue of the pseudo-full game.

Within a possession the score margin is fixed, and every score or change of
possession ends it. The possessing team ("O") faces a finite game over
(clock second, yardline, down, distance, both teams' timeouts). Its
possession-end values come from ``Continuation``: tries, kickoffs, punts and
the next possession, scored with the win-probability leaf. The game is
solved backward in clock time, like Melville et al.'s pseudo-full-game manager.

Each snap is a simultaneous zero-sum game. The offense picks run, screen,
short or deep; the defense picks Prevent, aggressive, balanced man or
balanced zone. Kneel, spike, field goal and punt are offense rows that the
defense call cannot affect. Each dead ball with a running clock is a
sequential choice: the offense either calls a timeout or leaves the
decision to the defense, then picks a tempo. Values are O's win probability.

``lindsey()`` reuses the same machinery for the Lindsey strategy: a one-snap
lookahead whose frontier, the next snap after the clock decision, is scored
by the leaf instead of by recursion.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import ClassVar

import numpy as np
from football_transition.core.dataset import DEFENSE, OFFENSE
from football_transition.kernel.data import BIN_OF_GAIN, GAIN_MIN, band_of
from football_transition.transition.clock import WARNING_SECONDS, clock_zone
from football_transition.transition.step import KNEEL_SECONDS
from scipy import sparse

from .laws import FG_MAX_YARDLINE, INCOMPLETE, PUNT_MIN_YARDLINE, SACK, TURNOVER, PlanningLaws
from .matrix import solve_games
from .value import Leaf

SPECIAL_ACTIONS = ("kneel", "spike", "field_goal", "punt")
ACTIONS = (*OFFENSE, *SPECIAL_ACTIONS)
TEMPOS = ("hurry", "normal", "drain")
NY, ND, NT = 99, 4, 4  # yardlines, downs, timeout counts 0..3
AB = NT * NT
GAME_TOLERANCE = 1e-6  # payoffs are float32 win probabilities; ties closer than this are ties
KNEEL_SAFE_YARDLINE = 95  # four kneels of a yard each from here stay out of the end zone


class Continuation:
    """O's win probability at the end of its possession, by score margin (O's view), over (t, A, B).

    ``A`` and ``B`` are O's and the opponent's timeouts; ``t`` is the clock after the
    play that ended the possession. Choices made at possession ends are optimized:
    the scoring team's try, and the kicking team's onside or regular kickoff.

    A new possession (``opp_ball`` / ``own_ball``) is valued one of two ways:

    - with the win-probability leaf (``solved=None``). Kick-return and kick-coverage
      scores (well under 1% of kicks) are scored by the leaf at a typical next start.
      A new possession is worth at least what four kneels guarantee the team with the
      ball: the chance they run out the clock times the end-of-half value (``kneel_out``).
      The leaf never reaches 0 or 1, so without this floor a turnover on downs to a
      leader who can kneel looked better than playing on.
    - with the next possession's solved snap values (``solved``, a ``HalfGame``). The
      opponent then plays out its possession, so no floor is needed. These values are
      filled one clock second at a time while the half is solved, so every table here
      is computed up to ``now`` (``field_goal`` and ``punt``, valued at the snap, up to
      ``now + 1``). A punt then takes at least one second, so that no two
      possessions' values at the same clock second depend on each other.
    """

    def __init__(self, laws: PlanningLaws, leaf: Leaf, receives_second_half: bool, solved: HalfGame | None = None,
                 *, kick_at_zero: bool = False, halftime: Callable[[int, bool], float] | None = None):
        self.laws, self.leaf, self.receives = laws, leaf, bool(receives_second_half)
        self.halftime = halftime  # Q2: O's value at the second-half kickoff, instead of the leaf
        self.q, self.horizon = laws.quarter, laws.horizon
        self.solved = solved
        self.kick_at_zero = kick_at_zero
        self.now = laws.horizon if solved is None else 0  # tables are filled up to this clock second
        self.min_punt_seconds = 0 if solved is None else 1
        self.t = np.arange(laws.horizon + 1)
        self._a = np.arange(NT)[:, None]
        self._b = np.arange(NT)[None, :]
        if solved is None:
            kneel = self.kneel_out()  # (t, defense timeouts)
            self._o_kneels = kneel[:, None, :]  # (t, A, B): O has the ball, B defends
            self._opp_kneels = kneel[:, :, None]  # the opponent has the ball, A defends
        self.end = cache(self._end)
        board = (NT, NT)
        self.opp_ball = self._table(self._opp_ball, (NY, *board))
        self.own_ball = self._table(self._own_ball, (NY, *board))
        self.ball_at = self._table(self._ball_at, board)
        self.kick = self._table(self._kick, board)
        self.kick_choice = self._table(self._kick_choice, board, dtype=bool)
        self.receive = self._table(self._receive, board)
        self.free_kick = self._table(self._free_kick, board)
        self.touchdown = self._table(self._touchdown, board)
        self.defense_touchdown = self._table(self._defense_touchdown, board)
        self.turnover_on_downs = self._table(self._turnover_on_downs, (NY, *board))
        self.turnovers = self._table(self._turnovers, (2, 4, NY, *board), dtype=np.float32)
        self.field_goal = self._table(self._field_goal, (NY, *board), lead=1)
        self.punt = self._table(self._punt, (NY, *board), lead=1)

    def _table(self, compute, shape: tuple[int, ...], dtype=float, lead: int = 0):
        """A cached (t, *shape) table per argument tuple; ``compute(*args, ts)`` fills clock seconds ``ts``."""
        arrays: dict[tuple, np.ndarray] = {}
        filled: dict[tuple, int] = {}

        def get(*args) -> np.ndarray:
            if args not in arrays:
                arrays[args] = np.zeros((self.horizon + 1, *shape), dtype) if dtype is bool else \
                    np.full((self.horizon + 1, *shape), np.nan, dtype)
                filled[args] = 0
            last = min(self.now + lead, self.horizon)
            if filled[args] <= last:
                ts = np.arange(filled[args], last + 1)
                arrays[args][ts] = compute(*args, ts)
                filled[args] = last + 1
            return arrays[args]

        return get

    def kneel_out(self) -> np.ndarray:
        """(t, defense timeouts): probability that four kneels from 1st down run out the clock.

        The defense stops the first runoffs with its timeouts, called at once. The others
        are drain-tempo runoffs, drawn from a law that no simulator draw inside the
        two-minute warning falls below (``laws.drain_floor``, the lower end of both zones'
        quantile functions), so the probability is a lower bound. Each kneel takes
        ``KNEEL_SECONDS``.
        Above the two-minute warning (horizons beyond 120 s) the warning would stop a runoff,
        so no floor is claimed there.
        """
        T = len(self.t)
        drained = np.zeros((T, 4))  # P(the unstopped runoffs drain at least s seconds)
        reach = np.zeros((4, T))  # reach[n, s]: n runoffs drain >= s
        reach[0, 0] = 1.0
        pmf = self.laws.drain_floor
        for n in range(1, 4):
            for s in range(T):
                left = s - np.arange(pmf.size)
                reach[n, s] = pmf @ np.where(left <= 0, 1.0, reach[n - 1, np.clip(left, 0, T - 1)])
        need = np.maximum(np.ceil(self.t - 4 * KNEEL_SECONDS), 0).astype(int)
        for d in range(NT):
            drained[:, d] = reach[max(0, 3 - d), need]
        if self.q in (2, 4):
            drained[self.t > WARNING_SECONDS] = 0.0
        return drained

    # ------------------------------------------------------------ new possessions

    def _after(self, ts: np.ndarray, seconds) -> np.ndarray:
        """Clock after something taking ``seconds`` from each of ``ts``; nothing runs through the quarter break."""
        floor = 0 if self.laws.period is None else np.where(ts > self.laws.period, self.laws.period, 0)
        if np.ndim(seconds):
            return np.maximum(ts[:, None] - np.asarray(seconds)[None, :], np.asarray(floor)[..., None])
        return np.maximum(ts - seconds, floor)

    def _end(self, margin: int) -> float:
        if self.q == 4:
            return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0
        if self.halftime is not None:
            return float(self.halftime(margin, self.receives))
        atoms = self.laws.kickoffs["standard"]
        live = atoms.points == 0
        p = atoms.probability[live] / atoms.probability[live].sum()
        receiver_has_ball = atoms.receiving[live]
        receiving = self.receives  # does O receive the second-half kickoff
        own = receiving == receiver_has_ball  # O has the ball after the kick
        wp = self.leaf(np.where(own, margin, -margin), 3, 900 - atoms.seconds[live], atoms.yardline[live], 1,
                       np.minimum(10, atoms.yardline[live]), 3, 3, 0)
        return float(np.sum(p * np.where(own, wp, 1 - wp)))

    def _solved_ball(self, margin: int, ts: np.ndarray, own: bool) -> np.ndarray:
        """(ts, yardline, A, B) from the solved snap values of the team that gets 1st down."""
        if own:
            return self.solved.first_downs(margin, self.receives, ts)
        return 1 - self.solved.first_downs(-margin, not self.receives, ts).transpose(0, 1, 3, 2)

    def _opp_ball(self, margin: int, ts: np.ndarray) -> np.ndarray:
        """(t, opponent yardline, A, B): the opponent has 1st down at its yardline."""
        if self.solved is not None:
            value = self._solved_ball(margin, ts, own=False)
        else:
            y = np.arange(1, NY + 1)[None, :, None, None]
            t = ts[:, None, None, None]
            wp = self.leaf(-margin, self.q, t, y, 1, np.minimum(10, y), self._b[None, None], self._a[None, None],
                           not self.receives)
            floor = self._opp_kneels[ts][:, None] * (1 - self.end(margin)) * (y <= KNEEL_SAFE_YARDLINE)
            value = np.minimum(1 - wp, 1 - floor)
        value[ts == 0] = self.end(margin)
        return value

    def _own_ball(self, margin: int, ts: np.ndarray) -> np.ndarray:
        """(t, own yardline, A, B): O has 1st down at its yardline."""
        if self.solved is not None:
            value = self._solved_ball(margin, ts, own=True)
        else:
            y = np.arange(1, NY + 1)[None, :, None, None]
            t = ts[:, None, None, None]
            value = self.leaf(margin, self.q, t, y, 1, np.minimum(10, y), self._a[None, None], self._b[None, None],
                              self.receives)
            value = np.maximum(value, self._o_kneels[ts][:, None] * self.end(margin) * (y <= KNEEL_SAFE_YARDLINE))
        value[ts == 0] = self.end(margin)
        return value

    def _ball_at(self, margin: int, yardline: int, own: bool, ts: np.ndarray) -> np.ndarray:
        """(t, A, B): one column of ``own_ball`` / ``opp_ball`` without the full table."""
        if self.solved is not None:
            value = self._solved_ball(margin, ts, own)[:, yardline - 1]
        elif own:
            t = ts[:, None, None]
            value = self.leaf(margin, self.q, t, yardline, 1, 10, self._a[None], self._b[None], self.receives)
            value = np.maximum(value, self._o_kneels[ts] * self.end(margin) * (yardline <= KNEEL_SAFE_YARDLINE))
        else:
            t = ts[:, None, None]
            value = 1 - self.leaf(-margin, self.q, t, yardline, 1, 10, self._b[None], self._a[None],
                                  not self.receives)
            value = np.minimum(value, 1 - self._opp_kneels[ts] * (1 - self.end(margin))
                               * (yardline <= KNEEL_SAFE_YARDLINE))
        value = np.array(value, dtype=float)
        value[ts == 0] = self.end(margin)
        return value

    # ------------------------------------------------------------ kicks

    def _kick_atoms(self, margin: int, atoms, o_kicks: bool, ts: np.ndarray) -> np.ndarray:
        """(ts, A, B) value of a kick's outcomes; ``o_kicks`` says whether O is the kicking team."""
        idx = self._after(ts, atoms.seconds)
        live = atoms.points == 0
        opp, own = self.opp_ball(margin), self.own_ball(margin)
        receiver, kicker = (opp, own) if o_kicks else (own, opp)
        out = np.zeros((len(ts), NT, NT))
        for mask, table in ((live & atoms.receiving, receiver), (live & ~atoms.receiving, kicker)):
            if mask.any():
                out += np.einsum("tnab,n->tab", table[idx[:, mask], atoms.yardline[mask] - 1],
                                 atoms.probability[mask])
        for pts in np.unique(atoms.points[~live]):
            mask = atoms.points == pts
            out += np.einsum("tnab,n->tab", self._rare_kick_score(margin, int(pts), o_kicks)[idx[:, mask]],
                             atoms.probability[mask])
        if not self.kick_at_zero:  # a score at 0:00 ends the half after its try
            out[ts == 0] = self.end(margin)
        return out

    def _rare_kick_score(self, margin: int, kicker_points: int, kicker_is_o: bool) -> np.ndarray:
        pts = kicker_points if kicker_is_o else -kicker_points
        xp = self.laws.tries["extra_point"]
        if abs(pts) == 6:  # the scorer's try is taken as an expected extra point; ball at the scorer's 30
            return self.ball_at(margin + round(np.sign(pts) * (6 + xp)), 70, pts < 0)
        # A safety: the team that conceded it free-kicks from its 20; the other starts near midfield.
        return self.ball_at(margin + pts, 60, pts > 0)

    def _kick_value(self, margin: int, kind: str, ts: np.ndarray) -> np.ndarray:
        return self._kick_atoms(margin, self.laws.kickoffs[kind], True, ts)

    def _receive_value(self, margin: int, kind: str, ts: np.ndarray) -> np.ndarray:
        return self._kick_atoms(margin, self.laws.kickoffs[kind], False, ts)

    def _kick(self, margin: int, ts: np.ndarray) -> np.ndarray:
        return np.maximum(self._kick_value(margin, "standard", ts), self._kick_value(margin, "onside", ts))

    def _kick_choice(self, margin: int, ts: np.ndarray) -> np.ndarray:
        """(t, A, B) True where O's onside kick is worth more than a regular kickoff."""
        return self._kick_value(margin, "onside", ts) > self._kick_value(margin, "standard", ts)

    def _receive(self, margin: int, ts: np.ndarray) -> np.ndarray:
        return np.minimum(self._receive_value(margin, "standard", ts), self._receive_value(margin, "onside", ts))

    def _free_kick(self, margin: int, ts: np.ndarray) -> np.ndarray:
        return self._kick_value(margin, "safety", ts)

    # ------------------------------------------------------------ scores

    def try_values(self, margin: int) -> dict[str, np.ndarray]:
        """O just scored a touchdown (margin before the six points); (t, A, B) per try."""
        p = self.laws.tries
        base = self.kick(margin + 6)
        return {"extra_point": p["extra_point"] * self.kick(margin + 7) + (1 - p["extra_point"]) * base,
                "two_point": p["two_point"] * self.kick(margin + 8) + (1 - p["two_point"]) * base}

    def _touchdown(self, margin: int, ts: np.ndarray) -> np.ndarray:
        values = self.try_values(margin)
        return np.maximum(values["extra_point"][ts], values["two_point"][ts])

    def _defense_touchdown(self, margin: int, ts: np.ndarray) -> np.ndarray:
        p = self.laws.tries
        base = self.receive(margin - 6)[ts]
        return np.minimum(p["extra_point"] * self.receive(margin - 7)[ts] + (1 - p["extra_point"]) * base,
                          p["two_point"] * self.receive(margin - 8)[ts] + (1 - p["two_point"]) * base)

    def safety(self, margin: int) -> np.ndarray:
        return self.free_kick(margin - 2)

    # ------------------------------------------------------------ turnovers

    def _turnover_on_downs(self, margin: int, ts: np.ndarray) -> np.ndarray:
        """(t, O's yardline, A, B): the opponent takes over at 100 - y."""
        return self.opp_ball(margin)[ts][:, ::-1]

    def _turnovers(self, margin: int, ts: np.ndarray) -> np.ndarray:
        """(t, interception / lost fumble, O's call, O's play start, A, B), returns included."""
        flat = self.opp_ball(margin)[ts].reshape(len(ts), NY, AB)
        dtd = self.defense_touchdown(margin)[ts].reshape(len(ts), 1, AB)
        law, td = self.laws.turnover, self.laws.turnover_td
        out = np.empty((len(ts), 2, 4, NY, NT, NT))
        for mech in range(2):
            for o in range(4):
                returns = np.einsum("yz,tza->tya", law[mech, o], flat)
                p = td[mech, o][None, :, None]
                out[:, mech, o] = (p * dtd + (1 - p) * returns).reshape(len(ts), NY, NT, NT)
        return out

    # ------------------------------------------------------------ fourth-down kicks

    def _field_goal(self, margin: int, ts: np.ndarray) -> np.ndarray:
        """(snap t, yardline, A, B); attempts beyond ``FG_MAX_YARDLINE`` are -inf."""
        c = self.laws.field_goal_seconds
        after = self._after(ts, c)
        y = np.arange(1, NY + 1)
        spot = np.clip(y + 7, 20, 99)  # a miss gives the opponent the spot of the kick
        p = self.laws.field_goal[ts][:, :, None, None]
        value = p * self.kick(margin + 3)[after][:, None] + (1 - p) * self.opp_ball(margin)[after][:, 100 - spot - 1]
        value[:, FG_MAX_YARDLINE:] = -np.inf
        value[ts == 0] = -np.inf
        return value

    def _punt(self, margin: int, ts: np.ndarray) -> np.ndarray:
        value = np.full((len(ts), NY, NT, NT), -np.inf)
        rare = {6: self.touchdown(margin), -6: self.defense_touchdown(margin)}
        opp, own = self.opp_ball(margin), self.own_ball(margin)
        for y, atoms in self.laws.punts.items():
            idx = self._after(ts, np.maximum(atoms.seconds, self.min_punt_seconds))
            live = atoms.points == 0
            total = np.zeros((len(ts), NT, NT))
            # Receiving team's ball; a blocked punt the kicking team recovers short of the line
            # on 4th down also goes to the opponent; a recovered muff is a new series for O.
            for mask, table, spot in ((live & atoms.receiving, opp, atoms.yardline),
                                      (live & ~atoms.receiving & atoms.blocked, opp, 100 - atoms.yardline),
                                      (live & ~atoms.receiving & ~atoms.blocked, own, atoms.yardline)):
                if mask.any():
                    total += np.einsum("tnab,n->tab", table[idx[:, mask], spot[mask] - 1], atoms.probability[mask])
            for pts in np.unique(atoms.points[~live]):
                mask = atoms.points == pts
                table = rare.get(int(pts))
                if table is None:
                    table = self._rare_kick_score(margin, int(pts), kicker_is_o=True)
                total += np.einsum("tnab,n->tab", table[idx[:, mask]], atoms.probability[mask])
            value[:, y - 1] = total
        value[ts == 0] = -np.inf
        return value


@dataclass(frozen=True)
class SnapDecision:
    payoff: np.ndarray  # (4 offense calls, defense calls)
    special: np.ndarray  # (4,) kneel, spike, field goal, punt; -inf when unavailable
    value: float
    offense: np.ndarray  # probabilities over ACTIONS
    defense: np.ndarray  # probabilities over the defense calls


@dataclass(frozen=True)
class ClockOptions:
    tempo: np.ndarray  # (3,) value of each tempo with no timeout
    offense_timeout: float  # -inf without a timeout
    defense_timeout: float  # +inf without a timeout

    @property
    def offense_calls_timeout(self) -> bool:
        return self.offense_timeout > self.defense_response + 1e-12

    @property
    def defense_response(self) -> float:
        return min(self.defense_timeout, float(self.tempo.max()))

    @property
    def defense_calls_timeout(self) -> bool:
        return self.defense_timeout < float(self.tempo.max()) - 1e-12

    @property
    def best_tempo(self) -> str:
        """Ties (e.g. any runoff ends the half) go to the normal tempo."""
        best = self.tempo.max()
        for i in (1, 2, 0):
            if self.tempo[i] >= best - 1e-9:
                return TEMPOS[i]
        raise AssertionError

    @property
    def value(self) -> float:
        return max(self.offense_timeout, self.defense_response)


@dataclass
class Tables:
    snap: np.ndarray  # (T + 1, NP, 4, 4) value at the snap
    dead: np.ndarray | None  # (T + 1, NP, 4, 4) running-clock dead-ball values; None: computed on query
    rows: np.ndarray | RowRing | None  # (T + 1, R, 16) frontier rows; only kept while solving
    solved: bool  # True: backward induction; False: Lindsey (leaf at the next snap)


class RowRing:
    """The frontier rows of the last ``size`` clock seconds: what one snap can reach."""

    def __init__(self, size: int, rows: int):
        self.size = size
        self.data = np.empty((size, rows, AB), dtype=np.float32)

    def __getitem__(self, t: int) -> np.ndarray:
        return self.data[t % self.size]

    def __setitem__(self, t: int, value: np.ndarray) -> None:
        self.data[t % self.size] = value

    def segments(self, lo: int, hi: int) -> list[tuple[int, np.ndarray]]:
        """Rows at clock lo .. hi - 1 as contiguous (first clock second, block) pieces."""
        if hi - lo > self.size:
            raise ValueError("window is longer than the ring")
        out = []
        while lo < hi:
            start = lo % self.size
            stop = min(self.size, start + hi - lo)
            out.append((lo, self.data[start:stop]))
            lo += stop - start
        return out


class PossessionGame:
    _shared: ClassVar[dict] = {}  # per (laws, leaf, ...) objects reused across margins in one process

    def __init__(self, laws: PlanningLaws, leaf: Leaf, margin: int, receives_second_half: bool = False,
                 max_to_go: int = 20, defense_calls: tuple[str, ...] = DEFENSE, solved: HalfGame | None = None):
        self.laws, self.leaf, self.margin = laws, leaf, int(margin)
        self.q, self.horizon, self.k = laws.quarter, laws.horizon, max_to_go
        self.calls = tuple(defense_calls)
        self.d_index = [DEFENSE.index(c) for c in self.calls]
        if solved is not None:
            self.cont = solved.continuation(receives_second_half)
        else:
            key = (id(laws), id(leaf), bool(receives_second_half))
            if key not in self._shared:
                self._shared[key] = Continuation(laws, leaf, receives_second_half)
            self.cont = self._shared[key]
        self.np = NY * ND * self.k
        y, dn, k = np.meshgrid(np.arange(1, NY + 1), np.arange(1, ND + 1), np.arange(1, self.k + 1), indexing="ij")
        self.y, self.dn, self.togo = y.ravel(), dn.ravel(), k.ravel()
        # Frontier row layout: running-clock and stopped-clock dead balls, touchdown, safety,
        # turnover on downs at each yardline, and interception / lost fumble at each play start.
        self.RUN, self.STOP = 0, self.np
        self.TD, self.SAF = 2 * self.np, 2 * self.np + 1
        self.TOD = self.SAF + 1
        self.INT = self.TOD + NY
        self.FUM = self.INT + 4 * NY
        self.R = self.FUM + 4 * NY
        # Whole halves: dead balls after going out of bounds before the protected window, when the
        # clock restarts on the ready signal. Elsewhere out of bounds stops the clock (``STOP``).
        self.ready = laws.protected is not None
        self.READY = self.R
        if self.ready:
            self.R += self.np
        self.OOB = self.READY if self.ready else self.STOP
        key = (id(laws), max_to_go, self.calls)
        if key not in self._shared:
            self._shared[key] = [self._scrimmage_matrix(o) for o in range(4)]
        self._matrices = self._shared[key]
        self._kneel_row, self._spike_row = self._special_rows()

    # ------------------------------------------------------------ indexing

    def index(self, y, dn, k) -> np.ndarray:
        y = np.clip(np.rint(y), 1, NY).astype(int)
        k = np.clip(np.minimum(np.ceil(np.asarray(k) - 1e-9), y), 1, self.k).astype(int)
        return ((y - 1) * ND + (np.asarray(dn) - 1)) * self.k + (k - 1)

    def _ends(self) -> tuple[np.ndarray, ...]:
        """Possession-end values (t, ..., 16): touchdown, safety, turnover on downs, turnovers."""
        c, m = self.cont, self.margin
        T = self.horizon + 1
        return (c.touchdown(m).reshape(T, AB), c.safety(m).reshape(T, AB),
                c.turnover_on_downs(m).reshape(T, NY, AB), c.turnovers(m).reshape(T, 2, 4 * NY, AB))

    def _scrimmage_matrix(self, o: int):
        """Sparse law from (defense call, state) rows to (time group, frontier row) columns."""
        laws, R = self.laws, self.R
        rows, cols, vals = [], [], []
        y, dn, k = self.y, self.dn, self.togo
        band = band_of(y)
        f = np.arange(self.np)
        y2 = np.arange(1, NY + 1)[None, :]
        gain = y[:, None] - y2  # interior gains: every legal next yardline
        gi = gain - GAIN_MIN
        group = BIN_OF_GAIN[gi]
        first = gain >= k[:, None]
        nxt_first = self.index(np.broadcast_to(y2, gain.shape), 1, np.minimum(10, y2))
        later = np.where(first, nxt_first,
                         self.index(np.broadcast_to(y2, gain.shape), np.minimum(dn[:, None] + 1, 4),
                                    np.minimum(k[:, None] - gain, self.k)))
        turnover_on_downs = (~first) & (dn[:, None] == 4)
        oob = laws.oob[o][group]
        for di, d in enumerate(self.d_index):
            r = di * self.np + f
            mech = laws.mech[o, d, band]
            play = laws.play[o, d, band] * mech[:, :1]
            sack = laws.sack[o, d, band] * mech[:, 2:3]
            up = np.cumsum(play[:, ::-1], axis=1)[:, ::-1]
            low = np.cumsum(play, axis=1)
            td_p = up[f, y - GAIN_MIN]
            saf_p = low[f, y - 100 - GAIN_MIN]
            p = play[f[:, None], gi]
            run_col = np.where(turnover_on_downs, self.TOD + y2 - 1, self.RUN + later)
            stop_col = np.where(turnover_on_downs, self.TOD + y2 - 1, self.OOB + later)
            moving = np.where(turnover_on_downs, 1.0, 1 - oob)
            rows += [r, r, np.repeat(r, NY), np.repeat(r, NY)]
            cols += [BIN_OF_GAIN[y - GAIN_MIN] * R + self.TD, BIN_OF_GAIN[y - 100 - GAIN_MIN] * R + self.SAF,
                     (group * R + run_col).ravel(), (group * R + stop_col).ravel()]
            vals += [td_p, saf_p, (p * moving).ravel(), (p * np.where(turnover_on_downs, 0.0, oob)).ravel()]
            # Incomplete: the clock stops; a 4th-down incompletion turns the ball over.
            inc = np.where(dn == 4, self.TOD + y - 1, self.STOP + self.index(y, np.minimum(dn + 1, 4), k))
            rows.append(r)
            cols.append(INCOMPLETE * R + inc)
            vals.append(mech[:, 1])
            # Sack: the clock runs; gain <= 0 so the next yardline is at or behind the line.
            sack_low = np.cumsum(sack, axis=1)
            ps = np.where(gain <= 0, sack[f[:, None], gi], 0.0)
            sack_next = np.where(dn[:, None] == 4, self.TOD + y2 - 1,
                                 self.RUN + self.index(np.broadcast_to(y2, gain.shape), np.minimum(dn[:, None] + 1, 4),
                                                       np.minimum(k[:, None] - gain, self.k)))
            rows += [r, np.repeat(r, NY)]
            cols += [np.full(self.np, SACK * R + self.SAF), (SACK * R + sack_next).ravel()]
            vals += [sack_low[f, y - 100 - GAIN_MIN], ps.ravel()]
            rows += [r, r]
            cols += [TURNOVER * R + self.INT + o * NY + y - 1, TURNOVER * R + self.FUM + o * NY + y - 1]
            vals += [mech[:, 3], mech[:, 4]]
        rows, cols, vals = (np.concatenate(x) for x in (rows, cols, vals))
        keep = vals > 1e-12
        rows, cols, vals = rows[keep], cols[keep], vals[keep]
        used, compact = np.unique(cols, return_inverse=True)
        matrix = sparse.csr_matrix((vals.astype(np.float32), (rows, compact)),
                                   shape=(len(self.calls) * self.np, used.size))
        matrix.sum_duplicates()
        return matrix, used // R, used % R

    def _special_rows(self) -> tuple[np.ndarray, np.ndarray]:
        y, dn, k = self.y, self.dn, self.togo
        y1 = y + 1
        kneel = np.where(y1 >= 100, self.SAF,
                         np.where(dn == 4, self.TOD + np.minimum(y1, NY) - 1,
                                  self.RUN + self.index(np.minimum(y1, NY), np.minimum(dn + 1, 4),
                                                        np.minimum(k + 1, self.k))))
        spike = np.where(dn == 4, -1, self.STOP + self.index(y, np.minimum(dn + 1, 4), k))
        return kneel, spike

    # ------------------------------------------------------------ frontier rows

    def _rows(self, t: int, snap: np.ndarray, dead: np.ndarray, ready: np.ndarray | None = None) -> np.ndarray:
        """All frontier rows at clock ``t`` (R, 16); ``ready`` is unused inside the protected window."""
        out = np.empty((self.R, AB), dtype=np.float32)
        out[self.RUN:self.STOP] = dead.reshape(self.np, AB)
        out[self.STOP:self.TD] = snap.reshape(self.np, AB)
        td, saf, tod, turnovers = self._ends()
        out[self.TD] = td[t]
        out[self.SAF] = saf[t]
        out[self.TOD:self.INT] = tod[t]
        out[self.INT:self.FUM] = turnovers[t, 0]
        out[self.FUM:self.FUM + 4 * NY] = turnovers[t, 1]
        if self.ready:
            out[self.READY:] = (snap if t <= self.laws.protected else ready).reshape(self.np, AB)
        return out

    def _stopped(self, t: int, after: int) -> bool:
        """A play or runoff from ``t`` to ``after`` ran into the two-minute warning or the quarter break."""
        period = self.laws.boundary(t)
        return bool(period and after <= period) or (self.q in (2, 4) and t > WARNING_SECONDS >= after)

    def _frontier(self, tables: Tables, t: int, after: int, index: np.ndarray) -> np.ndarray:
        """Frontier rows ``index`` (n, 16) at clock ``after`` for a snap at ``t``."""
        index = np.asarray(index)
        crossed = self._stopped(t, after)
        if tables.rows is not None and not crossed:
            return tables.rows[after][index]
        out = np.empty((index.size, AB), dtype=np.float32)
        run = (index >= self.RUN) & (index < self.STOP)
        if run.any():
            states = index[run] - self.RUN
            if crossed:  # a play that ran through the two-minute warning stops the clock
                out[run] = tables.snap[after][states].reshape(-1, AB)
            elif tables.dead is not None:
                out[run] = tables.dead[after][states].reshape(-1, AB)
            else:  # tables loaded from disk keep only snap values; rebuild just these dead balls
                out[run] = self._dead_value(tables.snap, after, states).reshape(-1, AB)
        ready = (index >= self.READY) if self.ready else np.zeros(index.shape, bool)
        if ready.any():
            states = index[ready] - self.READY
            if crossed or after <= self.laws.protected:  # out of bounds stops the clock
                out[ready] = tables.snap[after, states].reshape(-1, AB)
            else:
                out[ready] = self._dead_value(tables.snap, after, states, "ready").reshape(-1, AB)
        td, saf, tod, turnovers = self._ends()
        blocks = ((self.STOP, self.TD, tables.snap[after].reshape(self.np, AB)),
                  (self.TD, self.SAF, td[after][None]), (self.SAF, self.TOD, saf[after][None]),
                  (self.TOD, self.INT, tod[after]), (self.INT, self.FUM, turnovers[after, 0]),
                  (self.FUM, self.FUM + 4 * NY, turnovers[after, 1]))
        for lo, hi, source in blocks:
            mask = (index >= lo) & (index < hi)
            if mask.any():
                out[mask] = source[index[mask] - lo]
        return out

    def _time_weights(self, o: int, t: int) -> np.ndarray:
        time = self.laws.time[o]
        span = t - self.laws.boundary(t)
        if span >= time.shape[1] - 1:
            return time
        w = time[:, : span + 1].copy()
        w[:, span] += time[:, span + 1:].sum(axis=1)
        return w  # (groups, j = 0..span); j = 0 carries no mass; longer plays end the period

    def cells(self, tables: Tables, t: int, states: np.ndarray | None = None) -> np.ndarray:
        """Scrimmage payoffs (n, 4 offense, defense calls, 16) at snap clock ``t``."""
        n = self.np if states is None else len(states)
        out = np.empty((n, 4, len(self.calls), AB))
        for o, (matrix, col_group, col_row) in enumerate(self._matrices):
            if states is not None:
                sel = (np.arange(len(self.calls))[:, None] * self.np + states[None, :]).ravel()
                matrix = matrix[sel]
                cols = np.unique(matrix.indices)
                matrix = matrix[:, cols]
                col_group, col_row = col_group[cols], col_row[cols]
            w = self._time_weights(o, t)
            last = min(t, w.shape[1] - 1)
            if states is None:
                # Smooth every frontier row by each time group's live-time law, then gather.
                weights = np.ascontiguousarray(w[:, last:0:-1], dtype=np.float32)  # rows at t - last .. t - 1
                smoothed = None
                for start, window in self._windows(tables, t, last):
                    lo = start - (t - last)
                    part = weights[:, lo:lo + len(window)] @ window.reshape(len(window), -1)
                    smoothed = part if smoothed is None else smoothed + part
                z = smoothed.reshape(-1, self.R, AB)[col_group, col_row]
            else:
                z = np.zeros((col_row.size, AB), dtype=np.float32)
                for j in range(1, last + 1):
                    wj = w[col_group, j]
                    if wj.any():
                        z += wj[:, None] * self._frontier(tables, t, t - j, col_row)
            out[:, o] = (matrix @ z).reshape(len(self.calls), n, AB).transpose(1, 0, 2)
        return out

    def _windows(self, tables: Tables, t: int, last: int) -> list[tuple[int, np.ndarray]]:
        """Frontier rows at clock t - last .. t - 1 as (first clock second, (n, R, 16)) blocks."""
        if isinstance(tables.rows, RowRing):
            blocks = tables.rows.segments(t - last, t)
        else:
            blocks = [(t - last, tables.rows[t - last:t])]
        if (self.q in (2, 4) and t > WARNING_SECONDS) or self.laws.boundary(t):
            out = []
            for start, window in blocks:
                crossed = [i for i in range(len(window)) if self._stopped(t, start + i)]
                if crossed:
                    window = window.copy()
                    for i in crossed:  # a play that ran into the warning or the quarter break stops the clock
                        window[i, self.RUN:self.STOP] = window[i, self.STOP:self.TD]
                        if self.ready:
                            window[i, self.READY:] = window[i, self.STOP:self.TD]
                out.append((start, window))
            blocks = out
        return blocks

    def specials(self, tables: Tables, t: int, states: np.ndarray | None = None) -> np.ndarray:
        """(n, 4 specials, 16) values of kneel, spike, field goal and punt."""
        s = np.arange(self.np) if states is None else states
        kneel = self._frontier(tables, t, t - 1, self._kneel_row[s])
        spike_row = self._spike_row[s]
        spike = np.where((spike_row >= 0)[:, None], self._frontier(tables, t, t - 1, np.maximum(spike_row, 0)),
                         -np.inf)
        y = self.y[s]
        T = self.horizon + 1
        fg = self.cont.field_goal(self.margin).reshape(T, NY, AB)[t, y - 1]
        punt = np.where((self.dn[s] == 4)[:, None] & (y >= PUNT_MIN_YARDLINE)[:, None],
                        self.cont.punt(self.margin).reshape(T, NY, AB)[t, y - 1], -np.inf)
        return np.stack([kneel, spike, fg, punt], axis=1)

    # ------------------------------------------------------------ solving

    def _dead(self, snap: np.ndarray, t: int, states: np.ndarray | None = None,
              restart: str = "running") -> tuple[np.ndarray, ...]:
        """Clock-decision option values at a dead ball at ``t`` whose clock restarts on ``restart``
        (``running``, or ``ready`` in a whole half): tempo (3, n, 4, 4), timeouts."""
        s = slice(None) if states is None else states
        end = self.cont.end(self.margin)
        zone = clock_zone(self.q, t)
        period = self.laws.boundary(t)

        def at(after: int) -> np.ndarray:
            if period and after <= period:  # the quarter ends; the next one starts with the clock stopped
                after = period
            elif self.q in (2, 4) and t > WARNING_SECONDS >= after:
                after = int(WARNING_SECONDS)
            elif after <= 0:
                return np.full(snap[0, s].shape, end, dtype=np.float32)
            return np.asarray(snap[after, s], dtype=np.float32)  # half-precision tables are summed in float32

        runoff = self.laws.runoff if restart == "running" else self.laws.ready_runoff
        tempo = []
        for name in TEMPOS:
            pmf = runoff[(name, zone)]
            tempo.append(sum(p * at(t - r) for r, p in enumerate(pmf) if p > 0))
        boundary = period or (WARNING_SECONDS if self.q in (2, 4) and t > WARNING_SECONDS else 0.0)
        available = int(t - boundary)
        timeouts = []
        for caller in ("offense", "defense"):
            pmf = self.laws.delay_pmf(caller, zone, available, restart)
            v = sum(p * at(t - d) for d, p in enumerate(pmf) if p > 0)
            shifted = np.full_like(v, -np.inf if caller == "offense" else np.inf)
            if caller == "offense":
                shifted[..., 1:, :] = v[..., :-1, :]
            else:
                shifted[..., :, 1:] = v[..., :, :-1]
            timeouts.append(shifted)
        return np.stack(tempo), timeouts[0], timeouts[1]

    def _ready_value(self, snap: np.ndarray, t: int) -> np.ndarray | None:
        """Every ready-restart dead ball at ``t``, where out of bounds does not stop the clock."""
        return self._dead_value(snap, t, restart="ready") if self.ready and t > self.laws.protected else None

    def _dead_value(self, snap: np.ndarray, t: int, states: np.ndarray | None = None,
                    restart: str = "running") -> np.ndarray:
        if t == 0:
            return snap[0] if states is None else snap[0][states]
        tempo, o_to, d_to = self._dead(snap, t, states, restart)
        return np.maximum(o_to, np.minimum(d_to, tempo.max(axis=0)))

    def _game_values(self, cells: np.ndarray, specials: np.ndarray, hint: np.ndarray | None = None):
        n = cells.shape[0]
        games = cells.transpose(0, 3, 1, 2).reshape(n * AB, 4, len(self.calls))
        value, row, col, chosen = solve_games(games, tolerance=GAME_TOLERANCE, hint=hint)
        if hint is not None:
            hint[:] = chosen
        special = specials.transpose(0, 2, 1).reshape(n * AB, 4)
        best = special.max(axis=1)
        return np.maximum(value, best).reshape(n, NT, NT), value, row, col, special

    def solve(self) -> Tables:
        """Backward induction from the end of the half to ``horizon`` seconds."""
        T = self.horizon
        end = self.cont.end(self.margin)
        snap = np.full((T + 1, self.np, NT, NT), end, dtype=np.float32)
        dead = snap.copy()
        rows = np.empty((T + 1, self.R, AB), dtype=np.float32)
        tables = Tables(snap, dead, rows, solved=True)
        rows[0] = self._rows(0, snap[0], dead[0])
        hint = np.full(self.np * AB, -1)
        for t in range(1, T + 1):
            snap[t] = self._game_values(self.cells(tables, t), self.specials(tables, t), hint)[0]
            dead[t] = self._dead_value(snap, t)
            rows[t] = self._rows(t, snap[t], dead[t], self._ready_value(snap, t))
        tables.rows = None
        return tables

    def lindsey(self) -> Tables:
        """One-snap lookahead tables: the next snap is scored by the leaf."""
        T = self.horizon
        c = self.cont
        snap = np.empty((T + 1, self.np, NT, NT), dtype=np.float32)
        snap[0] = c.end(self.margin)
        a, b = np.arange(NT)[None, :, None], np.arange(NT)[None, None, :]
        y, dn, k = (x[:, None, None] for x in (self.y, self.dn, self.togo))
        for s in range(1, T + 1):
            snap[s] = self.leaf(self.margin, self.q, s, y, dn, k, a, b, c.receives)
        return self.from_snap(snap, solved=False)

    def from_snap(self, snap: np.ndarray, solved: bool) -> Tables:
        """Tables from snap values alone (e.g. loaded from disk).

        Dead-ball values are rebuilt once here (about two seconds) rather than at every queried
        snap, where they dominated the tournament's game time.
        """
        snap = np.asarray(snap, dtype=np.float32)
        dead = np.empty_like(snap)
        for t in range(snap.shape[0]):
            dead[t] = self._dead_value(snap, t)
        return Tables(snap, dead, None, solved=solved)

    # ------------------------------------------------------------ decisions

    def snap_decision(self, tables: Tables, t: float, y: float, down: int, to_go: float, own_timeouts: int,
                      opp_timeouts: int) -> SnapDecision:
        t = int(min(max(round(t), 1), self.horizon))
        s = np.atleast_1d(self.index(y, down, to_go))
        ab = own_timeouts * NT + opp_timeouts
        payoff = self.cells(tables, t, s)[0, :, :, ab]
        special = self.specials(tables, t, s)[0, :, ab]
        value, row, col, _ = solve_games(payoff[None], tolerance=GAME_TOLERANCE)
        value, row, col = float(value[0]), row[0], col[0]
        offense = np.zeros(len(ACTIONS))
        best = int(np.argmax(special))
        if special[best] > value + 1e-12:
            offense[4 + best] = 1.0
            value = float(special[best])
        else:
            offense[:4] = row
        return SnapDecision(payoff, special, value, offense, col)

    def clock_options(self, tables: Tables, t: float, y: float, down: int, to_go: float, own_timeouts: int,
                      opp_timeouts: int, restart: str = "running") -> ClockOptions:
        t = int(min(max(round(t), 1), self.horizon))
        s = np.atleast_1d(self.index(y, down, to_go))
        if not self.ready:
            restart = "running"  # end-of-half laws: out of bounds always stops the clock
        tempo, o_to, d_to = self._dead(tables.snap, t, s, restart)
        a, b = own_timeouts, opp_timeouts
        return ClockOptions(tempo[:, 0, a, b].astype(float), float(o_to[0, a, b]), float(d_to[0, a, b]))


class HalfGame:
    """Every margin's possession game, solved together backward in clock time.

    Instead of scoring a possession end with the leaf, the next possession is played
    out: a kickoff, punt, turnover or missed field goal hands the opponent its own
    solved possession game at the new margin, and an onside recovery or a muffed punt
    hands O a new one. Each clock second is solved for every margin before the next:
    a play takes at least one second, so the values a snap needs (the next snap, or
    the opponent's 1st down after the possession ends) are already known.

    Margins beyond ``cap`` are planned at the cap. In Q2 the second-half kickoff is valued
    by ``halftime`` (the solved second half) or else by the leaf (``Continuation.end``);
    Q4 ends in a win, tie or loss.
    """

    def __init__(self, laws: PlanningLaws, leaf: Leaf, cap: int, max_to_go: int = 20,
                 defense_calls: tuple[str, ...] = DEFENSE, snaps: dict[tuple[int, bool], np.ndarray] | None = None,
                 halftime: Callable[[int, bool], float] | None = None):
        self.laws, self.leaf, self.cap = laws, leaf, int(cap)
        self.q, self.horizon = laws.quarter, laws.horizon
        receives = (False, True) if self.q == 2 else (False,)
        self._conts = {r: Continuation(laws, leaf, r, solved=self, halftime=halftime) for r in receives}
        self.games = {(m, r): PossessionGame(laws, leaf, m, r, max_to_go, defense_calls, solved=self)
                      for m in range(-self.cap, self.cap + 1) for r in receives}
        y = np.arange(1, NY + 1)
        self._first = next(iter(self.games.values())).index(y, 1, np.minimum(10, y))
        self.snaps: dict[tuple[int, bool], np.ndarray] = {}
        if snaps is not None:
            self.snaps = {self.key(*k): v for k, v in snaps.items()}
            for c in self._conts.values():
                c.now = self.horizon

    def key(self, margin: int, receives: bool) -> tuple[int, bool]:
        return int(np.clip(margin, -self.cap, self.cap)), bool(receives) and self.q == 2

    def continuation(self, receives: bool) -> Continuation:
        return self._conts[bool(receives) and self.q == 2]

    def first_downs(self, margin: int, receives: bool, ts: np.ndarray) -> np.ndarray:
        """(ts, yardline, own timeouts, opponent timeouts): the possessing team's 1st-down snap values."""
        snap = self.snaps[self.key(margin, receives)]
        return np.asarray(snap[ts[:, None], self._first[None, :]], dtype=float)

    def solve(self, keys=None, barrier=None, out: dict[tuple[int, bool], np.ndarray] | None = None
              ) -> dict[tuple[int, bool], Tables]:
        """Backward induction over the whole half, from its end to ``horizon`` seconds.

        In parallel, each process solves its ``keys`` into shared arrays ``out`` (every key's,
        writable by all) and waits at ``barrier`` once per clock second, when every snap value
        at that second is written.
        """
        T = self.horizon
        keys = list(self.games) if keys is None else [self.key(*k) for k in keys]
        tables, hints = {}, {}
        if out is not None:
            self.snaps = {self.key(*k): v for k, v in out.items()}
        for key in keys:
            game = self.games[key]
            if out is None:
                self.snaps[key] = np.full((T + 1, game.np, NT, NT), game.cont.end(game.margin), dtype=np.float32)
            else:
                self.snaps[key][0] = game.cont.end(game.margin)
            tables[key] = Tables(self.snaps[key], None, RowRing(self.laws.time.shape[2], game.R), solved=True)
            hints[key] = np.full(game.np * AB, -1)
        conts = list(self._conts.values())
        for c in conts:
            c.now = 0
        for key in keys:
            snap = tables[key].snap
            tables[key].rows[0] = self.games[key]._rows(0, snap[0], snap[0])
        if barrier is not None:
            barrier.wait()
        for t in range(1, T + 1):
            for c in conts:  # snaps at t need possession ends up to t - 1
                c.now = t - 1
            for key in keys:
                game, tab = self.games[key], tables[key]
                tab.snap[t] = game._game_values(game.cells(tab, t), game.specials(tab, t), hints[key])[0]
            if barrier is not None:
                barrier.wait()
            for c in conts:  # every team's snap at t is known: possession ends at t can be valued
                c.now = t
            for key in keys:
                game, tab = self.games[key], tables[key]
                tab.rows[t] = game._rows(t, tab.snap[t], game._dead_value(tab.snap, t), game._ready_value(tab.snap, t))
        for tab in tables.values():
            tab.rows = None
        return tables
