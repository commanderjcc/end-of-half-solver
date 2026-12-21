# Council brief: end-of-half-solver presentation (read-only review)

You are one of three independent reviewers (different model providers). Do NOT edit any files, commit, push, or comment on GitHub. Write your review only to the file path given in your task, and return a short summary.

## What is being reviewed
A semi-informal ~20–25 min research talk (LaTeX Beamer), presented 11:00 MST 2026-12-10.
- Source: /home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/ (main.tex, figures/, SOURCES.md, build.sh)
- Built PDF: same dir, main.pdf. Page renders: run nothing that writes into that directory; to look at pages, render to /tmp/council-<yourname>/ e.g. `pdftoppm -r 80 -png main.pdf /tmp/council-<yourname>/p` (or `uvx --from pymupdf python ...`). Look at every page image.
- PR: https://github.com/commanderjcc/end-of-half-solver/pull/18 (draft)
- Red \PENDING{...} boxes are intentional placeholders for results still computing (final tournament, RL attempt). Don't penalize their existence; do flag if surrounding claims would be wrong for plausible outcomes.

## Required story (the user's brief)
1. Problem statement.
2. Reference to Tristan Mott, Will Melville and David Grimsman's matchup model + extensive-form game idea for baseball (Melville, Mott, Archibald/Grimsman, SSAC 2025; Mott et al. arXiv 2511.17733).
3. Overview of the modeling half from commanderjcc/football-mdp: dataset, imputation methods, hierarchical Bayesian ANOVA, side models for kicks etc., accuracy/calibration results.
4. Why the baseball extensive-form game couldn't be copied.
5. The failed / less successful ideas, ending on the model that played most optimally.
6. Insights from that best model, especially about prevent defense and passing efficiency.

## Evidence to check claims against
- /home/t3vm/eoh-deck-notes/: modeling.md, baseball-and-transfer.md, insights.md, improvement.md, (final-tournament.md when present), papers/*.pdf (both baseball papers + presenter's football-mdp poster)
- Repo main (git -C /home/t3vm/end-of-half-solver show origin/main:reports/README.md), PR descriptions via `gh pr view N --repo commanderjcc/end-of-half-solver` (#12 MCTS, #13 half, #14 EPA, #17 MCTS-EPA, #19 insights, #20 beat-half), and football-mdp repo (gh, read-only).

## Review dimensions (score each /10, plus overall /10)
A. **Accuracy**: every number, name, and claim traceable and correct; no overclaiming (CIs, ties, model caveats like Prevent support). Spot-check at least 15 numbers against sources and list which you checked.
B. **Presentation quality**: story flow matches the brief, one idea per slide, legibility at projector size, figure quality, pacing for 20–25 min.
C. **Anti-slop**: apply /home/t3vm/eoh-deck-notes/tooling-and-style.md "Anti-slop checklist" and https://github.com/jhuse25/anti-slop-design-skills (clone to /tmp if needed). Flag filler phrases, generic titles, decorative junk, bullet walls, inconsistent styling, AI-sounding wording.

## Output format
Markdown: scores table; then findings ranked most-severe first, each with frame number, the problem, the evidence, and a concrete fix. Keep it ≤120 lines. Separate "must fix" from "nice to have". Fight scope creep: don't ask for new analyses.

## Presenter's hard style rules (added 00:15 after user feedback; check mechanically)
- No em-dashes (no `---`, `—`, or `--` used as a dash; `--` in number ranges is fine). No semicolons. No "big number" slides. Titles short (≈≤6 words, one line), minimal on-slide text, explanation in speaker notes.
- Design should echo the presenter's poster (papers/football-mdp-poster.pdf): dark-green title bars, white cards, blue/orange/green accents, subtle football-field background.
- Any violation is a must-fix under Anti-slop.

## Round 2 (00:35 MST 2026-12-10) — final deck, head 7e74cca
- No \PENDING placeholders remain. The deck was redesigned after round 1 (poster style) and filled with the final numbers.
- Round 1 reviews and responses: /home/t3vm/eoh-deck-notes/council/r1-*.md and r1-response.md. Check that round-1 must-fixes are resolved, and do not re-raise items already skipped with a stated reason unless you think they still matter.
- New sources: final tournament = /home/t3vm/eoh-deck-notes/final-tournament.md and /home/t3vm/.t3/worktrees/end-of-half-solver/t3-bf62af40-c0bd745efa43a30b/reports/tournament-final/ (PR #21). RL = /home/t3vm/eoh-deck-notes/rl.md (section "Final RL results").
- Give a score for each dimension and overall, and say plainly whether the deck is ready to present after your must-fix items.

## Round 3 (head 4e45888) — confirmation round
- Round 2 reviews and responses: council/r2-*.md and r2-response.md. Confirm your round-2 must-fixes are resolved. Raise only NEW must-fix problems (wrong numbers, overclaims, broken layout, style-rule violations). Do not re-open items skipped with a stated reason, and do not request restructuring or new analyses.
- Score each dimension and overall, and give a ready/not-ready verdict.

## Round PPTX (09:00 MST 2026-12-10), PR #24, head d61e305. THIS SUPERSEDES the paths above.
The presenter asked for edits and a conversion to PowerPoint, with speaker notes. Their exact requests:
- Title slide: title "The Last Two Minutes" placed at midfield like a team logo. No github link, no white box, no hash marks.
- Slides 2 and 3 swapped. The "AI manager too big to solve" line removed. "Baseball's AI World Series" slide cut. Every Lindsey reference removed.
- "mechanism" renamed to "result" (kernel diagram).
- "The late clock runs long" slide cut.
- A new slide that lists every solution concept/coach, so that names like half, empirical and WP/EPA possession are explained before the results.
- Backgrounds after the title slide: darker and calmer, zoomed in, panning down the field through the deck (10, 20, 30...). Yard lines and slide numbers the same color as the yard numbers.

Where to look:
- Source: /home/t3vm/.t3/worktrees/end-of-half-solver/t3-a0fa3aba-db0318205d939f75/presentation/ (main.pptx, pptx/build_pptx.py, SOURCES.md).
- Renders: /tmp/deck-pptx-render/page-01..24.png. These are LibreOffice renders, so fonts may differ slightly from PowerPoint.
- Speaker notes: extract them with `uv run --no-project --with python-pptx python` (read-only), then check them for accuracy and for the style rules.

What to do:
- Verify every request above is done.
- Verify the coach definitions on the new slide against the repo code and reports/README.md.
- Check that no number changed from the merged Beamer deck (origin/main:presentation/main.tex + SOURCES.md).
- Check the style rules.
- Raise only must-fix problems plus a short nice-to-have list. Give scores and a ready/not-ready verdict.

## Round Day-2 (PR #31, head 959337d), supersedes all paths above. Talk is now 09:00 MST 2026-12-11.
The deck (PPTX canonical, with a Beamer PDF mirror for phone preview) was council-approved yesterday (Round PPTX, merged in #24/#25). PR #31 folds in three new analyses that were merged today, each after an independent statistical review:
- Large confirmatory tournament: reports/tournament-large/ (PR #29). Review: council/pr29-review.md.
- Kernel uncertainty (16 posterior kernel draws): reports/kernel-uncertainty/ (PR #30). Reviews: council/pr30-review.md and pr30-recheck.md.
- Real-game validation: reports/real-game-validation/ (PR #28). Reviews: council/pr28-review.md and pr28-recheck.md.
The reviews state what wording each result supports. Use them as the accuracy bar. Key limits:
- WP possession Q4 vs half is a small score loss with no points difference.
- half_exploit no longer loses Q4.
- The Prevent share is NOT robust (12 to 91% across draws). Only "worth little" and "more than the NFL" are robust.
- Real games: an association with nflverse WP change, mostly from 4th-down and clock calls. Run/pass evidence is weak. No "wins more games" claim and no one-for-one benchmark.

Where to look:
- Source: /home/t3vm/.t3/worktrees/end-of-half-solver/t3-1149c6f9-4c29a373c6cb4bc8, presentation/ (build_pptx.py, main.pptx, main.tex, main.pdf, SOURCES.md).
- PPTX renders (LibreOffice): /tmp/eoh-pptx-render/page-*.png. Beamer renders: /tmp/eoh-beamer-render/page-*.png.
- Speaker notes: extract them read-only with python-pptx.
- The PR body lists every changed slide as old → new.

What to do:
- Check every changed number against its report and SOURCES.md.
- Check that the two decks match slide for slide.
- Apply the style rules.
- Check the story flow with the new real-game slide.
- Raise must-fix items plus a short nice-to-have list. Give scores and a ready/not-ready verdict.
