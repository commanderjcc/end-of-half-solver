# Where every number in the deck comes from

Frame numbers match the page numbers in `main.pdf` (redesign of 2026-12-10: the old headline frame 3 is folded into the title slide, so later frames moved up by one). Rows marked *(notes)* are numbers that now appear only in the `\note{}` speaker notes, not on the slide. Abbreviations:

- **R** = `reports/README.md` in this repo (main at 60c28f0).
- **PR #n** = description of `commanderjcc/end-of-half-solver` PR #n (`gh pr view n`).
- **M** = `/home/t3vm/eoh-deck-notes/modeling.md`, which cites football-mdp files. **P** = football-mdp poster (`/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf`).
- **B** = Melville, Mott, Archibald, Grimsman, SSAC 2025 (`papers/melville2025-extensive-baseball.pdf`). **MT** = Mott, Bradshaw, Grimsman, Archibald, arXiv:2511.17733 (`papers/mott2025-matchup-models.pdf`).
- **BT** = `/home/t3vm/eoh-deck-notes/baseball-and-transfer.md`.
- **FT** = final tournament, `reports/tournament-final/` (`table.md`, `summary.json`, `forest.png`, `README.md`) on main (merged in PR #21, 60c28f0): 2024 pool, seed 2026, paired seeds, same 100-scenario draw per quarter, 4 reps, both seats, max-to-go 20, all four defenses, 22,720 games. MCTS and MCTS-EPA play scenarios 0–59 / 100–159 of that draw, 2 reps, 512 simulations, depth 80. `half_exploit` (Stage 2) and its empirical opponent are fit on 2021–23. Prose: `/home/t3vm/eoh-deck-notes/final-tournament.md`.
- **RL** = `reports/rl/README.md` on branch `t3/reinforcement-learning-mdp-solver`; prose in `/home/t3vm/eoh-deck-notes/rl.md` (section "Final RL results"). Its own evaluation: 2024 held out, 150 scenarios per quarter, both seats, tables planned to max-to-go 10, not the FT draw.
- **I** = `reports/insights/summary.json` (PR #19); prose in `/home/t3vm/eoh-deck-notes/insights.md`. **IMP** = `/home/t3vm/eoh-deck-notes/improvement.md` and R "Trying to beat the half solver" (PR #20).

Figures copied from football-mdp come from `poster/figures/*.pdf` at football-mdp commit `8477d55` (2026-12-07). `figures/drill_q4_offense.pdf` and `figures/prevent_usage.pdf` are drawn in the poster palette by `figures/make_figures.py` from `reports/strategy_maps.json` and I (no solving; `uv run --no-project --with matplotlib python presentation/figures/make_figures.py`).

| Frame | Claim / number | Source |
|---|---|---|
| 2 | State, actions, tempo/timeout order, Q4 1/½/0 and Q2 halftime-WP payoff, ≤2:00 scenarios | R "The game", "Tournament" |
| 1 | Title slide: +5 to +8 pp; `half` vs empirical 0.550 [0.543, 0.557] (Q2), 0.581 [0.562, 0.602] (Q4); *(notes)* 9 coaches, same 100 scenarios, 4 reps, both seats, one seed | FT `table.md` row `half` |
| 1 | *(notes)* Empirical = observed calls, tempo, timeouts by situation; never spikes, goes for two or kicks onside | R "AI coaches" (Empirical row), R line 97 |
| 3 | Stochastic, zero-sum, perfect-information EFG; batter → pitcher → chance; matchup model at chance nodes | B §1–2, pp. 1–5 |
| 3 | Author orders: B = Melville, Mott, Archibald, Grimsman; MT = Mott, Bradshaw, Grimsman, Archibald | MT p. 1 and reference [10]; BT §1 |
| 3 | *(notes)* Better matchup model ≈ one extra win, postseason simulations scaled to 162 games (assumes otherwise optimal play) | MT abstract and §3.1; BT line 21 |
| 4 | Deep Lindsey 1,000 / 0.533 (p=.020); MCTS (rollouts) 1,000 / 0.483 (p=.148, failed to qualify); half game 130,000 / 0.563; pseudo-full 80,000 / 0.571 (reported p=.00, shown <.01); final 643–637 (50.2%, p=.44) | B Tables 1–2, §4; BT line 27 |
| 4 | Lindsey validation: 2,296 games, 52.7%, p = 0.0045 | B §3 |
| 5 | Transition pipeline (pre-snap foul → kernel → live foul → administration → clock) | P "Problem Statement" |
| 5 | *(notes)* Side models; 8,261 punts | M §4 table |
| 6 | Title "Defense calls are mostly inferred" (figure: defense calls are inferred for most snaps); 172,696 snaps, 1,424 games, 2021–25; label sources; fit 2022–23 / validate 2024 / test 2025 | M §1; P "Data"; figure `label_sources.pdf` |
| 6 | *(notes)* Offense: screen imputer, short/deep from latent first-read depth (retrospective timing); defense: three-class imputer, Prevent from late-half context + alignment | M §1–2 |
| 6 | *(notes)* Prevent film check 82% precision, 74% recall on 40 selected plays | M §2 |
| 7 | Title "Sparse matchups share information" (partial pooling); ANOVA formula, 4×4×7 factors, HalfNormal(1) spreads, 5 mechanisms, 17 gain bins on −99…+99, censored TD/safety tail; weighted log-likelihoods over 16 pairs, weight = offense × defense soft label; (notes) NUTS 4 × 1,000 draws, no divergences | M §3; P "Yardage Model"; football-mdp `docs/kernel.md` |
| 8 | Title "Defense labels add little": the gain measures inferred labels, attenuated per the recovery panel. Take line: pass-depth labels use realized depth (a play outcome). Log scores −2.6133/−2.3208/−2.3165 (2024) and −2.6051/−2.3463/−2.3412 (2025), rounded; defense gain 0.00427 / 0.00511; 34,242 / 33,873 snaps; offense gain optimistic (realized depth) | M §5 |
| 8 | Soft labels recover 53–76% of true defense effects | P "Identifiability"; M §2; figure `recovery_slopes.pdf` |
| 9 | Component calibration figure | `easy_scorecard.pdf` (P "Components") |
| 9 | Clock runoff CRPS 2.92 s vs 6.08 s for the 30 s placeholder, all 2025 running- and ready-restart snaps | football-mdp `reports/between-play-clock/results.md`; M §4. (Removed the 99.5% "next state" callout: a rules-engine match, deleted from the current poster, football-mdp b263a57.) |
| 10 | Last 2:00: 2–4 pp too few incompletions; Q2 OOB under-predicted | M §5; P "Calibration"; figure `end_of_half.pdf` |
| 11 | Simultaneous 4×4 snap game, Shapley and Snow support, kneel/spike/FG/punt rows unaffected by defense | R "The game", "AI coaches"; BT §2 |
| 12 | Title "The clock multiplies football states" (no baseball state count is compared; B §1 gives none); "running-clock dead balls" matches frame 2; 127k states per second × 121 s, per possession table; *(notes)* 182 tables ≈ 4 CPU-hours (possession/Lindsey setup); tie = ½, no overtime | R "AI coaches" |
| 13 | *(caps and penalties in notes)* Exact integration of categorical laws; 1-s grid; yards-to-go cap 20; margin caps ±16 / ±14; penalties simulated not planned | R "AI coaches", "Planning model vs simulator" |
| 14 | Take line "A whole possession adds a Q2 edge. Q4 is unresolved." Coach names match frames 17–18 ("WP possession" = `possession`). Lindsey vs empirical 0.522 [0.514, 0.529] / 0.568 [0.547, 0.589]; possession vs empirical 0.539 [0.532, 0.547] / 0.584 [0.562, 0.604] | FT `table.md` rows `lindsey`, `possession` |
| 14 | possession vs Lindsey 0.517 [0.509, 0.524] / 0.506 [0.487, 0.526] (marked * on the slide: earlier run, FT did not play this pair); baseball deeper managers 0.563–0.571 (notes) | R "Tournament" table; B Table 1 |
| 15 | Card title "2 timeouts each" (was timeouts 2–2). Lead values +1…+4: leaf 42.7/67.6/71.9/78.3, `half` 52.2/52.3/72.4/80.6; floor allowed up to 20% | PR #13 |
| 15 | *(notes)* Leaf 2025 log loss 0.5044 vs nflverse 0.5010; last 2:00 0.4085 vs 0.4134 | R "Win-probability leaf" |
| 16 | MCTS (rollouts) vs empirical 0.475 [0.460, 0.489] / 0.440 [0.398, 0.483]; vs `half` 0.420 [0.403, 0.437] / 0.388 [0.344, 0.433]; MCTS-EPA vs empirical 0.507 [0.494, 0.520] / 0.527 [0.492, 0.562]; vs `half` 0.465 [0.451, 0.479] / 0.435 [0.390, 0.481]; 60 scenarios × 2 reps, 512 sims, depth 80 | FT `table.md` rows `mcts`, `mcts-epa`; FT `README.md` |
| 16 notes | MCTS-EPA = EP frontier + UCB instead of Exp3; baseball rollout MCTS failed to qualify | R "MCTS with expected points at the bottom"; PR #17; B |
| 17 | vs empirical, score / net points per half: EPA possession (`epa-possession`) 0.531 / +1.10, 0.546 / +1.36; EPA one-snap (`epa`) 0.527 / +0.89, 0.517 / +0.91; WP possession 0.539 / +1.08, 0.584 / +0.49; `epa-possession` vs `half` Q4 0.474 [0.453, 0.493], +1.08 points; *(notes)* `half` Q2 +1.39 points | FT `table.md` |
| 18 | Title "`half` holds up head to head", take "No tested coach clearly beats `half`". `half` drawn first as the reference row. Display names match frame 17: WP possession = `possession`, EPA possession = `epa-possession`, EPA one-snap = `epa`, MCTS, rollouts = `mcts`. All nine coaches: score vs empirical with 95% CI, Q2 and Q4 (strip); result vs `half` (tie = CI covers 0.5, loss = CI below 0.5) from the "Q2 vs half" / "Q4 vs half" columns. Ties: `half_exploit` Q2 0.501 [0.493, 0.509]; `possession` Q4 0.496 [0.479, 0.513]. `half_exploit` Q4 0.471 [0.450, 0.491] | FT `table.md`; redrawn from FT `forest.png` |
| 18 | *(notes)* no tested coach has a clear head-to-head edge over `half`; `half_exploit` has the highest vs-empirical means and possession's Q4 0.584 exceeds `half`'s 0.581; do not rank by tiny vs-empirical differences | FT `table.md`; final-tournament.md verdict lines |
| 19 | Left card "Offense mix differs, 2024 draw" (offense only, tournament scenarios). Right card "Either side differs at first snap", labelled a separate sample, opponent named: `half` vs possession 0.507. *(1.3 pp, self-play gap and dilution in notes)* 13% (Q4) vs 46% (Q2) first-snap offense disagreement in the tournament scenarios; 1.3 pp mean value gap; 254 of 807 Q4 scenarios (2022–25 pools, either side's mix); 12 reps, 6,096 games, 0.507 [0.501, 0.512]; self-play −0.026 ± 0.030; +0.002 diluted, ±0.012 | PR #13 |
| 20 | Strip row 1 ("final tournament"): `half_exploit` vs `half` Q2 0.501 [0.493, 0.509], Q4 0.471 [0.450, 0.491] | FT `table.md` row `half_exploit` |
| 20 | Strip row 2 ("separate run"): `half_no_prevent` vs `half` 0.502 [0.496, 0.509] / 0.494 [0.478, 0.508] (100 × 4, yards to go ≤ 20) | IMP Idea 1 table; R `tournament-variants/` |
| 20 | Strip row 3 ("separate run"): `rl` vs `half` margin 0.01, 8 reps: 0.500 [0.500, 0.501] / 0.501 [0.496, 0.505]; line "One offensive RL update showed no head-to-head gain" | RL; rl.md "Final RL results" table |
| 20 | Exploit gain over `half` vs empirical: Q2 +0.8 pp [+0.4, +1.2], labelled as a separate paired run (all 2024 scenarios × 12 reps, seed 13); *(notes)* Q4 +0.011 [−0.000, +0.023]; that run's `half` 0.542 / 0.574 vs FT's 0.550 / 0.581 explained as a different draw; FT exploit edge vs empirical 0.004 in Q2 | IMP Idea 2 table (12-rep row); R `tournament-exploit-12reps/`; FT |
| 20 notes | `half_shrunk` vs `half` 0.503 [0.495, 0.510] / 0.495 [0.479, 0.511] (100 × 4); lost Q4 once, 0.488 [0.480, 0.495] (all scenarios × 6, ≤10); 0.595 was a different draw; Q2 gain holds with exploit fit 2021–23 / opponent 2024; FT `half_exploit` vs empirical 0.554 / 0.586 | IMP Idea 1 table; R "Trying to beat the half solver"; FT |
| 20 notes | 437k games, 264,170 samples, 5 bagged GBMs on U − Q_plan; overrides 1% / 6% (margin 0.01); six margins 0.02…0 all tie; margin 0 overrides ~1/3, Q4 0.496 [0.489, 0.503]; uniform 3.3-pt bias, action signal cuts held-out MSE 3% (0.0353 → 0.0342); one step vs fixed training opponent, offensive calls only, own evaluation. The note no longer infers that the planner's shortcuts cost little in general | RL; rl.md |
| 21 | `half` first-snap offense call, Q4, 1st & 10 own 25, offense 2 and defense 3 timeouts (`snap_decision(..., 2, 3)` in `scripts/insights.py`), at 2:00/1:30/1:00/0:45/0:30/0:20/0:10/0:05: down 3 short, short, then deep; down 7 short then deep; up 3 run through 0:20, kneel at 0:10/0:05 (all pure) | I `first_and_ten_own_25_timeouts_2_3` (`Q4 -3`, `Q4 -7`, `Q4 +3`) |
| 21 | Drill worth 31.1% under `half`, 30.8% under possession, same first call | PR #13 |
| 22 | Prevent share by clock bin, `half` vs NFL labels on matched states (figure) | I `Q2`/`Q4` → `clock_bin` → `half_prevent`, `matched_observed_prevent`; figure `prevent_usage.pdf` |
| 22 | 59.6% vs 3.2% (Q2), 68.1% (0.68148) vs 5.6% (Q4); on the slide "Matched 2025 scrimmage states: Q2 n=2,017, Q4 n=1,128" (of 2,098 and 1,219 states) | I `Q2.all`, `Q4.all` (`half_prevent`, `matched_observed_prevent`, `n`, `n_half_scrimmage`) |
| 22 | *(notes)* NFL Prevent label rule: final 120 s; Q2 ≥35 yards out; Q4 ≥25 yards out and defense leads | M §1; football-mdp `docs/prevent-definition.md` |
| 22 | "Average value to the starting defense, both teams allowed Prevent": +0.15 (Q2) / +0.35 (Q4) WP points | I `whole_half_defense_wp_gain` 0.00145 / 0.00354 |
| 22 | On the slide: "0.83% of training snaps by weight. Q4 labels require a defensive lead and 25+ yards to goal." (579 of 69,545); *(notes)* ties go to Prevent, 14 of 28 cells empty, Q2 35-yard rule, value varies by state | insights.md item 1; I `prevent_support`; football-mdp `docs/prevent-definition.md` | insights.md item 1; I `prevent_support` |
| 22 notes | Q4 final 30 s 77% vs 21%; +0.66 down 4–8, −0.32 up 1–3; down 9+ 90% Prevent, 0.1-point gain on 0 of 196 snaps | insights.md items 1–2 |
| 23 | Title "Deep passes trade sacks for gains". Kernel vs Prevent, own 25 (screen/short/deep): yards 6.24/6.41/6.65; first down or TD 24.2/27.4/29.7%; 20+ 6.3/5.6/16.1%; sack 0.14/0.82/15.4%; turnover 2.0/3.4/4.6%; incomplete 19.4/36.3/34.6% | I `kernel_own_25` (`*.prevent`) |
| 23 | Q2 61–90 s screens 26.4% vs 3.8%; Q4 down 9+ deep 88.0% vs 31.3% | I `Q2.clock_bin["61–90 s"]`, `Q4.margin_bin["Down 9+"]` mixes |
| 23 | Screen-vs-Prevent cell rests on 13 weighted snaps | insights.md item 3; I `prevent_support.cells_by_band` |
| 23 notes | Spikes / two-point tries per half; two-point +8.33 under `half` vs −9.41 under `possession`; deep beats short for 10+ vs Prevent under all priors | R "Decisions per half in the tournament"; insights.md item 5; P "Model Priors" |
| 24 | Title "Model the late clock". Restates the title slide (+5 to +8 pp, FT) and that no tested coach clearly beats `half` (frame 18); +0.8 pp Q2 exploit gain labelled as the separate paired run, with the FT Q4 head-to-head loss; "no clear gain" from dropping Prevent or one RL update (frame 20). Next step card: the kernel misses 2–4 pp of late incompletions (frame 10). *(notes)* 0.550 / 0.581 FT, posterior kernel draws and real-game validation from R "Not tested here" and P "Conclusions" |  FT; IMP; RL; M §5; R; P |
| 25 (backup) | Possession solver drill (offense 2, defense 3 timeouts): short through 1:15, deep from 1:10; 30.8% (0.3078); no-Prevent 32.9% (0.3287), balanced man | R "Two-minute drill"; `reports/strategy_maps.json` `drill_q4_down3`, `drill_q4_down3_no_prevent`; figure `drill_q4_offense.pdf` |

## Known gaps

- Frames 1, 14 (top two rows), 16, 17, 18 and strip row 1 on frame 20 use FT. Frame 14's possession-vs-Lindsey row is the earlier R run (FT did not play that pair) and is marked on the slide.
- Frame 20 labels its other rows "separate run" (no-Prevent: IMP 100 × 4. RL: its own evaluation) and the +0.8 pp line as a separate paired run (IMP, all 2024 × 12). That run's `half` 0.542 / 0.574 is no longer on a slide. The notes explain the draw difference.
- Frame 19 (PR #13 targeted run) and frame 15 (PR #13 lead values) are not tournament numbers and were not changed.
- FT intervals are scenario-bootstrap intervals conditional on the fitted model (stated in the frame 14 notes). MCTS rows are 60 × 2 and wider.
- Colours: small text uses darker shades (`grey` #6B7075, `kerntxt` #BB5300, strip labels at 88% of the row colour) for at least 4.5:1 on white. `make_figures.py` uses the same text shades.
