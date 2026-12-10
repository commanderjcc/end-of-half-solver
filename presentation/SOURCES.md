# Where every number in the deck comes from

Frame numbers match the page numbers in `main.pdf` (redesign of 2026-12-10: the old headline frame 3 is folded into the title slide, so later frames moved up by one). Rows marked *(notes)* are numbers that now appear only in the `\note{}` speaker notes, not on the slide. Abbreviations:

- **R** = `reports/README.md` in this repo (main at 60845a5).
- **PR #n** = description of `commanderjcc/end-of-half-solver` PR #n (`gh pr view n`).
- **M** = `/home/t3vm/eoh-deck-notes/modeling.md`, which cites football-mdp files. **P** = football-mdp poster (`/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf`).
- **B** = Melville, Mott, Archibald, Grimsman, SSAC 2025 (`papers/melville2025-extensive-baseball.pdf`). **MT** = Mott, Bradshaw, Grimsman, Archibald, arXiv:2511.17733 (`papers/mott2025-matchup-models.pdf`).
- **BT** = `/home/t3vm/eoh-deck-notes/baseball-and-transfer.md`.
- **I** = `reports/insights/summary.json` (PR #19); prose in `/home/t3vm/eoh-deck-notes/insights.md`. **IMP** = `/home/t3vm/eoh-deck-notes/improvement.md` and R "Trying to beat the half solver" (PR #20).

Figures copied from football-mdp come from `poster/figures/*.pdf` at football-mdp commit `8477d55` (2026-12-07). `figures/drill_q4_offense.pdf` and `figures/prevent_usage.pdf` are drawn in the poster palette by `figures/make_figures.py` from `reports/strategy_maps.json` and I (no solving; `uv run --no-project --with matplotlib python presentation/figures/make_figures.py`).

| Frame | Claim / number | Source |
|---|---|---|
| 2 | State, actions, tempo/timeout order, Q4 1/½/0 and Q2 halftime-WP payoff, ≤2:00 scenarios | R "The game", "Tournament" |
| 1 | Title slide: +4 to +8 pp; `half` vs empirical 0.543 [0.535, 0.550] (Q2), 0.578 [0.556, 0.602] (Q4) | PR #13 tournament (ORC job 16171737) |
| 1 | *(notes)* Empirical = observed calls, tempo, timeouts by situation; never spikes, goes for two or kicks onside | R "AI coaches" (Empirical row), R line 97 |
| 1 | `\PENDING` final best coach and score | final-tournament.md (not yet written) |
| 3 | Stochastic, zero-sum, perfect-information EFG; batter → pitcher → chance; matchup model at chance nodes | B §1–2, pp. 1–5 |
| 3 | Author orders: B = Melville, Mott, Archibald, Grimsman; MT = Mott, Bradshaw, Grimsman, Archibald | MT p. 1 and reference [10]; BT §1 |
| 3 | *(notes)* Better matchup model ≈ one extra win, postseason simulations scaled to 162 games (assumes otherwise optimal play) | MT abstract and §3.1; BT line 21 |
| 4 | Deep Lindsey 1,000 / 0.533 (p=.020); MCTS 1,000 / 0.483 (p=.148, failed to qualify); half game 130,000 / 0.563; pseudo-full 80,000 / 0.571 (reported p=.00, shown <.01); final 643–637 (50.2%, p=.44) | B Tables 1–2, §4; BT line 27 |
| 4 | Lindsey validation: 2,296 games, 52.7%, p = 0.0045 | B §3 |
| 5 | Transition pipeline (pre-snap foul → kernel → live foul → administration → clock) | P "Problem Statement" |
| 5 | *(notes)* Side models; 8,261 punts | M §4 table |
| 6 | 172,696 snaps, 1,424 games, 2021–25; label sources; fit 2022–23 / validate 2024 / test 2025 | M §1; P "Data"; figure `label_sources.pdf` |
| 6 | *(notes)* Offense: screen imputer, short/deep from latent first-read depth (retrospective timing); defense: three-class imputer, Prevent from late-half context + alignment | M §1–2 |
| 6 | *(notes)* Prevent film check 82% precision, 74% recall on 40 selected plays | M §2 |
| 7 | ANOVA formula, 4×4×7 factors, HalfNormal(1) spreads, 5 mechanisms, 17 gain bins on −99…+99, censored TD/safety tail; weighted log-likelihoods over 16 pairs, weight = offense × defense soft label; (notes) NUTS 4 × 1,000 draws, no divergences | M §3; P "Yardage Model"; football-mdp `docs/kernel.md` |
| 8 | Log scores −2.6133/−2.3208/−2.3165 (2024) and −2.6051/−2.3463/−2.3412 (2025), rounded; defense gain 0.00427 / 0.00511; 34,242 / 33,873 snaps; offense gain optimistic (realized depth) | M §5 |
| 8 | Soft labels recover 53–76% of true defense effects | P "Identifiability"; M §2; figure `recovery_slopes.pdf` |
| 9 | Component calibration figure | `easy_scorecard.pdf` (P "Components") |
| 9 | Clock runoff CRPS 2.92 s vs 6.08 s for the 30 s placeholder, all 2025 running- and ready-restart snaps | football-mdp `reports/between-play-clock/results.md`; M §4. (Removed the 99.5% "next state" callout: a rules-engine match, deleted from the current poster, football-mdp b263a57.) |
| 10 | Last 2:00: 2–4 pp too few incompletions; Q2 OOB under-predicted | M §5; P "Calibration"; figure `end_of_half.pdf` |
| 11 | Simultaneous 4×4 snap game, Shapley–Snow support, kneel/spike/FG/punt rows unaffected by defense | R "The game", "AI coaches"; BT §2 |
| 12 | 127k states per second × 121 s; *(notes)* 182 tables ≈ 4 CPU-hours (possession/Lindsey setup); tie = ½, no overtime | R "AI coaches" |
| 13 | *(caps and penalties in notes)* Exact integration of categorical laws; 1-s grid; yards-to-go cap 20; margin caps ±16 / ±14; penalties simulated not planned | R "AI coaches", "Planning model vs simulator" |
| 14 | Lindsey vs empirical 0.520 [0.513, 0.527] / 0.554 [0.532, 0.575]; possession vs empirical 0.540 [0.533, 0.549] / 0.566 [0.545, 0.588]; possession vs Lindsey 0.517 [0.509, 0.524] / 0.506 [0.487, 0.526]; baseball deeper managers 0.563–0.571 | R "Tournament" table; B Table 1 |
| 15 | Lead values +1…+4: leaf 42.7/67.6/71.9/78.3, `half` 52.2/52.3/72.4/80.6; floor allowed up to 20% | PR #13 |
| 15 | *(notes)* Leaf 2025 log loss 0.5044 vs nflverse 0.5010; last 2:00 0.4085 vs 0.4134 | R "Win-probability leaf" |
| 16 | MCTS (Exp3, rollouts, 256 sims) vs empirical 0.470 [0.457, 0.484] / 0.438 [0.391, 0.478]; vs possession 0.424 [0.408, 0.439] / 0.375 [0.322, 0.422] | PR #12 |
| 16 | MCTS-EPA (UCB, EP frontier, 512 sims) vs empirical 0.504 [0.488, 0.520] / 0.503 [0.459, 0.547]; vs WP possession 0.483 [0.465, 0.501] / 0.403 [0.356, 0.447] | R "MCTS with expected points at the bottom"; PR #17 |
| 17 | EPA possession 0.538 / +1.18, 0.524 / +1.15; EPA one-snap 0.531 / +1.06, 0.526 / +0.87; WP possession 0.540 / +1.09, 0.566 / +0.28; Lindsey vs EPA one-snap Q4 0.533 [0.510, 0.556], −1.24 points | PR #14; R line 152 |
| 18 | `half` vs empirical 0.543 [0.535, 0.550] / 0.578 [0.556, 0.602]; `half` vs possession 0.509 [0.502, 0.515] / 0.491 [0.479, 0.503] (PR #13, ORC job 16171737); possession and Lindsey rows from the earlier R "Tournament" draw | PR #13; R |
| 18 | "best opponent-agnostic coach" | improvement.md "Best win-probability coach"; R verdict line 239 |
| 18 | `\PENDING` final round-robin | final-tournament.md |
| 19 | *(1.3 pp, self-play gap and dilution in notes)* 13% (Q4) vs 46% (Q2) first-snap offense disagreement in the tournament scenarios; 1.3 pp mean value gap; 254 of 807 Q4 scenarios (2022–25 pools, either side's mix); 12 reps, 6,096 games, 0.507 [0.501, 0.512]; self-play −0.026 ± 0.030; +0.002 diluted, ±0.012 | PR #13 |
| 20 | `half_exploit` vs empirical 0.550 [0.547, 0.553] / 0.585 [0.572, 0.597]; `half` same run 0.542 [0.539, 0.545] / 0.574 [0.562, 0.586] (all 2024 scenarios × 12 reps, seed 13) | IMP headline; R `tournament-exploit-12reps/` |
| 20 | `half_no_prevent` vs `half` 0.502 [0.496, 0.509] / 0.494 [0.478, 0.508]; `half_shrunk` vs `half` 0.503 [0.495, 0.510] / 0.495 [0.479, 0.511] (100 × 4, yards to go ≤ 20) | IMP Idea 1 table; R `tournament-variants/` |
| 20 | Exploit gain over `half` vs empirical: Q2 +0.008 [+0.004, +0.012], Q4 +0.011 [−0.000, +0.023] | IMP Idea 2 table (12-rep row) |
| 20 | Final-tournament draw (100 × 4, max-to-go 20, same seed for every coach, 3,200 games): `half_exploit` vs `half` Q2 0.501 [0.493, 0.509], Q4 0.471 [0.450, 0.491]; vs empirical 0.554 / 0.586 (notes) | Final tournament, relayed by the coordinating thread 2026-12-10 before final-tournament.md was written |
| 20 notes | `half_shrunk` lost Q4 once, 0.488 [0.480, 0.495] (all scenarios × 6, ≤10); shrunk = Prevent laws moved 50% toward the other calls; 0.595 was a different draw; Q2 gain holds with exploit fit 2021–23 / opponent 2024 | R "Trying to beat the half solver" table; IMP |
| 20 | RL row (approximate policy iteration on `half`) `\PENDING{rl result}` | arrives ~05:00 |
| 21 | `half` first-snap offense call, Q4, 1st & 10 own 25, timeouts 2–3, at 2:00/1:30/1:00/0:45/0:30/0:20/0:10/0:05: down 3 short, short, then deep; down 7 short then deep; up 3 run through 0:20, kneel at 0:10/0:05 (all pure) | I `first_and_ten_own_25_timeouts_2_3` (`Q4 -3`, `Q4 -7`, `Q4 +3`) |
| 21 | Drill worth 31.1% under `half`, 30.8% under possession, same first call | PR #13 |
| 22 | Prevent share by clock bin, `half` vs NFL labels on matched states (figure) | I `Q2`/`Q4` → `clock_bin` → `half_prevent`, `matched_observed_prevent`; figure `prevent_usage.pdf` |
| 22 | 59.6% vs 3.2% (Q2), 68.1% (0.68148) vs 5.6% (Q4); 2,017 of 2,098 Q2 and 1,128 of 1,219 Q4 states where `half` picks a scrimmage call (2025) | I `Q2.all`, `Q4.all` (`half_prevent`, `matched_observed_prevent`, `n`, `n_half_scrimmage`) |
| 22 | *(notes)* NFL Prevent label rule: final 120 s; Q2 ≥35 yards out; Q4 ≥25 yards out and defense leads | M §1; football-mdp `docs/prevent-definition.md` |
| 22 | Average whole-half value of Prevent to the starting defense, both sides can call it: +0.15 (Q2) / +0.35 (Q4) WP points | I `whole_half_defense_wp_gain` 0.00145 / 0.00354 |
| 22 | *(notes)* Ties go to Prevent; 579 of 69,545 weighted snaps (0.83%); 14 of 28 cells empty | insights.md item 1; I `prevent_support` |
| 22 notes | Q4 final 30 s 77% vs 21%; +0.66 down 4–8, −0.32 up 1–3; down 9+ 90% Prevent, 0.1-point gain on 0 of 196 snaps | insights.md items 1–2 |
| 23 | Kernel vs Prevent, own 25 (screen/short/deep): yards 6.24/6.41/6.65; first down or TD 24.2/27.4/29.7%; 20+ 6.3/5.6/16.1%; sack 0.14/0.82/15.4%; turnover 2.0/3.4/4.6%; incomplete 19.4/36.3/34.6% | I `kernel_own_25` (`*.prevent`) |
| 23 | Q2 61–90 s screens 26.4% vs 3.8%; Q4 down 9+ deep 88.0% vs 31.3% | I `Q2.clock_bin["61–90 s"]`, `Q4.margin_bin["Down 9+"]` mixes |
| 23 | Screen-vs-Prevent cell rests on 13 weighted snaps | insights.md item 3; I `prevent_support.cells_by_band` |
| 23 notes | Spikes / two-point tries per half; two-point +8.33 under `half` vs −9.41 under `possession`; deep beats short for 10+ vs Prevent under all priors | R "Decisions per half in the tournament"; insights.md item 5; P "Model Priors" |
| 24 | Restates the title slide and frame 20 (+0.8 pp Q2 exploit gain; final-draw Q4 loss to `half`), 20/22 (Prevent); next steps from R "Not tested here" and P "Conclusions" | R; P |
| 24 | `\PENDING` final next step | improvement.md / final-tournament.md |
| 25 (backup) | Possession solver drill: short through 1:15, deep from 1:10; 30.8% (0.3078); no-Prevent 32.9% (0.3287), balanced man | R "Two-minute drill"; `reports/strategy_maps.json` `drill_q4_down3`, `drill_q4_down3_no_prevent`; figure `drill_q4_offense.pdf` |

## Known gaps for the filling agent and the council

- The title slide (frame 1) uses the PR #13 `half` numbers until the final round-robin lands. Frame 20 uses PR #20's 12-rep run (`half` 0.542 / 0.574), a different draw from the PR #13 run on the title slide and frame 18.
- The PR #13 tournament and the report's `possession`/`Lindsey` rows are separate runs (both 100 scenarios × 4 reps, 2024 situations). Frame 18 shows them on one strip and says so in its speaker notes. Replace them with one round-robin when final-tournament.md exists.
- MCTS and MCTS-EPA rows are `--quick` runs (40 scenarios × 2 reps, planner yards-to-go capped at 10 for the possession opponent). Their CIs are wider and they are not directly comparable to the full runs.
