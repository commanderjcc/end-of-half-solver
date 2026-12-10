# Final tournament protocol

Stage 1 evaluates the coaches shipped at `9f0f6f14ae1bfcc3b82385df9359a44ba43526e3`.
The simulator dependency is pinned by `uv.lock` to
`football-mdp@da752424cc55dcee718246718b50a4395130b5f0`.

All runs use the 2024 regular-season scenario pool, seed 2026, the same
100-scenario draw per quarter, both seats, a 120-second planning horizon,
max-to-go 20, and all four defensive calls. Each seat pair shares one game
seed, derived from `(2026, scenario_id, repetition)` independently of the
coach pairing. This pairs draws across cohorts as well as within a matchup.
Coaches use the same fitted kernel and win-probability leaf. The EPA coaches
also use the same fitted expected-points model.

Table and EPA coaches play all 100 scenarios × 4 repetitions × 2 seats per
quarter. MCTS and MCTS-EPA play scenario IDs 0–59 (Q2) and 100–159 (Q4),
repetitions 0–1, from that same draw; they use 512 simulations per decision
and depth 80. Their larger uncertainty and smaller sample must be retained
in any comparison. No cohort uses `--quick`.

A score is `0.5 * (U_A(X as A) + 1 - U_A(Y as A))`. Q2 utility is the fitted
win probability at halftime; Q4 utility is 1/0.5/0 for win/tie/loss, with
overtime out of scope. Net points per half are
`0.5 * (change_in_margin_A(X as A) - change_in_margin_A(Y as A))`.
Average repetitions within each scenario, then average scenarios equally.
Intervals use 2,000 paired bootstrap draws of scenarios, percentile 2.5–97.5%,
with bootstrap seed 0. They quantify scenario/simulation sampling uncertainty,
not uncertainty in the fitted transition model. The 2024 starting situations
run under the shipped simulator's 2025 kickoff rules. Matchup intervals are not
simultaneous multiple-comparison intervals. An interval covering 0.5 is
reported as a tie, not proof that coaches are equivalent.

`summary.json` retains each cohort's settings, status counts, means and score
and points intervals. The cohort subdirectories retain every game and the
selected scenarios. `scenarios.csv` is the complete shared draw; `table.md`
is the machine-rendered table; `forest.png` uses a shared axis and 0.5 line.
Empirical-vs-half is the complementary orientation of half-vs-empirical.
Self-play rows provide a paired-seed control and are not separate evidence
that one coach is better.

Stage 2 adds `half_exploit` from main `60845a5` using all 100 scenarios × 4
repetitions per quarter and the same seed and planning settings. Both its
opponent policy and the policy it exploits are fitted on 2021–2023, matching
Stage 1's empirical coach. This best response to empirical play is not an
equilibrium guarantee against other opponents.

## Reproduce on ORC

Stage the repository and its fitted data as described in `docs/orc.md`,
then run from the staged repository root. Each command uses the CPU-only
`dg77` Slurm script. The original four cohort jobs ran concurrently on one
24-CPU, 96-GiB node each. Commands below run sequentially for convenience.

```bash
sbatch --wait --time=04:00:00 scripts/tournament.sbatch \
  --season 2024 --seed 2026 --paired-seeds --scenarios 100 --reps 4 --max-to-go 20 \
  --pairs 'empirical|empirical,half|empirical,half|half,possession|empirical,possession|half,lindsey|empirical,lindsey|half' \
  --output reports/tournament-final/table
sbatch --wait --time=04:00:00 scripts/tournament.sbatch \
  --season 2024 --seed 2026 --paired-seeds --scenarios 100 --reps 4 --max-to-go 20 \
  --pairs 'epa|empirical,epa|half,epa-possession|empirical,epa-possession|half' \
  --output reports/tournament-final/epa
sbatch --wait --time=04:00:00 scripts/tournament.sbatch \
  --season 2024 --seed 2026 --paired-seeds --scenarios 100 --scenario-limit 60 --reps 2 --max-to-go 20 \
  --mcts-simulations 512 --mcts-depth 80 --pairs 'mcts|empirical,mcts|half' \
  --output reports/tournament-final/mcts
sbatch --wait --time=04:00:00 scripts/tournament.sbatch \
  --season 2024 --seed 2026 --paired-seeds --scenarios 100 --scenario-limit 60 --reps 2 --max-to-go 20 \
  --mcts-simulations 512 --mcts-depth 80 --pairs 'mcts-epa|empirical,mcts-epa|half' \
  --output reports/tournament-final/mcts-epa
```

Stage 2, after updating to main with the improvement coach:

```bash
sbatch --wait --time=02:00:00 scripts/tournament.sbatch \
  --season 2024 --seed 2026 --paired-seeds --scenarios 100 --reps 4 --max-to-go 20 \
  --empirical-seasons 2021-2023 --exploit-seasons 2021-2023 \
  --pairs 'half_exploit|empirical,half_exploit|half' --output reports/tournament-final/half-exploit
```

Install the optional plotting package during login-node preparation with
`uv pip install --python .venv/bin/python matplotlib`. Render through Slurm:

```bash
sbatch --wait --account=dg77 --nodes=1 --ntasks=1 --cpus-per-task=1 --mem=4G --time=00:15:00 \
  --wrap='OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python scripts/report_final_tournament.py reports/tournament-final/table reports/tournament-final/epa reports/tournament-final/mcts reports/tournament-final/mcts-epa reports/tournament-final/half-exploit'
```

The report verifies the saved settings, scenario order, complete game/seat/
repetition grid, derived seeds, status counts, and recomputed score/points
summaries before drawing. The fitted artifacts are not distributed in Git;
these SHA-256 digests identify the Stage 1 inputs:

```text
4e63b60c06da945cde74bb425135fe3f4057e3e9f81b6ec6c34e115aff4d63b5  win_probability.joblib
7b881393742746596c84b46835f5cfb20feabdb228c05d644e2ae32d09214867  expected_points.joblib
4f773ecbd4827da4eb2ca5a7e1b2fab0f4a21fa0a1a3d64f67002595399dfdb8  kernel/cells.npz
a95dcd59b51bfeb61066dac8d59b48b071613f95766268bb792e63f8ff7cc391  kernel/conjugate.npz
```
