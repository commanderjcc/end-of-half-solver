# PR #29 review: large confirmatory tournament (head bfd476c)

Checked against the raw ORC outputs (`/nobackup/autodelete/usr/jcc01/eoh-tournament-large-t3-772d4d4c/data/tournament-large`).
I reran `report_large_tournament.py` locally on them. Every check passed, and summary.json, table.md and scenarios.csv were
byte-identical; the plot was skipped because matplotlib isn't installed locally. I also recomputed 8 rows with my own code
and a different bootstrap seed (half/emp, poss/half, exploit/half, noprev/half, Q2+Q4). All match to within bootstrap noise.

## Protocol fidelity: OK
- Settings match the final run: max-to-go 20, all four defensive calls, empirical/exploit fit on 2021–2023, and kernel/WP/EP
  SHA-256 equal to the final README. The RL artifact hash matches. Between the final run's source and d6ef256c, the
  src/tournament.py diff only adds RL, so half/empirical play is unchanged.
- Starts: the cap of 272 is above both pools, so `g.sample` takes each whole pool. That gives 240 Q2 + 193 Q4 = 433. It's the
  same `scenarios()` pool (first snap at ≤2:00 per game and quarter, margin limit) that every earlier report records
  (pool 240/193). It is per quarter, and all 200 earlier starts appear in it unchanged. 433×24×2×10 = 207,840 ✓.
- Seeds: derived from (852724, scenario_id, rep), the same in both seats and in all 10 runs. I verified this directly on 4 runs,
  and verify_run checks all of them.
- Bootstrap unit: scenario, 2,000 draws, seed 0, percentile. Points use the same draws. The tie rule (CI covers 0.50, unrounded)
  is the one the earlier reports used. Width ratios in the README/PR (54%, 24%) are correct.

## Must-fix (wording only; no code or number bugs found)
1. **WP possession vs `half`, Q4 "resolves to a loss".** The rule supports the label: the upper bound is 0.49757, about 3.1 SE below
   0.5, and it would just survive Bonferroni across the 20 rows. But the effect is 0.6 pp of score with net points of
   −0.008 [−0.053, +0.036]. 74 starts favour `half` and 44 favour possession, and 75 are exact ties. Suggested wording:
   "a small but detectable Q4 score loss (0.494), with no difference in points." Don't say "loses" without that qualifier, and
   don't call it a points loss.
2. **The "earlier" RL row isn't the same protocol.** `rl/margin-0.01/summary.json` used **max-to-go 10**, 150 starts, 8 reps
   and unpaired seeds. The README says the model was trained at mtg 10 and that the earlier RL run used matchup-specific seeds.
   It doesn't say the earlier *comparison row* was played at mtg 10. Add that to the RL sentence and the table footnote.
   (The variants no-Prevent baseline is mtg 20, 100 starts, 4 reps, seed 2026. That's fine, and the README already
   discloses its seeds.)
3. **"The points interval excludes zero" for `half_exploit` (Q4 upper bound −0.001), and the no-Prevent Q4 −0.001.** These depend on
   the bootstrap draw. With an independent bootstrap seed I got no-Prevent Q4 points [−0.085, **+0.001**] and exploit Q4
   [−0.091, −0.002]. Describe both as "borderline, about −0.05 points", not as clear differences in points.

## Plausibility (sampling, not bugs)
- **`half` vs empirical Q2, 0.550 → 0.543: the larger scenario set does NOT explain it.** On the same 100 Q2 starts, the earlier
  run gave 0.5496 and this run gives 0.5413 (diff −0.008, z ≈ −1.8 on simulation noise alone). The 140 new starts average
  0.5442, *above* the old 100. The earlier 4-rep run was a high simulation draw. Q2 per-start scores correlate only 0.12
  across the two runs, so at 4 reps Q2 per-start variation was mostly simulation noise. Q4 on the same starts: 0.5813 vs
  0.5804. Say "earlier estimate was a high draw; 24 reps tighten it", not "more scenarios changed it".
- **`half_exploit` vs `half` Q4, 0.471 → 0.498.** On the same 100 starts: 0.4713 → 0.4957 (z ≈ +2.5, simulation noise only).
  No code changed for these coaches. The earlier "loss" was most likely an unlucky 4-rep draw. Any deck slide that says
  "exploit loses Q4 to half" should be retracted, not just footnoted.
- Possession vs half shifted by ≤0.002 on the same starts (z ≤ 0.4), so the Q4 call gets sharper without moving.
- Nothing looks like a bug. The completeness checks (status counts, full scenario×rep×seat grid per quarter, seed
  derivation, no drops, identical pool, reproduction of summary stats from games) are sound, and they ran.

## Nice-to-have
- README: put the absolute ORC path of the raw outputs (above) in the README. It's on autodelete scratch, so archive or note
  the expiry. The ORC staging dir isn't a git checkout, so the source SHA d6ef256c can't be checked there.
- README "Settings": note that the earlier no-Prevent/RL rows come from different seeds, rep counts and (for RL) max-to-go, so
  "holds/changes" compares verdicts, not draws from the same design.
- `report_large_tournament.py`: the `reps <= 4` guard is weak; check `reps == 24` (or the CLI value). The new
  `results.get(...)`/`continue` in `plot()` silently skips missing rows. That's fine for this report, but it weakens the
  final report's guarantee that every cell is drawn. Consider a flag.
- Mention multiplicity: 20 unadjusted rows. Possession Q4 only just survives Bonferroni; no-Prevent Q2 (z ≈ 3.9) clears it.

## Verdict
**Merge after the three wording fixes.** Numbers, protocol and verification all reproduce from the raw games. For the talk: the headline `half` vs empirical holds (Q2 0.543, Q4 0.580). Present possession Q4 as a tiny score-only
loss, and drop the earlier half_exploit Q4 loss.
