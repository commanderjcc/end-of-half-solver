# Council Review Round 2 — Gemini

Reviewed `presentation/main.pdf` (25 frames, commit `7e74cca`) against rendered PNGs (`/tmp/council-gemini2/p-01.png`–`p-25.png`), `main.tex`, `SOURCES.md`, `final-tournament.md`, `reports/tournament-final/summary.json`, `rl.md`, `insights/summary.json`, and `r1-response.md`.

| Dimension | Score | Notes |
|---|---:|---|
| A. Accuracy | 9/10 | All R1 accuracy issues resolved; FT and RL numbers match primary JSONs/notes cleanly. |
| B. Presentation quality | 8/10 | Cohesive poster redesign, fixed R1 story order and collisions; two new card overflows on F4 and F7. |
| C. Anti-slop | 8/10 | Zero em-dashes, semicolons, or big-number slides; F24 reverted to a generic label title. |
| **Overall** | **8.3/10** | **Ready to present after fixing the 3 must-fix items** (2 visual overflows + F24 title). |

## Hard style rules check (mechanical)

- **Em-dashes:** Pass — zero `---`, `—`, or dash `--` in prose (`--` appears only in number ranges and `Shapley--Snow`).
- **Semicolons:** Pass — zero semicolons in slide or note prose (only TikZ command terminators).
- **Big-number slides:** Pass — none.
- **Short one-line titles (≈≤6 words) & minimal slide text:** Pass — all 25 titles are 1–6 words on one line; details sit in `\note`.
- **Poster echo:** Pass — dark-green title bars, pale field canvas, white/`hcard` panels, blue/orange/green accents echo `football-mdp-poster.pdf`.

## Must fix

1. **Frame 4 (`p-04.png`, `main.tex` L226–240) — Table overflows the white card [B, C]:**
   - *Problem:* The `AI manager vs Lindsey` table extends past the right edge of its `card`, leaving horizontal rules and the `p` column (`.020`, `.148`, `<.01`) floating on the green field.
   - *Evidence:* `p-04.png`; `0.6\textwidth` column with default `\tabcolsep`.
   - *Fix:* Widen the left column slightly (e.g., `0.63\textwidth` vs `0.33\textwidth`), set `\setlength{\tabcolsep}{4pt}`, and shorten `MCTS (random rollouts)` to `MCTS (rollouts)`.

2. **Frame 7 (`p-07.png`, `main.tex` L303–308) — Right diagram box protrudes past card edge [B, C]:**
   - *Problem:* The `TD or safety` TikZ box extends ~0.3 cm past the right border of the white `card`.
   - *Evidence:* `p-07.png`; three `text width=3.9cm` boxes + two `0.5cm` gaps inside `card[width=0.94\textwidth]`.
   - *Fix:* Shrink `text width` to `3.4cm` (and `right=0.35cm`) so all three boxes sit inside the card.

3. **Frame 24 (`p-24.png`, `main.tex` L724) — Generic close title reverts Round 1 anti-slop fix [C]:**
   - *Problem:* `"What to take away"` is a generic topic label rather than a takeaway sentence (violates `tooling-and-style.md` #1 and `antislop-decks` Part C). Frames 6 (`"Data"`) and 7 (`"Yardage model"`) are also bare topic labels.
   - *Evidence:* `main.tex` L724 (vs `r1-response.md` L21, reverted during title-shortening).
   - *Fix:* Replace `"What to take away"` with a ≤6-word assertion, e.g., `"Solve the half, then fix the model"` (and optionally `"Data"` → `"Defense calls are mostly inferred"`, `"Yardage model"` → `"Bayesian ANOVA pools sparse cells"`).

## Nice to have

- **Frame 20 (`p-20.png`, `main.tex` L621–626) — Repo jargon `"PR 20"` on slide [B, C]:** Replace `"PR 20"` in the `run` column with `"all 2024 × 12"` (rows 1–2) and `"100 × 4"` (rows 3–4) so the audience sees sample differences without needing GitHub context.
- **Frame 22 (`p-22.png`, `main.tex` L674–676) — Missing `"matched"` qualifier on slide [A]:** Change `"Share of scrimmage calls"` to `"Share of matched scrimmage calls"` (denominators `2,017/2,098` and `1,128/1,219` and the Q4 defense-leads label rule remain in `\note`).
- **Frame 18 (`p-18.png`, `main.tex` L106, L569–571) — Color reuse [B]:** `good` (green) marks both the `half_exploit` row and `"tie"` in the `vs half` column; setting `"tie"` to `ink` avoids overloading green.

## Round 1 resolution check

All Round 1 must-fixes are resolved except the reverted F24 title above: story order (`18 → 19 → 20`), F9 99.5% removal (`2.92 s` vs `6.08 s` CRPS), F1/F14/F18/F24 score definitions and uncertainty phrasing, F3–4 baseball framing and credits, F11 label collision, F16 MCTS CI (`[0.344, 0.433]` arrow below 0.36), F17 EPA-vs-Lindsey clarity, F19 cohort labeling (`13%/46%` vs `254/807`), F21/F25 drill solver separation (`half` `31.1%` vs `possession` `30.8%/32.9%`), F22–23 Prevent/passing claims (`first down or TD`, plain `incomplete`, `13` snaps on-slide), and accent semantics.

## Spot-check log (24 numbers verified against primary sources)

- **FT `summary.json` / `table.md` (F1, F14, F16, F17, F18, F20, F24):** `half` vs empirical Q2 `0.550 [0.543, 0.557]` (`+1.39` pts in notes), Q4 `0.581 [0.562, 0.602]`; `half_exploit` vs empirical `0.554 [0.546, 0.563]` / `0.586 [0.564, 0.609]`, vs `half` `0.501 [0.493, 0.509]` (tie) / `0.471 [0.450, 0.491]` (loss); `possession` vs empirical `0.539 [0.532, 0.547]` (`+1.08` pts) / `0.584 [0.562, 0.604]` (`+0.49` pts), vs `half` Q4 `0.496 [0.479, 0.513]` (tie); `lindsey` vs empirical `0.522 [0.514, 0.529]` / `0.568 [0.547, 0.589]`; `epa-possession` vs empirical `0.531 / +1.10` and `0.546 / +1.36`, Q4 vs `half` `0.474 [0.453, 0.493]` (`+1.08` pts); `epa` vs empirical `0.527 / +0.89` and `0.517 / +0.91`; `mcts` vs empirical `0.475 [0.460, 0.489]` / `0.440 [0.398, 0.483]`, vs `half` `0.420 [0.403, 0.437]` / `0.388 [0.344, 0.433]`; `mcts-epa` vs empirical `0.507 [0.494, 0.520]` / `0.527 [0.492, 0.562]`, vs `half` `0.465 [0.451, 0.479]` / `0.435 [0.390, 0.481]`; `22,720` games.
- **RL (`rl.md`, F20):** `rl` vs `half` (margin `0.01`, 8 reps) `0.500 [0.500, 0.501]` Q2 / `0.501 [0.496, 0.505]` Q4; margin `0` Q4 `0.496 [0.489, 0.503]`, `~1/3` overrides (`40%/32%`); `437k` games, `264,170` samples, `3.3`-pt bias, `3%` MSE cut (`0.0353 → 0.0342`).
- **Insights (`insights/summary.json`, F21–23):** `Q4 -3/-7/+3` drill grids match `1.0` pure choices at all 8 clocks; Prevent shares `59.6%/3.2%` Q2, `68.1%/5.6%` Q4, values `+0.15/+0.35`, `2,017/2,098` & `1,128/1,219`; own-25 table yards `6.2/6.4/6.6` (`6.6497`), FD/TD `24/27/30%`, 20+ `6.3/5.6/16.1%`, sack `0.1/0.8/15.4%`, TO `2.0/3.4/4.6%`, inc `19/36/35%`, `13` weighted snaps, Q2 61–90 s screens `26%` vs `4%`, Q4 down 9+ deep `88%` vs `31%`.
- **Unchanged R1 baseline numbers (F4, F6, F8, F9, F14, F19, F20):** verified in Round 1 and unchanged (`172,696 / 1,424`, log scores, `2.92 s / 6.08 s` CRPS, `0.507 [0.501, 0.512]`, PR #20 `+0.8 pp [+0.4, +1.2]`).
