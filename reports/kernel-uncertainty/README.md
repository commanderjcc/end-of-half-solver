# Do the headline results survive kernel uncertainty?

**Question.** Every result in the talk uses one fitted transition kernel, the posterior mean of football-mdp's hierarchical Bayesian ANOVA. Do the results still hold when the true world is a different plausible kernel?

**Answer.**
- `half`'s edge over the fixed, fitted NFL policy holds in all 16 sampled worlds. In each posterior draw, `half` planned on the fitted kernel beats `empirical`, and every per-draw 95% interval is above 0.5. This describes the 16 sampled worlds, not every world the posterior allows.
- Re-planning on the true draw: we did not detect an average gain against this fixed opponent. Individual draws vary, and one Q4 draw reaches +2.06 pp.
- The Prevent *usage* number does not hold. The selected equilibrium's mean share on the sampled 2025 states ranges from 12% to 91% across draws.
- Prevent's mean value over the sampled 2025 states stays small in every draw: below 0.4 WP points in Q2 and 1.0 in Q4. These are averages over states, not bounds for each state. In every draw the selected share is still above the NFL labels' 3–6%.

![Score vs empirical and Prevent share across 16 posterior draws](kernel_uncertainty.png)

## Design

**Posterior draws are real draws.** `data/kernel/cells.npz` stores the 4,000 NUTS draws (4 chains × 1,000) of the kernel's mechanism, gain and sack cells. The shipped kernel is their mean. `ScrimmageKernel.draw(i, rng)` fixes one joint draw of those cells and draws the conjugate parts from their posteriors. The conjugate parts are out-of-bounds, live time and turnover returns. No refit or perturbation was needed.

- **Draws.** K = 16 draws: the first 16 of one permutation of the 4,000 with seed 2026, so a larger K nests this one. The conjugate parts of each draw are seeded by `(2026, draw index)`. Slot 0 is the fitted kernel itself, as a control.
- **Truth swap.** For each draw, the simulator's scrimmage kernel is the draw. Penalties, special teams, the clock and the win-probability leaf are unchanged; those models are not part of this posterior.
- **Matches.** `half` planned on the fitted kernel plays `empirical` with the final tournament's protocol:
  - the same 2024 scenario draw (seed 2026, 100 per quarter);
  - 4 repetitions, both seats;
  - game seeds from `(2026, scenario, repetition)`.

  So every draw plays identical start states and random streams, and only the kernel differs.
- **Oracle.** `half_oracle` is `half` re-solved on the draw. It plays the same 1,600 games per draw. Its paired difference from `half` estimates what planning on the true kernel would gain against this fixed opponent.
- **Prevent.** For each draw, `scripts/insights.py`'s own functions recompute Prevent's selected equilibrium share and its value to the defense. They run on the 2025 states, with the draw's own full and no-Prevent `half` tables. The draw plays the role of the true game.
- **Scale.** 52,800 games in all (1,600 for the control plus 3,200 per draw), with zero failed or unsupported.
- **Intervals.** 95% percentile intervals from 2,000 bootstrap resamples. Per draw, the bootstrap resamples scenarios.
  - **Pooled (crossed) interval.** It resamples draws and scenarios together. It is an interval for the **posterior-averaged** score, the average over plausible worlds. It narrows toward that average as K grows. It is *not* an interval for performance under one unknown true kernel.
  - **One-world mixture interval.** For that question, each replicate picks one posterior draw and resamples scenarios within it.

  Neither interval for the oracle difference bounds the cost of misspecification in any single plausible world. The per-draw estimates show that spread.

**Control.** Slot 0 reproduces the final tournament game for game: all 1,600 `half|empirical` utilities match within 5e-11, giving 0.550 and 0.581. It also reproduces the insights report exactly: Prevent 59.57% and 68.15%, values +0.15 and +0.35.

## Results

| | Q2 | Q4 |
| --- | ---: | ---: |
| `half` vs empirical, fitted world (final tournament) | 0.550 [0.543, 0.557] | 0.581 [0.562, 0.602] |
| `half` vs empirical, posterior-averaged over 16 draws [crossed bootstrap] | **0.550** [0.543, 0.556] | **0.584** [0.564, 0.605] |
| same, one-world mixture interval | [0.541, 0.559] | [0.560, 0.609] |
| range of per-draw means | 0.547–0.554 | 0.574–0.594 |
| draws with 95% CI above 0.5 | 16 / 16 | 16 / 16 |
| `half_oracle` vs empirical, posterior-averaged [crossed] | 0.547 [0.541, 0.553] | 0.590 [0.570, 0.611] |
| oracle − fitted, posterior-averaged [crossed] | −0.28 pp [−0.73, +0.16] | +0.56 pp [−0.38, +1.43] |
| oracle − fitted, one-world mixture interval | [−1.35, +0.77] pp | [−1.50, +2.88] pp |
| oracle − fitted, per-draw range | −0.99 to +0.27 pp | −0.56 to +2.06 pp |
| Selected Prevent share (mean over sampled 2025 states), fitted kernel | 59.6% | 68.1% |
| same, across draws (min / median / max) | 16.5% / 43.6% / 90.6% | 12.5% / 52.0% / 89.0% |
| NFL labels on the same states | 3.1–3.4% | 5.5–5.9% |
| Whole-half Prevent value to the defense (mean over states), fitted | +0.15 WP pts | +0.35 WP pts |
| same, across draws (min / median / max) | −0.01 / +0.13 / +0.38 | −0.01 / +0.31 / +1.00 |
| same, largest 90th percentile over states in any draw | +0.98 (draw 9) | +3.50 (draw 16) |
| same, largest offense-down-4–8 subgroup mean in any draw | +0.47 (draw 9) | +2.03 (draw 16) |
| Current-snap Prevent value (mean over states) across draws (min / max) | +0.01 / +0.17 | +0.01 / +0.36 |

Per draw, with draw indices into `cells.npz` and pooled intervals in `summary.json`:

| Draw | Q2 half | Q2 oracle | Q4 half | Q4 oracle | Prevent Q2 | Prevent Q4 | Prevent value Q2 | Prevent value Q4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fitted (control) | 0.550 | = | 0.581 | = | 59.6% | 68.1% | +0.15 | +0.35 |
| 1 (#3089) | 0.550 | 0.549 | 0.574 | 0.574 | 18.0% | 21.9% | +0.02 | +0.07 |
| 2 (#3694) | 0.554 | 0.550 | 0.587 | 0.582 | 60.1% | 63.8% | +0.13 | +0.30 |
| 3 (#3034) | 0.549 | 0.539 | 0.591 | 0.591 | 45.7% | 58.0% | +0.14 | +0.40 |
| 4 (#473) | 0.550 | 0.544 | 0.594 | 0.598 | 39.7% | 46.0% | +0.14 | +0.41 |
| 5 (#3552) | 0.551 | 0.546 | 0.589 | 0.595 | 72.8% | 81.2% | +0.32 | +0.89 |
| 6 (#3720) | 0.548 | 0.550 | 0.582 | 0.595 | 32.8% | 36.9% | +0.06 | +0.14 |
| 7 (#1014) | 0.551 | 0.542 | 0.584 | 0.586 | 41.4% | 32.8% | +0.07 | +0.18 |
| 8 (#3704) | 0.547 | 0.549 | 0.579 | 0.598 | 17.2% | 15.5% | −0.01 | −0.01 |
| 9 (#457) | 0.548 | 0.551 | 0.584 | 0.605 | 90.6% | 89.0% | +0.38 | +0.85 |
| 10 (#312) | 0.547 | 0.545 | 0.584 | 0.585 | 18.4% | 12.5% | +0.02 | +0.03 |
| 11 (#3665) | 0.549 | 0.546 | 0.579 | 0.588 | 71.8% | 68.6% | +0.15 | +0.33 |
| 12 (#853) | 0.548 | 0.551 | 0.579 | 0.586 | 20.2% | 22.5% | +0.11 | +0.29 |
| 13 (#84) | 0.553 | 0.549 | 0.578 | 0.583 | 16.5% | 17.3% | +0.00 | +0.04 |
| 14 (#3069) | 0.549 | 0.543 | 0.591 | 0.586 | 65.7% | 69.7% | +0.27 | +0.73 |
| 15 (#2949) | 0.549 | 0.546 | 0.583 | 0.593 | 47.5% | 59.2% | +0.15 | +0.35 |
| 16 (#1801) | 0.551 | 0.548 | 0.589 | 0.594 | 64.8% | 67.5% | +0.35 | +1.00 |

Scores are X's paired score against `empirical`, where 0.5 is even. Prevent values are in WP points.

**Reading the Prevent rows.**
- Draws where Prevent is called more are the draws where it is worth more. The Spearman rank correlation between share and whole-half value across draws is 0.94 in Q2 and 0.89 in Q4.
- **The swing is not equilibrium degeneracy.** An independent review (ORC job 16261485) re-solved every 2025 state for slots 0, 8, 9 and 13. It ran two checks:
  - Reversing the defense column order moved mean shares by at most 0.15 pp in Q2 and 1.24 pp in Q4.
  - Linear programs for the minimum and maximum optimal Prevent mass, holding continuation values fixed, gave a mean width under 0.0015 pp in every case. That includes draw 8, where Prevent's mean value is near zero.

  Selection effects are small relative to the posterior swing.
- **Restricting to shared states leaves the swing.** Restricting every checked world to the same states (2,002 in Q2, 1,119 in Q4) still left shares from 16% to 91% and 15% to 89%. The shift is genuine sensitivity to the Prevent parameters, which rest on 0.83% of training snaps. It does not establish a single optimal Prevent rate.
- **The fitted kernel is not a typical draw.** Its 60% and 68% sit above the median draw. The game is nonlinear in the cells, so the posterior-mean kernel need not behave like a typical draw. We did not test why.
- **Tiny negative values.** The smallest whole-half means (−0.014 pp) are within the planner's numerical approximation. These approximations include half-precision cached tables, the one-second clock grid and the matrix-game tolerance. Read them as zero, not as Prevent hurting the defense.

**Reading the oracle rows.**
- We did not detect an average gain from re-planning on the true draw against this fixed opponent, in either quarter. That is not evidence of zero gain.
  - In Q4 the posterior-averaged difference is +0.56 pp, with a crossed interval of [−0.38, +1.43].
  - Individual Q4 draws reach +2.06 pp. The one-world mixture interval is [−1.50, +2.88] pp.
- In Q2 the oracle is nominally worse. That is possible because `half` plays a maximin equilibrium strategy, not a best response to `empirical`. Knowing the true kernel improves the worst case, not necessarily the score against this opponent.

## Caveats

- **Scope of the posterior.** Only the scrimmage kernel's posterior is propagated. The win-probability leaf, penalties, kicking, the between-play clock and the `empirical` opponent stay at their fitted values.
- **The model is assumed correct.** The posterior describes parameter uncertainty within the ANOVA structure, given the call labels. Structural error and label error are not covered. That includes no defense × field interaction, retrospective short/deep labels and the Prevent detector's 82% precision.
- **Only 16 draws.** They show the spread and give a posterior-averaged interval. Tail quantiles over draws are rough.
- **One opponent.** Only `half` vs `empirical` was re-run. Head-to-head results among solver coaches were not.
- **Oracle tables cover only the four defensive calls.** The insights' no-Prevent tables were re-solved per draw. The tournament's no-Prevent and `half_shrunk` variants were not.
- **Equilibrium selection still matters in principle.** The reported share belongs to the selected equilibrium. The review's checks show the selection effect is small here, but they cover only four slots.
- **What the Prevent numbers measure.** Shares and values are means over the sampled 2025 states, one vote per observed snap. States where that draw's solver picks a special action are excluded, so denominators vary by draw. These are not rollout visitation frequencies or bounds for each state.

## What this means for the talk

Across 16 posterior worlds, the fitted policy kept its edge over the fixed, fitted NFL policy: about 5 points in Q2 and 8 in Q4. We detected no average gain from oracle re-planning. Prevent's selected equilibrium share varied widely, from 12% to 91%. Its mean value over the sampled 2025 states stayed below 0.4 WP points in Q2 and 1.0 in Q4. Drop the 60%/68% usage figure, or label it as specific to the fitted kernel.

## Reproduce on ORC

The scripts are opt-in. Stage the repository and data as in `docs/orc.md`, then from the staged root:

```bash
# 68 one-CPU solves: half tables for slot 0 (the fitted kernel every slot's `half` plans on) and
# 16 draws, x {Q2, Q4} x {all calls, no Prevent}. Up to 1 h 50 min each; fast when cached.
s=$(sbatch --parsable --array=0-67 scripts/kernel_uncertainty_solve.sbatch --k 16)
# Control (slot 0) and 16 draws, only after every table exists: 24 workers that each solved a
# cold table at once could exceed the job's memory. 1,600-3,200 games plus insights, ~12 min on 24 CPUs.
sbatch --wait --array=0-16 --dependency=afterok:$s scripts/kernel_uncertainty.sbatch --k 16
# Refuses to pool unless slots 0..K, their draw indices and every paired game are present.
uv run --with matplotlib python scripts/kernel_uncertainty.py report --k 16
```

The run used football-mdp `da75242` (pinned in `uv.lock`) and kernel `cells.npz` from 2026-12-04. The committed run predates the slot-0 solve tasks. Slot 0 reused the fitted-kernel table caches of the insights run instead (fingerprints `0c1ebafe4cddf002` and `1ce2f75f1e301292`), so the results are the same. `summary.json` records SHA-256 hashes of the kernel files and the leaf. `slots/` holds every game (`games_SS.csv.gz`) and each slot's Prevent summary (`slot_SS.json`). `summary.json` holds the pooled results.
