# Reinforcement learning on top of `half`: one step of policy iteration

**Question.** `half` plans with integrated laws that approximate the simulator: it ignores penalties, caps yards to go (10 in these runs) and margins (±16 / ±14), and plans on a 1-second clock. Against a fixed opponent, the end of a half is a single-agent MDP whose transition is the full simulator. Can reinforcement learning in that MDP find decisions that beat `half`?

**Answer: no measurable gain.** One step of Monte Carlo policy improvement over 264k simulated decisions ties `half` at every deviation margin. The tightest interval puts the gain below about 0.5 points of win probability per half in Q2 and 1 point in Q4. So `half` stays the best win-probability coach, and the planner's approximations cost it little in decision quality.

## Method (`src/end_of_half/rl.py`)

1. **Policy evaluation by Monte Carlo.** Team A plays `half`, except at one offensive snap per half (25% chance at each eligible snap until the first). There it picks a uniformly random legal action: run, screen, short, deep, kneel, spike, field goal or punt. Team B is `empirical`. Team A's end-of-half utility is then an unbiased sample of Q^half(s, a). Start states are the first snap at or under 2:00 of Q2 and Q4 in the **2021–2023** regular seasons (1,345 states). 2024 is held out for the tournament. Two 24-CPU ORC nodes ran 110 minutes each: 437k games and 264,170 samples (`scripts/rl_collect.py`).
2. **Q fit.** The target is the residual U − Q_plan(s, a), where Q_plan is `half`'s own planned value of the action: its payoff row against its equilibrium defense, or the special action's value. Five bagged gradient-boosting models, each fit on a bootstrap resample, learn it from the state, the action and the planned values (`scripts/rl_train.py`). Starting from the plan keeps the estimate at the planner wherever the data are thin.
3. **Conservative improvement.** The `rl` coach plays `half`'s mixed strategy. It switches to the greedy action only where **every** bag says that action beats `half`'s mixture by more than a margin. Defense, clock, try and kickoff decisions stay `half`'s.

## What the Q model learned (`q_model.json`)

Validation held out 20% of shard–scenario groups. Both collection shards
sampled the same start-state pool, so a start state can occur in both the fit
and validation groups. The 2024 evaluation below uses a separate season.

| | Mean squared error |
| --- | --- |
| `half`'s planned value | 0.0364 |
| Planned value + its mean bias (a constant shift changes no decision) | 0.0353 |
| Learned Q | 0.0342 |

`half` underrates its own win probability against `empirical` by 3.3 points, and by about the same amount for every action (2.7–4.8). That is expected: it plans against an equilibrium opponent, and the replayed coaches are weaker. The action-specific signal beyond that shift cuts squared error by only 3%.

## Separate RL evaluation (2024, held out, both seats, paired bootstrap 95% CIs)

This evaluation drew 150 scenarios per quarter, assigned game seeds separately
for each matchup, and used quick planning tables (max-to-go 10). The [final
tournament](../tournament-final/README.md) used a single shared scenario draw,
paired seeds across matchups, and max-to-go 20.

`rl` vs `half` and `rl` vs `empirical`, 150 scenarios per quarter:

| Run | Margin | Q2 | Q4 | Games where `rl` deviates (Q2 / Q4) |
| --- | --- | --- | --- | --- |
| `rl` vs `half`, 8 reps | 0.02 | 0.500 [0.500, 0.500] | 0.502 [0.499, 0.505] | 0% / 2% |
| | 0.01 | 0.500 [0.500, 0.501] | 0.501 [0.496, 0.505] | 1% / 6% |
| | 0.005 | 0.501 [0.500, 0.502] | 0.503 [0.495, 0.510] | 3% / 12% |
| `rl` vs `half`, 16 reps, new seed | 0.005 | 0.500 [0.499, 0.501] | 0.498 [0.493, 0.504] | 3% / 11% |
| | 0.0025 | 0.500 [0.498, 0.501] | 0.499 [0.493, 0.505] | 8% / 17% |
| | 0 | 0.499 [0.497, 0.502] | 0.496 [0.489, 0.503] | 40% / 32% |
| `half` vs `empirical`, 8 reps | — | 0.543 [0.539, 0.548] | 0.578 [0.563, 0.593] | |
| `rl` vs `empirical`, 8 reps | 0.01 | 0.541 [0.536, 0.545] | 0.593 [0.577, 0.610] | |

`rl` vs `empirical` in Q4 (0.593) looks higher than `half` vs `empirical` (0.578), but the two pairings use different seeds and their intervals overlap. The direct head-to-head (0.501) is the comparison that counts.

In only the games where `rl` deviated (8 reps), it scored 0.522 [0.504, 0.540] in Q2 at margin 0.005. That subset was chosen after the fact, and the 16-rep rerun with a new seed did not reproduce an overall gain at that margin. With no margin at all, `rl` overrides `half` in a third of games and is slightly worse, though within the interval. This is the usual way a noisy greedy step fails.

## Reading

- **The simulator gaps `half` ignores (penalties, distance cap, margin cap) do not leave exploitable decisions worth more than about a point of win probability.** Within the power of 264k samples, `half` is close to a best response to the simulator against the replayed coaches.
- **The remaining edge over real coaches comes from planning, not from fine-tuning single snaps.** The 4–8 point gain of `half` over `empirical` is not followed by a further gain when its choices are tuned against the simulator.
- **Limits.** This is one policy-improvement step with a fixed `empirical` opponent, not a full RL solution of the two-player game. The Q model has to detect value differences of about one point from outcomes whose standard deviation is about 0.45. Only offensive snap calls were tuned, while clock, timeout, defense, try and kickoff decisions stayed `half`'s. The tables plan yards to go up to 10 (the quick preset).

## Reproduce (BYU ORC, account dg77)

Use the archived `data/rl/q.joblib` from the ORC directory below to replay
the reported evaluation. To train a fresh model, submit both collectors and
wait for both Slurm jobs to complete before fitting. Collection stops by wall
time, so fresh shards can differ from the archived `shard1.npz` and `shard2.npz`.

```sh
sbatch scripts/rl_collect.sbatch --minutes 110 --seed 1 --max-to-go 10 --out data/rl/shard1.npz
sbatch scripts/rl_collect.sbatch --minutes 110 --seed 2 --max-to-go 10 --out data/rl/shard2.npz
# After both collectors complete, fit a fresh model on a CPU allocation.
srun --account=dg77 --nodes=1 --ntasks=1 --cpus-per-task=1 --mem=8G --time=01:00:00 \
    .venv/bin/python scripts/rl_train.py data/rl/shard1.npz data/rl/shard2.npz --out data/rl/q.joblib
```

```sh
sbatch scripts/tournament.sbatch --season 2024 --scenarios 150 --reps 8 --max-to-go 10 \
    --rl-model data/rl/q.joblib --rl-margin 0.01 --pairs "rl|half,rl|empirical,half|empirical" \
    --output reports/rl/margin-0.01
sbatch scripts/tournament.sbatch --season 2024 --scenarios 150 --reps 16 --max-to-go 10 --seed 7 \
    --rl-model data/rl/q.joblib --rl-margin 0 --pairs "rl|half" --output reports/rl/r16-margin-0
```

The margin 0.005/0.02 and 16-rep 0.0025/0.005 runs use the same commands with the margin, pairs and output changed. Files: each run's `summary.json`; every game and the scenarios of the margin-0.01 run (`games.jsonl.gz`, `scenarios.csv`); and the Q model's held-out report (`q_model.json`; that file's earlier `r2_of_residual` field used the wrong baseline, so the table above is computed from its MSE and bias fields). The training samples and model (`data/rl/`) stay on ORC at `/nobackup/autodelete/usr/jcc01/eoh-rl-t3-5e33b251`.
