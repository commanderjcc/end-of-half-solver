# Confirmatory tournament

This run repeats the ten requested matchups under the [final tournament's
protocol](../tournament-final/README.md) using the entire eligible 2024
regular-season pool. It includes 240 Q2 and 193 Q4 scenarios, one start per
eligible game and quarter. All pairings use the same starting situations,
24 repetitions per scenario, both seats, and seed `852724` in place of
`2026`. The simulations are fresh even where the starts overlap the
earlier draw.

[Results and comparison](table.md) · [Forest plot](forest.png) · [Machine-readable results](summary.json) · [Starting scenarios](scenarios.csv)

## Findings

All 207,840 games completed with zero failed, unsupported, or dropped
games. The report verified the same 433 starts across all ten pairings,
both seats, every repetition, and the saved-game bootstrap reproduction.

All six tested coaches beat empirical in both quarters. The `half` result
holds: Q2 is 0.54297 [0.54037, 0.54558], with +1.183 net points per half;
Q4 is 0.58004 [0.56952, 0.59121], with +0.427 points. Its Q4 interval is
about 54% of the earlier width, close to the target of halving it.

WP possession's Q4 tie with `half` resolves to a small but detectable
score loss, with no difference in points: 0.49369 [0.48953, 0.49757],
compared with about 0.496 [0.479, 0.513]. The upper bound sits about 3.1
standard errors below 0.50, but the gap is only 0.6 points of score. Its Q2
loss holds at 0.48946 [0.48741, 0.49141]. Its net points are -0.231
[-0.295, -0.166] in Q2 and -0.008 [-0.053, +0.036] in Q4. The Q4
score interval is about 24% of its earlier width.

The earlier Q4 loss of `half_exploit` to `half` changes to a statistical
tie: 0.49827 [0.49314, 0.50335], compared with about 0.471
[0.450, 0.491]. It remains a Q2 tie. Its point differential is still
negative in both quarters: -0.076 [-0.134, -0.012] in Q2 and
-0.047 [-0.093, -0.001] in Q4. The Q4 points interval only barely
excludes zero, so treat it as borderline. Score and points measure different
objectives, so the score verdict can be a tie while the points interval
excludes zero.

RL remains a tie against `half` in both quarters: Q2 is 0.49988
[0.49972, 0.50002], and Q4 is 0.49833 [0.49563, 0.50086]. The earlier RL
result came from a different protocol (max-to-go 10, 150 starts, 8 reps),
so this "holds" compares runs under different settings. This offers
no evidence that the archived RL model improves on `half` under these
settings.

Removing Prevent still beats empirical, but its earlier Q2 tie against
`half` resolves to a loss: 0.49621 [0.49431, 0.49814], with -0.122
[-0.180, -0.068] net points. Q4 remains a score tie at 0.49779
[0.49315, 0.50205], with -0.044 [-0.088, -0.001] points. That points
interval is borderline: with another bootstrap seed its upper bound
reaches about +0.001. The headline
advantage over empirical survives without Prevent, although the larger run
detects a small Q2 disadvantage against `half`.

## Settings

The simulations used solver source at
`d6ef256c08863344bbd73593e93c1b92ac19bfb5` and the locked
`football-mdp@da752424cc55dcee718246718b50a4395130b5f0` simulator dependency.

The solver horizon is 120 seconds with max-to-go 20. Every coach uses the
same fitted transition kernel and simulator. WP possession is
`possession`, EPA possession is `epa-possession`, and the no-Prevent coach is
`half_no_prevent`. The no-Prevent coach plans without and never calls Prevent
when on defense. The regular `half` opponent retains all four defensive
calls. The empirical and exploit policies are fitted on 2021–2023.
The RL coach uses the archived five-bag model from the [earlier RL
evaluation](../rl/README.md) at deviation margin 0.01. That model was trained
with max-to-go 10. Here it scores decisions from the max-to-go 20 planner,
like the other `half`-based coaches.

Each repetition uses the same game seed in both seats and across all
matchups. Q2 scores use the fitted win probability at halftime. Q4 uses
1, 0.5, or 0 for a win, tie, or loss at the end of regulation. We average
the seat swap and repetitions within a scenario, then give each scenario
equal weight. Net points use the same pairing applied to the change in
score margin. The intervals use 2,000 paired scenario-bootstrap draws
(seed 0) and the 2.5th and 97.5th percentiles. They describe uncertainty
across scenarios and simulation draws under the fitted models and the
simulator's 2025 kickoff rules.

These are scenario-bootstrap intervals, not uncertainty intervals for the
fitted transition, WP, EP, or coach models, and they do not adjust for
multiple comparisons. A statistical tie is not evidence of equivalence.
Using every eligible start expands the scenario sample from 100 per quarter;
the additional repetitions reduce simulation noise but do not create more
independent starting situations.

A win or loss means the score interval lies entirely above or below 0.50.
A tie means it includes 0.50. Verdicts use the unrounded bounds. The
comparison uses [PR #21](../tournament-final/summary.json) where available,
the [max-to-go 20 variants run](../tournament-variants/summary.json) for
no Prevent, and the [margin-0.01 evaluation](../rl/margin-0.01/summary.json)
for RL. The no-Prevent and RL reference runs used matchup-specific seeds.

## Reproduce on BYU ORC

Stage the checkout, fit or recover the input files described in
[the final tournament](../tournament-final/README.md), and place the
archived RL artifact at `data/rl/q.joblib`. The expected-points model,
win-probability model, and kernel files match the SHA-256 digests in the
final report. The RL artifact's SHA-256 is
`c5eed4af177562727f95e92062f7d34ec452931a71d8fcee1303ea54d5023f01`.

From the staged project root, prepare the environment on a login node.
The array uses CPU allocations only, one matchup per task. A cache with
the matching planning fingerprints can be reused and a cold run will
build the required tables.

The pilot (Slurm `16257634`) used `--array=2,7,8,9` with arguments
`data/tournament-pilot 18 2` and 48 GiB per task. All four tasks finished
in under five minutes. The no-Prevent head-to-head used about 44 GiB
at peak, so the production array (`16257852`) used 72 GiB per task.
All production tasks succeeded in 18 minutes to 2 hours 24 minutes;
the largest recorded peak RSS was 67.3 GiB. Dependent report job
`16257853` completed the full verification and rendering in 90 seconds.

```bash
uv sync --locked
uv pip install --python .venv/bin/python matplotlib==3.11.2
sbatch --wait --array=0-9 scripts/tournament_large.sbatch
sbatch --wait --account=dg77 --nodes=1 --ntasks=1 --cpus-per-task=1 --mem=8G --time=00:15:00 \
  --wrap='OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python scripts/report_large_tournament.py data/tournament-large'
```

The raw scenario CSVs and game JSONL files are written under
`data/tournament-large/` on ORC. This run's copy is at
`/nobackup/autodelete/usr/jcc01/eoh-tournament-large-t3-772d4d4c/data/tournament-large`,
which is auto-deleted scratch, so archive it elsewhere if it needs to outlive
the purge window. The report checks the shared scenario
draw, every repetition and seat, seed derivation, and successful
completion, then reproduces the score and points intervals from the
archived games.
