# Round PPTX · Sol

**Verdict for `d61e305` — fix the wording and slide 11 layout before presenting.** The retained benchmark numbers agree with the merged Beamer deck. The largest issue is that the new coach glossary obscures how the three EPA coaches score their horizons and omits two tested variants.

| Dimension | Score |
| --- | ---: |
| Accuracy | 8.4/10 |
| Presentation quality | 8.7/10 |
| Anti-slop | 8.7/10 |
| Overall | 8.6/10 |

## Must fix

1. **Slide 11 · Correct and complete the coach glossary.** The three EPA rows say “none” under “End of horizon,” even though their learned expected-points values are what distinguish them from the win-probability coaches. Label the column “Cutoff value.” For EPA one-snap, show “margin + EP at next snap,” and for EPA possession, “margin + EP at possession end.” For MCTS-EPA, show “margin + EP at a new node, no rollout,” and make the same distinction in the notes. Spell out WP and EPA once. Give `half` explicit end values, “Q4 game result, Q2 halftime WP.” Add `half_shrunk` and `half_robust` as compact entries under Prevent variants so the slide covers every approach tested. The former shrinks Prevent's fitted laws toward the other calls. The latter plans offense without Prevent and keeps the full tables on defense. Clarify in the no-Prevent note that the variant plans with three defensive calls and its opponent keeps all four. [Glossary and notes](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-a0fa3aba-db0318205d939f75/presentation/pptx/build_pptx.py:404) · [EPA code](/home/t3vm/end-of-half-solver/src/end_of_half/epa.py:1) · [MCTS-EPA code](/home/t3vm/end-of-half-solver/src/end_of_half/mcts.py:281) · [Variant results](/home/t3vm/end-of-half-solver/reports/README.md:248)
2. **Slides 13, 17 and 19 · Keep the result tied to the benchmark.** Slide 13 says “beats NFL habits” twice, while the evidence compares WP possession with a fitted policy inside the simulator. Put “beats the fitted NFL policy in simulation” in the visible takeaway. Slide 19 says “None beat half head to head,” although no Prevent has a Q2 mean of 0.502 and RL has a Q4 mean of 0.501. Both intervals cover 0.50. Use “No variant clearly beats half head to head.” In slide 17's notes, “every other coach” should be “the coaches shown,” since the table is a subset of the final tournament. [Final tournament](/home/t3vm/eoh-deck-notes/final-tournament.md:5) · [Prevent variants](/home/t3vm/eoh-deck-notes/improvement.md:13) · [RL evaluation](/home/t3vm/eoh-deck-notes/rl.md:33)
3. **Slide 10 · Qualify the table count and timing.** The revised note says “Solving every margin needed 182 of these tables,” dropping the original two-coach qualifier. The 182 tables and roughly 4 CPU-hours were for the earlier two-coach benchmark across margins and halftime receivers. Say so or leave the benchmark figure in the source notes. On screen, “121 seconds” reads like the duration. Use “127k states × 121 clock values” for 0:00 through 2:00. [Benchmark and state count](/home/t3vm/end-of-half-solver/reports/README.md:30) · [PPTX notes](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-a0fa3aba-db0318205d939f75/presentation/pptx/build_pptx.py:654)
4. **Slide 14 · Attribute the 20% to the combined approximation.** “Its hand-built floor let a trailing team keep up to 20%” assigns the error to the floor. The floor raises the value for the side that can kneel, so it mitigates the leaf's error. The proof reports up to 20% for the trailing team with the leaf and floor together. Use “Even with the kneel-out floor, the leaf-based solver gave the trailing team up to 20%.” [Floor implementation](/home/t3vm/end-of-half-solver/src/end_of_half/possession.py:194) · [PR #13 real-kernel proof](https://github.com/commanderjcc/end-of-half-solver/pull/13)
5. **Slide 11 · Clear the footer collision.** The final digit in the slide number merges with a same-color vertical yard line in the render. Shift the footer within a clear patch of turf while keeping its color. [Slide 11 render](/tmp/deck-pptx-render/page-11.png)
6. **Slide 24 · Scope the Prevent claim to the plotted states.** “Prevent on every snap” implies a played-out drive. The report evaluates the first-and-10 starting state at five-second clock increments, with yard line, margin and timeouts fixed. Use “At every starting clock shown, the defense calls Prevent.” [Drill implementation](/home/t3vm/end-of-half-solver/scripts/strategy_maps.py:37)

## Nice to have

- **Slides 7, 15 and 18–22.** Several yard lines run through white takeaway text. Keep the shared field color and give those lines of text a clear background.
- **Slides 18 and 22.** Label the left card “PR #13's 2024 draw” to give the disagreement rates an explicit source. On slide 22, name short passes as the comparator for “nearly 3×” and say “gains of 20+ yards.” [PR #13](https://github.com/commanderjcc/end-of-half-solver/pull/13) · [Passing comparison](/home/t3vm/eoh-deck-notes/insights.md:11)
- **PPTX source notes.** Align `SOURCES.md` with the deliverable. It still calls the notes TeX `\note{}` blocks, says the nine-coach count appears in slide 1 notes, and has two editorial mentions of the removed baseline. The PPTX itself contains no occurrences. [PPTX source notes](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-a0fa3aba-db0318205d939f75/presentation/SOURCES.md:3)

## Request and style checks

- Visually inspected all 24 LibreOffice page images, including the backup. The render input's SHA-256 matches the reviewed PPTX. All 24 slides have embedded speaker notes. PowerPoint's own rendering was outside this check.
- The title is “The Last Two Minutes” at midfield. The white box, hash marks and GitHub link are gone. Baseball is now slide 2 and game setup slide 3. The “too big to solve” line, baseball tournament slide and standalone late-clock slide are gone. The late-clock calibration caveat survives in notes and the closing slide. Slide 6's diagram reads “result.” Slide 11 follows the former slide 12 and precedes the results.
- Content backgrounds are darker, cropped and advance from around the own 10 toward the far goal line. Yard lines, yard numbers and slide numbers use the same mark color. Dark-green headings, white cards and blue/orange/green accents match the poster's visual style. No title exceeds six words or wraps. No big-number slide. A text and notes scan found zero Lindsey mentions, em dashes, double or triple hyphens, or semicolons.

## Numeric checks

Compared the retained text and notes with `origin/main:presentation/main.tex` and its source register, checked all 15 retained forest-plot rows against Beamer for all six values per row, and confirmed the five reused figure PDFs are byte-identical. I found no changed estimate; the title's figures moved to notes and the cut material's figures were removed. Spot checks against underlying evidence:

| Slides | Values checked | Evidence |
| --- | --- | --- |
| 1, 13, 17 | `half` 0.550 [0.543, 0.557] / 0.581 [0.562, 0.602], WP possession 0.539 / 0.584, 22,720 games | [Final tournament](/home/t3vm/eoh-deck-notes/final-tournament.md:5) |
| 2, 4–8 | One win per 162 games, toy HR 70% / 30%, 8,261 punts, 172,696 snaps and 1,424 games, film 82% / 74% on 40 plays, defense +0.004 / +0.005, 53–76% recovery, clock 2.92 / 6.08 s | [Baseball papers](/home/t3vm/eoh-deck-notes/papers) · [Modeling notes](/home/t3vm/eoh-deck-notes/modeling.md) · [Poster](/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf) |
| 14, 18, 20 | The two rows 42.7 / 67.6 / 71.9 / 78.3 and 52.2 / 52.3 / 72.4 / 80.6, 13% / 46%, 254 of 807, 12 reps and 6,096 games, 0.507 [0.501, 0.512], 31.1% / 30.8% | [PR #13](https://github.com/commanderjcc/end-of-half-solver/pull/13) |
| 15–17 | MCTS 512 simulations, depth 80, 60 × 2, Q4 lower CI 0.344. EPA possession Q4 +1.36 vs empirical and 0.474 [0.453, 0.493] with +1.08 points vs `half`. WP possession Q4 0.496 [0.479, 0.513] vs `half` | [Tournament table](/home/t3vm/end-of-half-solver/reports/README.md:44) |
| 19 | Exploit +0.8 pp [+0.4, +1.2] in the paired Q2 run, 0.501 / 0.471 head to head in FT. No Prevent 0.502 / 0.494. RL 0.500 [0.500, 0.501] / 0.501 [0.496, 0.505] | [Improvement results](/home/t3vm/eoh-deck-notes/improvement.md:13) · [Final tournament](/home/t3vm/eoh-deck-notes/final-tournament.md:5) · [RL evaluation](/home/t3vm/eoh-deck-notes/rl.md:33) |
| 21–24 | Prevent 59.6% / 68.1% vs 3.2% / 5.6%, +0.15 / +0.35 WP points, 0.83% support. Deep 16.1% for 20+ yards and 15.4% sacks, 13 weighted screen–Prevent snaps. Late incompletions 2–4 pp low. Backup 30.8% / 32.9% | [Insights](/home/t3vm/eoh-deck-notes/insights.md:5) · [Late-clock validation](/home/t3vm/eoh-deck-notes/modeling.md:207) · [Drill values](/home/t3vm/end-of-half-solver/reports/README.md:100) |
