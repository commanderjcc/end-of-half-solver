<p align="center">
  <img src="assets/logo.svg" width="120" height="120" alt="end-of-half-solver logo: a two-minute backward-induction stopwatch with twin offense and defense pushers, a 4x4 payoff matrix with a highlighted 2x2 Shapley-Snow kernel and Nash mixture bars, over max_p min_q p^T V_t q">
</p>

<h1 align="center">end-of-half-solver</h1>

<p align="center">
  <b>Game-theoretic end-of-half NFL coaching solver</b>
</p>

<p align="center">
  <a href="reports/README.md"><b>Results</b></a> ·
  <a href="docs/literature-review.md">Literature Review</a> ·
  <a href="#layout">Layout</a> ·
  <a href="#setup">Setup</a>
</p>

---

What do optimal head-coaching decisions look like at the end of Q2 and Q4? This repository treats the end of an NFL half as a zero-sum stochastic game between two coaches and solves it approximately, following Melville et al.'s *Extensive Investigation of Strategies in Baseball* (BYU, SSAC 2025).

The game runs on the transition simulator from [football-mdp](https://github.com/commanderjcc/football-mdp), installed as the `football-transition` package at the commit pinned in `pyproject.toml`. This repository holds the solver, the AI coaches, the tournament, the report and the literature review.

## Layout

| Path | What |
| --- | --- |
| `src/end_of_half/matrix.py` | Exact solver for the per-snap simultaneous call games |
| `src/end_of_half/laws.py` | Planning laws integrated from the kernel, clock and special-teams models |
| `src/end_of_half/possession.py` | Backward induction over one possession (the pseudo-full game) |
| `src/end_of_half/value.py` | Win-probability leaf that scores possession ends |
| `src/end_of_half/epa.py` | Expected-points model and the EPA-maximizing coaches |
| `src/end_of_half/coaches.py` | Empirical, one-snap (Lindsey), possession and half solver coaches (plus opt-in Prevent and exploit variants), and the table cache |
| `src/end_of_half/mcts.py` | Experimental budgeted Monte Carlo tree-search coach in the full simulator |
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
uv run pytest -m slow  # opt-in expensive integration checks
```

The scripts read football-mdp's fitted artefacts, which are not in Git. Build them in a football-mdp checkout and link them here:

```sh
mkdir -p data/game
ln -s /path/to/football-mdp/data/kernel  data/kernel
ln -s /path/to/football-mdp/data/raw     data/raw
ln -s /path/to/football-mdp/data/dataset data/dataset
```

`reports/README.md` has the commands that reproduce the results.

## Faster iteration

A tournament spends its time solving the 182 tables (each change to the planning code invalidates them) and then playing the games. For quick turnarounds, run on a whole ORC node with the quick preset:

```sh
sbatch scripts/tournament.sbatch --quick                       # 40 scenarios per quarter, 2 reps, yards to go planned up to 10
sbatch scripts/tournament.sbatch --quick --pairs "possession|empirical"  # skips the Lindsey tables and two thirds of the games
```

Measured on ORC (24 CPUs unless noted), with 100 scenarios × 4 reps as the full run:

| Run | Wall time |
| --- | --- |
| Full, 6 CPUs, before this change | 1 h 57 min |
| Full, 6 CPUs | 1 h 37 min (same scores) |
| `--quick`, cold table cache | 19 min |
| `--quick`, warm table cache (only non-planning code changed) | 13 min |

Quick scores land within the full run's intervals but are wider (e.g. Q4 possession vs empirical 0.584 [0.541, 0.631] against 0.566 [0.545, 0.588]). Confirm a result with a full run before reporting it.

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

`mcts-epa` searches the same way, with expected points as the heuristic at the
bottom of the tree instead of rollouts; it needs the EP model from
`scripts/fit_expected_points.py`. See "MCTS with expected points at the bottom"
in `reports/README.md`.

## Experimental quarter-specific clock coach

`half_quarter_clock` solves separate Q2 and Q4 value tables with live-play
durations and out-of-bounds rates fitted to each quarter's final two minutes.
It fits those clock laws on the regular-season snaps from `--empirical-seasons`
and gives each offense-call and outcome bin 50 effective snaps from the shipped
kernel as a prior. It uses the same scoring, possession transitions, and
terminal values as `half`. Both coaches play in the shipped simulator.

```sh
sbatch scripts/tournament.sbatch --season 2024 --empirical-seasons 2021-2023 \
  --seed 852724 --paired-seeds --scenarios 272 --reps 8 \
  --pairs 'half_quarter_clock|half,half_quarter_clock|empirical,half|empirical' \
  --output data/quarter-clock
```

## Updating football-mdp

Bump `rev` in `pyproject.toml` and run `uv lock`. The table cache key covers the kernel parameters, leaf, models and this package's planning code, but not football-mdp's source. If football-mdp changes how a transition behaves, delete `data/game/tables/` before you rerun anything.
