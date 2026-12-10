# Where every number in the deck comes from

Frame numbers match the page numbers in `main.pdf`. Abbreviations:

- **R** = `reports/README.md` in this repo (main at 60845a5).
- **PR #n** = description of `commanderjcc/end-of-half-solver` PR #n (`gh pr view n`).
- **M** = `/home/t3vm/eoh-deck-notes/modeling.md`, which cites football-mdp files. **P** = football-mdp poster (`/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf`).
- **B** = Melville, Mott, Archibald, Grimsman, SSAC 2025 (`papers/melville2025-extensive-baseball.pdf`). **MT** = Mott, Bradshaw, Grimsman, Archibald, arXiv:2511.17733 (`papers/mott2025-matchup-models.pdf`).
- **BT** = `/home/t3vm/eoh-deck-notes/baseball-and-transfer.md`.
- **I** = `reports/insights/summary.json` (PR #19); prose in `/home/t3vm/eoh-deck-notes/insights.md`. **IMP** = `/home/t3vm/eoh-deck-notes/improvement.md` and R "Trying to beat the half solver" (PR #20).

Figures copied from football-mdp come from `poster/figures/*.pdf` at football-mdp commit `8477d55` (2026-12-07). `figures/drill_q4_offense.pdf` and `figures/prevent_usage.pdf` are drawn by `figures/make_figures.py` from `reports/strategy_maps.json` and I (no solving; `uv run --no-project --with matplotlib python presentation/figures/make_figures.py`).

| Frame | Claim / number | Source |
|---|---|---|
| 2 | State, actions, tempo/timeout order, Q4 1/½/0 and Q2 halftime-WP payoff, ≤2:00 scenarios | R "The game", "Tournament" |
| 3 | +4 to +8 pp; `half` vs empirical 0.543 (Q2), 0.578 (Q4) | PR #13 tournament (ORC job 16171737); "0.55 ≈ 5 points" reading from R "Tournament" |
| 3 | `\PENDING` final best coach and score | final-tournament.md (not yet written) |
| 4 | Stochastic, zero-sum, perfect-information EFG; batter → pitcher → chance; matchup model at chance nodes | B §1–2, pp. 1–5 |
| 4 | Author order Melville, Mott, Archibald, Grimsman | MT reference [10]; BT §1 |
| 4 | Better matchup model ≈ one extra win per 162 games | MT abstract and §3.1 |
| 5 | Deep Lindsey 1,000 / 0.533; MCTS 1,000 / 0.483; half game 130,000 / 0.563; pseudo-full 80,000 / 0.571; final 643–637 (50.2%) | B Tables 1–2, §4 |
| 5 | Lindsey validation: 2,296 games, 52.7%, p = 0.0045 | B §3 |
| 6 | Transition pipeline (pre-snap foul → kernel → live foul → administration → clock) | P "Problem Statement" |
| 6 | Side models; 8,261 punts | M §4 table |
| 7 | 172,696 snaps, 1,424 games, 2021–25; label sources; fit 2022–23 / validate 2024 / test 2025 | M §1; P "Data"; figure `label_sources.pdf` |
| 7 | Prevent film check 82% precision, 74% recall on 40 plays | M §2 |
| 8 | ANOVA formula, 4×4×7 factors, HalfNormal(1) spreads, 5 mechanisms, 17 gain bins on −99…+99, censored TD/safety tail, soft-label likelihood over 16 pairs, NUTS 4 × 1,000 draws, no divergences | M §3; P "Yardage Model" |
| 9 | Log scores −2.6133/−2.3208/−2.3165 (2024) and −2.6051/−2.3463/−2.3412 (2025), rounded; defense gain 0.00427 / 0.00511; 34,242 / 33,873 snaps; offense gain optimistic (realized depth) | M §5 |
| 9 | Soft labels recover 53–76% of true defense effects | P "Identifiability"; M §2; figure `recovery_slopes.pdf` |
| 10 | Component calibration figure | `easy_scorecard.pdf` (P "Components") |
| 10 | 99.5% next down/distance/yard line/score match; clock CRPS 2.9 s | P "Components" |
| 10 | Placeholder clock CRPS 6.0 s (5.99 / 6.08) | M §4 clock validation |
| 11 | Last 2:00: 2–4 pp too few incompletions; Q2 OOB under-predicted | M §5; P "Calibration"; figure `end_of_half.pdf` |
| 12 | Simultaneous 4×4 snap game, Shapley–Snow kernels, kneel/spike/FG/punt rows unaffected by defense | R "The game", "AI coaches"; BT §2 |
| 13 | 127k states per second × 121 s; 182 tables ≈ 4 CPU-hours; tie = ½, no overtime | R "AI coaches" |
| 14 | Exact integration of categorical laws; 1-s grid; yards-to-go cap 20; margin caps ±16 / ±14; penalties simulated not planned | R "AI coaches", "Planning model vs simulator" |
| 15 | Lindsey vs empirical 0.520 [0.513, 0.527] / 0.554 [0.532, 0.575]; possession vs empirical 0.540 [0.533, 0.549] / 0.566 [0.545, 0.588]; possession vs Lindsey 0.517 [0.509, 0.524] / 0.506 [0.487, 0.526] | R "Tournament" table |
| 16 | Lead values +1…+4: leaf 42.7/67.6/71.9/78.3, `half` 52.2/52.3/72.4/80.6; floor allowed up to 20% | PR #13 |
| 16 | Leaf 2025 log loss 0.5044 vs nflverse 0.5010; last 2:00 0.4085 vs 0.4134 | R "Win-probability leaf" |
| 17 | MCTS (256 sims) vs empirical 0.470 [0.457, 0.484] / 0.438 [0.391, 0.478]; vs possession 0.424 [0.408, 0.439] / 0.375 [0.322, 0.422] | PR #12 |
| 17 | MCTS-EPA (512 sims) vs empirical 0.504 [0.488, 0.520] / 0.503 [0.459, 0.547]; vs WP possession 0.483 (no CI) / 0.403 [0.356, 0.447] | PR #17 |
| 18 | EPA possession 0.538 / +1.18, 0.524 / +1.15; EPA one-snap 0.531 / +1.06, 0.526 / +0.87; WP possession 0.540 / +1.09, 0.566 / +0.28; Lindsey vs EPA one-snap Q4 0.533, −1.24 points | PR #14 |
| 19 | `half_exploit` vs empirical 0.550 [0.547, 0.553] / 0.585 [0.572, 0.597]; `half` same run 0.542 [0.539, 0.545] / 0.574 [0.562, 0.586] (all 2024 scenarios × 12 reps, seed 13) | IMP headline; R `tournament-exploit-12reps/` |
| 19 | `half_no_prevent` vs `half` 0.502 [0.496, 0.509] / 0.494 [0.478, 0.508]; `half_shrunk` vs `half` 0.503 [0.495, 0.510] / 0.495 [0.479, 0.511] (100 × 4, yards to go ≤ 20) | IMP Idea 1 table; R `tournament-variants/` |
| 19 | Exploit gain over `half` vs empirical: Q2 +0.008 [+0.004, +0.012], Q4 +0.011 [−0.000, +0.023] (tie); ties `half` head to head; opt-in because exploitable | IMP Idea 2 table (12-rep row) and verdict |
| 19 | RL row (approximate policy iteration on `half`) `\PENDING{rl result}` | arrives ~05:00 |
| 19 notes | Shrunk = Prevent laws moved 50% toward the other calls; 0.595 was a different draw; Q2 gain holds with exploit fit 2021–23 / opponent 2024 | IMP |
| 20 | `half` vs empirical 0.543 [0.535, 0.550] / 0.578 [0.556, 0.602]; `half` vs possession 0.509 [0.502, 0.515] / 0.491 [0.479, 0.503]; other rows as frame 15 | PR #13; R |
| 20 | `\PENDING` final round-robin | final-tournament.md |
| 21 | 13% (Q4) vs 46% (Q2) first-snap disagreement; 1.3 pp mean value gap; 254 scenarios, 12 reps, 6,096 games, 0.507 [0.501, 0.512]; self-play −0.026 ± 0.030; +0.002 diluted, ±0.012 | PR #13 |
| 22 | Down 3, 1st & 10 own 25, timeouts 2–3: pure short through 1:15, pure deep from 1:10; 30.8% (0.3078); no-Prevent 32.9% (0.3287), balanced man | R "Two-minute drill"; `reports/strategy_maps.json` `drill_q4_down3`, `drill_q4_down3_no_prevent`; figure `drill_q4_offense.pdf` |
| 23 | Prevent share by clock bin, `half` vs NFL labels on matched states (figure) | I `Q2`/`Q4` → `clock_bin` → `half_prevent`, `matched_observed_prevent`; figure `prevent_usage.pdf` |
| 23 | 59.6% vs 3.2% (Q2), 68.2% vs 5.6% (Q4); 2,098 Q2 and 1,219 Q4 states (2025) | I `Q2.all`, `Q4.all` (`half_prevent`, `matched_observed_prevent`, `n`) |
| 23 | Whole-half value of Prevent to the defense +0.15 (Q2) / +0.35 (Q4) WP points | I `whole_half_defense_wp_gain` 0.00145 / 0.00354 |
| 23 | Ties go to Prevent; 579 of 69,545 weighted snaps (0.83%); 14 of 28 cells empty | insights.md item 1; I `prevent_support` |
| 23 notes | Q4 final 30 s 77% vs 21%; +0.66 down 4–8, −0.32 up 1–3; down 9+ 90% Prevent, 0.1-point gain on 0 of 196 snaps | insights.md items 1–2 |
| 24 | Kernel vs Prevent, own 25: yards 6.24/6.41/6.65, 20+ 6.3/5.6/16.1%, sack 0.14/0.82/15.4%, turnover 2.0/3.4/4.6%, incomplete-or-OOB 30.4/50.5/47.6% (screen/short/deep) | I `kernel_own_25` (`*.prevent`) |
| 24 | Q2 61–90 s screens 26.4% vs 3.8%; Q4 down 9+ deep 88.0% vs 31.3%; down 3 short at 2:00/1:30, deep at 1:00 | I `Q2.clock_bin["61–90 s"]`, `Q4.margin_bin["Down 9+"]` mixes; `first_and_ten_own_25_timeouts_2_3["Q4 -3"]` |
| 24 | Screen-vs-Prevent cell rests on 13 weighted snaps | insights.md item 3 |
| 24 notes | Spikes / two-point tries per half; two-point +8.33 under `half` vs −9.41 under `possession`; deep beats short for 10+ vs Prevent under all priors | R "Decisions per half in the tournament"; insights.md item 5; P "Model Priors" |
| 25 | Takeaways restate frames 3, 15–23 (third bullet: frame 19); next steps from R "Not tested here" and P "Conclusions" | R; P |
| 25 | `\PENDING` final next step | improvement.md / final-tournament.md |

## Known gaps for the filling agent and the council

- Frame 3 uses the PR #13 `half` numbers until the final round-robin lands.
- The PR #13 tournament and the report's `possession`/`Lindsey` rows are separate runs (both 100 scenarios × 4 reps, 2024 situations). Frame 20 shows them on one strip. Replace them with one round-robin when final-tournament.md exists.
- MCTS and MCTS-EPA rows are `--quick` runs (40 scenarios × 2 reps, planner yards-to-go capped at 10 for the possession opponent). Their CIs are wider and they are not directly comparable to the full runs.
