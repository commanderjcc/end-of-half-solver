# Council round 3 · Sol

| Dimension | Score |
| --- | ---: |
| Accuracy | 8.8/10 |
| Presentation quality | 8.8/10 |
| Anti-slop | 9.2/10 |
| **Overall** | **8.9/10** |

**Not ready at `4e45888`. Ready after the four local fixes below.** I inspected all 25 pages of the rebuilt PDF, including the backup, and checked slide copy and speaker notes against the sources. The 24 main frames fit the 20–25 minute slot if the speaker keeps the dense comparisons focused on their highlighted results. [Reviewed PDF](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.pdf)

## Must fix

1. **F20 · The projected no-Prevent line misstates the matchup.** “Neither side calls it” describes a mutual ban. The run records `solver_defense_calls: all four`. The variant uses three-call tables for both sides of its own planning model and omits Prevent from its own calls. Its opponent, baseline `half`, uses the four-call planner. The game logs omit defensive calls, so they cannot tell us how often baseline `half` used the option in this run. Use “No Prevent: the variant drops the call. No clear edge over `half` in either quarter.” In notes, distinguish its planning assumptions from the opponent’s available calls. Keep the reported scores. [Saved run](/home/t3vm/end-of-half-solver/reports/tournament-variants/summary.json) · [Planner wiring](/home/t3vm/end-of-half-solver/scripts/tournament.py:103) · [Play log](/home/t3vm/end-of-half-solver/src/end_of_half/play.py:78)

2. **F14 and F20 · The narrower strips hide the confidence intervals.** On F14 all three Q2 intervals disappear under 5.18 pt markers in the PDF. For example, the direct comparison’s interval `[0.509, 0.524]` measures 4.64 pt and falls entirely inside the dot. On F20 the markers obscure all three Q2 intervals and the RL Q4 interval. Keep the new card widths and use smaller or hollow markers with visible interval end caps. For the almost zero-width RL Q2 interval, a numeric label or note can carry the exact limits. [Strip code](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.tex:92) · [Reviewed PDF](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.pdf)

3. **F14 · Correct the newly identified draw attribution.** The older possession-versus-Lindsey run and the final table cohort have byte-identical scenario CSVs. The simulation seeds differ. For possession vs empirical, scenario 0, seat 0, rep 0 uses seed `2951078599336186671` in the older log and `825191178436918890` in the final log. Replace “same design, different draw” with “Earlier run on the same starting scenarios.” [Earlier scenarios](/home/t3vm/end-of-half-solver/reports/tournament/scenarios.csv) · [Final scenarios](/home/t3vm/end-of-half-solver/reports/tournament-final/table/scenarios.csv) · [Final seeding protocol](/home/t3vm/end-of-half-solver/reports/tournament-final/README.md)

4. **F22 · The new speaker note calls 0.4 the average.** The projected qualifications are correct. The actual averages are +0.15 and +0.35 WP points. Say “Both quarter averages are under 0.4 WP points, and the effect varies by state.” [Speaker note](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.tex:687) · [Insights report](/home/t3vm/eoh-deck-notes/insights.md)

## Nice to have

None added in this confirmation round.

## Round 1 and round 2 confirmation

- The round-one baseball attribution and p-values, removal of the 99.5% callout, separation of disagreement samples, and main-talk drill all survive. The possession drill remains in backup. All intentional placeholders have been filled. [Round 1 response](/home/t3vm/eoh-deck-notes/council/r1-response.md)
- F8 limits its claim to inferred labels and names the outcome-based offense feature. F12 scopes 127k × 121 to one possession table and qualifies the clock rule. F19 separates offense-only from either-side disagreement and names the direct opponent. [TeX source](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.tex)
- F1/F18/F24 distinguish the fitted-policy benchmark from the head-to-head result. F1/F18 give the MCTS exception. F14 notes define conditional scenario-bootstrap intervals. F20 separates its three evaluations and limits its RL conclusion to one offensive update. F22 puts the sample sizes, availability comparison and thin label support on screen. F24 ends on the late-clock model. [Round 2 response](/home/t3vm/eoh-deck-notes/council/r2-response.md)
- F4, F7, F14 and F20 now contain their evidence within their cards. F6/F7/F23 have specific titles. F11 uses “Shapley and Snow,” and F15/F21/F25 spell out the timeout counts. Source and PDF checks found no em dashes, prose dash substitutes or semicolons. The only en dashes in PDF text mark numeric ranges. Titles fit on one line and are six words or fewer. There are no big-number slides. Small labels are darker, and the poster’s green bars, white cards, accent colors and football field carry through the deck. [Reviewed PDF](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.pdf) · [Poster](/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf)

## Numerical spot checks

- **F4** · 0.533 (p=.020), 0.483 (p=.148), 0.563 in 130,000 games, 0.571 in 80,000, final 643 wins to 637 (50.2%, p=.44), and 52.7% in 2,296 MLB games (p=.0045). [Melville et al., sections 3 and 4](/home/t3vm/eoh-deck-notes/papers/melville2025-extensive-baseball.pdf)
- **F6, F8, F9** · 172,696 snaps and 1,424 games, +0.004 and +0.005 nats per snap after rounding the defense-label gain, recovery of 53–76%, and 2025 runoff CRPS 2.92 s vs 6.08 s. [Modeling notes](/home/t3vm/eoh-deck-notes/modeling.md) · [Clock report](https://github.com/commanderjcc/football-mdp/blob/main/reports/between-play-clock/results.md)
- **F1, F14, F16–18** · `half` vs empirical 0.550 [0.543, 0.557] and 0.581 [0.562, 0.602]. Legacy possession vs Lindsey 0.517 [0.509, 0.524] and 0.506 [0.487, 0.526]. Final MCTS-EPA vs empirical 0.507 and 0.527. EPA possession scored 0.474 [0.453, 0.493] with +1.08 net points against `half` in Q4. Verified 60 × 2 for MCTS and 22,720 completed games overall. [Final table](/home/t3vm/end-of-half-solver/reports/tournament-final/table.md) · [Final summary](/home/t3vm/end-of-half-solver/reports/tournament-final/summary.json) · [Earlier table](/home/t3vm/end-of-half-solver/reports/README.md:87)
- **F15, F19, F21** · +2 lead values of 67.6% vs 52.3%, 13% and 46% offense-only disagreement, 254 of 807 Q4 starts and 6,096 games for the separate either-side sample, 0.507 [0.501, 0.512] against possession, and the 31.1% drill value. [PR #13](https://github.com/commanderjcc/end-of-half-solver/pull/13)
- **F20** · Final `half_exploit` Q4 0.471 [0.450, 0.491]. Separate paired Q2 exploit gain +0.8 pp [+0.4, +1.2]. No-Prevent 0.502 [0.496, 0.509] and 0.494 [0.478, 0.508]. RL at margin 0.01 scores 0.500 [0.500, 0.501] and 0.501 [0.496, 0.505]. [Final table](/home/t3vm/end-of-half-solver/reports/tournament-final/table.md) · [Paired exploit gain](/home/t3vm/end-of-half-solver/reports/tournament-exploit-12reps/paired_gain.json) · [Prevent run](/home/t3vm/end-of-half-solver/reports/tournament-variants/summary.json) · [RL report](/home/t3vm/eoh-deck-notes/rl.md:25)
- **F22, F23** · Matched samples 2,017 and 1,128, Prevent shares 59.6%/68.1% vs labels 3.2%/5.6%, +0.15/+0.35 WP points, 579 of 69,545 weighted snaps (0.83%), 13 weighted own-25 screen snaps, deep gains of 20+ at 16.1% vs short at 5.6%, deep sacks at 15.4%, and screens at 2.0% turnovers. The Q4 Prevent rule requires a defensive lead, at least 25 yards to goal and at most 120 seconds. [Insights JSON](/home/t3vm/end-of-half-solver/reports/insights/summary.json) · [Prevent definition](https://github.com/commanderjcc/football-mdp/blob/main/docs/prevent-definition.md)
