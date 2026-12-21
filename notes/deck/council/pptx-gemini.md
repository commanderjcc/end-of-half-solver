# Council Review Round PPTX — Gemini

Reviewed `/home/t3vm/.t3/worktrees/end-of-half-solver/t3-a0fa3aba-db0318205d939f75/presentation/main.pptx` (24 slides, PR #24 head `d61e305`) against all 24 LibreOffice renders (`/tmp/deck-pptx-render/page-01..24.png`), `pptx/build_pptx.py`, `pptx/graphics.tex`, `SOURCES.md`, `origin/main:presentation/main.tex`, `origin/main:reports/README.md`, `src/end_of_half/{coaches,possession,epa,mcts,rl}.py`, and `reports/tournament-final/table.md`.

| Dimension | Score | Notes |
|---|---:|---|
| A. Accuracy | 9.5/10 | All numbers match `origin/main:presentation/main.tex`; coach glossary matches code except one 1-line note math slip (`182` vs `91` tables on Slide 10). |
| B. Presentation quality | 9.5/10 | Crisp LibreOffice renders across all 24 pages; darker panning field (`#203D24`/`#4C7351`), midfield logo title, and Slide 11 glossary read cleanly. |
| C. Anti-slop | 10/10 | Zero em-dashes, non-numeric en-dashes, semicolons, `PENDING` boxes, or Lindsey references; all titles 3–6 words on one line. |
| **Overall** | **9.5/10** | **Ready to present** (with one quick speaker-note fix on Slide 10 if time permits). |

## Round PPTX request & baseline verification

- **Title slide (Slide 1, `page-01.png`):** Title `"The Last Two Minutes"` sits inside the dark-green midfield oval like a team logo; no GitHub link, no white box, no hash marks.
- **Swaps, cuts & Lindsey removal:** Baseball idea (Slide 2) and end-of-half setup (Slide 3) are swapped; `"Too big to solve..."` line, `"Baseball's AI World Series"`, and `"The late clock runs long"` are cut (late-clock caveat retained in Slide 8 notes). Regex scan of all 24 slides and notes finds zero `lindsey` matches; Slide 13 and Slide 17 drop Lindsey rows cleanly.
- **Kernel diagram (Slide 6, `page-06.png`):** `"mechanism"` renamed to **`result`**.
- **Coach glossary (Slide 11, `page-11.png`):** Verified all 10 rows against `coaches.py`, `possession.py`, `epa.py`, `mcts.py`, `rl.py`, and `reports/README.md`. Display names match Slides 13–19 verbatim.
- **Backgrounds:** Dark zoomed field (`#203D24`/`#223F26`/`#16301A`) pans smoothly from own 10 (Slide 2) to the far end zone (Slide 23); yard lines, yard numbers, and slide numbers share `#4C7351`.
- **Numbers vs `origin/main:presentation/main.tex`:** Verified unchanged across all slides, tables, strip plots, and speaker notes (Title `+5 to +8 pp` / `0.550` / `0.581`; Slide 7 log scores; Slide 8 `2.92 s` / `6.08 s`; Slide 13–19 tournament strips & CIs; Slide 20–24 insights).

## Must fix

1. **Slide 10 notes — table count after Lindsey removal (`build_pptx.py:657-658`)**
   - **Problem:** `NOTES[10]` reads `"Solving every margin needed 182 of these tables, about 4 CPU-hours."` Previously (`main.tex:431`), `"182"` explicitly referred to `"The possession and Lindsey setup"` (2 coaches × [33 Q4 margins + 2×29 Q2 margin/receives pairs] = 2 × 91 = 182 in `reports/README.md:40`). For a single coach across every margin, there are **91** tables, not 182.
   - **Fix:** Change `NOTES[10]` to `"Solving every margin takes 91 of these tables (182 across two table setups, about 4 CPU-hours)."`

## Nice to have

- **Slide 11 (`End of horizon` column, `build_pptx.py:412-415`):** `EPA possession` and `EPA one-snap` say `none (expected points)` while `MCTS-EPA` says `none (margin + expected points)`. In `epa.py`, all three use `EPALeaf` (`margin + EP`) and `EPAContinuation`; aligning all three to `none (margin + expected points)` avoids implying a difference.
- **Slide 11 card centering (`build_pptx.py:406`):** `card(s, 0.45, 1.15, 12.2, 5.75)` leaves `0.45"` on the left vs `0.68"` on the right; matching `x=0.6, w=12.1` centers it with the rest of the deck.
- **Slide 3 alignment (`build_pptx.py:330`, `page-03.png`):** `"or kneel, spike, FG, punt"` is padded with proportional spaces and sits slightly right of `"run"`.
- **Slide 17 notes & `SOURCES.md:18`:** `NOTES[17]` cites `"22,720 games"` while Slide 17 plots 7 coaches (total includes `empirical` and cut `lindsey`); `SOURCES.md:18` still mentions `"9 coaches"` for Slide 1 notes. Both are harmless for the talk.
