# PR #30 re-check — b0665a8

Read-only review of https://github.com/commanderjcc/end-of-half-solver/pull/30 at b0665a83d009ee97a3ca17c1fb5b3104d29fac97. No repository edits, commits, pushes or GitHub comments.

No new or unresolved must-fix items. The four previous blockers are resolved:

1. **Cold-cache chain:** the 68 solve tasks cover slots 0–16 × Q2/Q4 × full/no-Prevent. Slot 0 uses the same fitted planner/cache keys as play. The documented play array includes control and depends on the entire solve array; `sbatch --wait` waits for all play tasks before reporting. Checked mappings and shell syntax; no expensive cold solve was repeated.
2. **Intervals:** crossed intervals are explicitly for the posterior-averaged score. The mixture uniformly selects exactly one posterior world per replicate and resamples scenarios within it. Oracle differences are formed before resampling, preserving draw/scenario pairing. An independent mixture calculation agrees exactly; a separated-world check retains the between-world spread.
3. **Oracle claim:** README, PR body and talk paragraph say no average gain was detected against this fixed opponent, explicitly reject zero-gain inference, and disclose the +2.06 pp individual Q4 draw and wider mixture interval.
4. **Prevent claim:** headline/talk wording now identifies the selected equilibrium's mean share and mean value over sampled 2025 states. The added tail rows reproduce: maximum Q4 p90 +3.50342 WP points and down-4–8 mean +2.02606 (draw 16); Q2 +0.97656/+0.47175 (draw 9). Tie-break dominance is removed; the limited four-slot selection checks and general selection caveat are stated.

**Regeneration:** ran the current report from committed slots into [/tmp/pr30-recheck.wHmgIJ](/tmp/pr30-recheck.wHmgIJ/summary.json). Its complete `summary.json`, including input hashes, matches the committed file byte for byte. The previous code also regenerates its previous committed summary byte for byte from those same slots. All 52,800 game records, point estimates and 66 per-slot rows/intervals are unchanged.

The README's revised crossed/mixture/oracle/tail numbers match the regeneration:
- Fitted-policy crossed Q2 0.550 [0.543, 0.556], Q4 0.584 [0.564, 0.605]; mixture [0.541, 0.559]/[0.560, 0.609].
- Oracle difference −0.28 pp [−0.73, +0.16] / +0.56 pp [−0.38, +1.43]; mixture [−1.35, +0.77]/[−1.50, +2.88] pp.

**Why crossed endpoints moved:** the new dictionary eagerly evaluates both random row selections even when only one mode is used; the added mixture calls also advance the shared RNG. This changes the finite 2,000-resample realization without changing the crossed sampling distribution. The largest endpoint shift is 0.000891602 score units (0.08916 pp). It is benign bootstrap Monte Carlo variation; the inferences do not change.

**Validation:** accepted the committed grid and rejected missing/extra slots, mismatched K/seed/index, missing seats, duplicate cells, wrong quarters and wrong game seeds. Invalid K bounds and a different posterior draw count behave correctly. No merge-blocking validation defect found. Checks are recorded in [/tmp/pr30-recheck.wHmgIJ/checks.log](/tmp/pr30-recheck.wHmgIJ/checks.log).

No remaining merge-blocking overclaim found in the README, PR body or “what this means for the talk.” Their conclusions remain conditional on these sampled kernels and the fixed opponent/models. GitHub's `test` check passes; no unresolved review threads.

**Verdict: MERGE.**
