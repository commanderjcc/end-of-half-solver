# Council Review Round 3 — Gemini

Reviewed `presentation/main.pdf` (25 frames, commit `4e45888`, `git diff 7e74cca..4e45888`) against all 25 rendered PNGs (`/tmp/council-gemini3/p-01.png`–`p-25.png`), `main.tex`, `SOURCES.md`, `r2-response.md`, `origin/main:reports/tournament-final/table.md`, `origin/main:reports/insights/summary.json`, `improvement.md`, and `rl.md`.

| Dimension | Score | Notes |
|---|---:|---|
| A. Accuracy | 9.5/10 | All R2 overclaims, scope qualifiers, sample labels, and FT/RL/Insights numbers verified cleanly. |
| B. Presentation quality | 9.5/10 | F4/F7/F14/F20 card overflows resolved; darkened small text and redrawn figures read cleanly. |
| C. Anti-slop | 9.5/10 | All mechanical style rules pass; F6/F7/F23/F24 titles are concrete takeaways; repo jargon removed. |
| **Overall** | **9.5/10** | **Ready to present.** Zero must-fix items remain. |

## Round 2 resolution check

- **Gemini R2 #1 (F4 table overflow):** Fixed (`p-04.png`). Column split `0.62`/`0.34`, `\tabcolsep=4pt`, and `MCTS (rollouts)` keep rules and the `p` column cleanly inside the white card.
- **Gemini R2 #2 (F7 TD box overflow):** Fixed (`p-07.png`). `3.45cm` boxes and `0.4cm` gaps sit inside the card with balanced margins.
- **Gemini R2 #3 (F24 generic close + F6/F7/F23 topic titles):** Fixed (`p-06.png`, `p-07.png`, `p-23.png`, `p-24.png`). Titles are now `Model the late clock`, `Defense calls are mostly inferred`, `Sparse matchups share information`, and `Deep passes trade sacks for gains`.
- **Gemini R2 nice-to-haves:** Fixed (`p-18.png`, `p-20.png`, `p-22.png`). `PR 20`/`RL eval` replaced by `final tournament` / `separate run` and `separate paired run, all 2024 scenarios × 12 reps`; F22 includes `Matched 2025 scrimmage states: Q2 n=2,017, Q4 n=1,128` and `Average value to the starting defense`; F18 `tie` uses `ink`.
- **Other R2 council items verified:** F8 (`Defense labels add little`, pass-depth caveat), F12 (`The clock multiplies football states`, `running-clock dead balls`), F14 (`0.568`/`0.584`/`0.506` inside card, coach names aligned with F17/F18), F19 (both sample cards explicitly separated), F1/F18/F24 (`half holds up head to head`, `No tested coach clearly beats half`), F20/F24 (RL/Prevent phrasing and caveat notes), F11 (`Shapley and Snow support`), F15/F21/F25 (timeouts spelled out), and WCAG contrast (`kerntxt` `#BB5300`, `grey` `#6B7075`, 88% strip text, redrawn figures).

## Hard style rules check (mechanical)

- **Em-dashes & non-numeric en-dashes:** Pass — PyMuPDF scan of all 25 pages finds zero `—` and zero non-numeric `–` (only numeric ranges like `2021–25`, `53–76%`, `2–4 pp`).
- **Semicolons & placeholders:** Pass — zero `;` and zero `PENDING` in rendered PDF text.
- **Big-number slides:** Pass — none.
- **Short one-line titles (≤6 words) & minimal slide text:** Pass — all 24 content/backup titles render on one line in 2–6 words (`main.tex` `\begin{frame}{...}`).
- **Poster echo & layout check:** Pass — visually verified all 25 PNGs (`p-01.png`–`p-25.png`); zero clipping, card overflow, or label collision.

## Must fix

None.

## Nice to have

None — no new blocking or substantive polish issues introduced in `4e45888`.

## Spot-check log (new/modified Round 3 numbers, 16 checked)

- **F1, F18, F20 (`reports/tournament-final/table.md`):** `half` vs empirical `0.550 [0.543, 0.557]` / `0.581 [0.562, 0.602]`; `half_exploit` vs `half` `0.501 [0.493, 0.509]` (tie) / `0.471 [0.450, 0.491]` (loss); `WP possession` vs `half` `0.491 [0.484, 0.498]` (loss) / `0.496 [0.479, 0.513]` (tie); all remaining Q2/Q4 `vs half` CIs strictly below `0.500` (`loss`).
- **F20 (`improvement.md`, `rl.md`):** `+0.8 pp [+0.4, +1.2]` (all 2024 × 12 paired run); `no Prevent vs half` `0.502 [0.496, 0.509]` / `0.494 [0.478, 0.508]`; `RL vs half` margin `0.01` `0.500 [0.500, 0.501]` / `0.501 [0.496, 0.505]`.
- **F22 (`reports/insights/summary.json`):** `n_half_scrimmage` `2,017` (Q2, of `2,098`) and `1,128` (Q4, of `1,219`); `prevent_mass` `579.0` of `69,545` = `0.83%`.

**Verdict: Ready to present.**
