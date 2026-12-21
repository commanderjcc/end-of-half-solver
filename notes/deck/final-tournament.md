# Final tournament — final (Stage 2, half_exploit included)

2024, seed 2026; full planning (max-to-go 20), all four defenses, both seats.
Each cell: WP score [95% paired scenario-bootstrap CI] · net-point advantage per half.

| Coach | Q2 vs empirical | Q4 vs empirical | Q2 vs half | Q4 vs half |
| --- | ---: | ---: | ---: | ---: |
| empirical | 0.500 [0.500, 0.500] · +0.00 pt | 0.500 [0.500, 0.500] · +0.00 pt | 0.450 [0.443, 0.457] · -1.39 pt | 0.419 [0.398, 0.438] · -0.38 pt |
| lindsey | 0.522 [0.514, 0.529] · +0.56 pt | 0.568 [0.547, 0.589] · +0.33 pt | 0.477 [0.469, 0.485] · -0.71 pt | 0.472 [0.453, 0.491] · -0.23 pt |
| possession | 0.539 [0.532, 0.547] · +1.08 pt | 0.584 [0.562, 0.604] · +0.49 pt | 0.491 [0.484, 0.498] · -0.16 pt | 0.496 [0.479, 0.513] · +0.06 pt |
| half | 0.550 [0.543, 0.557] · +1.39 pt | 0.581 [0.562, 0.602] · +0.38 pt | 0.500 [0.500, 0.500] · +0.00 pt | 0.500 [0.500, 0.500] · +0.00 pt |
| half_exploit | 0.554 [0.546, 0.563] · +1.54 pt | 0.586 [0.564, 0.609] · +0.60 pt | 0.501 [0.493, 0.509] · -0.02 pt | 0.471 [0.450, 0.491] · -0.22 pt |
| epa | 0.527 [0.520, 0.534] · +0.89 pt | 0.517 [0.498, 0.537] · +0.91 pt | 0.490 [0.481, 0.499] · -0.09 pt | 0.452 [0.434, 0.469] · +0.89 pt |
| epa-possession | 0.531 [0.524, 0.538] · +1.10 pt | 0.546 [0.525, 0.569] · +1.36 pt | 0.493 [0.486, 0.499] · +0.03 pt | 0.474 [0.453, 0.493] · +1.08 pt |
| mcts | 0.475 [0.460, 0.489] · -0.84 pt | 0.440 [0.398, 0.483] · -0.83 pt | 0.420 [0.403, 0.437] · -2.23 pt | 0.388 [0.344, 0.433] · -0.86 pt |
| mcts-epa | 0.507 [0.494, 0.520] · +0.32 pt | 0.527 [0.492, 0.562] · +0.97 pt | 0.465 [0.451, 0.479] · -0.85 pt | 0.435 [0.390, 0.481] · +0.54 pt |

Best common head-to-head WP choice: **half**, with **Q2 tied with half_exploit** and **Q4 tied with possession**.
Half vs empirical: Q2 0.550 [0.543, 0.557], +1.39 pt; Q4 0.581 [0.562, 0.602], +0.38 pt.
Half_exploit has the highest empirical-opponent means: Q2 0.554 / Q4 0.586.
It ties half in Q2 (0.501 [0.493, 0.509]) but loses in Q4 (0.471 [0.450, 0.491]).
Possession vs half in Q4: 0.496 [0.479, 0.513], a tie. Do not rank by tiny empirical-opponent mean differences.

Figure: [forest.png](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-bf62af40-c0bd745efa43a30b/reports/tournament-final/forest.png)
Results: /home/t3vm/.t3/worktrees/end-of-half-solver/t3-bf62af40-c0bd745efa43a30b/reports/tournament-final

- Table/EPA/half_exploit: 100 scenarios × 4 reps per quarter. MCTS: first 60 of the same draw × 2 reps (IDs 0–59 Q2, 100–159 Q4); 512 simulations, depth 80.
- All 22,720 games completed; 0 failed, 0 unsupported. Settings, draws, seats, seeds and summaries passed the report audit.
- CIs bootstrap scenarios (2,000 draws); they omit fitted-model uncertainty. A head-to-head CI covering 0.5 is a tie, not equivalence.
- Q2 uses the halftime WP leaf; Q4 ties score 0.5. The shipped simulator uses 2025 kickoff rules for these 2024 starts.
- half_exploit and its empirical opponent both use call tendencies fitted on 2021–23. It is a best response to that policy, not an equilibrium guarantee.
An RL coach (approximate policy iteration on top of half, separate evaluation) tied half; not included in this table.
