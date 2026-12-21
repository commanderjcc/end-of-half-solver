# Council round 4 · Sol

**Not ready at `4dcb3ef`.** Three round-3 must-fixes are resolved. The score-strip fix still needs one local change on F20.

| Dimension | Score |
| --- | ---: |
| Accuracy | 9.5/10 |
| Presentation quality | 9.0/10 |
| Anti-slop | 9.4/10 |
| **Overall** | **9.3/10** |

## Remaining must-fix

- **F20 · Give the RL confidence limits in the speaker notes.** At slide scale the blue marker merges with the caps in both quarters. In Q2 the cap centers are 0.27 PDF points apart and each stroke is 1.2 points wide, so the two ends merge even when magnified. The notes give only the point estimates for the displayed run. Add the 95% CIs at margin 0.01, Q2 [0.500, 0.501] and Q4 [0.496, 0.505], beside the existing estimates. [Enlarged render](/tmp/council-sol4/f20-crop.png) · [Speaker notes](/home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.tex:642) · [RL results](/home/t3vm/eoh-deck-notes/rl.md:33)

## Verified

- **F14.** The earlier possession-versus-Lindsey row now says it used the same starting scenarios. The two scenario CSVs match byte for byte. The Q2 interval caps are visible.
- **F20.** The projected line assigns the change to the variant. The notes correctly distinguish its three-call planning tables from baseline `half`'s four available calls. The No Prevent and exploit intervals have visible caps.
- **F22.** The notes give +0.15 and +0.35 WP points and say the effect varies by state. The revised 0.83% caption names Prevent and clears the yard numbers.
- **Regression check.** I rendered and inspected all six visually changed pages, F14, F16, F17, F18, F20 and F22. These include every score strip. The F16 truncation arrow remains legible, the F18 marks fit their rows, and the F17 headers fit the table. I found no new problems or hard style violations in the edits. The other 19 pages render identically to round 3 at 100 dpi.
