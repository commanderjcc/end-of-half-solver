# end-of-half-solver

What do optimal head-coaching decisions look like at the end of Q2 and Q4? This repository treats the end of an NFL half as a zero-sum stochastic game between two coaches and solves it approximately, following Melville et al.'s *Extensive Investigation of Strategies in Baseball* (BYU, SSAC 2025).

The game runs on the transition simulator from [football-mdp](https://github.com/commanderjcc/football-mdp), installed as the `football-transition` package at the commit pinned in `pyproject.toml`. This repository holds the solver, the AI coaches, the tournament, the report and the literature review.

## Layout

| Path | What |
| --- | --- |
| `src/end_of_half/matrix.py` | Exact solver for the per-snap simultaneous call games |
| `src/end_of_half/laws.py` | Planning laws integrated from the kernel, clock and special-teams models |
| `src/end_of_half/possession.py` | Backward induction over one possession (the pseudo-full game) |
| `src/end_of_half/value.py` | Win-probability leaf that scores possession ends |
| `src/end_of_half/coaches.py` | Empirical, one-snap (Lindsey) and possession-solver coaches, and the table cache |
| `src/end_of_half/mcts.py` | Experimental budgeted Monte Carlo tree-search coach in the full simulator |
| `src/end_of_half/play.py` | Plays a half in the simulator |
| `scripts/` | Fit the leaf, run the tournament, draw the strategy maps |
| `reports/README.md` | Results, strategy maps and caveats |

## Literature

The [football modeling literature review](docs/literature-review.md) compares
football-mdp's transition models with research on yardage, penalties, special
teams, valuation, and tracking.

## Setup

```sh
uv sync
uv run pytest        # synthetic kernel and leaf; needs no local data
```

The scripts read football-mdp's fitted artefacts, which are not in Git. Build them in a football-mdp checkout and link them here:

```sh
mkdir -p data/game
ln -s /path/to/football-mdp/data/kernel  data/kernel
ln -s /path/to/football-mdp/data/raw     data/raw
ln -s /path/to/football-mdp/data/dataset data/dataset
```

`reports/README.md` has the commands that reproduce the results.

## Experimental MCTS coach

To try on-demand search without pre-solving every clock, field position and
score margin, add `mcts` to a tournament pairing:

```sh
uv run python scripts/tournament.py --pairs 'mcts|empirical' \
  --mcts-simulations 512 --mcts-depth 80 --scenarios 5 --reps 2 --workers 2
```

Each decision gets a fresh tree with the requested number of trajectories.
Search samples the full simulator, including penalties, clock decisions,
tries, kicks and the opponent's possessions. Independent Exp3 bandits learn
mixed offense and defense strategies; neither sees the other's sampled call.
Clock choices preserve offensive timeout priority. Nearby outcomes share
whole-second/yard tree keys; simulated states retain their original precision.

New nodes use a simple rollout policy through the rest of the half. The depth
limit counts plays, clock advances and special-team transitions. Cutoffs use
the win-probability leaf at scrimmage states; pending tries and kicks are
integrated with the existing planning laws first. An untimed final try uses
exact conversion probabilities and terminal values. Q4 terminal values score wins/ties/losses exactly;
Q2 uses the existing halftime boundary. Search does not use possession tables,
although the Q2 boundary and special-teams cutoffs still initialize planning laws. Smaller
budgets make iteration cheaper but noisier. This is an experimental strategy,
with no equilibrium guarantee or measured improvement on fitted-data games yet.
Existing default tournament pairings and table coaches are unchanged.

## Updating football-mdp

Bump `rev` in `pyproject.toml` and run `uv lock`. The table cache key covers the kernel parameters, leaf, models and this package's planning code, but not football-mdp's source. If football-mdp changes how a transition behaves, delete `data/game/tables/` before you rerun anything.
