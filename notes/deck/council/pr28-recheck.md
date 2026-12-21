# PR #28 re-check

Reviewed [PR #28](https://github.com/commanderjcc/end-of-half-solver/pull/28) at `eeb2b10622acad86e75d1afe41e725fa0509e2ae`, including the live PR body. No new or unresolved must-fix problems found.

1. **Label sensitivity: resolved.** The headline names the weak run/pass evidence, and the results table places the pooled headline beside all requested label variants. The committed script reproduces every table row, including explicit run/pass −0.075 [−0.227, +0.077], 2025 run/pass with pre-snap subtypes −0.086 [−0.383, +0.211], and the constant-mix check. The attenuation claim is gone.
2. **Estimand and benchmark: resolved.** Both READMEs and the PR describe an association with nflverse WP change. The design explains the continuation-value, call-label and defense assumptions needed for a −1 slope; the retained figure reference is explicitly not an expectation or calibration test.
3. **2025, manifest and placebo: resolved.** The README limits the 2025 holdout claim to the kernel (2022–23) and leaf (2021–24), preserves the labeling caveat, and identifies the all-call sample. All ten manifest hashes match the available source inputs; the loaded kernel split and leaf metadata confirm those seasons. The placebo uses adjacent eligible snaps on the same drive/team and is described as compatible with zero, without ruling out confounding or same-snap leakage.
4. **Figure and auditability: resolved.** Bin indicators are fitted jointly with the controls and game-clustered CR1 errors. The 4+ bin reproduces −4.237 [−5.678, −2.796] WP points, versus the −8.055 reference. The corrected fourth-down share is 164/301 = 54.5% (77 field goals, 39 punts, 48 go-for-it plays). The committed 51-column artifact includes spread, provenance, probabilities and per-call regrets.

Reproduction used committed copies of the script, CSV and counts in [the temporary directory](/tmp/pr28-recheck.xeif1u):

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=2 uv run --locked --with matplotlib python /tmp/pr28-recheck.xeif1u/real_game_validation.py analyze --leaf /tmp/unused-leaf --output /tmp/pr28-recheck.xeif1u
```

The entire regenerated summary matches the committed JSON within 4.6e−13; the PNG is byte-identical. All README estimates and counts match their displayed precision: 20,521 snaps/1,288 games; pooled slope −0.473961 [−0.623342, −0.324580]; Q4 paired 266/492 = 54.1%, Wilson [49.6%, 58.4%], p = .0786. Rebuilding `table` from the hashed stage-1 data and raw sources also reproduces every parsed CSV field exactly.

**Lag-bug clarification.** I independently reconstructed the author's interim mistake: shifting a snap-masked series over all play-by-play rows breaks links after timeouts and other non-snap rows. It gives 9,708 same-drive/team pairs; shifting within snap rows gives 15,177, recovering **5,469**, approximately the reported 5,600. Every committed previous-snap ID matches the raw-source reconstruction. The corrected estimate is **−0.057509 [−0.139399, +0.024382]**, as reported. This bug occurred while implementing the revision; the original committed analysis used previous included snaps (15,334 pairs), not that faulty adjacent-link implementation.

**Claim check.** No remaining must-fix overclaim in either README or the PR body. The talk paragraph limits its positive claim to an association carrying game-management signal against the nflverse proxy, and explicitly withholds confirmation of play-call mixtures or more game wins. The surrounding caveats explain residual confounding, shared state inputs and the lack of comparison against simpler late-game rules; retain that scope when moving the result into slides.

Evidence: [analysis log](/tmp/pr28-recheck.xeif1u/analyze.log), [independent checks](/tmp/pr28-recheck.xeif1u/check.log), [check script](/tmp/pr28-recheck.xeif1u/check.py). Review was read-only apart from temporary reproduction files and this report; no commits, pushes or GitHub comments.

**Verdict: merge.**
