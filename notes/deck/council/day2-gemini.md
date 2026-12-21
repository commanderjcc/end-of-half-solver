# Council Review — Round Day-2 (PR #31, head `959337d`)

**Verdict: Ready after 1 small must-fix** (one wording fix on Slide 24).

| Dimension | Score | Notes |
| --- | :---: | --- |
| A. Accuracy | 9/10 | All spot-checked LR, KU, RG, and FT numbers match source JSONs/tables; Slide 24 says "real WP change" instead of "nflverse WP change". |
| B. Presentation quality | 9.5/10 | Crisp 25-slide parity between PPTX and Beamer PDF; clean new KU and RG TikZ figures; Slide 23 fits the story flow naturally. |
| C. Anti-slop & style rules | 9.5/10 | Zero em-dashes, en-dashes, semicolons, or Lindsey hits in `main.pptx` or `main.tex` body/notes; all titles ≤6 words on one line; zero clipping. |
| **Overall** | **9/10** | Strong, disciplined update; fix the Slide 24 label before presenting. |

## Must fix

1. **Slide 24 — Replace "real WP change" with "nflverse WP change".**
   - **Problem:** Row 3 of the closing summary table reads `0.47 | smaller real WP change per point of regret, mostly from 4th-down and clock calls.` Calling the outcome "real WP change" conflates `nflverse`'s historical WP model with actual/ground-truth win probability. Slide 23 and Slide 24's speaker notes correctly attribute it to `nflverse`'s WP model.
   - **Evidence:** `council/pr28-review.md` Must-fix #2 ("Use 'associated with a 0.47-point smaller *nflverse WP change*' in both READMEs, the PR and the talk"), `reports/real-game-validation/README.md:23` ("The outcome is nflverse's WP model, not a ground truth"), and `council-brief.md` ("Real games: an association with nflverse WP change").
   - **Fix:** Change `smaller real WP change` to `smaller nflverse WP change` in `presentation/pptx/build_pptx.py:615`, `presentation/main.tex:791`, and `presentation/SOURCES.md:75`, then rebuild `main.pptx` and `main.pdf`.

## Nice to have

- **`presentation/SOURCES.md:63`:** Lists per-draw matched NFL Prevent labels in Q2 as `3.1 to 3.5%`, whereas `reports/kernel-uncertainty/summary.json` (`prevent.Q2.matched_observed_prevent.draws`) has max `0.0344828` (`3.4%`, matching `reports/kernel-uncertainty/README.md:51`). Update `3.5%` to `3.4%`.
- **Slide 17 footer:** `Small: a 0.6-point score loss, no points difference.` Using `0.6 pp` instead of `0.6-point` avoids reading "point" in two senses in the same clause.
- **Slide 18 takeaway band:** In both `/tmp/eoh-pptx-render/page-18.png` and `/tmp/eoh-beamer-render/page-18.png`, the dark translucent band extends slightly past the right card margin (`x=12.7`). Slightly trimming or wrapping is purely cosmetic.
- **Slide 23 bottom-right card:** `explicit labels: −0.08 [−0.23, +0.08]` uses a signed slope while the top-right card uses positive phrasing (`0.47 [0.32, 0.62] smaller WP change`). Prefixing `slope:` makes the sign convention immediate.
- **Slide 1 notes:** When listing runs excluded from the large run (`MCTS, EPA one-snap and the Prevent-shrinking variants`), optionally add `half_robust and EPA possession vs half` for completeness (Slides 16–17 already label `EPA possession vs half` accurately).

## Spot-checked numbers (22 checks)

- **Large run (`reports/tournament-large/summary.json`, `table.md`):**
  1. `half|empirical` Q2 `0.543 [0.540, 0.546]`, `+1.18` pts (`0.54297 [0.54037, 0.54558]`, `+1.1826`) — Slides 1 notes, 16 notes, 17, 19.
  2. `half|empirical` Q4 `0.580 [0.570, 0.591]` (`0.58004 [0.56952, 0.59121]`) — Slides 1 notes, 17.
  3. `possession|empirical` Q2 `0.537 [0.535, 0.539]`, `+1.04` pts (`0.53696`, `+1.037`) — Slides 13, 16, 17.
  4. `possession|empirical` Q4 `0.576 [0.566, 0.586]`, `+0.43` pts (`0.57551`, `+0.430`) — Slides 13, 16, 17.
  5. `epa-possession|empirical` Q2 `0.530 [0.528, 0.533]`, `+1.05` pts; Q4 `0.540 [0.533, 0.548]`, `+1.34` pts — Slides 16, 17.
  6. `half_exploit|empirical` Q2 `0.548 [0.545, 0.551]`, Q4 `0.582 [0.572, 0.593]` — Slides 17, 19.
  7. `half_exploit|half` Q2 `0.498 [0.496, 0.500]` tie, Q4 `0.498 [0.493, 0.503]` tie — Slides 17, 19.
  8. `possession|half` Q2 `0.489` loss, Q4 `0.494 [0.490, 0.498]` small score loss / net pts `-0.008 [-0.053, +0.036]` — Slides 17, 18 notes.
  9. `half_no_prevent|half` Q2 `0.496 [0.494, 0.498]` loss (`-0.12` pts), Q4 `0.498 [0.493, 0.502]` tie (`-0.044` pts) — Slide 19.
  10. `rl|half` Q2 `0.500 [0.500, 0.500]` tie, Q4 `0.498 [0.496, 0.501]` tie — Slide 19.
- **Final tournament (`reports/tournament-final/table.md`):**
  11. `epa` vs empirical `0.527 / +0.89`, `0.517 / +0.91`; `epa-possession` vs `half` Q4 `0.474 [0.453, 0.493]`, `+1.08` pts — Slides 16, 17.
- **Kernel uncertainty (`reports/kernel-uncertainty/summary.json`):**
  12. `half|empirical` crossed posterior-averaged Q2 `0.550 [0.543, 0.556]`, Q4 `0.584 [0.564, 0.605]`; `16 / 16` draws CI > 0.50 — Slide 17 & notes.
  13. Prevent selected share Q2 `16.5%` to `90.6%` (fitted `59.6%`, NFL `3.2%`); Q4 `12.5%` to `89.0%` (fitted `68.1%`, NFL `5.6%`); all 16 Q2 and Q4 dot positions match `summary.json` to 1 decimal — Slide 21.
  14. Prevent whole-half defense WP gain: fitted `+0.15` (Q2), `+0.35` (Q4); max across 16 draws `0.38` (`0.003846`) Q2, `1.00` (`0.009969`) Q4 — Slide 21.
- **Real-game validation (`reports/real-game-validation/summary.json`):**
  15. Sample `20,521` snaps, `1,288` games; main slope `-0.474 [-0.623, -0.325]` (displayed `0.47 [0.32, 0.62]`) — Slides 23, 24.
  16. 4th downs `11.3%` (`11%`) of snaps, `50.0%` of residual covariance — Slide 23.
  17. Explicit labels run/pass `-0.075 [-0.227, +0.077]` (displayed `−0.08 [−0.23, +0.08]`) — Slide 23.
  18. Paired Q4 raw `54.1% [49.6, 58.4]` of `492` games, `p = 0.0786` (`0.08`) — Slide 23 notes.
  19. All 7 bin estimates and CIs in `graphics.tex` page 13 (`0`, `-0.252`, `-0.650`, `-0.682`, `-0.855`, `-1.442`, `-4.237`) match `figure_bins` to 3 decimals — Slide 23.

## Deck & mechanical checks

- **Slide-by-slide render inspection:** Viewed all 25 PPTX renders (`/tmp/eoh-pptx-render/page-01..25.png`) and all 25 Beamer renders (`/tmp/eoh-beamer-render/page-01..25.png`). Both decks match slide for slide in content, layout, and typography with no clipping or overlapping text.
- **Speaker notes & mechanical scan:** Extracted all 25 PPTX speaker notes via `python-pptx` and compared against `main.tex`; only line-wrap hyphenation differs. Mechanical scan of `main.pptx` (all slides + notes) and `main.tex` (document body + notes + `graphics.tex` text nodes) confirmed 0 em-dashes, 0 en-dashes, 0 semicolons, and 0 `Lindsey` references; all titles are 3–6 words on one line.
