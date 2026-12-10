# Do the headline results survive kernel uncertainty?

**Question.** Every result in the talk uses one fitted transition kernel, the posterior mean of football-mdp's hierarchical Bayesian ANOVA. Do the results still hold when the true world is a different plausible kernel?

**Answer.**
- `half`'s edge over the fitted NFL policy holds. In all 16 posterior draws, `half` planned on the fitted kernel beats `empirical`, and every per-draw 95% interval is above 0.5.
- Planning on the true draw instead gains nothing measurable.
- The Prevent *usage* number does not hold. Prevent's equilibrium share ranges from 12% to 91% across draws.
- What holds is that Prevent is worth little: at most 0.4 WP points in Q2 and 1.0 in Q4. In every draw the solver still calls it well above the NFL's 3–6%.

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
- **Oracle.** `half_oracle` is `half` re-solved on the draw. It plays the same 1,600 games per draw. Its paired difference from `half` is the cost of planning on the wrong kernel.
- **Prevent.** For each draw, `scripts/insights.py`'s own functions recompute Prevent's selected equilibrium share and its value to the defense. They run on the 2025 states, with the draw's own full and no-Prevent `half` tables. The draw plays the role of the true game.
- **Scale.** 52,800 games in all (1,600 for the control plus 3,200 per draw), with zero failed or unsupported.
- **Intervals.** 95% percentile intervals from 2,000 bootstrap resamples. Per draw, the bootstrap resamples scenarios. Pooled, it resamples draws and scenarios together, so it includes kernel uncertainty.

**Control.** Slot 0 reproduces the final tournament game for game: all 1,600 `half|empirical` utilities match within 5e-11, giving 0.550 and 0.581. It also reproduces the insights report exactly: Prevent 59.57% and 68.15%, values +0.15 and +0.35.

## Results

| | Q2 | Q4 |
| --- | ---: | ---: |
| `half` vs empirical, fitted world (final tournament) | 0.550 [0.543, 0.557] | 0.581 [0.562, 0.602] |
| `half` vs empirical, pooled over 16 draws | **0.550** [0.543, 0.557] | **0.584** [0.565, 0.605] |
| range of per-draw means | 0.547–0.554 | 0.574–0.594 |
| draws with 95% CI above 0.5 | 16 / 16 | 16 / 16 |
| `half_oracle` vs empirical, pooled | 0.547 [0.541, 0.553] | 0.590 [0.570, 0.610] |
| oracle − fitted (cost of misspecification) | −0.28 pp [−0.69, +0.16] | +0.56 pp [−0.33, +1.46] |
| Prevent share, fitted kernel | 59.6% | 68.1% |
| Prevent share across draws (min / median / max) | 16.5% / 43.6% / 90.6% | 12.5% / 52.0% / 89.0% |
| NFL labels on the same states | 3.1–3.4% | 5.5–5.9% |
| Whole-half Prevent value to the defense, fitted | +0.15 WP pts | +0.35 WP pts |
| Whole-half Prevent value across draws (min / median / max) | −0.01 / +0.13 / +0.38 | −0.01 / +0.31 / +1.00 |
| Current-snap Prevent value across draws (min / max) | +0.01 / +0.17 | +0.01 / +0.36 |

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
- When Prevent is worth almost nothing, the defenses are nearly tied, and the selected equilibrium's share is set by a tie-break: Prevent comes first when all defenses tie.
- Usage tracks the sparse Prevent cells, which rest on 0.83% of training snaps. It is not a stable property of the game.
- The fitted kernel's 60% and 68% sit above the median draw. Averaging the cells smooths Prevent's laws toward a slightly better call than a typical draw.

**Reading the oracle rows.**
- Re-planning on the true draw does not beat the fitted plan in either quarter.
- In Q2 it is nominally worse. That is possible because `half` plays an equilibrium strategy, not a best response to `empirical`. Knowing the true kernel improves the worst case, not the score against this opponent.
- The planner's results are therefore not an artifact of planning on the kernel it is scored on.

## Caveats

- **Scope of the posterior.** Only the scrimmage kernel's posterior is propagated. The win-probability leaf, penalties, kicking, the between-play clock and the `empirical` opponent stay at their fitted values.
- **The model is assumed correct.** The posterior describes parameter uncertainty within the ANOVA structure, given the call labels. Structural error and label error are not covered. That includes no defense × field interaction, retrospective short/deep labels and the Prevent detector's 82% precision.
- **Only 16 draws.** They show the spread and give a pooled interval. Tail quantiles over draws are rough.
- **One opponent.** Only `half` vs `empirical` was re-run. Head-to-head results among solver coaches were not.
- **Oracle tables cover only the four defensive calls.** The insights' no-Prevent tables were re-solved per draw. The tournament's no-Prevent and `half_shrunk` variants were not.
- **The Prevent share depends on equilibrium selection.** A different tie-break among equally valued defenses would give different shares, in every draw and in the fitted kernel alike.

## What this means for the talk

The headline result is robust. Across 16 plausible kernels, `half` still beats the NFL policy by about 5 points in Q2 and 8 in Q4, and knowing the true kernel would not have helped. For Prevent, drop the 60%/68% usage figure, or label it as specific to the fitted kernel, because the posterior moves it anywhere from 12% to 91%. The defensible claim is that Prevent is worth at most a fraction of a WP point and the solver calls it more often than NFL coaches do.

## Reproduce on ORC

The scripts are opt-in. Stage the repository and data as in `docs/orc.md`, then from the staged root:

```bash
# 64 one-CPU solves: oracle half tables for 16 draws x {Q2, Q4} x {all calls, no Prevent}. Up to 1 h 50 min each.
s=$(sbatch --parsable --array=0-63 scripts/kernel_uncertainty_solve.sbatch --k 16)
# Control (slot 0) and 16 draws. Each runs 1,600-3,200 games plus the Prevent insights (~12 min on 24 CPUs).
sbatch --array=0 scripts/kernel_uncertainty.sbatch --k 16
sbatch --wait --array=1-16 --dependency=afterok:$s scripts/kernel_uncertainty.sbatch --k 16
uv run --with matplotlib python scripts/kernel_uncertainty.py report --k 16
```

The run used football-mdp `da75242` (pinned in `uv.lock`) and kernel `cells.npz` from 2026-12-04. Slot 0 reused the fitted-kernel table caches of the insights run (fingerprints `0c1ebafe4cddf002` and `1ce2f75f1e301292`). `slots/` holds every game (`games_SS.csv.gz`) and each slot's Prevent summary (`slot_SS.json`). `summary.json` holds the pooled results.
