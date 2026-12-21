# Council review, Round Day-2 (Opus), PR #31 head 959337d

I reviewed both decks. The PPTX renders in /tmp/eoh-pptx-render are byte-identical to the worktree main.pptx (`cmp`). I looked at all 25 PPTX pages and all 25 Beamer pages. I extracted the speaker notes read-only with python-pptx. The bar for accuracy is pr28/29/30-review.md and their rechecks.

| Dimension | Score |
| --- | ---: |
| A. Accuracy | 9 / 10 |
| B. Presentation quality | 9 / 10 |
| C. Anti-slop / style rules | 9.5 / 10 |
| **Overall** | **9 / 10** |

**Verdict: ready to present after the two one-line must-fixes below.** Each is a wording change and changes no numbers.

## Must fix

1. **Slide 24, row 3: "smaller real WP change".** Change "real" to "nflverse". PR28 review must-fix 2 asked for "nflverse WP change" in the talk. "Real" suggests actual win outcomes, and the outcome is a WP model, as the slide 23 notes themselves say. Slides 23 and 24 should use the same term.
   Suggested fix: "**0.47** smaller nflverse WP change per point of regret, mostly from 4th-down and clock calls." Apply it in build_pptx.py and main.tex.
2. **Slide 17, footnote: "Small: a 0.6-point score loss, no points difference."** In one sentence, "point" means two different things: 0.6 pp of score, then net game points. Read aloud, it sounds self-contradictory. Slide 16 and the notes use "points" for game points.
   Suggested fix: "Small: 0.494, a score loss under 0.01, no points difference." Another option is "a 0.6 pp score loss". The number itself is correct: 0.49369 [0.48953, 0.49757] and −0.008 [−0.053, +0.036] points, from LR table.md.

## Nice to have (short)

- **Slide 23 notes: say which seasons were in-sample.** The slide says "2021 to 2025", but the kernel was fit on 2022–23 and the leaf on 2021–24 (RG README, manifest). Someone will ask "isn't this in-sample?". RG has the answer: 2025 only, all calls, gives −0.49 [−0.72, −0.26], with the run/pass caveat. One sentence in the notes covers it.
- **Slide 23/24, "clock calls".** The only scored clock calls are kneels and spikes, and kneels carry 5.4% of the covariance. The signal is really "mostly 4th-down decisions" (50%), or "4th-down and non-run/pass calls" (54.5%). The wording is allowed by the brief and the RG README ("largely from 4th-down and clock decisions"), so this is optional. Consider adding the kneel 5.4% figure to the notes in case someone asks.
- **Slide 19 notes: "Its net points are borderline in both quarters, about −0.05 to −0.08."** That is true for Q4: −0.047 [−0.093, −0.001], with a borderline upper bound. Q2 is −0.076 [−0.134, −0.012], a clear (if small) points loss. Suggested: "a small Q2 points loss, −0.08, and a borderline Q4 one, −0.05."
- **Slide 24, row 1: "+4 to +8 pp … Holds in 16 posterior kernel draws."** The per-draw means are Q2 0.547–0.554 and Q4 0.574–0.594 (+4.7 to +9.4 pp, on the 100-scenario FT draw), so the magnitude doesn't match the LR range exactly. What holds is the *edge*. Suggested: "The edge holds in all 16 posterior kernel draws." The slide 17 footer already says it this way.
- **Slide 21, take line.** "It is worth little" repeats the title. You could drop that sentence and let the value card carry it, which leaves one short take line.
- **Slide 23 notes, last sentence: "carries signal outside its own model".** The PR28 recheck allows "an association carrying game-management signal against the nflverse proxy". "Against nflverse's WP model" is more exact than "outside its own model", because both metrics share state inputs.
- **Slide 19 layout.** The white card has about 1/4 empty space below the text, in both decks. Optional: shrink the card or enlarge the strip.

## What I checked (numbers against source; all match)

LR `table.md`:
- `half` vs emp: 0.543 [0.540, 0.546] and 0.580 [0.570, 0.591]. That gives "4 to 8 points", and Q2 net +1.18.
- possession vs emp: 0.537 [0.535, 0.539] / 0.576 [0.566, 0.586], net +1.04 / +0.43.
- EPA possession: 0.530 / +1.05 and 0.540 / +1.34.
- `half_exploit` vs emp: 0.548 / 0.582. `half_exploit` vs `half`: 0.498 [0.496, 0.500] tie and 0.498 [0.493, 0.503] tie.
- possession vs `half`: Q2 0.489 loss. Q4 0.494 [0.490, 0.498], with points −0.01 [−0.05, +0.04].
- no Prevent vs `half`: 0.496 [0.494, 0.498] loss, then 0.498 [0.493, 0.502] tie. Q2 points −0.12. vs emp: 0.545 / 0.575.
- `rl` vs `half`: 0.500 [0.500, 0.500] (0.49988 [0.49972, 0.50002]) and 0.498 [0.496, 0.501].
- Size: 433 = 240 + 193 starts. 207,840 games.

KU README and summary:
- Posterior-averaged score: 0.550 [0.543, 0.556] / 0.584 [0.564, 0.605]. CIs above 0.5 in 16 of 16 draws.
- Prevent share across draws: 16.5–90.6% and 12.5–89.0%. With the fitted kernel: 59.6% / 68.1%. NFL labels: 3.1–3.4% and 5.5–5.9%, shown as "3 to 6%".
- Prevent value: fitted +0.15 / +0.35. Maximum over draws: 0.38 / 1.00.
- Other figures: 0.83% of training snaps, selection check ≤1.24 pp, Spearman 0.94 / 0.89 ("draws that call Prevent more…"). Oracle wording: "no average gain detected".
- The 16 dot positions in the slide 21 figure match the per-draw table.

RG README and summary:
- 20,521 snaps and 1,288 games. Slope 0.47 [0.32, 0.62] (−0.474 [−0.623, −0.325]).
- 4th downs: 11.3% of snaps, 50.0% of covariance. Explicit labels, run/pass: −0.075 [−0.227, +0.077].
- Q4 paired: 54.1% [49.6, 58.4] of 492, p = 0.08.
- All 7 figure bins match `figure_bins`: 0, −0.25, −0.65, −0.68, −0.85, −1.44, −4.24 [−5.68, −2.80].

Brief's key limits:
- All four hold.
- Possession Q4 is a small score loss with no points difference (slide 17).
- `half_exploit` no longer loses Q4 (slides 17, 19 and 24, and the notes call 0.471 "an unlucky draw").
- Prevent share is not presented as robust (slide 21 shows the range, and "fitted" is labelled).
- Real games: association only. The notes reject both the one-for-one benchmark and "wins more games", and say run/pass is weak.

## Parity, style, flow

- **Two decks.** For every page I compared the numbers in the PPTX→PDF text with the Beamer PDF text. There are no PPTX-only numbers. The Beamer-only numbers are text inside vector figures (axis ticks, bars), which are images in the PPTX. Titles, take lines, cards and run labels match slide for slide, 25 pages each.
- **Style scan.** I scanned PPTX slide text and notes for em dashes, en dashes, semicolons, " -- " and "Lindsey": 0 hits. Titles are all ≤ 6 words and fit on one line. There are no big-number slides. Poster styling is consistent, and the backgrounds pan down the field (yard numbers run 10→50→10 across slides 2–25).
- **Flow.** Model → why baseball's method doesn't carry over → coaches → failures → `half` → insights (20–22) → real-game check (23) → close (24). The real-game slide closes the baseball parallel, because the notes tie it to the SSAC validation, and it leads naturally into "what's next". The run labels (large / both / final) on slides 13, 15, 16, 17 and 19 make clear which numbers come from which run. Story and pacing look fine for 20–25 minutes.
