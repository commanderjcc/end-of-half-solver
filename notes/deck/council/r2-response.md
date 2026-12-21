# Council round 2: response

The branch was rebased onto origin/main (60c28f0, PR #21 merged). SOURCES.md now cites `reports/tournament-final/` on main. I checked each finding against its source before editing. The deck was rebuilt with `build.sh render`, and I inspected all 25 page images. Mechanical checks: no em dashes, `---` or dash `--`, and every en dash in the PDF text is a numeric range. No semicolons appear in slide text or notes (TikZ terminators only). No big-number slides. All titles are 6 words or fewer and fit on one line.

## Must fix

| Finding | Status |
|---|---|
| F8 overclaims (Sol 1, Opus 2) | Fixed. Title is "Defense labels add little". The take line is now "Offense calls carry the signal, but pass-depth labels use play outcomes." The table row reads "+ defense label". The notes say the gain measures inferred labels and is not proof that defense calls don't matter. |
| F20 mixed runs, 0.542/0.574 vs 0.550/0.581, "PR 20"/"RL eval" tags (Opus 1, Sol 2/8, Gemini nice) | Fixed. The strip has three rows: `half_exploit` vs `half` (final tournament), no Prevent vs `half` and RL vs `half` (each tagged "separate run"). There is one result line each for Exploit, No Prevent and RL. RL reads "one offensive RL update showed no head-to-head gain". The +0.8 pp [+0.4, +1.2] carries a small-text label as a separate paired run (all 2024 × 12). The PR #20 `half` 0.542/0.574, the shrunk-Prevent rows and the ensemble details moved to notes, with the draw difference explained. I removed the note's inference that the planner's shortcuts cost little. |
| F22 dropped scope (Sol 3, Gemini nice) | Fixed. The slide shows "Matched 2025 scrimmage states: Q2 n=2,017, Q4 n=1,128" and "Average value to the starting defense, both teams allowed Prevent". The orange slogan is replaced by "0.83% of training snaps by weight. Q4 labels require a defensive lead and 25+ yards to goal." Checked against summary.json (`n_half_scrimmage` 2017/1128, `prevent_mass` 579 of 69,545 = 0.83%), insights.md and football-mdp `docs/prevent-definition.md` (Q4 offense trailing, 25+ yards). The notes keep "Near-indifferent, not advice", the 35-yard Q2 rule, the tie-break and per-state variation ("an average, not a ceiling"). |
| F12 state comparison (Sol 4) | Fixed. Title is "The clock multiplies football states", and the table says "running-clock dead balls". The notes say 127k is per possession table and that the baseball paper gives no comparable count. Table row spacing is also increased (Opus nice). |
| F19 two samples (Sol 5) | Fixed. The left card is "Offense mix differs, 2024 draw". The right card is "Either side differs at first snap", with "`half` vs possession: 0.507" and "Separate sample: ..." in the fine print. Take: "In a separate Q4 sample, `half` edged possession." |
| F1/F18/F24 benchmark claims (Sol 6) | Fixed. F18 is titled "`half` holds up head to head", with the take "No tested coach clearly beats `half`." F18 notes add that possession's Q4 0.584 exceeds `half`'s 0.581 and that `half_exploit` has the highest means. F1 notes give the headline as the "no tested coach clearly beats" claim, and the F1 and F18 notes name the MCTS 60 × 2 exception. F24 labels +0.8 pp as the separate paired run and the loss as the Q4 head to head with `half`. The "big gain" note line is replaced by the measured benchmark. F14 notes define the 95% CI once as scenario-bootstrap intervals conditional on the fitted model. |
| F24 generic close (Sol 7, Gemini 3, Opus nice) | Fixed. Title is "Model the late clock". The last card says "Next: a clock-aware kernel" and cites the 2–4 pp late-incompletion miss. Posterior draws and real-game validation moved to notes. Rows: "No tested coach clearly beats it" and "no clear gain from dropping Prevent or from one RL update". |
| F4 table overflow (Sol 8, Gemini 1) | Fixed. Column widths are 0.62/0.34, `\tabcolsep` is 4pt, and the row now reads "MCTS (rollouts)". |
| F7 TD box overflow (Sol 8, Gemini 2) | Fixed. Box width is 3.45 cm and gaps are 0.4 cm. |
| F14 Q4 values outside card (Sol 8) | Fixed. The strip is narrower (x=0.78). F20 was also narrowed so its run tags stay inside the card. |
| Low-contrast small text (Sol 9) | Fixed. `grey` changed to #6B7075 (5.0:1). Small orange text and the white-on-orange drill cells use `kerntxt` #BB5300 (4.8:1). Strip labels and values use 88% of the row colour. `make_figures.py` uses #5F6265 and #BB5300 for small figure text, and both generated figures were redrawn (colour only, no new analysis). |
| Topic titles "Data", "Yardage model", "Passing against Prevent" (Sol 8, Gemini 3) | Fixed. New titles: "Defense calls are mostly inferred", "Sparse matchups share information", "Deep passes trade sacks for gains". |
| F11 "Shapley–Snow" (Sol 9) | Fixed. Now "Shapley and Snow support". |
| Timeout pairs as ranges, F15/F21/F25 (Sol 9) | Fixed. F15 reads "2 timeouts each" and F21/F25 read "offense 2, defense 3 timeouts". I confirmed the order from `snap_decision(..., own=2, opp=3)` in `scripts/insights.py`. |
| Move the attempts slide before the final summary (Sol 7) | Skipped. Round 1 deliberately introduced `half` before the attempts to beat it, and that order stays. |

## Nice to have

| Finding | Status |
|---|---|
| F18 row order, `half` as reference (Opus) | Fixed. `half` is on top, labelled "reference", followed by `half_exploit` and the rest. |
| Coach names F17 vs F18 (Opus) | Fixed. F14 and F18 now use the F17 names: WP possession, EPA possession, EPA one-snap, Lindsey, MCTS-EPA, MCTS, rollouts. SOURCES.md maps them to code names. |
| F18 "tie" in green (Gemini) | Fixed. "tie" is now ink. |
| F14 weakest row in orange, take duplicates title (Opus) | Fixed. That row is muted grey, and the take is now "A whole possession adds a Q2 edge. Q4 is unresolved." |
| "+0.3 to +0.8 pp" on F24 (Opus) | Skipped. The deck keeps +0.8 pp, labelled as the separate paired run, and the exploit edge in the final draw is in the F20 notes. |
| F9/F10 wording, F16 spacing, imported figure font sizes (Sol, Opus) | Skipped. These are optional, and the figures come from football-mdp unchanged. |

head 4e4588842c1eb43974e620e45484537bf6201f71, PDF /home/t3vm/.t3/worktrees/end-of-half-solver/t3-b6e37bf5-aac6bfab84f1ff0e/presentation/main.pdf
