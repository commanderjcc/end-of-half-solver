"""AI coaches for the end-of-half game (the analogues of Melville et al.'s AI managers).

- ``EmpiricalCoach``: observed NFL behaviour. ``EmpiricalPolicy`` supplies the
  calls and 4th-down choices, and ``EmpiricalClockPolicy`` the tempo and
  timeouts. It kneels out the clock when the kneels can outlast the
  defense's timeouts, always kicks the extra point and never kicks onside.
- ``SolverCoach("lindsey")``: one-snap lookahead with the leaf as the frontier.
- ``SolverCoach("possession")``: exact backward induction over the current
  possession (the pseudo-full-game analogue).
- ``SolverCoach("half")``: exact backward induction over the rest of the half.
  The opponent's next possession is solved too, instead of scored by the leaf
  (the full-game analogue).
- ``epa`` and ``epa-possession``: the one-snap and possession solvers planning with
  expected points (``epa.py``), so each maximizes EPA.
- ``GameCoach`` (``game``): exact backward induction over the whole game (``whole.py``).
  Each half is solved over all 1,800 seconds, and the first half ends at the solved
  second-half kickoff instead of the leaf. It plays any quarter.

Variants of ``half`` for the Prevent question (the kernel's Prevent cells rest on
about 0.8% of snaps): plan with a ``Planner`` built without Prevent, or on
``shrink_prevent`` parameters, or give ``SolverCoach`` an ``offense_planner``
so its offense plans against a defense without Prevent while its defense keeps
the full tables.

``ExploitCoach`` keeps ``half``'s solved values but, at each snap, best-responds to the
empirical coach's call mix instead of playing the equilibrium mix.

Solver coaches play mixed equilibrium strategies; they do not model or exploit
the opponent. A ``Planner`` holds the planning laws and caches solved tables
by (quarter, offense margin, offense receives the second-half kickoff), in
memory and optionally on disk. A quarter's ``half`` tables are solved together.
"""

from __future__ import annotations

import dataclasses
import hashlib
import pickle
from collections import OrderedDict
from collections.abc import Mapping
from importlib.resources import files
from pathlib import Path
from typing import ClassVar

import numpy as np
from football_transition.core.dataset import DEFENSE
from football_transition.core.rules import GameState
from football_transition.kernel.sampler import KernelParameters
from football_transition.transition.clock import TEMPOS, EmpiricalClockPolicy
from football_transition.transition.empirical_policy import DIST_EDGES, EmpiricalPolicy
from football_transition.transition.step import KNEEL_SECONDS, Models

from .laws import QUARTER_SECONDS, PlanningLaws
from .play import HalfContext, Side
from .possession import ACTIONS, KNEEL_SAFE_YARDLINE, Continuation, HalfGame, PossessionGame, Tables
from .value import Leaf
from .whole import halftime_value, solve_half

KINDS = ("lindsey", "possession", "half")
KNEEL_RUNOFF = 40.0  # game-clock seconds the runoff after a kneel drains, roughly


def kneel_out(state: GameState, at_dead_ball: bool = False) -> bool:
    """The leading offense can run out the clock with kneels despite the defense's timeouts.

    At a snap on ``down`` there are ``5 - down`` kneels with a runoff between each pair; at the
    dead ball after a kneel, the runoff about to happen counts too. Each kneel takes
    ``KNEEL_SECONDS`` and each runoff the defense cannot stop drains ``KNEEL_RUNOFF``. No team
    kneels where the kneels could reach its own end zone. In Q2, a team that is not trailing
    also kneels in its own territory with 30 s or less.
    """
    if state.quarter not in (2, 4):
        return False
    margin = state.offense_score - state.defense_score
    if state.yardline_100 > KNEEL_SAFE_YARDLINE:
        return False
    runoffs = 4 - state.down + int(at_dead_ball)
    drainable = (5 - state.down) * KNEEL_SECONDS + KNEEL_RUNOFF * max(0, runoffs - state.defense_timeouts)
    if margin > 0 and state.seconds_remaining <= drainable:
        return True
    return state.quarter == 2 and margin >= 0 and state.seconds_remaining <= 30 and state.yardline_100 >= 60


class EmpiricalCoach:
    name = "empirical"

    def __init__(self, policy: EmpiricalPolicy, clock: EmpiricalClockPolicy):
        self.policy, self.clock_policy = policy, clock

    def snap(self, context: HalfContext, state: GameState, side: Side, rng: np.random.Generator) -> str:
        if side == "offense" and kneel_out(state):
            return "kneel"
        offense, defense = self.policy(state, rng)
        return offense if side == "offense" else defense

    def clock(self, context, state, side, rng) -> tuple[str, bool]:
        if side == "offense" and kneel_out(state, at_dead_ball=True):
            return "drain", False
        mix, calls = self.clock_policy.probabilities(state)
        tempo = TEMPOS[int(rng.choice(len(TEMPOS), p=mix / mix.sum()))]
        return tempo, bool(rng.random() < calls[side])

    def try_choice(self, context, state, rng) -> str:
        return "extra_point"

    def kickoff_choice(self, context, state, rng) -> str:
        return "kickoff"


PLANNING_SOURCES = ("laws.py", "possession.py", "value.py", "matrix.py", "whole.py")


def fingerprint(params: KernelParameters, models: Models, leaf_path: Path | None, horizon: int,
                defense_calls: tuple[str, ...], max_to_go: int = 20,
                sources: tuple[str, ...] = PLANNING_SOURCES) -> str:
    h = hashlib.sha256()
    for array in (params.mech, params.gain, params.sack, params.oob, params.time_mu, params.time_sigma,
                  params.turnover, params.turnover_td):
        h.update(np.ascontiguousarray(array, dtype=np.float64).tobytes())
    if leaf_path is not None:
        h.update(Path(leaf_path).read_bytes())
    for name in sources:
        h.update(files(__package__).joinpath(name).read_bytes())
    planning = (str(models.game_date), models.kickoff_rules, models.try_probabilities, horizon, defense_calls)
    if max_to_go != 20:  # the default keeps existing cache keys
        planning += (max_to_go,)
    h.update(repr(planning).encode())
    return h.hexdigest()[:16]


def shrink_prevent(params: KernelParameters, weight: float) -> KernelParameters:
    """Move Prevent's mechanism, gain and sack laws ``weight`` of the way to the other calls' mean.

    Mixtures of probability vectors stay probability vectors, so every law keeps its shape.
    """
    if not 0.0 <= weight <= 1.0:
        raise ValueError(f"weight must lie in [0, 1], got {weight}")
    p = DEFENSE.index("prevent")
    others = [i for i in range(len(DEFENSE)) if i != p]

    def mix(law: np.ndarray) -> np.ndarray:
        law = np.array(law, dtype=float)
        law[:, p] = (1 - weight) * law[:, p] + weight * law[:, others].mean(axis=1)
        return law

    return dataclasses.replace(params, mech=mix(params.mech), gain=mix(params.gain), sack=mix(params.sack))


class Planner:
    """Planning laws, possession games and solved tables, cached by key.

    ``game_class`` and ``sources`` let a planner use other possession values (``epa.EPAGame``); the
    sources are the package modules whose code the cached tables depend on.
    """

    MARGIN_CAP: ClassVar[dict[int, int]] = {2: 14, 4: 16}  # larger margins are planned at the cap
    WHOLE_CAP: ClassVar[int] = 21  # the whole game's tables, both halves

    def __init__(self, params: KernelParameters, models: Models, leaf: Leaf, *, horizon: int = 120,
                 defense_calls: tuple[str, ...] = DEFENSE, cache_dir: Path | None = None,
                 leaf_path: Path | None = None, keep: int = 4, margin_cap: dict[int, int] | None = None,
                 max_to_go: int = 20, game_class: type[PossessionGame] = PossessionGame,
                 sources: tuple[str, ...] = PLANNING_SOURCES, disk_dtype: type = np.float16,
                 quarter_params: Mapping[int, KernelParameters] | None = None):
        self.params, self.models, self.leaf = params, models, leaf
        self._quarter_params = dict(quarter_params or {})
        self.max_to_go = max_to_go
        self.horizon, self.calls, self.keep = horizon, tuple(defense_calls), keep
        self.margin_cap = self.MARGIN_CAP if margin_cap is None else margin_cap
        self.game_class, self.disk_dtype = game_class, disk_dtype
        self.cache_dir = None
        self._quarter_cache_dirs: dict[int, Path] = {}
        if cache_dir is not None:
            self.cache_dir = Path(cache_dir) / fingerprint(params, models, leaf_path, horizon, self.calls, max_to_go,
                                                           sources)
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            for quarter, fitted in self._quarter_params.items():
                quarter_dir = Path(cache_dir) / fingerprint(fitted, models, leaf_path, horizon, self.calls,
                                                            max_to_go, sources)
                quarter_dir.mkdir(parents=True, exist_ok=True)
                self._quarter_cache_dirs[quarter] = quarter_dir
        self._laws: dict[int, PlanningLaws] = {}
        self._games: OrderedDict[tuple, PossessionGame] = OrderedDict()
        self._tables: OrderedDict[tuple, Tables] = OrderedDict()
        self._halves: dict[int, HalfGame] = {}
        self._wholes: dict[int, HalfGame] = {}
        self.whole_cap, self.whole_period = self.WHOLE_CAP, QUARTER_SECONDS
        # Processes and shared scratch directory for solving a half's margins together (``whole.solve_half``).
        self.solve_workers, self.solve_scratch = 1, None

    def _cache_for(self, quarter: int) -> Path | None:
        return self._quarter_cache_dirs.get(quarter, self.cache_dir)

    def laws(self, quarter: int) -> PlanningLaws:
        if quarter not in self._laws:
            directory = self._cache_for(quarter)
            path = directory / f"laws_q{quarter}.pkl" if directory else None
            if path is not None and path.exists():
                self._laws[quarter] = pickle.loads(path.read_bytes())
            else:
                params = self._quarter_params.get(quarter, self.params)
                self._laws[quarter] = PlanningLaws.build(params, self.models, quarter, self.horizon)
                if path is not None:
                    _atomic_write(path, pickle.dumps(self._laws[quarter]))
        return self._laws[quarter]

    def key(self, quarter: int, margin: int, receives: bool) -> tuple[int, int, bool]:
        cap = self.margin_cap[quarter]
        return quarter, int(np.clip(margin, -cap, cap)), bool(receives) if quarter == 2 else False

    def game(self, quarter: int, margin: int, receives: bool) -> PossessionGame:
        key = self.key(quarter, margin, receives)
        if key in self._games:
            self._games.move_to_end(key)
        else:
            self._games[key] = self.game_class(self.laws(quarter), self.leaf, key[1], key[2],
                                               max_to_go=self.max_to_go, defense_calls=self.calls)
            while len(self._games) > 2 * self.keep + 2:  # each game holds tens of MB of continuation arrays
                self._games.popitem(last=False)
        return self._games[key]

    def half(self, quarter: int) -> HalfGame:
        """Every margin's tables for one quarter, solved together (or read from the cache)."""
        if quarter in self._halves:
            return self._halves[quarter]
        laws, cap = self.laws(quarter), self.margin_cap[quarter]
        keys = [(m, r) for m in range(-cap, cap + 1) for r in ((False, True) if quarter == 2 else (False,))]
        directory = self._cache_for(quarter)
        paths = {k: directory / f"half_q{quarter}_c{cap}_m{k[0]}_r{int(k[1])}.npy" for k in keys} \
            if directory else None
        if paths is None:
            half = HalfGame(laws, self.leaf, cap, self.max_to_go, defense_calls=self.calls)
            half.solve()
            self._halves[quarter] = half
            return half
        if not all(p.exists() for p in paths.values()):
            solve_half(laws, self.leaf, cap, paths, max_to_go=self.max_to_go, defense_calls=self.calls,
                       workers=self.solve_workers, scratch=self.solve_scratch)
        # Read back from disk so every process plans with the same (half-precision) values.
        half = HalfGame(laws, self.leaf, cap, self.max_to_go, defense_calls=self.calls,
                        snaps={k: np.load(p, mmap_mode="r") for k, p in paths.items()})
        self._halves[quarter] = half
        return half

    def whole_laws(self, quarter: int) -> PlanningLaws:
        """Laws for the whole half ending with ``quarter`` (2 or 4); the clock counts seconds left in the half."""
        key = ("whole", quarter)
        if key not in self._laws:
            period = self.whole_period
            path = self.cache_dir / f"laws_whole_q{quarter}_p{period}.pkl" if self.cache_dir else None
            if path is not None and path.exists():
                self._laws[key] = pickle.loads(path.read_bytes())
            else:
                self._laws[key] = PlanningLaws.build(self.params, self.models, quarter, 2 * period, whole_half=True,
                                                     period=period)
                if path is not None:
                    _atomic_write(path, pickle.dumps(self._laws[key]))
        return self._laws[key]

    def whole(self, quarter: int) -> HalfGame:
        """Every margin's tables for the whole half ending with ``quarter`` (solved, or read from the cache).

        The first half's second-half kickoff is valued by the solved second half.
        """
        if quarter in self._wholes:
            return self._wholes[quarter]
        laws, cap = self.whole_laws(quarter), self.whole_cap
        halftime = halftime_value(self.whole(4)) if quarter == 2 else None
        keys = [(m, r) for m in range(-cap, cap + 1) for r in ((False, True) if quarter == 2 else (False,))]
        if self.cache_dir is None:
            raise ValueError("whole-game tables need a cache_dir")
        name = f"game_q{quarter}_p{self.whole_period}_c{cap}"
        paths = {k: self.cache_dir / f"{name}_m{k[0]}_r{int(k[1])}.npy" for k in keys}
        if not all(p.exists() for p in paths.values()):
            solve_half(laws, self.leaf, cap, paths, max_to_go=self.max_to_go, defense_calls=self.calls,
                       halftime=halftime, workers=self.solve_workers, scratch=self.solve_scratch)
        half = HalfGame(laws, self.leaf, cap, self.max_to_go, defense_calls=self.calls, halftime=halftime,
                        snaps={k: np.load(p, mmap_mode="r") for k, p in paths.items()})
        self._wholes[quarter] = half
        return half

    def continuation(self, kind: str, quarter: int, receives: bool) -> Continuation:
        """Possession-end values (tries, kickoffs) as the coach of ``kind`` plans them.

        For ``game``, ``quarter`` is 2 for the first half and 4 for the second.
        """
        if kind == "half":
            return self.half(quarter).continuation(receives)
        if kind == "game":
            return self.whole(quarter).continuation(receives)
        return self.game(quarter, 0, receives).cont

    def tables(self, kind: str, quarter: int, margin: int, receives: bool) -> tuple[PossessionGame, Tables]:
        key = (kind, *self.key(quarter, margin, receives))
        if kind == "game":  # half-precision snap values on disk; dead balls are valued as queried
            half = self.whole(quarter)
            k = half.key(margin, receives)
            key = ("game", quarter, *k)
            if key not in self._tables:
                self._tables[key] = Tables(half.snaps[k], None, None, solved=True)
            return half.games[k], self._tables[key]
        if kind == "half":
            half = self.half(quarter)
            game = half.games[half.key(margin, receives)]
            if key not in self._tables:
                self._tables[key] = game.from_snap(half.snaps[half.key(margin, receives)], solved=True)
                while len(self._tables) > self.keep:
                    self._tables.popitem(last=False)
            self._tables.move_to_end(key)
            return game, self._tables[key]
        game = self.game(quarter, margin, receives)
        if key in self._tables:
            self._tables.move_to_end(key)
            return game, self._tables[key]
        directory = self._cache_for(quarter)
        path = directory / f"{kind}_q{key[1]}_m{key[2]}_r{int(key[3])}.npy" if directory else None
        if path is not None and path.exists():
            tables = game.from_snap(np.load(path), solved=kind == "possession")
        else:
            tables = game.solve() if kind == "possession" else game.lindsey()
            if path is not None:
                # Half precision on disk by default: the dead-ball values are rebuilt from the snap values.
                _atomic_save(path, tables.snap.astype(self.disk_dtype))
        self._tables[key] = tables
        while len(self._tables) > self.keep:
            self._tables.popitem(last=False)
        return game, tables

    def end_value(self, quarter: int, margin: int, receives: bool) -> float:
        return self.game(quarter, 0, receives).cont.end(int(margin))


def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_suffix(path.suffix + f".{np.random.default_rng().integers(1 << 30)}.tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def _atomic_save(path: Path, array: np.ndarray) -> None:
    tmp = path.with_name(path.stem + f".{np.random.default_rng().integers(1 << 30)}.tmp.npy")
    np.save(tmp, array)
    tmp.replace(path)


class SolverCoach:
    """Plays a solved table's equilibrium mix.

    With ``offense_planner``, the coach's own snaps, offense clock choices and tries come from
    that planner's tables; its defense, defense timeouts and kickoffs from ``planner``'s.
    """

    def __init__(self, planner: Planner, kind: str, name: str | None = None,
                 offense_planner: Planner | None = None):
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}")
        self.planner, self.kind, self.name = planner, kind, name or kind
        self.offense_planner = offense_planner or planner
        self._last: tuple = (None, None)  # both teams query the same snap; solve it once

    def _receives(self, context: HalfContext, team: str) -> bool:
        return context.quarter == 2 and context.second_half_receiver == team

    def _lookup(self, context: HalfContext, state: GameState, side: Side = "defense"):
        margin = state.offense_score - state.defense_score
        planner = self.offense_planner if side == "offense" else self.planner
        return planner.tables(self.kind, context.quarter, margin, self._receives(context, state.offense))

    def _t(self, state: GameState) -> float:
        return min(state.seconds_remaining, self.planner.horizon)

    def snap(self, context: HalfContext, state: GameState, side: Side, rng: np.random.Generator) -> str:
        game, tables = self._lookup(context, state, side)
        key = (id(tables), state)
        if self._last[0] != key:
            self._last = (key, game.snap_decision(tables, self._t(state), state.yardline_100, state.down,
                                                  state.yards_to_go, state.offense_timeouts, state.defense_timeouts))
        decision = self._last[1]
        if side == "offense":
            return ACTIONS[int(rng.choice(len(ACTIONS), p=decision.offense))]
        return game.calls[int(rng.choice(len(game.calls), p=decision.defense))]

    def clock(self, context, state, side, rng) -> tuple[str, bool]:
        game, tables = self._lookup(context, state, side)
        options = game.clock_options(tables, self._t(state), state.yardline_100, state.down, state.yards_to_go,
                                     state.offense_timeouts, state.defense_timeouts)
        if side == "offense":
            return options.best_tempo, options.offense_calls_timeout
        return "normal", options.defense_calls_timeout

    def _index(self, state: GameState) -> tuple[int, int, int]:
        t = round(min(state.seconds_remaining, self.planner.horizon))
        return t, state.offense_timeouts, state.defense_timeouts

    def try_choice(self, context, state, rng) -> str:
        cont = self.offense_planner.continuation(self.kind, context.quarter, self._receives(context, state.offense))
        values = cont.try_values(state.offense_score - 6 - state.defense_score)
        t, a, b = self._index(state)
        return max(values, key=lambda name: values[name][t, a, b])

    def kickoff_choice(self, context, state, rng) -> str:
        cont = self.planner.continuation(self.kind, context.quarter, self._receives(context, state.offense))
        t, a, b = self._index(state)
        onside = cont.kick_choice(state.offense_score - state.defense_score)[t, a, b]
        return "onside_kick" if onside else "kickoff"


class GameCoach(SolverCoach):
    """Plays the whole game's equilibrium (``Planner.whole``) in any quarter.

    The tables count seconds left in the half, so Q1 and Q3 clocks are read 900 s later.
    """

    def __init__(self, planner: Planner, name: str = "game"):
        super().__init__(planner, "half", name)
        self.kind = "game"

    def _half(self, state: GameState) -> int:
        return 2 if state.quarter <= 2 else 4

    def _receives(self, context: HalfContext, team: str, state: GameState | None = None) -> bool:
        first_half = state is None or state.quarter <= 2
        return first_half and context.second_half_receiver == team

    def _lookup(self, context: HalfContext, state: GameState, side: Side = "defense"):
        margin = state.offense_score - state.defense_score
        return self.planner.tables("game", self._half(state), margin,
                                   self._receives(context, state.offense, state))

    def _t(self, state: GameState) -> float:
        period = self.planner.whole_period  # min(): smaller test periods than the simulator's quarters
        s = state.seconds_remaining
        if state.quarter in (1, 3):  # row ``period`` is the next quarter's start: keep live Q1/Q3 clocks above it
            s = (max(s, 1.0) if s > 0 else 0.0) + period
        return min(s, 2 * period)

    def _index(self, state: GameState) -> tuple[int, int, int]:
        return round(self._t(state)), state.offense_timeouts, state.defense_timeouts

    def clock(self, context, state, side, rng) -> tuple[str, bool]:
        game, tables = self._lookup(context, state, side)
        options = game.clock_options(tables, self._t(state), state.yardline_100, state.down, state.yards_to_go,
                                     state.offense_timeouts, state.defense_timeouts, restart=state.clock_restart)
        if side == "offense":
            return options.best_tempo, options.offense_calls_timeout
        return "normal", options.defense_calls_timeout

    def try_choice(self, context, state, rng) -> str:
        cont = self.planner.continuation("game", self._half(state), self._receives(context, state.offense, state))
        values = cont.try_values(state.offense_score - 6 - state.defense_score)
        t, a, b = self._index(state)
        return max(values, key=lambda name: values[name][t, a, b])

    def kickoff_choice(self, context, state, rng) -> str:
        cont = self.planner.continuation("game", self._half(state), self._receives(context, state.offense, state))
        t, a, b = self._index(state)
        onside = cont.kick_choice(state.offense_score - state.defense_score)[t, a, b]
        return "onside_kick" if onside else "kickoff"


class ExploitCoach(SolverCoach):
    """``half`` tables, but each snap's call is a best response to ``EmpiricalPolicy``'s call mix.

    Only the current snap deviates: later snaps are still valued at equilibrium. Clock choices,
    tries and kickoffs are ``half``'s. Against an opponent that is not the empirical coach the
    pure calls can be exploited in turn.
    """

    def __init__(self, planner: Planner, policy: EmpiricalPolicy, name: str = "half_exploit"):
        super().__init__(planner, "half", name)
        self.policy = policy

    def snap(self, context: HalfContext, state: GameState, side: Side, rng: np.random.Generator) -> str:
        game, tables = self._lookup(context, state)
        d = game.snap_decision(tables, self._t(state), state.yardline_100, state.down, state.yards_to_go,
                               state.offense_timeouts, state.defense_timeouts)
        down, dist = state.down - 1, int(np.searchsorted(DIST_EDGES, state.yards_to_go, side="left"))
        if side == "offense":
            their = self.policy.defense[down, dist][[DEFENSE.index(c) for c in game.calls]]
            rows = d.payoff @ (their / their.sum())
            if d.special.max() > rows.max():
                return ACTIONS[4 + int(np.argmax(d.special))]
            return ACTIONS[int(np.argmax(rows))]
        return game.calls[int(np.argmin(self.policy.offense[down, dist] @ d.payoff))]
