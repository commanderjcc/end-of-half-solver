# Where every number in the deck comes from

**This file refers to `main.pptx`**, the talk deck built by `pptx/build_pptx.py`. Frame numbers follow the 25-slide talk (slide 25 is the thank-you slide). The Beamer version follows the same coaching story from slide 10. Abbreviations:

- **R** = `reports/README.md` in this repo (main at 60c28f0).
- **PR #n** = description of `commanderjcc/end-of-half-solver` PR #n (`gh pr view n`).
- **M** = `/home/t3vm/eoh-deck-notes/modeling.md`, which cites football-mdp files. **P** = football-mdp poster (`/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf`).
- **B** = Melville, Mott, Archibald, Grimsman, SSAC 2025 (`papers/melville2025-extensive-baseball.pdf`). **MT** = Mott, Bradshaw, Grimsman, Archibald, arXiv:2511.17733 (`papers/mott2025-matchup-models.pdf`).
- **BT** = `/home/t3vm/eoh-deck-notes/baseball-and-transfer.md`.
- **FT** = final tournament, `reports/tournament-final/` (`table.md`, `summary.json`, `forest.png`, `README.md`) on main (merged in PR #21, 60c28f0): 2024 pool, seed 2026, paired seeds, same 100-scenario draw per quarter, 4 reps, both seats, max-to-go 20, all four defenses, 22,720 games. MCTS and MCTS-EPA play scenarios 0–59 / 100–159 of that draw, 2 reps, 512 simulations, depth 80. `half_exploit` (Stage 2) and its empirical opponent are fit on 2021–23. Prose: `/home/t3vm/eoh-deck-notes/final-tournament.md`.
- **LR** = large confirmatory run, `reports/tournament-large/` (`table.md`, `summary.json`, `README.md`) on main (PR #29, f158523): all 433 eligible 2024 starts (240 Q2, 193 Q4), 24 reps, both seats, seed 852724, same protocol as FT, 207,840 games. LR replaces FT wherever both cover a matchup. Not in LR: MCTS, MCTS-EPA, EPA one-snap (`epa`), `half_shrunk`, `half_robust`, and EPA possession vs `half`. Wording from `/home/t3vm/eoh-deck-notes/council/pr29-review.md`.
- **KU** = kernel uncertainty, `reports/kernel-uncertainty/` (`README.md`, `summary.json`) on main (PR #30, merged 0ac06fc, report head b0665a8): 16 posterior kernel draws, `half` vs empirical on the FT scenario draw, Prevent recomputed on the 2025 states per draw. Wording from `/home/t3vm/eoh-deck-notes/council/pr30-review.md` and KU "What this means for the talk".
- **RG** = real-game validation, `reports/real-game-validation/` (`README.md`, `summary.json`) on main (PR #28): 20,521 scored real snaps, 1,288 games, 2021 to 2025. Wording from `/home/t3vm/eoh-deck-notes/council/pr28-review.md` and `pr28-recheck.md`.
- **RL** = `reports/rl/README.md` on main (PR #22); prose in `/home/t3vm/eoh-deck-notes/rl.md` (section "Final RL results"). Its own evaluation: 2024 held out, 150 scenarios per quarter, both seats, tables planned to max-to-go 10, not the FT draw.
- **I** = `reports/insights/summary.json` (PR #19); prose in `/home/t3vm/eoh-deck-notes/insights.md`. **IMP** = `/home/t3vm/eoh-deck-notes/improvement.md` and R "Trying to beat the half solver" (PR #20).

Figures copied from football-mdp come from `poster/figures/*.pdf` at football-mdp commit `8477d55` (2026-12-07). `figures/drill_q4_offense.pdf` and `figures/prevent_usage.pdf` are drawn in the poster palette by `figures/make_figures.py` from `reports/strategy_maps.json` and I (no solving; `uv run --no-project --with matplotlib python presentation/figures/make_figures.py`).

| Frame | Claim / number | Source |
|---|---|---|
| 1 | Byline date December 11, 2026 (talk date) | presenter schedule |
| 1 | *(notes)* +4 to +8 pp (was +5 to +8); `half` vs empirical 0.543 [0.540, 0.546] (Q2), 0.580 [0.570, 0.591] (Q4) (was FT 0.550 / 0.581); 433 starts (240 / 193), 24 reps, both seats, one seed; MCTS, EPA one-snap and Prevent-shrinking variants keep FT | LR `table.md` row `half` vs `empirical` |
| 1 | *(notes)* Empirical = observed calls, tempo, timeouts by situation; never spikes, goes for two or kicks onside | R "AI coaches" (Empirical row), R line 97 |
| 2 | Stochastic, zero-sum, perfect-information EFG; batter → pitcher → chance; matchup model at chance nodes | B §1–2, pp. 1–5 |
| 2 | Author orders: B = Melville, Mott, Archibald, Grimsman; MT = Mott, Bradshaw, Grimsman, Archibald | MT p. 1 and reference [10]; BT §1 |
| 2 | *(notes)* Better matchup model ≈ one extra win, postseason simulations scaled to 162 games (assumes otherwise optimal play) | MT abstract and §3.1; BT line 21 |
| 3 | State including the second-half kickoff receiver in Q2, actions, tempo/timeout order, Q4 1/½/0 and Q2 halftime-WP payoff, ≤2:00 scenarios | R "The game", "Tournament" |
| 4 | Transition pipeline (pre-snap foul → kernel → live foul → administration → clock) | P "Problem Statement" |
| 4 | *(notes)* Side models; 8,261 punts | M §4 table |
| 5 | Title "Inferred Calls" (figure: defense calls are inferred for most snaps); 172,696 snaps, 1,424 games, 2021–25; label sources; fit 2022–23 / validate 2024 / test 2025 | M §1; P "Data"; figure `label_sources.pdf` |
| 5 | *(notes)* Offense: screen imputer, short/deep from latent first-read depth (retrospective timing); defense: three-class imputer, Prevent from late-half context + alignment | M §1–2 |
| 5 | *(notes)* Prevent film check 82% precision, 74% recall on 40 selected plays | M §2 |
| 6 | Title "Model Architecture" (partial pooling); ANOVA formula, 4×4×7 factors, HalfNormal(1) spreads, 5 mechanisms, 17 gain bins on −99…+99, censored TD/safety tail; weighted log-likelihoods over 16 pairs, weight = offense × defense soft label; (notes) NUTS 4 × 1,000 draws, no divergences | M §3; P "Yardage Model"; football-mdp `docs/kernel.md` |
| 7 | Component calibration figure | `easy_scorecard.pdf` (P "Components") |
| 7 | Clock runoff CRPS 2.92 s vs 6.08 s for the 30 s placeholder, all 2025 running- and ready-restart snaps | football-mdp `reports/between-play-clock/results.md`; M §4. (Removed the 99.5% "next state" callout: a rules-engine match, deleted from the current poster, football-mdp b263a57.) |
| 7 notes | Last 2:00: 2–4 pp too few incompletions; Q2 OOB under-predicted (the old "late clock" slide, now in the notes; its figure is no longer shown) | M §5; P "Calibration"; figure `end_of_half.pdf` |
| 8 | Simultaneous 4×4 scrimmage game, Shapley and Snow support, separate kneel/spike/FG/punt options unaffected by defense | R "The game", "AI coaches"; BT §2 |
| 9 | Title "Football has a lot of States" (no baseball state count is compared; B §1 gives none); "running-clock dead balls" matches frame 3; 127k states per second × 121 clock values (0:00 to 2:00), per possession table; *(notes)* 182 tables ≈ 4 CPU-hours for the original two-coach benchmark across margins and halftime receivers; tie = ½, no overtime | R "AI coaches" |
| 10 | `empirical`: scrimmage calls by down × yards-to-go bucket (≤1, 2–3, 4–6, 7–10, 11+), 4th-down go/punt/FG by distance × 10-yard field bucket, tempo and timeouts by clock, margin and timeouts. Ball mixes in the figure are illustrative. | football-mdp `transition/empirical_policy.py` (`DIST_EDGES`, `FIELD_EDGES`), `transition/clock.py` `EmpiricalClockPolicy`, `coaches.py` `EmpiricalCoach` |
| 11 | `lookahead-play` (code `lindsey`): one-play WP lookahead, including the clock decision before the next snap. Outcome probabilities and WPs in the figure are illustrative. | R “AI coaches” |
| 12 | `lookahead-drive` (code `possession`): backward induction from possession changes and 0:00, with the possession-end WP leaf and a kneel-out floor | R, possession solver |
| 13 | First tournament, one play vs empirical 0.520/0.554, one drive vs empirical 0.540/0.566. Drive vs one play 0.517 [0.509, 0.524] and 0.506 [0.487, 0.526]. | R “Tournament”, `reports/tournament/` |
| 14 | `MCTS-WP` (code `mcts`: rollouts, WP leaf at the depth cutoff) and `MCTS-EPA`, 512 simulations per decision, 60 starts × 2 reps per quarter. Intervals condition on the fitted simulator. | FT |
| 15, 17 | Line charts. Opponent at own 35 with 1:00 and two timeouts each. Leads +1 through +4, leaf 42.7/67.6/71.9/78.3%, half 52.2/52.3/72.4/80.6%. The leaf jump from +1 to +2 is 24.9 percentage points. | PR #13 |
| 16 | Margin caps ±16 Q4 and ±14 Q2, second-half receiver, 20 yards to go, penalties simulated only | R, half solver and tournament settings |
| 17 notes | `half` vs empirical 0.543/0.580. Against possession, 1 − 0.48946 and 1 − 0.49369 yield 0.511/0.506. Possession vs empirical 0.537/0.576. (The former slide 18 was cut.) | LR `table.md` |
| 18 | `half_quarter_clock`, quarter-specific clocks vs half, Q2 0.5012 [0.4995, 0.5031], Q4 0.4982 [0.4956, 0.5008]. | [PR #34](https://github.com/commanderjcc/end-of-half-solver/pull/34), job 16405658 |
| 18 | Full game (`game`) vs half in late Q4 0.500 [0.500, 0.501]. Against empirical from opening and second-half kickoffs 0.750 and 0.642. | R “Whole game”, `reports/whole-game/summary.json` |
| 19 | `half` first-snap offense call, Q4, 1st & 10 own 25, offense 2 and defense 3 timeouts (`snap_decision(..., 2, 3)` in `scripts/insights.py`), at 2:00/1:30/1:00/0:45/0:30/0:20/0:10/0:05: down 3 short, short, then deep; down 7 short then deep; up 3 run through 0:20, kneel at 0:10/0:05 (all pure) | I `first_and_ten_own_25_timeouts_2_3` (`Q4 -3`, `Q4 -7`, `Q4 +3`) |
| 20 | Fitted outcomes vs Prevent at own 25, including 13 weighted screen snaps. Screen rate 26.4% vs 3.8% in Q2 with 61 to 90 seconds, deep 88.0% vs 31.3% in Q4 down 9+. | I |
| 21 | Prevent share across 16 draws, 12.5% to 90.6%. Mean defensive value +0.15/+0.35 WP points, at most 0.38 across draws. Training share 0.83%. | KU, I, R |
| 22 | Title "Defense Labels Add Little": the gain measures inferred labels, attenuated per the recovery panel. Log scores −2.6133/−2.3208/−2.3165 (2024) and −2.6051/−2.3463/−2.3412 (2025), rounded; defense gain 0.00427 / 0.00511; 34,242 / 33,873 snaps; offense gain optimistic (realized depth) | M §5 |
| 22 | Soft labels recover 53–76% of true defense effects | P "Identifiability"; M §2; figure `recovery_slopes.pdf` |
| 23 | 20,521 snaps, 0.47 [0.32, 0.62] smaller nflverse WP change per regret point. Fourth downs account for 11% of snaps and 50% of the association. | RG |
| 24 | Simulation scores, 1:30 first calls and fourth-down association | Slides 17 notes, 19 and 23 |
