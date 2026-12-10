"""Budgeted Monte Carlo tree search in the full, two-coach simulator.

Independent bandits (Exp3 for ``MCTSCoach``, decoupled UCB for
``EPAMCTSCoach``) choose simultaneous actions without observing the other
coach's draw. Return average strategies, not the most visited pure
move: a zero-sum call game can require mixing. This is an experimental
approximation, not an equilibrium certificate. Chance is sampled afresh;
whole-second/yard keys pool nearby outcomes without rounding simulated states.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from football_transition.core.dataset import OFFENSE
from football_transition.core.rules import GameState
from football_transition.transition.clock import ClockDecision
from football_transition.transition.step import step

from .coaches import Planner, kneel_out
from .epa import SCALE, EPAContinuation
from .laws import FG_MAX_YARDLINE, PUNT_MIN_YARDLINE
from .play import HalfContext, Side
from .possession import Continuation


class _Bandit:
    def __init__(self, actions: tuple[str, ...], exploration: float):
        self.actions, self.gamma = actions, exploration
        self.weights = np.zeros(len(actions))  # log weights
        self.total = np.zeros(len(actions))
        self.visits = 0

    def draw(self, rng: np.random.Generator) -> tuple[int, float]:
        p = np.exp(self.weights - self.weights.max())
        p = (1 - self.gamma) * p / p.sum() + self.gamma / len(p)
        self.total += p
        self.visits += 1
        i = int(rng.choice(len(p), p=p))
        return i, float(p[i])

    def update(self, i: int, probability: float, reward: float) -> None:
        self.weights[i] += self.gamma * reward / (len(self.actions) * probability)
        self.weights -= self.weights.max()

    @property
    def strategy(self) -> np.ndarray:
        return self.total / self.visits


class _UCB:
    """Decoupled UCT: UCB1 on this side's mean reward; the strategy is the visit frequencies.

    Mean rewards average out chance, so it learns from small point gaps that
    Exp3's single-draw importance weights bury in noise. Not guaranteed to
    reach an equilibrium in every simultaneous game, but usually close.
    """

    def __init__(self, actions: tuple[str, ...], exploration: float):
        self.actions, self.c = actions, exploration
        self.sum = np.zeros(len(actions))
        self.count = np.zeros(len(actions))
        self.visits = 0

    def draw(self, rng: np.random.Generator) -> tuple[int, float]:
        self.visits += 1
        untried = np.flatnonzero(self.count == 0)
        if untried.size:
            return int(rng.choice(untried)), 1.0
        score = self.sum / self.count + self.c * np.sqrt(np.log(self.visits) / self.count)
        return int(rng.choice(np.flatnonzero(score == score.max()))), 1.0

    def update(self, i: int, probability: float, reward: float) -> None:
        self.sum[i] += reward
        self.count[i] += 1

    @property
    def strategy(self) -> np.ndarray:
        return self.count / self.count.sum()


@dataclass
class SearchResult:
    offense_actions: tuple[str, ...]
    defense_actions: tuple[str, ...]
    offense: np.ndarray
    defense: np.ndarray
    value: float  # root offense's utility
    simulations: int
    nodes: int


class MCTSCoach:
    """On-demand search; no possession tables or pre-solving of score margins.

    Each query starts a fresh tree. The two sides of the same decision share
    one search, but independently sample its mixed strategies. ``simulations``
    bounds trajectories and ``max_depth`` bounds simulator transitions in each.
    New nodes use a simple rollout policy; depth cutoffs use the existing leaf.
    Q2 terminal utility uses the same halftime boundary as the table coaches.
    """

    name = "mcts"
    continuation_class = Continuation
    rollouts = True  # False: score each newly expanded node with the cutoff value instead
    bandit = _Bandit
    default_exploration = 0.2  # Exp3's gamma; UCB's constant

    def __init__(self, planner: Planner, kernel, *, simulations: int = 512, max_depth: int = 80,
                 exploration: float | None = None):
        if simulations < 1 or max_depth < 1:
            raise ValueError("simulations and max_depth must be positive")
        exploration = self.default_exploration if exploration is None else exploration
        if not 0 < exploration <= 1:
            raise ValueError("exploration must be in (0, 1]")
        self.planner, self.kernel = planner, kernel
        self.simulations, self.max_depth, self.exploration = simulations, max_depth, exploration
        self._last: tuple | None = None
        self._continuations: dict[tuple[int, bool], Continuation] = {}

    def _continuation(self, quarter: int, receives: bool) -> Continuation:
        key = quarter, receives
        if key not in self._continuations:
            # A live special-teams decision can round down to clock index zero.
            self._continuations[key] = self.continuation_class(self.planner.laws(quarter), self.planner.leaf,
                                                               receives, kick_at_zero=True)
        return self._continuations[key]

    def _end(self, quarter: int, margin: int, receives: bool) -> float:
        if quarter == 4:
            return 1.0 if margin > 0 else 0.5 if margin == 0 else 0.0
        return self._continuation(quarter, receives).end(margin)

    def _actions(self, state: GameState, stage: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
        if stage == "clock":
            return (("hurry", "normal", "drain") + (("timeout",) if state.offense_timeouts else ()),
                    ("pass", "timeout") if state.defense_timeouts else ("pass",))
        if state.phase == "scrimmage":
            actions = (*OFFENSE, "kneel", "spike")
            if state.yardline_100 <= FG_MAX_YARDLINE:
                actions += ("field_goal",)
            if state.down == 4 and state.yardline_100 >= PUNT_MIN_YARDLINE:
                actions += ("punt",)
            return actions, self.planner.calls
        if state.phase == "try":
            return ("extra_point", "two_point"), ("balanced_zone",)
        if state.phase == "kickoff":
            return ("kickoff", "onside_kick"), ("balanced_zone",)
        return ("kickoff",), ("balanced_zone",)  # free kick

    def _advance(self, state, stage, offense, defense, rng):
        if stage == "clock":
            timeout = "offense" if offense == "timeout" else "defense" if defense == "timeout" else None
            tempo = "normal" if offense == "timeout" else offense
            return self.planner.models.clock.advance(state, ClockDecision(tempo, timeout), rng).state, "play"
        after = step(state, offense, defense, rng, kernel=self.kernel, models=self.planner.models).state
        if after.phase == "scrimmage":
            if after.clock_restart != "snap":
                return after, "clock"
            # Preserve the simulator's clock-context handling even with no runoff.
            after = self.planner.models.clock.advance(after, ClockDecision(), rng).state
        return after, "play"

    def _value(self, context: HalfContext, state: GameState, team: str) -> float:
        margin = state.offense_score - state.defense_score
        receives = context.quarter == 2 and context.second_half_receiver == state.offense
        if state.phase in {"period_end", "final"}:
            own = self._end(context.quarter, margin, receives)
        elif state.phase == "try" and state.seconds_remaining == 0:
            # The untimed try must be taken before applying the terminal utility.
            miss = self._end(context.quarter, margin, receives)
            own = max(p * self._end(context.quarter, margin + points, receives) + (1 - p) * miss
                      for action, points in (("extra_point", 1), ("two_point", 2))
                      for p in (self.planner.models.try_probabilities[action],))
        elif state.phase in {"try", "kickoff", "free_kick"}:
            # The leaf describes scrimmage snaps. Integrate the outstanding
            # special-teams transition before evaluating its next possession.
            cont = self._continuation(context.quarter, receives)
            index = (round(min(state.seconds_remaining, self.planner.horizon)),
                     state.offense_timeouts, state.defense_timeouts)
            if state.phase == "try":
                own = max(float(v[index]) for v in cont.try_values(margin - 6).values())
            else:
                own = float((cont.kick(margin) if state.phase == "kickoff" else cont.free_kick(margin))[index])
        else:
            own = float(self.planner.leaf(margin, state.quarter, state.seconds_remaining, state.yardline_100,
                                         state.down, state.yards_to_go, state.offense_timeouts,
                                         state.defense_timeouts, receives))
        return own if state.offense == team else 1 - own

    def _reward(self, value: float, start: GameState) -> float:
        """Map a cutoff value for ``start.offense`` to the bandits' [0, 1] reward."""
        return value

    def _rollout_actions(self, state, stage, rng):
        offense, defense = self._actions(state, stage)
        if stage == "clock":
            leading = state.offense_score > state.defense_score
            o = "drain" if leading else "timeout" if state.offense_timeouts else "hurry"
            d = "timeout" if leading and state.defense_timeouts else "pass"
        elif state.phase == "scrimmage" and kneel_out(state):
            o, d = "kneel", defense[0]
        else:
            o, d = str(rng.choice(offense)), str(rng.choice(defense))
        return o, d

    def search(self, context: HalfContext, start: GameState, rng: np.random.Generator, *,
               stage: str = "play") -> SearchResult:
        if context.quarter not in (2, 4) or start.quarter != context.quarter:
            raise ValueError("Start in the context's quarter, Q2 or Q4")
        if start.phase in {"period_end", "final"} or stage not in {"play", "clock"}:
            raise ValueError("Search requires a decision state and a play or clock stage")
        if stage == "clock" and (start.phase != "scrimmage" or start.clock_restart == "snap"):
            raise ValueError("Clock search requires a running/ready scrimmage dead ball")
        tree: dict[tuple, tuple[_Bandit, _Bandit]] = {}
        total = 0.0
        for _ in range(self.simulations):
            state, current, path, rollout = start, stage, [], False
            for _ in range(self.max_depth):
                if state.phase in {"period_end", "final"}:
                    break
                if rollout:
                    o, d = self._rollout_actions(state, current, rng)
                else:
                    actions, calls = self._actions(state, current)
                    key = (current, replace(state, seconds_remaining=round(state.seconds_remaining),
                                            yardline_100=min(99, max(1, round(state.yardline_100))),
                                            yards_to_go=max(1, round(state.yards_to_go))), actions, calls)
                    if key not in tree:
                        tree[key] = (self.bandit(actions, self.exploration), self.bandit(calls, self.exploration))
                        if self.rollouts:
                            rollout = True  # expand one node per trajectory
                        elif path and current == "play":
                            # The heuristic scores the new node. The root always gets a draw, and a
                            # running-clock dead ball plays its clock decision first: time may expire.
                            break
                    row, col = tree[key]
                    i, pi = row.draw(rng)
                    j, pj = col.draw(rng)
                    path.append((row, col, i, j, pi, pj, state.offense == start.offense))
                    o, d = row.actions[i], col.actions[j]
                state, current = self._advance(state, current, o, d, rng)
            value = self._reward(self._value(context, state, start.offense), start)
            total += value
            for row, col, i, j, pi, pj, same in path:
                own = value if same else 1 - value
                row.update(i, pi, own)
                col.update(j, pj, 1 - own)
        row, col = next(iter(tree.values()))
        return SearchResult(row.actions, col.actions, row.strategy, col.strategy,
                            total / self.simulations, self.simulations, len(tree))

    def _choice(self, context, state, stage, side, rng):
        if (side == "offense" or self._last is None or self._last[0] != context
                or self._last[1] is not state or self._last[2] != stage or self._last[3] is not rng):
            # Search consumes a separate stream so its budget does not consume
            # the simulator's subsequent random draws one rollout at a time.
            result = self.search(context, state, np.random.default_rng(rng.integers(1 << 63)), stage=stage)
            self._last = context, state, stage, rng, result
        result = self._last[4]
        if side == "defense":
            self._last = None
        actions, p = ((result.offense_actions, result.offense) if side == "offense"
                      else (result.defense_actions, result.defense))
        return actions[int(rng.choice(len(actions), p=p))]

    def snap(self, context: HalfContext, state: GameState, side: Side, rng: np.random.Generator) -> str:
        return self._choice(context, state, "play", side, rng)

    def clock(self, context, state, side, rng) -> tuple[str, bool]:
        action = self._choice(context, state, "clock", side, rng)
        return action if action in {"hurry", "normal", "drain"} else "normal", action == "timeout"

    def try_choice(self, context, state, rng) -> str:
        return self._choice(context, state, "play", "offense", rng)

    def kickoff_choice(self, context, state, rng) -> str:
        return self._choice(context, state, "play", "offense", rng)


class EPAMCTSCoach(MCTSCoach):
    """MCTS with expected points as the heuristic at the bottom of the tree.

    No random rollouts: each trajectory descends the tree, expands one node and
    scores it with the root offense's ``margin + EP`` (``epa.EPALeaf``), with
    pending tries and kicks integrated by ``epa.EPAContinuation``. Each side
    selects with UCB on its mean reward (``_UCB``), since Exp3 learned little
    from point-sized gaps within a tournament's budget. Ends of the
    half are worth their points (Q4 margin; Q2 margin plus the second-half
    kickoff's EP), so the search maximizes expected net points, like the
    ``epa`` coaches, rather than win probability. Use it with a planner whose
    leaf is ``EPALeaf``.

    Planning values are ``0.5 + points / epa.SCALE``. Rewards are the points
    gained since the root, ``0.5 + gain / (2 * REWARD_POINTS)`` clipped to
    [0, 1], so Exp3 sees a usable range; the map is symmetric, so the
    defense's ``1 - reward`` remains its exact complement.
    """

    name = "mcts-epa"
    continuation_class = EPAContinuation
    rollouts = False
    bandit = _UCB
    default_exploration = 0.05  # about a third of a 14-point reward's typical spread

    REWARD_POINTS = 14.0

    def _end(self, quarter: int, margin: int, receives: bool) -> float:
        if quarter == 4:
            return 0.5 + margin / SCALE
        return self._continuation(quarter, receives).end(margin)

    def _reward(self, value: float, start: GameState) -> float:
        gain = (value - 0.5) * SCALE - (start.offense_score - start.defense_score)
        return float(np.clip(0.5 + gain / (2 * self.REWARD_POINTS), 0.0, 1.0))
