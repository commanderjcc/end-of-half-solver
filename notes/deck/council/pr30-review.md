# PR #30 review — d62a1ac

Read-only review of https://github.com/commanderjcc/end-of-half-solver/pull/30; no PR edits, commits, pushes, or GitHub comments.

## Must fix

1. **Precompute the fitted/control tables in the reproduction workflow.** [Solve array](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-7f1b4d9a-4eca9ab5dd129aa4/scripts/kernel_uncertainty_solve.sbatch:20) only covers slots 1–16, while [play](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-7f1b4d9a-4eca9ab5dd129aa4/scripts/kernel_uncertainty.py:154) starts 24 workers without prewarming fitted tables. With a fresh cache, many workers independently enter the same expensive `Planner.half()` solve; 24 × roughly 7 GB can exceed the 96 GB job allocation. Precompute slot 0, both quarters and both defense sets, and make play depend on these solves. Also wait for control play before reporting. Existing committed results reused caches and are unaffected.

2. **Name the pooled interval's estimand correctly.** [bootstrap](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-7f1b4d9a-4eca9ab5dd129aa4/scripts/kernel_uncertainty.py:183) is a crossed draw/scenario bootstrap of an average over worlds. It preserves scenario pairing and is defensible for the posterior-averaged score, but averages away kernel variation as K grows; it is not an interval for performance under one unknown true kernel. Label it accordingly, or also report a mixture that selects one posterior world per bootstrap replicate. Do not present its oracle interval as bounding misspecification cost in an individual plausible world.

3. **Remove the oracle equivalence claim.** [README](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-7f1b4d9a-4eca9ab5dd129aa4/reports/kernel-uncertainty/README.md:80) says the oracle “does not beat” the fitted plan and the talk wording says knowing truth “would not have helped.” The pooled Q4 estimate is +0.56 pp with CI [−0.33,+1.46]; this establishes no significant average gain, not zero or negligible gain. Individual Q4 draw estimates reach +2.06 pp. Use “we did not detect an average gain against this fixed opponent”; the maximin-versus-best-response explanation is appropriate.

4. **Scope the Prevent claims and correct the tie-break explanation.** [Talk wording](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-7f1b4d9a-4eca9ab5dd129aa4/reports/kernel-uncertainty/README.md:95) should say “mean value over the sampled 2025 states,” and “selected equilibrium's mean share on those states.” These are neither statewise value bounds nor rollout visitation frequencies. Draw 16 Q4 has mean +0.997 WP points, but its 90th percentile is +3.503 and its down-4–8 subgroup mean is +2.026. Rewrite README:75's suggestion that near-zero average value makes the reported share tie-break-driven: the local LP/column-order checks below show that selection effects are small relative to the posterior swing, even for draw 8's near-zero value. Keep the general selection caveat.

## Nice to have

- Validate report inputs: [report](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-7f1b4d9a-4eca9ab5dd129aa4/scripts/kernel_uncertainty.py:195) silently globs every slot, ignores requested K for inclusion, and writes the CLI draw seed without comparing metadata. A rerun with another K/seed can pool stale worlds. Check expected slots, seed/index consistency, complete scenario/rep/seat grids, and record kernel/leaf/data hashes.
- Derive draw count from `kernel.n_draws` instead of hardcoding 4,000; reject invalid K. This does not affect the shipped 4,000-draw run.
- Remove or soften the untested causal explanation that averaging specifically improves Prevent relative to a typical draw (README:77). Above-median shares in a nonlinear game do not establish that mechanism. Tiny negative whole-half gains (minimum mean −0.014 pp) also deserve an explicit numerical-approximation note.

## Independently reproduced

- All 52,800 saved games are complete; every slot has the expected 100 scenarios/quarter × 4 reps × 2 seats, with no duplicate cells and exactly the prescribed seeds. Full `summary.json` regenerates identically.
- Control: all 1,600 utilities match final-tournament records within 4.8181e−11; final margins and keys match exactly. Both quarters' Prevent `all` and `margin_bin` summaries equal the committed insights report exactly.
- Fitted-plan means: Q2 0.549644, Q4 0.584219. The “16/16 CIs above 0.5” count is correct; smallest lower limits are 0.538323 and 0.553750. This is a statement about the 16 sampled worlds, not all posterior worlds.
- Draw selection reproduces indices [3089,3694,3034,473,3552,3720,1014,3704,457,312,3665,853,84,3069,2949,1801]. Source fit/build uses retained NUTS samples and softmax-transformed probabilities, not prior draws or logits. Loaded cell shapes and normalization agree; one index is shared across mechanism/gain/sack, and all five conjugate components are drawn consistently. Every parameter enters the oracle cache fingerprint.
- The fitted categorical laws are componentwise posterior means and are the shipped baseline, a fair deployment comparison; the conjugate live-time spread is a predictive moment approximation. This is conditional scrimmage-parameter robustness, not structural/label/leaf uncertainty.
- Prevent selected-share ranges reproduce as 16.46–90.58% Q2 and 12.45–89.00% Q4. Spearman share/value correlations reproduce as 0.9412 and 0.8882. States are weighted once per observed snap, excluding states where that draw chooses a special action; denominators vary (1,996–2,030 Q2; 1,100–1,149 Q4).
- **Prevent swing survives adversarial sensitivity checks.** ORC CPU job 16261485 completed for slots 0, 8, 9, 13, both quarters, on every original 2025 state. Selected shares reproduce the saved results. Reversing defense columns moves average shares by at most 0.151 pp Q2 / 1.236 pp Q4. Tight LP minimum/maximum optimal Prevent mass, holding cached continuation payoffs fixed, has mean width <0.0015 pp in every checked case: the swing is not primarily equilibrium degeneracy.
- Changing the scrimmage denominator is also insufficient: restricting all checked worlds to the same 2,002 Q2 / 1,119 Q4 states leaves selected shares spanning 16.14–90.76% / 14.93–88.87%. This supports genuine parameter sensitivity of the selected mix; it does not establish a universal optimal Prevent rate.

## Verdict

**Merge after fixes.** The headline that fitted `half` beats the fixed `empirical` policy in these 16 worlds is supported. Fix cold-cache reproducibility and narrow the interval/oracle/Prevent wording before using it in the talk; the current evidence does not require rerunning the tournament.

Suggested talk wording: “Across 16 posterior worlds, the fitted policy retained its edge over the fixed fitted NFL policy. We detected no average gain from oracle re-planning. Prevent's selected equilibrium share varied widely; its mean value over the sampled 2025 states stayed below 0.4 WP points in Q2 and 1.0 in Q4.”
