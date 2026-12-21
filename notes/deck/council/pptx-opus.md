# Council review, Round PPTX (Opus), PR #24 head d61e305

Reviewed: all 24 renders in /tmp/deck-pptx-render/, slide text and speaker notes pulled from main.pptx with python-pptx, pptx/build_pptx.py, pptx/graphics.tex, and SOURCES.md. Compared against origin/main:presentation/main.tex, reports/README.md and src/end_of_half/mcts.py.

| Dimension | Score |
| --- | --- |
| A. Accuracy | 9/10 |
| B. Presentation quality | 8.5/10 |
| C. Anti-slop and style rules | 9/10 |
| **Overall** | **9/10** |

**Verdict: ready to present.** The one must-fix below is a two-cell wording change. Nothing blocks the 11:00 talk.

## Presenter requests

| Request | Status |
| --- | --- |
| Title at midfield like a team logo, no GitHub link, no white box, no hash marks | Done. Dark-green ellipse with a white outline on the 50, on a bright full field. No hash marks and no GitHub link. |
| Swap slides 2 and 3 | Done. Baseball is slide 2, the end-of-half game is slide 3. |
| Remove the "AI manager too big to solve" line | Done. The old `\take{Too big to solve...}` line is gone. |
| Cut "Baseball's AI World Series" | Done |
| Remove every Lindsey reference | Done. grep finds no "Lindsey" in slide text, notes or graphics.tex. The Lindsey rows are gone from the scorecards on slides 13 and 17. |
| Rename "mechanism" to "result" | Done (slide 6, first kernel box) |
| Cut "The late clock runs long" | Done. Its content survives in the slide 8 notes and on slide 23. |
| New slide listing every coach before the results | Done. Slide 11 comes before the first result on slide 13 and covers all 10 coach names used later. |
| Darker, calmer, zoomed backgrounds panning down the field | Done. The background runs 10, 20 … 50 by slides 9 to 12, then 40 back down to 10 and the end zone on slides 22 to 24. Arrows point at the nearer goal line. |
| Yard lines and slide numbers the same color as the yard numbers | Done. All three use `FIELD_MARK = 4C7351` (build_pptx.py:43, :261). |

## Numbers versus the merged Beamer deck

I diffed every numeric token in origin/main main.tex (slides plus notes) against the PPTX text (slides plus notes) and graphics.tex.
- Numbers only in the old deck fall into three groups. Some are TikZ coordinates. Some come from the cut World Series slide (0.563, 0.571, 643/637, 50.2%, 52.7%, 2,296, p=0.0045, 130,000, 80,000). The rest are Lindsey scorecard rows (0.522 [0.514, 0.529], 0.568 [0.547, 0.589], 0.517, 0.506 …). All of these were removed on purpose.
- Numbers only in the new deck are 300 (render DPI) and coordinate pairs. **No reported number changed.**

I also checked these numbers directly against reports/README.md "Final tournament" and found them correct: half 0.550 [0.543, 0.557] and 0.581 [0.562, 0.602]; half_exploit 0.554 and 0.586; WP possession 0.539 and 0.584; EPA possession 0.531/+1.10 and 0.546/+1.36; EPA one-snap 0.527/+0.89 and 0.517/+0.91; WP possession +1.08 and +0.49; EPA possession vs half Q4 0.474 [0.453, 0.493] and +1.08 pts; MCTS 0.475, 0.440, 0.420, 0.388; MCTS-EPA 0.507, 0.527, 0.465, 0.435; half_exploit vs half 0.501 [0.493, 0.509] and 0.471 [0.450, 0.491]; possession vs half Q4 0.496 [0.479, 0.513]; 22,720 games; 512 simulations at depth 80; MCTS on 60 scenarios × 2 reps; 127k × 121; 182 tables and about 4 CPU-hours. I also checked every vs-half tie/loss label on slide 17 against its CI.

## Coach definitions on slide 11, checked against the code

- **empirical, WP possession, half, half_exploit, no Prevent, rl:** these match the README "AI coaches" section and the improvement section. The notes' "kneel-out floor" for WP possession matches README line 38. "No floor" for EPA matches epa.py and the README.
- **MCTS, rollouts:** "rollouts, then the leaf" matches mcts.py:99 ("New nodes use a simple rollout policy, depth cutoffs use the existing leaf"). Exp3 for this coach and UCB for MCTS-EPA match mcts.py:3 and :51.
- **EPA coaches: see must-fix 1.**

## Must fix

1. **Slide 11, "End of horizon" says "none" for the three EPA coaches. Those coaches do have a terminal value.**
   - **Problem:** The EPA one-snap, EPA possession and MCTS-EPA rows read "none (expected points)" or "none (margin + expected points)". The README says otherwise. One-snap EPA scores the matrix game "by EP at the next snap, like Lindsey's frontier" (README line 182). The possession version's value at the end of the possession is the EP there (line 183). MCTS-EPA "expands one node and scores it with margin + EP" (line 208).
   - **Why it matters:** These coaches swap the WP leaf for an EP leaf. They do not drop the leaf. "None" invites the question "then how does one-snap value the next state?"
   - **Fix:** For the three EPA rows, write "expected points" and "margin + expected points", without "none". Also check that "none" for empirical still reads correctly once the EPA rows change.

## Nice to have (do not block)

- **Slide numbers run into yard numbers.** Because they share a color, the page number merges with the yard digits on slides 4, 6, 11 ("11" over the "4" of 40), 16 ("16" over the "0" of 20) and 18. Possible fixes: keep yard numbers out of the bottom-right 1.2 in, or put a slightly brighter or darker plate under the number.
- **Yard numbers peek out from under cards** on slides 5, 7, 8, 11, 17, 21, 22 and 24. You see half digits, such as "1 0" cut at the left edge of slide 5 and "2 0" behind the card on slide 22. That reads a little busy against the "calmer" request. A cheap fix is to set the yard-number baseline below the lowest card, or skip a number when a card covers more than 50% of it.
- **Slide 18 subtitle wraps to two lines.** Possible fix: "half edged WP possession in a separate Q4 sample." Move the "offense mixes seldom differ" clause to the notes.
- **Slide 21 caption** wraps onto an orphan "yards." Shorten it to "Prevent: 0.83% of training snaps. Q4 labels need a lead, 25+ yards."
- **Slide 10 notes:** "Solving every margin needed 182 of these tables." The README defines 182 as 2 coaches × margins × kickoff receiver, and since Lindsey's removal one of those two coaches is no longer named. Suggest: "Two table coaches across every margin needed 182 tables, about 4 CPU-hours."
- **Slide 17 notes:** the 22,720-game total includes the Lindsey coach's games, which no longer appear on the slide. This is accurate as the tournament total, so leave it, but know where the count comes from if asked.
- **Slide size:** presentation.xml has `type="screen4x3"` with 16:9 cx/cy. PowerPoint uses cx/cy, so it displays correctly, but the Slide Size dialog may say 4:3. Cosmetic only.
- **Mono font:** the build sets Courier New, which is thinner in PowerPoint than the LibreOffice render. `half_exploit` in the slide 11 column 1 still fits (about 1.6 in of a 2.3 in column). Before you present, flip through once in PowerPoint itself.

## Style rules, checked mechanically

- No em-dashes, `---` or semicolons in slide text or notes. grep found no `--` outside number ranges.
- Every title is one line and at most 6 words.
- There are no big-number slides. Slide 23's three-row takeaway table is a summary, not a hero number.
- The poster look holds: dark-green title bars, white cards, blue/orange/green accents and a field background.
- The notes add explanation without filler.
