# Day-2 Sol review

Reviewed PR #31 at `959337d732ff1347b5eb9f408d16c3d4b697a7ba` against the current Round Day-2 brief.

| Dimension | Score /10 |
| --- | ---: |
| Accuracy | 9.3 |
| Presentation quality | 9.2 |
| Anti-slop | 9.4 |
| Overall | 9.3 |

**Verdict: ready to present. No must-fix findings.**

I inspected every individual page render of both decks, slides 1 through 25 in each, and extracted all PPTX speaker notes. The two decks match in order, claims, chart data and notes' numerical content. Differences in font metrics and line wrapping do not change meaning or cause clipping. The statistical reviews for PRs #28, #29 and #30, including their rechecks, were the accuracy bar.

## Must fix

None. The earlier `half_exploit` Q4 loss is retracted. WP possession's Q4 result is described as a small score loss with no detectable points difference. Prevent's fitted share is explicitly kernel-specific, with the posterior spread visible. The real-game result remains an association with nflverse WP change, with weak run/pass evidence and no claim of more game wins.

## Nice to have

1. **Frames 17, 19 and 21, source-document cleanup.** [SOURCES.md:82](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/presentation/SOURCES.md:82) still says slide 19 labels no-Prevent and RL as separate runs, although all three displayed rows now use the large run. The unmarked frame-17 notes row at line 51 still says WP possession's 0.584 exceeds half's 0.581, and frame-21 rows at lines 65 and 68 describe removed slide text or old notes. These do not contaminate the actual decks. **Fix:** remove those stale descriptions or label each explicitly superseded, including the obsolete Known gaps bullet.

2. **Frames 17, 19 and 24, optional statistical qualifier.** “No tested coach beats half” and “none beats it” are understandable under slide 17's explicit CI-based tie rule, but can sound like equivalence when repeated alone. The [large-run report](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/reports/tournament-large/README.md) explicitly says a statistical tie is not evidence of equivalence. **Fix:** restore “clearly” or use “No tested coach showed a head-to-head gain.” This is precision polish, not a request for further analysis.

3. **Frame 24, keep the outcome proxy's name.** “0.47 smaller real WP change” abbreviates slide 23's correctly scoped nflverse result. The outcome remains a model prediction even when evaluated on real plays. **Fix:** say “0.47 smaller nflverse WP change per point of regret.” The speaker notes already preserve this distinction.

## Numerical audit

Primary sources: [LR table](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/reports/tournament-large/table.md), [FT table](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/reports/tournament-final/table.md), [KU summary](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/reports/kernel-uncertainty/summary.json), [RG summary](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/reports/real-game-validation/summary.json), and [SOURCES.md](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8/presentation/SOURCES.md).

I checked all 48 numeric entries in the replaced tournament strips against LR at displayed precision, all 32 Prevent draw dots and their range/fitted/NFL marks against KU, and all 7 real-game bin effects plus 14 CI endpoints against RG. All match. Explicit spot checks, exceeding the requested 15 numbers:

| Frame | Checked values | Source | Result |
| --- | --- | --- | --- |
| 1, 17, 24 | half 0.543 [0.540, 0.546] / 0.580 [0.570, 0.591] | LR | Match |
| 1, 13, 17, 19 | 433 starts = 240 Q2 + 193 Q4, 24 reps, 207,840 games | LR | Match |
| 13, 17 | WP possession 0.537 [0.535, 0.539] / 0.576 [0.566, 0.586] | LR | Match |
| 16 | EPA possession 0.530 / +1.05 and 0.540 / +1.34 | LR | Match |
| 16 | WP possession +1.04 / +0.43 net points | LR | Match |
| 16 | EPA one-snap 0.527 / +0.89 and 0.517 / +0.91 | FT | Match, run labelled |
| 16 | EPA possession vs half 0.474 [0.453, 0.493], +1.08 points | FT | Match, run labelled |
| 17, 19 | exploit vs empirical 0.548 / 0.582 | LR | Match |
| 17, 19 | exploit vs half 0.498 [0.496, 0.500] / 0.498 [0.493, 0.503] | LR | Match, unrounded Q2 upper bound exceeds 0.5 |
| 17, 18 | WP possession Q4 vs half 0.494 [0.490, 0.498], points −0.008 [−0.053, +0.036] | LR | Match |
| 19 | no Prevent 0.496 [0.494, 0.498] / 0.498 [0.493, 0.502] | LR | Match |
| 19 | RL 0.500 [0.500, 0.500] / 0.498 [0.496, 0.501] | LR | Match, Q2 CI collapses only after rounding |
| 17 notes | posterior-averaged 0.550 [0.543, 0.556] / 0.584 [0.564, 0.605], 16/16 per-draw CIs above 0.5 | KU | Match |
| 21 | Prevent ranges 16.5 to 90.6% / 12.5 to 89.0%, fitted 59.6% / 68.1% | KU | Match |
| 21 | fitted value +0.15 / +0.35 WP points, draw maxima 0.38 / 1.00 | KU | Match, means over sampled states |
| 23 | 20,521 snaps, 1,288 games, 2021 to 2025 | RG | Match |
| 23 | 0.47 [0.32, 0.62] smaller nflverse WP change | RG | Match |
| 23 | 4th downs 11% of snaps, half of residual covariance | RG | Match, 11.26% / 49.99% |
| 23 | explicit run/pass −0.08 [−0.23, +0.08] | RG README | Matches the reviewed report's displayed rounding |
| 23 notes | 54.1% [49.6, 58.4], 492 games, p = 0.08 | RG | Match, correctly suggestive only |
| 23 figure | highest-regret bin −4.237 [−5.678, −2.796] WP points | RG | Match, no one-for-one benchmark drawn |

## Visual, style and story checks

- All 25 PPTX pages and 25 Beamer pages were inspected individually. No broken layout, clipped labels, overlapping cards or slide-order mismatch found.
- All 25 pairs of speaker notes have matching numerical sequences. Both PDFs contain 25 pages.
- Mechanical scan of PPTX native text, tables and notes found zero em dashes, en dashes, semicolons, dash substitutes, Lindsey references or placeholders. The Beamer document body and extracted PDF/graphics text also pass. All content-slide titles have at most six whitespace-delimited words and stay on one line.
- No big-number slide. The dark-green bars, white cards, poster palette and quiet football field form a consistent visual motif. The new charts inherit the existing hollow markers, CI caps and restrained gridlines. No new filler, decorative icons or bullet wall.
- The new real-game slide fits after model-derived strategy insights and before the specific clock-aware-kernel close. It provides an external check while immediately showing the limitations. The main talk remains 24 slides plus one backup, feasible for 20 to 25 minutes if slide 11 is treated as a glossary rather than read row by row.
- Keep the existing notes' cautions in delivery: only scrimmage-parameter uncertainty was propagated, posterior head-to-head tournaments were not rerun, Prevent values are state averages, and real-game evidence is mostly about game management.

No deck edits, commits, pushes or GitHub comments were made.
