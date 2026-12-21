# Council round 1: Opus review

Deck: `presentation/main.pdf` (25 frames) at worktree t3-b6e37bf5, commit 69c797d. I looked at every page, rendered to /tmp/council-opus/.

| Dimension | Score /10 |
|---|---|
| A. Accuracy | 7 |
| B. Presentation quality | 7 |
| C. Anti-slop | 8 |
| **Overall** | **7** |

Short version: every number I checked matches its source. The problems are in how some claims are framed: a wrong baseball comparison, scenario pools mixed on one slide, a speaker note that contradicts the data, a drill slide taken from the wrong solver, and two titles that say more than the data shows. The story also puts "beat `half`" (frame 19) before `half` is introduced (frame 20).

## Must fix

1. **F15: the baseball comparison is backwards.** The body says "As in baseball, the deeper coach's edge over the baseline is small: 0.506 in Q4." In baseball the deeper managers beat the Lindsey baseline by a wide margin: 0.563 and 0.571 with p≈0 (F5, B Table 1). Only the final-round edges were small (half vs Deep Lindsey 51.5%, p=.12; pseudo-full vs half 50.2%). *Fix:* "Unlike baseball, where the deeper managers beat Lindsey 56–57%, the football gain from a deeper solve is small and only shows up in Q2."

2. **F21: two different scenario pools on one slide make the title wrong.** "13% / 46%" is first-snap *offense* TV disagreement in the tournament scenarios. "254 Q4 scenarios" comes from the 2022–25 pools, where 254 of **807** Q4 scenarios (31%) disagree on *either side's* mix (PR #13). Read together, the slide implies 254 is the 13%. *Fix:* label the right column "254 of 807 Q4 scenarios (2022–25 pools) where either side's mix differs". Optionally soften the title to "In Q4 `half` and possession seldom disagree at the first snap; where they disagree, `half` wins."

3. **F19 speaker note is contradicted by the data.** "Both tie half in every full run" is false: `half_shrunk` all×6 in Q4 scored **0.488 [0.480, 0.495], a loss** (README "Trying to beat half" table, bold; improvement.md). *Fix:* "no_prevent ties in every run; shrunk ties except one full run where it lost Q4 (0.488)." The title still holds because it is about dropping Prevent.

4. **F22 vs F24: the drill comes from a different solver than the insights.** F22's source is "Possession-solver tables" (`strategy_maps.json`; README "throws short until about 1:15"). F24 uses `half` and says "starts short and goes deep near 1:00" (insights.md: short at 1:30, deep at 1:00). The brief asks for insights from the *best* model, so F22 contradicts F24 by ~15 s and uses the possession solver. *Fix (pick one):* (a) add "possession solver" to F22's title and body and change F24 to "Down 3, `half` switches to deep by 1:00"; or (b) drop the drill sentence from F24. Either way, say once which solver F22–24 come from.

5. **F19 comes before F20, so the story runs backwards.** F19 ("Exploiting NFL call tendencies adds a point…") tries to beat `half` before F20 introduces `half` as "the best coach so far". The brief wants the less successful ideas to end on the best model, then insights from it. *Fix:* order F20 → F21 → F19, with F19 titled as attempts to beat `half`, so the section ends on the final best coach. When `final-tournament.md` lands, F20's round-robin can absorb F19's exploit row.

6. **F3, F20 and F25 titles depend on PENDING outcomes.** F3 says "*Equilibrium* coaching gains…". If the final best coach is `half_exploit` or `rl`, it is not an equilibrium coach and the title is wrong. F20 says "best coach so far: `half`", but F19 already shows `half_exploit` scoring higher vs empirical. *Fix:* F3 title "Solving the whole half gains 4–7 pp of win probability over real coaches", with the best variant as a second line. F20 title "`half` is the best equilibrium coach; no variant beats it head to head" (improvement.md verdict).

7. **F3 headline uses the noisier run.** F3 uses PR #13's 100×4 numbers (0.543 / 0.578 → "+4 to +8"). The README headline says "about **4–7** pp". The 12-rep full run in F19 has `half` at 0.542 [0.539, 0.545] / 0.574 [0.562, 0.586]. The deck shows two different `half` vs empirical pairs. *Fix:* use one run, preferably the final tournament or else the 12-rep run, and say "+4 to +7 pp".

8. **F24 title says more than the table shows, and one row mixes good and bad outcomes.** "Screens keep drives alive", but in the same `kernel_own_25.screen.prevent` record screens have the *lowest* first-down-or-TD rate (24.2% vs short 27.4%, deep 29.7%). The "incomplete or OOB" row also counts out-of-bounds plays, which *help* a hurry-up offense, as a cost. *Fix:* title "Against Prevent, screens are the low-risk call; deep passes trade sacks for big plays". Use the plain incomplete rate (19.4 / 36.3 / 34.6%) or rename the row "clock stops".

9. **F23 title: "worth under half a point" is ambiguous.** F18 uses football points, so "point" is easy to misread. The value is +0.15/+0.35 *win-probability* points. *Fix:* "…yet it is worth under 0.4 pp of win probability".

10. **F18: the 0.533 belongs to a different row than the text implies.** "Lindsey (WP) beats *it* on Q4 wins, 0.533" follows a highlighted EPA-*possession* 0.524. The 0.533 is Lindsey vs EPA **one-snap** (PR #14). *Fix:* "Lindsey beats EPA one-snap head to head in Q4, 0.533 [0.510, 0.556], while losing 1.24 points per half."

## Nice to have

- **F17:** the source line says "MCTS-EPA vs possession Q2: no CI reported", but README gives **0.483 [0.465, 0.501]**. Draw the bar and drop the note. Several value labels (0.470, 0.438, 0.403, 0.483) sit on the 0.50 line or CI. Move labels to a fixed right column, or nudge them.
- **F17/F5 baseball MCTS:** 483–517 had p=.148. "MCTS lost … as it did in baseball" works better as "failed to qualify, as in baseball". On F5, add "p = .44" to the 643–637 final so it reads as a coin flip, which is what baseball-and-transfer.md warns about.
- **F16:** "only a 3-point lead survives it". In Q4 a field goal *ties* a 3-point lead (½), as the README says. Write "a FG only ties a 3-point lead".
- **F20:** the strip shows `half` vs possession Q4 at 0.491 in accent orange, which looks like a loss on a slide titled "best". Add "(tie in Q4; see next slide)".
- **F14:** the `\src` approximations line nearly collides with the two columns. Reduce `\\[1em]` above the columns or put the footnote at the bottom.
- **F13:** the table starts right under the title. Add ~0.5em.
- **F22 figure:** axis ticks, the y-label and "without Prevent (32.9%)" are about 6 pt at 16:9 and won't read on a projector. Re-export at roughly 2× font size and put the 32.9% label on the dashed line in readable type.
- **F23 / F7 figures:** bar value labels and legends are small. Prevent's pink in F7 is invisible at 1–2%, so drop it from the legend or say "Prevent rule (≈1%, not visible)". F7 title "nearly every defensive call": 2022 is ~42% charted, so "most" is safer.
- **Accent semantics:** orange marks the *best* coach in F19/F20 and the *bad* result in F5, F17 and F18 (0.483, MCTS rows, EPA 0.524). Use one meaning, best or the focal coach, and use muted grey for losers.
- **F12:** "Shapley–Snow kernel" reuses "kernel", which elsewhere means the yardage model. Write "Shapley–Snow support (2×2 here)". The rotated column labels sit about half a column left of their columns.
- **F10:** "of held-out snaps" isn't in the poster sentence ("matches the next snap's … 99.5% of the time"). Confirm it's held out or drop the words.

## Anti-slop (checklist items)

- Item 1: titles are full-sentence takeaways and read as a story, with one exception: **F25 "What we learned, and what to try next"** is generic. Use the one-line conclusion, e.g. "Solve the whole half; treat the Prevent habit as a model artifact".
- Item 5: F25 is a 3+3 bullet wall with large empty space below. Keep three bullets at most and end on one specific next step (the PENDING slot).
- Items 6/7/9/11: the strip motif is consistent and well chosen. The palette is restrained, tables are open booktabs, and there are no gradients or stock art. The football-mdp figures (F9–F11) bring their own blue/green/orange palette. Acceptable, but F10's orange "kernel" dots conflict with accent-as-emphasis.
- Item 13: no filler wording found. "leaks football nonsense" (F16) is informal but concrete, so fine for this talk.
- Items 2/3: one idea per slide holds, except F19, which packs exploit, two Prevent variants and RL into one slide. After the reorder, consider splitting RL out when its result lands.

## Pacing and flow

25 frames suit 20–25 min. The sections run: problem/headline (2–3), baseball (4–5), modeling (6–11), why-not-copy (12–14), ideas (15–19), best (20–21), insights (22–24), close (25). Modeling takes 6 frames, which is right for the brief. Speaker notes exist on only 6 frames, so add one-line notes to F6–F11 and F15–F18 if time allows.

## Numbers spot-checked (all match unless flagged above)

- **football-mdp:** 172,696 / 1,424; 82% / 74%; log scores −2.613/−2.321/−2.317 and −2.605/−2.346/−2.341; 34,242 / 33,873; defense gain 0.004 / 0.005; 53–76%; 99.5%; 2.9 s; 6.0 s; 8,261 punts; incompletion gap 2–4 pp.
- **Solver scale:** 127k × 121; 182 tables; 4 CPU-h.
- **Coach strips:** Lindsey 0.520 / 0.554; possession vs Lindsey 0.517 / 0.506; leaf table (8 values) and 20% floor; leaf log loss 0.504/0.501/0.409/0.413.
- **EPA:** EPA table (12 values) and 0.533 / −1.24; 4,800 games.
- **MCTS-EPA:** 0.504 / 0.503 / 0.483 / 0.403.
- **`half`:** 0.543 / 0.578 / 0.509 / 0.491; 13% / 46% / 1.3 pp / 254 / 6,096 / 0.507 [0.501, 0.512] / −0.026 ± 0.030.
- **Beat-half:** exploit 0.550 / 0.585 and `half` 0.542 / 0.574; +0.8 [+0.4, +1.2]; no_prevent 0.502 / 0.494; shrunk 0.503 / 0.495.
- **Insights:** Prevent 59.6 / 68.2 / 3.2 / 5.6; +0.15 / +0.35; 579 / 69,545; screen/short/deep table (15 values vs `summary.json`); 26% / 4%; 88% / 31%; drill 30.8% / 32.9%.
- **Baseball:** 0.533 / 0.483 / 0.563 / 0.571; 130k / 80k; 643–637; 2,296 / 52.7% / p=.0045; Mott et al. author list (paper p. 1).
