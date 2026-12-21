# Council round 3: Opus review (head 4e45888)

I rendered all 25 pages to /tmp/council-opus3/ with PyMuPDF and looked at every one. F19, F20 and F22 I also checked at 160 dpi. I read main.tex in full along with r2-opus.md and r2-response.md, and I checked numbers against the final tournament `table.md` on origin/main, rl.md, improvement.md, insights.md, `reports/insights/summary.json` on origin/main, modeling.md and baseball-and-transfer.md.

| Dimension | Score /10 |
|---|---|
| A. Accuracy | 9 |
| B. Presentation quality | 9 |
| C. Anti-slop (incl. hard style rules) | 9 |
| **Overall** | **9** |

**Verdict: ready to present.** There is one small new must-fix (F22 caption, about 2 minutes). It is a clarity and layout issue, not a wrong number. The deck would still be presentable without it.

## Hard style rules (checked mechanically)
- Em-dashes: none (`—` and `---` grep count 0). Every `--` in main.tex is a numeric range (2021--25, 2022--23, 53--76, 2--4, 2022--25) or a TikZ path. **Pass.**
- Semicolons: only TikZ statement terminators. None in slide text or `\note{}`. **Pass.**
- Big-number slides: none. F24's "+5 to +8 pp" is a row label in a three-row table. **Pass.**
- Titles: all fit on one line, 2–6 words. The longest are "Deep passes trade sacks for gains" and "The clock multiplies football states". **Pass.**
- Poster echo: dark-green title bars, white cards and green-header cards, blue/orange/green accents and a pale field background, consistent on every page. **Pass.**
- `\PENDING`: 0.

## Round-2 must-fixes: status
1. **F20 mixed runs: resolved.** The strip shows only the three "X vs `half`" rows, each tagged "final tournament" or "separate run". The +0.8 pp [+0.4, +1.2] has its own fine-print label ("separate paired run, all 2024 scenarios × 12 reps"). The 0.542/0.574 vs 0.550/0.581 draw difference is explained in the note.
2. **F8 overclaim: resolved.** The title is now "Defense labels add little". The take line flags that pass-depth labels use play outcomes, and the note says the result is about the inferred labels, not about defense calls themselves.

My round-2 nice-to-haves are also done: `half` is now first on F18 as "reference", F14/F17/F18 use the same coach names, the weak F14 row is muted, the F14 take no longer repeats the title, F24 has a specific title ("Model the late clock"), the F20 RL wording is fixed, and F12 has more row spacing. I'm not re-raising "+0.3 to +0.8 pp" (skipped with a reason) or the imported-figure font sizes (skipped).

## Must fix

1. **F22: the bold orange caption under the Prevent chart has no subject, takes three lines, and pushes the card into the yard-number band.**
   - What I saw: the caption reads "0.83% of training snaps by weight. Q4 labels require a defensive lead and 25+ yards to goal." Read cold, "0.83% of training snaps" doesn't say *what* is 0.83%. It is also the most prominent text on the slide, yet it's a caveat.
   - Evidence: at 160 dpi it wraps to three lines and "goal." sits alone on the last line. The left card ends at about y = 238 pt, which overlaps the yard numbers (y = 225–253 pt). This is the only slide where a card covers the yard numbers.
   - Fix: change it to `\fine{Prevent is 0.83\% of training snaps by weight. NFL Q4 label: defense leads, 25+ yards to goal.}`, or keep the orange but drop `\bfseries` and use `\scriptsize`. Either way it should fit in two lines and clear the yard numbers. The 0.83% (579 of 69,545) and the label rule both check out against summary.json and the F22 note.

## Nice to have
- **F20 take: "Small gains against NFL habits."** The plural overstates the evidence. Only `half_exploit` has a measured gain against the fitted NFL policy, and the slide shows no vs-empirical numbers for no-Prevent or RL. Suggest: "A small Q2 gain against NFL habits. None beat `half` head to head."
- **F19 right card: the CI wraps mid-bracket** ("[0.501, / 0.512]"). Put `\\` before the bracket so the interval sits on one line.
- **F20 note: "Six margins from 0.02 down to 0 all tie half."** rl.md has six *runs* but five distinct margins (0.005 appears twice). Suggest: "Six runs, margins 0.02 down to 0, all tie half."
- **F17 "points" is football points, while F20/F22/F24 use WP points or pp.** The note says "net points per half", but the column header doesn't. "net pts" or "game points" would prevent a mix-up if someone reads F17 right after F22.

## Presentation
- The story order matches the brief and is unchanged from round 2. It was already approved, so I have no structural comments.
- F20 is now much lighter: three strip rows and three one-line results. F18 reads cleanly, with the reference row on top and the tie/loss column easy to scan.
- Small text on F14/F16/F18/F20 and the contrast fixes read well at 160 dpi.

## Anti-slop
- No filler, emoji, gradients or bullet walls. Takeaway lines are concrete. The new titles ("Defense calls are mostly inferred", "Sparse matchups share information", "Deep passes trade sacks for gains") all state a claim.
- F22's bold three-line orange caption is the one place where styling outweighs the content (must-fix 1).

## Numbers spot-checked (36, all match)
- Final tournament `table.md`: `half` 0.550 [0.543, 0.557] / 0.581 [0.562, 0.602]. `half_exploit` 0.554 / 0.586, vs `half` 0.501 [0.493, 0.509] (tie) / 0.471 [0.450, 0.491] (loss). Possession 0.539 / 0.584, vs `half` 0.491 [0.484, 0.498] (loss) / 0.496 [0.479, 0.513] (tie). Lindsey 0.522 / 0.568, vs `half` 0.477 / 0.472 [0.453, 0.491] (loss). EPA possession 0.531 +1.10 / 0.546 +1.36, vs `half` Q2 0.493 [0.486, 0.499] (loss), Q4 0.474 [0.453, 0.493] +1.08. EPA one-snap 0.527 +0.89 / 0.517 +0.91, vs `half` 0.490 [0.481, 0.499] / 0.452. MCTS 0.475 / 0.440, vs `half` 0.420 / 0.388 [0.344, 0.433]. MCTS-EPA 0.507 / 0.527, vs `half` 0.465 / 0.435 [0.390, 0.481]. `half` +1.39 pt in Q2 (F17 note). Every tie/loss mark on F18 matches its CI.
- improvement.md: no Prevent 0.502 [0.496, 0.509] / 0.494 [0.478, 0.508] (100×4, ytg ≤ 20). Exploit +0.008 [+0.004, +0.012], Q4 +0.011 [−0.000, +0.023].
- rl.md: margin 0.01, 0.500 [0.500, 0.501] / 0.501 [0.496, 0.505], overrides 1%/6%. 437k games, 264,170 samples. Margin 0: Q4 0.496 [0.489, 0.503]. 3.3-pt bias, 3% MSE.
- summary.json (own 25 vs Prevent): screen/short/deep yards 6.24/6.41/6.65, first down or TD 24/27/30%, 20+ 6.3/5.6/16.1%, sack 0.1/0.8/15.4%, turnover 2.0/3.4/4.6%, incomplete 19/36/35%. Screen-vs-Prevent band-4 cell = 13. Prevent mass 579 of 69,545, 14 empty cells.
- insights.md: 59.6/68.1 vs 3.2/5.6, +0.15/+0.35, 77% vs 21%, 26.4% vs 3.8%, 88.0% vs 31.3%, drill short-short-deep from 1:00 (down 3) and from 1:30 (down 7), +8.33 vs −9.41.
- modeling.md: 172,696 snaps, 1,424 games. Log scores −2.6133/−2.3208/−2.3165 and −2.6051/−2.3463/−2.3412, which give defense gains +0.004/+0.005. CRPS 2.92 vs 6.08 s. 53–76% recovery. 8,261 punts.
- baseball-and-transfer.md: 127k states × 121 s, 182 tables, about 4 CPU-hours. Baseball 0.533 (p=.020), 0.483 (p=.148), 0.563, 0.571, 643–637 (50.2%, p=.44), 52.7% of 2,296 games (p=.0045).
