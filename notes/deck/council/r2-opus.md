# Council round 2: Opus review (head 7e74cca)

I rendered all 25 pages to /tmp/council-opus2/ and looked at every one. I read main.tex, SOURCES.md, the r1 reviews and the r1 response, and checked numbers against final-tournament.md, the PR #21 `table.md`, rl.md, insights.md, improvement.md, README at origin/main and the PR #13 body.

| Dimension | Score /10 |
|---|---|
| A. Accuracy | 8.5 |
| B. Presentation quality | 8.5 |
| C. Anti-slop (incl. hard style rules) | 9 |
| **Overall** | **8.5** |

**Verdict: ready to present once the two small must-fixes below are done** (about 10 minutes of editing, no new analysis). Nothing below would embarrass the presenter if it were left as is. Must-fix 1 is the only one an audience member is likely to ask about.

## Hard style rules (checked mechanically)
- Em-dashes and semicolons: none, in slide text or in `\note{}` (grep of main.tex plus PyMuPDF text extraction of every page). Every en-dash is a numeric range (2021–25, 53–76%, 2–4 pp, timeouts 2–3) or the name "Shapley–Snow". **Pass.**
- Big-number slides: none. F24 is a three-row number+claim table, not a hero number. **Pass.**
- Titles: all fit on one line and run 2–6 words. **Pass.**
- Poster echo: dark-green title bars, white cards with green header strips, blue/orange/green accents, pale field background with yard numbers, and a full-field title slide. Consistent on every page. **Pass.**
- No `\PENDING` left (grep count 0).

## Round-1 must-fixes: status
All resolved, or superseded by the final numbers: the 99.5% callout is gone, score definitions are on the strip legend, the baseball framing is fixed (F14 note), MCTS intervals have arrows (F16), the baseball p column and p=.44 are in (F4), cohorts are labeled (F19), the drill uses `half`, with possession in backup (F21/F25), the Prevent table is scoped and has an "incomplete" row (F22–23), and the story order is now best → disagreement → attempts to beat. My r1 item 7 (one run for `half` vs empirical) is fixed on F1 and F18, but it comes back on F20. See must-fix 1.

## Must fix

1. **F20 shows `half` vs empirical as 0.542 / 0.574, two slides after F18 and F1 showed 0.550 / 0.581 for the same matchup. Its run tags ("PR 20", "RL eval") mean nothing to the audience.**
   Evidence: F20 strip rows 1–2 come from the 12-rep run in improvement.md. F18 uses the final tournament, where `half_exploit` leads `half` by only 0.004 in Q2 (0.554 vs 0.550), yet F20 and F24 say "+0.8 pp". SOURCES "Known gaps" already records the draw difference, but nothing on the slide explains it. Someone will ask "why did half's score drop?" or "isn't the exploit gain 0.4?"
   Fix (pick one):
   (a) Drop strip rows 1–2. Keep the "+0.8 pp [+0.4, +1.2]" text line, labeled "paired, all 2024 scenarios × 12 reps". The strip then shows only the three "X vs half" rows, which is what the slide title is about.
   (b) Keep the rows, replace the tags with "12-rep run", "100×4 run" and "RL run", and add one `\fine` line: "Each run has its own draw, so `half`'s score differs from slide 18."
   Also consider "+0.3 to +0.8 pp" on F24. Across the four exploit runs in improvement.md the Q2 gain is +0.7, +0.7, +0.3 (not significant) and +0.8. The final draw shows +0.4. Or keep "+0.8 pp" and say "best-measured run" in the note.

2. **F8 title "Defense calls barely matter" overclaims. The slide's own right-hand panel says the measurement is attenuated.**
   Evidence: modeling.md: "Recovery simulations retain 53–76% of tested defense contrasts". The F8 note says the soft labels recover only 53 to 76%. The data supports "defense *labels* add little predictive signal", not that defense calls have no effect in football. The Prevent conclusions on F22 also depend on this distinction: "weakly identified" is the caveat in the F24 note.
   Fix: retitle to "Defense labels add little signal" (5 words). Optionally change the take line to "Offense calls carry the signal. Inferred defense labels add almost nothing."

## Nice to have

- **F18 row order contradicts its own advice.** Rows are sorted by score vs empirical, so `half_exploit` sits on top in green above `half`, while the title says `half` is best and the note says "don't rank by tiny vs-empirical differences". Put `half` first, then `half_exploit`, then the rest by head-to-head result. Or leave the order and add a small "best vs empirical" tag next to `half_exploit`.
- **Coach names change between slides.** F14 and F17 use prose names ("Lindsey (one snap)", "EPA one-snap", "WP possession"). F18 uses code names (`lindsey`, `epa`, `epa-possession`). The audience can't tell that `epa` = "EPA one-snap". Use the F17 names on F18, or add the code name in parentheses on F17.
- **F14: the weakest row has the strongest colour.** "possession vs Lindsey*" (the earlier run, Q4 CI covers 0.50) is drawn in accent orange, which F18/F20 use for `half`. Make it ink and keep orange for `half`.
- **F14 title and take line say the same thing** ("Lookahead beats NFL habits" / "One-snap lookahead beats NFL habits…"). Cut the take line to "A whole possession adds a Q2 edge, Q4 unresolved."
- **F24 title "What to take away" is generic** (checklist items 1 and 5). R1 fixed this, but the redesign reverted it. It fits the 6-word limit: "Solve the half, then fix the model."
- **F20 RL line wording.** "found no call that beats `half` by over 1 WP point" reads as an exhaustive search. What was shown: following RL's overrides tied `half` at every margin from 0.02 to 0. Suggest "One round of RL in the full simulator tied `half` at every margin." Keep the caveats (one step, fixed opponent, offense only) in the note, which already has them.
- **Legibility of imported figures.** The F8 recovery panel's smallest text is 5.4 pt (PyMuPDF span sizes), and its legend "predicted by M" is undefined. The F9 scorecard bottoms out at 7 pt. Both are support panels whose card titles carry the message, so this is acceptable, but the presenter should say the takeaway aloud rather than point at the ticks.
- **F12 table rows run together.** "discrete plate / appearances" wraps and butts against "3 outs end a half-inning". Add `\addlinespace` or `\renewcommand{\arraystretch}{1.3}`.
- **`half` is used on F13 and F15–F17 before F18 introduces it as best.** F13 defines it in one phrase. One spoken sentence at F13 ("half = solve the whole half, both possessions; it'll be our best coach") covers it.

## Presentation and pacing
- The story matches the brief: problem (1–2), baseball credit (3–4), modeling (5–10), why not copy (11–13), less successful ideas ending on `half` (14–18), checks and attempts to beat it (19–20), insights on Prevent and passing (21–23), close (24), possession backup (25).
- Twenty-four main frames at about 55 s each fit 20–25 min. Modeling gets about 5–6 min, insights about 3–4.
- One idea per slide holds. F20 is the busiest (strip plus three text lines). Must-fix 1(a) also thins it.
- The redesign is clean and consistent. The strip motif (Q2/Q4 axes, 0.50 line, right-hand value column) is a strong content-derived signature, and the CI arrows read well on F16.

## Anti-slop
- No filler vocabulary, emoji, gradients, stock art or bullet walls. Tables are open booktabs with one highlighted cell. "Near-indifferent, not advice." (F22) is a slogan, but a concrete one. Keep it.
- Topic-label titles (Data, Yardage model, A learned transition model) are acceptable under the short-title rule, because each has a takeaway line or a self-explanatory figure. Only F24 is generic in a way that hurts.

## Numbers spot-checked (32, all match unless flagged)
- FT (`table.md`): `half` 0.550 [0.543, 0.557] / 0.581 [0.562, 0.602], +1.39 pt. `half_exploit` 0.554 [0.546, 0.563] / 0.586 [0.564, 0.609], vs `half` 0.501 [0.493, 0.509] / 0.471 [0.450, 0.491]. Possession 0.539 / 0.584, vs `half` 0.491 [0.484, 0.498] (loss) / 0.496 [0.479, 0.513] (tie). Lindsey 0.522 / 0.568, vs `half` 0.477 / 0.472. `epa-possession` 0.531 +1.10 / 0.546 +1.36, vs `half` Q4 0.474 [0.453, 0.493] +1.08. `epa` 0.527 +0.89 / 0.517 +0.91, vs `half` Q2 0.490 [0.481, 0.499] (loss, upper bound below 0.5). MCTS 0.475 / 0.440 and vs `half` 0.420 / 0.388 [0.344, 0.433] (arrow correct). MCTS-EPA 0.507 / 0.527 and vs `half` 0.465 / 0.435. 22,720 games, 9 coaches. Every tie/loss mark in F18's "vs half" column checked against its CI.
- PR 20 / improvement.md: 0.550 [0.547, 0.553] / 0.585 [0.572, 0.597]; 0.542 / 0.574; +0.008 [+0.004, +0.012]; Q4 +0.011 [−0.000, +0.023]. no_prevent 0.502 [0.496, 0.509] / 0.494 [0.478, 0.508]. shrunk 0.503 / 0.495; 0.488 [0.480, 0.495].
- RL (rl.md): margin 0.01 0.500 [0.500, 0.501] / 0.501 [0.496, 0.505]; overrides 1% / 6%; 437k games, 264,170 samples; margin 0 Q4 0.496 [0.489, 0.503]; 3.3-pt bias; 3% MSE.
- PR #13: leaf 42.7/67.6/71.9/78.3 vs `half` 52.2/52.3/72.4/80.6; 20% floor; 31.1% vs 30.8%; 13% / 46%; 254 of 807; 6,096; 0.507 [0.501, 0.512].
- Insights: 59.6 / 68.1 (0.68148) vs 3.2 / 5.6; +0.15 / +0.35; 579 of 69,545; 14 of 28 empty; 77% vs 21%; 90% and 0 of 196; 26.4% vs 3.8%; 88.0% vs 31.3%; deep 16.1% 20+ and 15.4% sack vs short 5.6% / 0.8%; screen turnover 2.0% vs 3.4%; drill calls short, short, deep from 1:00 (insights item 4); +8.33 vs −9.41.
- README: EPA kneels 0.06 vs 0.71 per Q4 half (supports F17 take); 30.8% / 32.9% and switch near 1:15 (backup).
