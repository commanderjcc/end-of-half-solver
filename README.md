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
| `src/end_of_half/play.py` | Plays a half in the simulator |
| `scripts/` | Fit the leaf, run the tournament, draw the strategy maps |
| `reports/README.md` | Results, strategy maps and caveats |

## Literature

The [football modeling literature review](docs/literature-review.md) compares
football-mdp's transition models with research on yardage, penalties, special
teams, valuation, and tracking.
The [game-management supplement](docs/literature/game-management.md) ranks
prior work on NFL clock management, kicking, play calling and automated coaches.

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

## Updating football-mdp

Bump `rev` in `pyproject.toml` and run `uv lock`. The table cache key covers the kernel parameters, leaf, models and this package's planning code, but not football-mdp's source. If football-mdp changes how a transition behaves, delete `data/game/tables/` before you rerun anything.
