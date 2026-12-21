# RL attempt (approximate policy iteration on top of `half`) — from user's thread 25d4057f (branch t3/reinforcement-learning-mdp-solver)

Method: opponent fixed to `empirical` → single-agent MDP in the true simulator (step + clock, penalties, uncapped distance/margin).
Data: real end-of-half starts 2021–2023 (2024 held out). Team A plays `half` except one random offensive snap per game → Monte Carlo Q^half(s,a).
Q-hat: gradient boosting on ~264k samples. `rl` = argmax Q-hat only where its advantage over half's choice clears a margin, else `half`.

First evaluation (2024 held out, 150 scenarios × 8 reps per quarter, both seats; NOT the final-tournament draw/seed):

| Matchup | Q2 | Q4 |
| --- | --- | --- |
| half vs empirical | 0.543 [0.539, 0.548] | 0.578 [0.563, 0.593] |
| rl vs empirical (margin 0.01) | 0.541 [0.536, 0.545] | 0.593 [0.577, 0.610] |
| rl vs half (margin 0.005) | 0.501 [0.500, 0.502] | 0.503 [0.495, 0.510] |
| rl vs half (margin 0.01) | 0.500 [0.500, 0.501] | 0.501 [0.496, 0.505] |
| rl vs half (margin 0.02) | 0.500 [0.500, 0.500] | 0.502 [0.499, 0.505] |

- No measurable gain over half: every rl vs half CI covers 0.5.
- Q4 0.593 vs 0.578 vs empirical is a seed difference, not an improvement (head-to-head 0.501).
- rl rarely overrides half: ~6% of Q4 games, <1% of Q2 games at margin 0.01.
- Overrides lean positive but noisy (post-hoc subset Q2 margin 0.005: 0.522 [0.504, 0.540], 71 pairs) — a hint only.
- Q-hat mostly learned a bias: half underrates its own WP vs empirical by ~3.3 WP points.
- Second round (margins 0, 0.0025, 0.005; 16 reps × 150 scenarios, rl vs half only) was running at 00:18 MST; check the thread for its result.
Takeaway for deck: one round of policy improvement in the true simulator finds nothing to fix in `half` → evidence that half's planning approximations (no penalties, capped distance, 1 s grid) cost little.

## Final RL results (from RL thread, ~00:40 MST) — supersedes "second round running" above
Data: 437k games, 264,170 samples (2 × 24-CPU ORC nodes, 110 min each). Q model: 5 bagged GBMs fit residual U − Q_plan(s,a); `rl` deviates only when all 5 agree another action beats half's mixture by > margin.
Q model: half underrates its own WP vs empirical by 3.3 pts, ~uniform across actions (2.7–4.8); action-specific signal cuts held-out MSE only 3% (0.0353 → 0.0342).
Tournament (2024, 150 scenarios/quarter, quick tables max_to_go 10, both seats, paired bootstrap):

| Pairing | Margin | Q2 | Q4 | rl deviates (Q2/Q4) |
| --- | --- | --- | --- | --- |
| rl vs half, 8 reps | 0.02 | 0.500 [0.500, 0.500] | 0.502 [0.499, 0.505] | 0% / 2% |
| rl vs half, 8 reps | 0.01 | 0.500 [0.500, 0.501] | 0.501 [0.496, 0.505] | 1% / 6% |
| rl vs half, 8 reps | 0.005 | 0.501 [0.500, 0.502] | 0.503 [0.495, 0.510] | 3% / 12% |
| rl vs half, 16 reps, new seed | 0.005 | 0.500 [0.499, 0.501] | 0.498 [0.493, 0.504] | 3% / 11% |
| rl vs half, 16 reps, new seed | 0.0025 | 0.500 [0.498, 0.501] | 0.499 [0.493, 0.505] | 8% / 17% |
| rl vs half, 16 reps, new seed | 0 | 0.499 [0.497, 0.502] | 0.496 [0.489, 0.503] | 40% / 32% |

With no margin rl overrides half in ~1/3 of games and is slightly (n.s.) worse: classic noisy greedy step.
Suggested deck line: "RL against the full simulator (penalties, no caps) found no decisions that beat half by more than ~1 WP point. The planner's simplifications cost it little."
Caveats: one improvement step vs fixed empirical opponent (not two-player RL); offensive snap calls only; tables plan to-go ≤ 10.
Write-up: reports/rl/README.md on branch t3/reinforcement-learning-mdp-solver (PR coming).
