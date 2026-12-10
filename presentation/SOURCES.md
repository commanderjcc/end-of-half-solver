# Where every number in the deck comes from

Frame numbers match the page numbers in `main.pdf`. Abbreviations:

- **R** = `reports/README.md` in this repo (main at c61d96e).
- **PR #n** = description of `commanderjcc/end-of-half-solver` PR #n (`gh pr view n`).
- **M** = `/home/t3vm/eoh-deck-notes/modeling.md`, which cites football-mdp files. **P** = football-mdp poster (`/home/t3vm/eoh-deck-notes/papers/football-mdp-poster.pdf`).
- **B** = Melville, Mott, Archibald, Grimsman, SSAC 2025 (`papers/melville2025-extensive-baseball.pdf`). **MT** = Mott, Bradshaw, Grimsman, Archibald, arXiv:2511.17733 (`papers/mott2025-matchup-models.pdf`).
- **BT** = `/home/t3vm/eoh-deck-notes/baseball-and-transfer.md`.

Figures copied from football-mdp come from `poster/figures/*.pdf` at football-mdp commit `8477d55` (2026-12-07). `figures/drill_q4_offense.png` is the top-left panel of `reports/drill_mixtures.png`.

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
| 19 | `\PENDING` attempts to beat `half` | improvement.md (not yet written) |
| 20 | `half` vs empirical 0.543 [0.535, 0.550] / 0.578 [0.556, 0.602]; `half` vs possession 0.509 [0.502, 0.515] / 0.491 [0.479, 0.503]; other rows as frame 15 | PR #13; R |
| 20 | `\PENDING` final round-robin | final-tournament.md |
| 21 | 13% (Q4) vs 46% (Q2) first-snap disagreement; 1.3 pp mean value gap; 254 scenarios, 12 reps, 6,096 games, 0.507 [0.501, 0.512]; self-play −0.026 ± 0.030; +0.002 diluted, ±0.012 | PR #13 |
| 22 | Down 3, 1st & 10 own 25, timeouts 2–3: short until ~1:15 then deep; 30.8%; no-Prevent 32.9%, balanced man | R "Two-minute drill"; `reports/drill_mixtures.png` |
| 23 | 579 weighted Prevent snaps (0.83%); 36 weighted runs; 14 empty cells | M §2; P "Prevent Coverage"; figure `prevent_support.pdf` |
| 23 | No-Prevent solver vs empirical 0.542 / 0.595 | R "Tournament" table |
| 23 | `\PENDING` Prevent insight | insights.md, reports/insights/ (not yet written) |
| 24 | Decisions per team-half table | R "Decisions per half in the tournament" |
| 24 | Deep beats short for 10+ yards vs Prevent at midfield under all priors/labels | P "Model Priors" |
| 24 | `\PENDING` passing-efficiency insight | insights.md, reports/insights/ |
| 25 | Takeaways restate frames 3, 15–23; next steps from R "Not tested here" and P "Conclusions" | R; P |
| 25 | `\PENDING` final next step | improvement.md / final-tournament.md |

## Known gaps for the filling agent and the council

- Frame 3 uses the PR #13 `half` numbers until the final round-robin lands.
- The PR #13 tournament and the report's `possession`/`Lindsey` rows are separate runs (both 100 scenarios × 4 reps, 2024 situations). Frame 20 shows them on one strip. Replace them with one round-robin when final-tournament.md exists.
- MCTS and MCTS-EPA rows are `--quick` runs (40 scenarios × 2 reps, planner yards-to-go capped at 10 for the possession opponent). Their CIs are wider and they are not directly comparable to the full runs.
- The drill figure keeps the report's palette; redraw it in the deck palette if time allows.
