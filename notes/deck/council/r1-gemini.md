# Council Review Round 1 — Gemini

| Dimension | Score | Notes |
|---|---:|---|
| A. Accuracy | 8/10 | Almost all claims/numbers trace to sources; 1 omitted CI hides a tie, 1 footnote misattributes draws. |
| B. Presentation quality | 7/10 | Strong pacing (25 frames) and clean figures, but Frames 19–20 are out of order and Frame 17 overlaps/clips. |
| C. Anti-slop | 8/10 | Assertion-evidence titles, zero buzzwords, real score-strip signature; Frame 25 reverts to bullet mold. |
| **Overall** | **7.5/10** | Ready in structure and evidence; fix the ordering, Frame 17 strip, and accuracy nits below. |

## Must fix

1. **Frames 19–20 (Story order & undefined `half` — B):** Brief #5 asks to cover failed/less-successful ideas *ending on the best coach*. Currently Frame 16's table uses `half` unexplained, Frame 19 evaluates variants *of* `half` (`half_exploit`, `half_no_prevent`, `half_shrunk`, RL), and Frame 20 finally introduces `half`.
   - *Evidence:* `main.tex` lines 403, 460–492; `council-brief.md` item 5.
   - *Fix:* Move Frame 20 (introducing `half`) right after Frame 16 (or before Frame 19) so `half` is defined before MCTS/EPA/Prevent/RL variants try to beat it, then end the methods arc on the round-robin winner. Briefly gloss `half` on Frame 16 if it stays in that table.

2. **Frame 17 (Omitted Q2 CI hides a tie; visual collisions & clipping — A, B, C):** Footnote claims `MCTS-EPA vs possession Q2: no CI reported` and draws `0.483` with no bar, making a tie look like a loss. Visually, `0.438`, `0.483`, and `0.403` collide with the `0.50` line, and `MCTS-EPA vs WP possession` Q4 (`[0.356, 0.447]`) sticks past the `0.36` axis edge.
   - *Evidence:* `reports/README.md` lines 175–177 report `0.483 [0.465, 0.501]` (PR #17 omitted the CI); `p-17.png`.
   - *Fix:* Plot `0.483 [0.465, 0.501]` and remove the "no CI reported" note. Widen Frame 17's strip axis (`0.30--0.62`, unclipping `[0.322, 0.422]` too) and put labels to the left of bars when the upper CI is near `0.50`.

3. **Frame 20 (Footnote misattributes earlier runs to ORC job 16171737 — A):** The 4-row strip puts `half` rows (PR #13, job `16171737`) and `possession`/`Lindsey` rows (earlier `reports/README.md` draw) under one `ORC job 16171737` caption.
   - *Evidence:* `SOURCES.md` line 68; PR #13 vs `reports/README.md` lines 48–50.
   - *Fix:* Until the `\PENDING` final round-robin replaces it, note in the footnote that rows 2–3 are from an earlier `100 × 4` draw.

4. **Frame 19 (Three ideas crammed on one slide; ambiguous "tie in Q4" — A, B, C):** Combines `half_exploit`, Prevent ablation, and RL `[PENDING]`. Text says `+0.8 pp [+0.4, +1.2] over half in Q2, a tie in Q4` right under `0.585` vs `0.574`, which reads ambiguously (vs `empirical` or vs `half`?).
   - *Evidence:* `improvement.md` lines 33–37 (`+1.1 pp [−0.0, +2.3]` vs empirical; `0.496 / 0.502` vs `half`); `tooling-and-style.md` #2.
   - *Fix:* Split Prevent ablation into the "failed ideas" slot (with MCTS/EPA) and give `half_exploit` + RL its own frame (or drop Prevent from the title if split). Reword Q4 to `+1.1 pp [−0.0, +2.3] in Q4 (not significant); ties half head-to-head`.

5. **Frame 12 (Label collision — B):** Rotated column headers `Prev`, `Aggr`, `Man`, `Zone` nearly touch `Football: call at the same time`.
   - *Evidence:* `p-12.png`; `main.tex` lines 311, 319.
   - *Fix:* Shift the matrix down ~0.3 cm (or title up 0.25 cm).

6. **Frame 25 (Generic label title & bullet mold — C):** `"What we learned, and what to try next"` is a topic label, not a takeaway sentence, and the slide is a 2-column bullet list.
   - *Evidence:* `tooling-and-style.md` #1, #3, #5; `antislop-decks/SKILL.md` A.2, A.5.
   - *Fix:* Replace the title with a concrete takeaway sentence (e.g., `"Solving the full half adds 4–8 pp; modeling clock and uncertainty comes next"`), and keep the close action-oriented once the `\PENDING` result lands.

7. **Frames 3, 19, 25 (`\PENDING` surrounding-claim guardrails — A):** Frame 3's title says `"Equilibrium coaching..."` and `half` is `+4 to +8 pp`; if `half_exploit` (non-equilibrium, `+5.0 / +8.5 pp`) or `rl` wins the round-robin, Frame 3's title and Frame 25's bullet 2 (`search and EPA do not`) must be updated to match.

## Nice to have

- **Frames 22 vs 24 (Solver consistency — A):** Frame 22 shows `possession` (`30.8%`, switches short→deep near `1:15`), while Frame 24 uses `half` (`near 1:00`, `31.1%` in PR #13). Mention `possession` in Frame 22's body (not only the tiny footer) or note `half` is `31.1%` so the two switch times don't look contradictory.
- **Frame 18 (Pronoun clarity — A):** `"Lindsey (WP) beats it on Q4 wins, 0.533"` follows a sentence about `"the EPA coach"` (`EPA possession` in the table), whereas `0.533` was against `EPA one-snap` (`reports/README.md` line 152). Say `"beats EPA one-snap"`.
- **Frame 8 (Hyphenation & math font — B):** `incom-plete` splits awkwardly across lines (`text width=3.7cm` -> `4.1cm`), and `-99...+99` uses math serif inside a sans box (`\text{--}99\ldots+99` or sans math).
- **Frame 9 (Undefined symbol `M` — B):** `recovery_slopes.pdf` legend says `predicted by M` without defining `M` (mixing matrix) on the slide.
- **Frame 7 (Poster palette & Prevent scope — A, C):** Note in speaker notes that the Q4 Prevent rule also requires the defense to lead and the 40-play film check was an enriched sample. `label_sources.pdf` uses green/blue/pink outside the deck palette (acceptable since imported from the poster).

## Spot-check log (24 numbers verified against primary sources)

- **Frame 4:** Mott et al. `~1 extra win / 162 games` (`mott2025-matchup-models.pdf` Abstract).
- **Frame 5:** Melville et al. Table 1 & §3–4: Deep Lindsey `1,000 / 0.533`, MCTS `1,000 / 0.483`, Half game `130,000 / 0.563`, Pseudo-full `80,000 / 0.571`, Final `643–637 (50.2%)`, validation `2,296` games / `52.7%` / `p=0.0045` (`melville2025-extensive-baseball.pdf`).
- **Frame 7:** `172,696` snaps, `1,424` games (`football-mdp-poster.pdf`); Prevent film `82%` (`82.4%`) prec / `74%` (`73.7%`) recall on `40` plays (`commanderjcc/football-mdp` `film-results.md`).
- **Frame 9:** Log scores `−2.613/−2.321/−2.317` (2024), `−2.605/−2.346/−2.341` (2025), defense gain `+0.004/+0.005`, `34,242 / 33,873` snaps (`modeling.md` §5); `53–76%` (`0.53/0.75/0.74/0.76`, poster).
- **Frame 10:** `99.5%` match, `2.9 s` CRPS (poster); placeholder `6.0 s` (`5.99/6.08 s`, `modeling.md` §4).
- **Frame 15 & 20:** Lindsey `0.520/0.554`, possession `0.540/0.566`, pos-vs-Lindsey `0.517/0.506` (`reports/README.md`); `half` vs empirical `0.543/0.578`, vs possession `0.509/0.491` (PR #13).
- **Frame 16:** Lead `+1..+4`: leaf `42.7/67.6/71.9/78.3`, `half` `52.2/52.3/72.4/80.6`, `20%` floor (PR #13); 2025 log loss `0.504` vs `0.501` (`0.409` vs `0.413` late, `reports/README.md`).
- **Frame 17 & 18:** MCTS `0.470/0.438` & `0.424/0.375` (PR #12); MCTS-EPA `0.504/0.503` & `0.483/0.403` (`reports/README.md`); EPA pos `0.538 (+1.18) / 0.524 (+1.15)`, WP pos Q4 `0.566 (+0.28)`, Lindsey vs EPA Q4 `0.533 (−1.24)` (PR #14, `reports/README.md`).
- **Frame 19:** `half_exploit` `0.550/0.585`, `half` same run `0.542/0.574`, Q2 gain `+0.8 pp [+0.4, +1.2]` (`improvement.md`, PR #20).
- **Frame 21–22:** `13%/46%` diff, `1.3 pp`, `254` scen / `6,096` games / `0.507 [0.501, 0.512]`, self-play `−0.026 ± 0.030` (PR #13); drill `30.8%` (`0.3078`) vs `32.9%` (`0.3287`, `strategy_maps.json`).
- **Frame 23–24:** Prevent `59.6%/3.2%` Q2, `68.2%/5.6%` Q4, WP gain `+0.15/+0.35`, support `579/69,545` (`0.83%`), `14/28` empty, `2,098` Q2 / `1,219` Q4 states; own-25 yards `6.2/6.4/6.6`, 20+ `6.3/5.6/16.1%`, sack `0.1/0.8/15.4%`, TO `2.0/3.4/4.6%`, inc/OOB `30/50/48%`, Q2 screens `26%` vs `4%`, Q4 down 9+ deep `88%` vs `31%`, `13` weighted snaps (`summary.json`, `insights.md`).
