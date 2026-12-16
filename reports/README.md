# What does equilibrium coaching look like at the end of Q2 and Q4?

**Question.** Treat the last two minutes of a half as a game between two head coaches, each trying to win. What do equilibrium strategies look like, and how much do they gain over how NFL coaches actually behave?

**Approach.** This follows Melville, Mott, Grimsman and Archibald, *An Extensive Investigation of Strategies in Baseball* (MIT Sloan SSAC 2025). That paper models a game as a zero-sum stochastic game between managers, notes that it cannot be solved exactly, and builds several "AI managers" that approximate it. It then ranks them in a tournament of simulated games. This report does the same for the end of an NFL half. The simulator is the one shipped in this repository (kernel, penalties, special teams, tries and the between-play clock).

**Answer (2024 situations, full simulator, 2025 kickoff rules).** Equilibrium coaching gains about **4–7 percentage points of win probability** over replayed NFL behaviour. In Q2 the gain is measured on win probability at halftime. Solving the whole possession beats a one-snap lookahead in Q2. In Q4 the two cannot be told apart. The headline gain survives removing Prevent from the solver's defense. The strategy maps below show *how* the solver plays differently. A trailing two-minute drill throws short and then deep. The trailing offense hurries and saves its timeouts for the last 30–40 s. A trailing defense calls timeouts at once when the offense leads. A tied team attacks before halftime only from near midfield with 20–60 s left. A team that must score twice kicks onside when it has no timeouts. Relative to real coaches, the solver throws more screens before the half, throws deep more in Q4, spikes, and goes for two.

Everything here is conditional on the shipped transition model and on the win-probability leaf. Both are conjectures, and the next sections list the tests each has survived.

## The game

| Paper (baseball) | Here (football) |
| --- | --- |
| Players: home manager, away manager, chance | Two head coaches; chance is the shipped simulator (`transition.step`, `BetweenPlayClock.advance`) |
| Choice nodes alternate (batter, then pitcher) | Each snap is a **simultaneous** matrix game: offense run / screen / short / deep vs defense Prevent / aggressive / balanced man / balanced zone. Kneel, spike, field goal and punt are offense rows the defense call cannot change |
| Pinch hitters, relievers, intentional walks | Tempo (hurry, normal, drain) and timeouts at each running-clock dead ball (offense decides first, then the defense); extra point or two-point try; regular or onside kickoff |
| Utility: 1 if the home team wins | Q4: 1 for a win, ½ for a tie (overtime is out of scope), 0 for a loss. Q2: the leaf's win probability at the second-half kickoff |
| Lindsey's table HiW(l) | `game/value.py`: a win-probability model fit on 2021–24 play-by-play |
| (rules of the season) | Kickoffs follow the rules in force on the models' game date (the 2025 dynamic kickoff, commanderjcc/football-mdp#104), in both the simulator and the solver |

Penalties stay in the simulator. None of the solvers plan for them, so the tournament measures what ignoring them costs.

## AI coaches

| Coach | Paper analogue | How it decides |
| --- | --- | --- |
| **Empirical** | real managers | `EmpiricalPolicy` (observed calls and 4th-down choices by down, distance and field position) and `EmpiricalClockPolicy` (observed tempo and timeouts by clock, margin and timeouts left). It kneels out the clock when the remaining kneels outlast the defense's timeouts. It always kicks the extra point and never kicks onside |
| **Lindsey** | Lindsey strategy | One-snap lookahead. It scores the next snap, after the clock decision, with the leaf, and solves the resulting matrix game |
| **Possession solver** | pseudo-full-game manager | Exact backward induction over the current possession. Inside a possession the margin is fixed and every score or turnover ends it, so the state is just (clock second, yardline, down, distance, both teams' timeouts): 127k states per second × 121 seconds. Possession ends (try, kickoff, punt, turnover, field goal, end of half) are scored with the leaf; this is the paper's chance node for "the other half-inning" |

**Handling any number of yards.** The kernel's gain laws are categorical on an integer-yard grid, so the solver integrates them exactly instead of sampling. This covers every gain, first down, touchdown and safety tail, sack, interception and lost-fumble return, out-of-bounds clock stop and live-time law. The approximations are elsewhere:

- the clock moves on a 1-second grid, with each duration split between its floor and ceiling so the mean is preserved;
- yards to go are capped at 20;
- margins beyond ±16 (Q4) or ±14 (Q2) are planned as ±16 or ±14;
- kick-return and coverage touchdowns (under 1% of kicks) are scored with the leaf at a typical next start;
- the leaf never reaches 0 or 1. A new possession is therefore worth at least what four kneels guarantee the team with the ball: the probability they run out the clock times the end-of-half value. That probability is a lower bound on the simulator's, checked against simulated kneels (`Continuation.kneel_out`). Without this floor, the solver preferred a turnover on downs to a leader who could kneel, because the leaf still gave the trailing team a few percent.

Each snap's matrix game is solved exactly (Shapley–Snow kernels, `game/matrix.py`). Every solved table is reused across games. All 182 tables (2 coaches × Q4 margins −16..16 and Q2 margins −14..14 × who receives the second-half kickoff) take about 4 CPU-hours to compute.

## Final tournament

**Final: Stage 2 improvement winner included.** One shared 2024 draw, seed 2026,
max-to-go 20, all four defensive calls. Table/EPA/`half_exploit` coaches use
100 scenarios × 4 reps per quarter; MCTS uses IDs 0–59 (Q2) and 100–159 (Q4),
reps 0–1, from that same draw, with 512 simulations and depth 80. Both seats
share their scenario/repetition seed across matchups. All **22,720 games
completed; zero failed or unsupported**.

Each cell is **paired win-probability score [95% scenario-bootstrap CI] · paired
net-point advantage per half**. Q2 scores use the halftime win-probability leaf;
Q4 scores count a tie as half a win. Intervals use 2,000 paired bootstrap draws.

| Coach | Q2 vs empirical | Q4 vs empirical | Q2 vs half | Q4 vs half |
| --- | ---: | ---: | ---: | ---: |
| empirical | 0.500 [0.500, 0.500] · +0.00 pt | 0.500 [0.500, 0.500] · +0.00 pt | 0.450 [0.443, 0.457] · -1.39 pt | 0.419 [0.398, 0.438] · -0.38 pt |
| lindsey | 0.522 [0.514, 0.529] · +0.56 pt | 0.568 [0.547, 0.589] · +0.33 pt | 0.477 [0.469, 0.485] · -0.71 pt | 0.472 [0.453, 0.491] · -0.23 pt |
| possession | 0.539 [0.532, 0.547] · +1.08 pt | 0.584 [0.562, 0.604] · +0.49 pt | 0.491 [0.484, 0.498] · -0.16 pt | 0.496 [0.479, 0.513] · +0.06 pt |
| half | 0.550 [0.543, 0.557] · +1.39 pt | 0.581 [0.562, 0.602] · +0.38 pt | 0.500 [0.500, 0.500] · +0.00 pt | 0.500 [0.500, 0.500] · +0.00 pt |
| half_exploit | 0.554 [0.546, 0.563] · +1.54 pt | 0.586 [0.564, 0.609] · +0.60 pt | 0.501 [0.493, 0.509] · -0.02 pt | 0.471 [0.450, 0.491] · -0.22 pt |
| epa | 0.527 [0.520, 0.534] · +0.89 pt | 0.517 [0.498, 0.537] · +0.91 pt | 0.490 [0.481, 0.499] · -0.09 pt | 0.452 [0.434, 0.469] · +0.89 pt |
| epa-possession | 0.531 [0.524, 0.538] · +1.10 pt | 0.546 [0.525, 0.569] · +1.36 pt | 0.493 [0.486, 0.499] · +0.03 pt | 0.474 [0.453, 0.493] · +1.08 pt |
| mcts | 0.475 [0.460, 0.489] · -0.84 pt | 0.440 [0.398, 0.483] · -0.83 pt | 0.420 [0.403, 0.437] · -2.23 pt | 0.388 [0.344, 0.433] · -0.86 pt |
| mcts-epa | 0.507 [0.494, 0.520] · +0.32 pt | 0.527 [0.492, 0.562] · +0.97 pt | 0.465 [0.451, 0.479] · -0.85 pt | 0.435 [0.390, 0.481] · +0.54 pt |

`half` is the strongest common head-to-head baseline: it ties `half_exploit` in Q2
and `possession` in Q4. `half_exploit` has the highest mean against empirical,
but ties `half` in Q2 (0.501 [0.493, 0.509]) and loses in Q4
(0.471 [0.450, 0.491]). These results are conditional on the fitted simulator and leaf.

The [separate RL evaluation](rl/README.md) used different game seed assignments
and quick planning tables (max-to-go 10). One step of approximate policy
iteration tied `half` head to head.

![Final tournament score intervals](tournament-final/forest.png)

[Settings, exact reproduction commands and fitted-artifact hashes](tournament-final/README.md) ·
[Verification and review ledger](tournament-final/verification.md).

## Tournament

Scenarios are the first scrimmage snap with two minutes or less left in Q2 or Q4 of each 2024 regular-season game. Q4 margins are within ±16 and Q2 margins within ±14 (240 Q2 and 193 Q4 situations). Then 100 per quarter are sampled (150 for the no-Prevent run, a separate draw). Each pairing plays every scenario 4 times from **both seats**, with the same seed for both seats. Coach X's score is ½[U_A(X as A) + 1 − U_A(Y as A)], where U_A is team A's end-of-half win probability. Above 0.500, X did better from identical situations. Intervals are 95% bootstrap intervals over scenarios. All 4,800 games completed, none unsupported.

| X vs Y | Q2 score [95% CI] | Q4 score [95% CI] |
| --- | --- | --- |
| Possession solver vs Empirical | **0.540** [0.533, 0.549] | **0.566** [0.545, 0.588] |
| Lindsey vs Empirical | 0.520 [0.513, 0.527] | 0.554 [0.532, 0.575] |
| Possession solver vs Lindsey | 0.517 [0.509, 0.524] | 0.506 [0.487, 0.526] |
| *No-Prevent solver vs Empirical (150 scenarios, 2 reps)* | 0.542 [0.533, 0.551] | 0.595 [0.568, 0.623] |

A score of 0.55 means that, from the same real situation, swapping in the solver for one team moves that team's end-of-half win probability by about 5 points on average, counting both seats.

As in the paper, deeper solving beats the depth-1 Lindsey baseline (Q2). Both approximations beat real behaviour by a wide margin. Here the gap between the two AI coaches is small: the paper's pseudo-full and half-game managers split 50.2–49.8, and possession solver vs Lindsey in Q4 here is 50.6.

## What equilibrium coaching does differently

All maps come from the possession solver's tables (`strategy_maps.json`). Choices whose values differ by less than about 0.1–0.3 points are effectively ties. Where a map flips back and forth from one second to the next, read it as a tie, not a rule.

**Two-minute drill** (`drill_mixtures.png`). Q4, down 3, 1st & 10 at the own 25, timeouts 2–3. The offense throws short until about 1:15, then deep (win probability 30.8% from 2:00). The equilibrium defense is Prevent throughout, which is the kernel artifact discussed below. Without Prevent, the offense's plan barely changes, the defense plays balanced man, and the offense's value rises to 32.9%. Tied in Q2 at the own 25 with 2:00 left, the possession is worth 50.06%: almost nothing to gain. The solver screens early, runs from about 1:20 to let the half end, and kneels in the last 10 s.

![Two-minute drill mixtures](drill_mixtures.png)

**Field goals, spikes and kneels** (`kick_and_kneel_maps.png`).
- Q4, down 3, 3rd down, no timeouts: with about 20 s or less left, the offense stops calling plays inside field-goal range and either kicks at once or spikes to kick on 4th down. The two are within 0.25 points of each other, so the stripes are ties.
- Tied in Q2 on 2nd down, the same switch comes only in the last 6 s.
- The right panel shows what a tied Q2 team gains by attacking instead of kneeling (1st & 10, timeouts 3–3). It peaks at 3.2 points near midfield with 20–30 s left. It is under 0.1 point in 18% of cells, mostly with less than 15 s left or deep in the team's own territory. There, kneeling costs nothing.

![Kick and kneel maps](kick_and_kneel_maps.png)

**Clock** (`clock_choices.png`). A running-clock dead ball at 2nd & 6 at the 50, timeouts 2–2, Q4.
- A trailing offense hurries. It calls its own timeouts only inside about 40 s (down 4 or more) or about 30 s (down 1–3).
- When the offense leads, the trailing defense stops the clock with a timeout at once. The exception is a defense down 5–8 with 15–45 s left, which lets the clock run (the offense drains it) and saves its timeouts for its own drive.
- The stripe of offense timeouts at 1:50 is a 0.1-point tie.

![Clock choices](clock_choices.png)

**Kickoffs** (`onside_gain` in the JSON; receiving team has 3 timeouts). A team trailing by 1–4 with no timeouts kicks onside for the rest of the half. A deep kick would let the receiver kneel out, and the onside kick is worth up to 4.1 points more at −1. With all three timeouts it kicks deep at −1 to −4 (an onside kick costs up to 4.4 points at −1). At −5 to −8 the two choices are within 0.4 points.

**Tries** (`two_point_gain`; Q4, timeouts 2–2, extra point 95.0%, two-point 47.9%). Going for two is right down 8 (worth up to 24 points) and down 4, and wrong up 1 (worth −3.9) or 2 after the score. Elsewhere the choice is driven by how the leaf separates adjacent margins, and that separation is not trustworthy. With 1:00 left and the opponent at its own 35, the leaf puts a 1-point lead at 46.7%, a 2-point lead at 69.2% and a 3-point lead at 73.4%. Football logic says the larger jump should be from 2 to 3 points, because a field goal beats a 1- or 2-point lead and only ties a 3-point lead. That is why the map says "kick" down 5. Read the try map as a property of the leaf; the tournament scores the tries in the full simulator.

**Decisions per half in the tournament** (`behaviour_per_half`; per team-half, counting both seats):

| | Q2 empirical | Q2 possession solver | Q4 empirical | Q4 possession solver |
| --- | --- | --- | --- | --- |
| Screens | 0.17 | 0.93 | 0.17 | 0.21 |
| Deep passes | 0.73 | 1.01 | 0.64 | 1.22 |
| Runs | 1.45 | 1.09 | 1.22 | 1.04 |
| Kneels | 0.47 | 0.13 | 0.59 | 0.71 |
| Spikes | 0 | 0.29 | 0 | 0.17 |
| Hurry-up dead balls | 0.68 | 1.12 | 0.71 | 0.73 |
| Timeouts | 0.91 | 0.70 | 0.72 | 0.67 |
| Two-point tries | 0 | 0.13 | 0 | 0.09 |
| Onside kicks | 0 | 0.01 | 0 | 0.05 |

The empirical coach never spikes, goes for two or kicks onside: its policies have no such actions.

## Insights from the half solver

`half` plays out whoever gets the ball next. We evaluated its calls on 2,098 Q2 and 1,219 Q4 run/dropback states from the 2025 regular season, with 1–120 seconds left and margins within ±14 and ±16, respectively. Each snap gets one vote. NFL shares use football-mdp's call-label weights. Special actions appear when the solver would replace an observed run or dropback. Q2 uses the win-probability leaf at the second-half kickoff. Q4 gives a tie half-credit.

**Prevent.** On matched states where the solver chooses a scrimmage play, its selected equilibrium calls Prevent **59.57% in Q2 and 68.15% in Q4**, versus **3.17% and 5.59%** in the NFL labels. Across all eligible snaps the labels flag 83 (3.96%) and 68 (5.58%). In Q4 the selected share reaches 77.13% in the last 30 seconds and 89.59% with the offense down 9+. It drops from 84.28% in the offense's own 1–39 to 47.05% inside the opponent's 40. Prevent comes first when all defenses tie, so high usage can coexist with little added value. [Prevent by margin, clock and field position](insights/prevent_usage.png)

In this fitted game, having Prevent available helps the starting defense on average. Removing it on the current snap while keeping later play fixed costs **0.09 win-probability points in Q2 and 0.16 in Q4**. It is worth at least 0.1 points on 39.28% and 44.54% of eligible snaps, respectively, and on zero of 196 Q4 snaps where the offense trails by 9+. Comparing full-half solves with both teams allowed Prevent versus neither gives the starting defense **+0.15 in Q2 and +0.35 in Q4**. In Q4 the gain is **+0.66** with the offense down 4–8, and **−0.32** with the offense up 1–3. The whole-half comparison includes each team's opportunity to defend later. These are estimates of the value of making the call available. [Prevent value](insights/prevent_value.png)

**Support.** Prevent accounts for 579 of 69,545 training snaps by weight (0.83%), with 14 of 28 offense × field cells empty. Only 13 weighted screens against Prevent support the 51–80 yards-to-goal cell used at the own 25. The published label requires at least 35 yards to goal in Q2, or a defensive lead and at least 25 yards to goal in Q4, in addition to late-half timing and alignment criteria. The fitted distribution can be applied outside that window. For instance, with the score tied in Q4, the model calls Prevent 48.84% and the label assigns zero by design. Sparse samples, extrapolation and label errors limit what the estimates say about a real NFL coverage change. [Label and support audit](https://github.com/commanderjcc/football-mdp/pull/106) · [One-play uncertainty analysis](https://github.com/commanderjcc/football-mdp/pull/108)

**Passing.** `half` substitutes screens before halftime and deep passes near the end of the game. With 61–90 seconds in Q2 it calls screens **26.4%** versus **3.8%** in the data. With 1–30 seconds in Q4 it calls deep **56.1%** versus **23.6%**. A Q4 offense down 9+ calls deep **88.0%** versus **31.3%**. At 1st-and-10 on the own 25 with two timeouts against three, down 3 in Q4, the solver calls short exclusively at 2:00 and 1:30, then deep exclusively at 1:00. Down 7 it has already switched to deep at 1:30. [Offense mixtures by clock and score](insights/offense_mixtures.png)

| Quarter and source | Run | Screen | Short | Deep | Kick, kneel or spike |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q2 half | 28.6% | 16.4% | 24.8% | 26.4% | 3.9% |
| Q2 NFL labels | 20.8% | 3.7% | 53.3% | 22.2% | — |
| Q4 half | 24.9% | 5.1% | 28.9% | 33.6% | 7.5% |
| Q4 NFL labels | 26.9% | 2.9% | 47.5% | 22.7% | — |

At the own 25 against fitted Prevent, screens trade 0.17 yards per call for fewer turnovers and a clock that runs more often. A tied Q2 offense kicking off after halftime screens almost exclusively at 2:00 in the own-25 example. Short passes move the chains nearly as often as deep ones and take far fewer sacks. With little time left, deep offers nearly three times the chance of gaining 20 yards. The JSON gives the same rates for all four defenses.

| Call | Yards per call¹ | First down or TD | Gains 20+ | Turnovers | Sacks | Incomplete or out of bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Run | 5.53 | 15.86% | 3.80% | 0.91% | 0.16% | 9.06% |
| Screen | 6.24 | 24.17% | 6.35% | 2.04% | 0.14% | 30.44% |
| Short | 6.41 | 27.41% | 5.59% | 3.41% | 0.82% | 50.49% |
| Deep | 6.65 | 29.73% | 16.12% | 4.58% | 15.38% | 47.56% |

¹ Includes sacks and credits zero yards on incompletions and lost balls. Clock-stop rates here count incompletions and out-of-bounds plays, excluding scores and changes of possession.

**Clock and special teams.** In Q4 at midfield with the offense up 3 (2nd-and-6, two timeouts each), the trailing defense saves its timeout at 0:40 through 0:15 under `half` and spends it under `possession`. Tied in Q2 at the own 45 (1st-and-10, three timeouts each, kicking off after halftime), attacking at 0:25 beats kneeling by **1.17 WP points** versus **2.66**. After a Q4 touchdown from down 5 at 2:00 with two timeouts each, going for two gains **8.33 WP points** over the extra point versus **−9.41**. A conversion puts the scorer up 3, so an opposing field goal ties. Down 3 at a kickoff with 1:00 and three timeouts each, onside gains **1.17 WP points** versus **−1.59**. [Half versus possession](insights/game_management.png)

Reproduce the [JSON](insights/summary.json) and four PNGs from the repository root after setting up the [football-mdp data links](../README.md#setup) and fitting the win-probability leaf. The command uses or creates separate full and no-Prevent `half` tables. On [BYU ORC](../docs/orc.md), cache Matplotlib on the login node with `uv run --locked --with matplotlib python -c 'import matplotlib'`, then run the analysis under CPU Slurm with `UV_OFFLINE=1`.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --locked --with matplotlib python scripts/insights.py
```

## Do real calls that agree with `half` do better?

On 20,521 real 2021–2025 end-of-half snaps, each win-probability point a real offensive call gives up against `half`'s equilibrium is associated with a **0.47 [0.32, 0.62]**-point smaller nflverse WP change on that play, after state controls. The association comes largely from 4th-down and clock decisions: 4th downs are 11% of snaps but carry half the residual covariance. For run and pass call types the evidence is weak and depends on the labels. With explicitly charted labels only, the slope is −0.08 [−0.23, +0.08]. Whole-game outcomes are too noisy to confirm it: the closer team won 54.1% [49.6, 58.4] of Q4 games. [Design, label sensitivity and caveats](real-game-validation/README.md)

## Maximizing EPA instead of win probability

**Question.** What if a coach maximizes expected points added (EPA) instead of win probability, and its defense minimizes the offense's EPA?

**Coaches** (`epa.py`). The EPA coaches run the same solvers with points instead of win probability as the value. A state is worth the margin plus the possessing team's expected points (EP), so the game stays zero-sum. The half's end is worth its margin, plus in Q2 the EP of the second-half kickoff. There is no kneel-out floor. EP is a gradient-boosted fit to nflverse's `ep` (holdout 2025: R² 0.970, RMSE 0.24 points; 0.960 and 0.25 in the final two minutes; `expected_points.json`), so it can be evaluated at any planning state. Values are linear in the margin, so the score never changes a decision and only margin 0 is solved.

- **EPA (one-snap)** maximizes each snap's EPA: the matrix game is scored by EP at the next snap, like Lindsey's frontier.
- **EPA possession solver** maximizes the possession's total EPA by backward induction. EPA telescopes, so that is the EP at the possession's end.

**Results** (same 2024 scenarios and protocol as above: 100 per quarter, 4 reps, both seats, all 4,800 games completed). Points are the net points scored by X's team over the rest of the half relative to Y's in the same seat. The win-probability coaches' points come from the original tournament's games.

| X vs Y | Q2 score | Q2 points | Q4 score | Q4 points |
| --- | --- | --- | --- | --- |
| EPA possession solver vs Empirical | **0.538** [0.530, 0.546] | **+1.18** [+0.95, +1.42] | 0.524 [0.503, 0.546] | **+1.15** [+0.88, +1.42] |
| EPA (one-snap) vs Empirical | 0.531 [0.524, 0.538] | +1.06 [+0.85, +1.27] | 0.526 [0.507, 0.544] | +0.87 [+0.64, +1.10] |
| Lindsey (win probability) vs EPA (one-snap) | 0.496 [0.488, 0.504] | −0.27 [−0.49, −0.03] | **0.533** [0.510, 0.556] | −1.24 [−1.54, −0.95] |
| *WP possession solver vs Empirical* | *0.540* | *+1.09* [+0.87, +1.31] | *0.566* | *+0.28* [+0.06, +0.48] |
| *Lindsey vs Empirical* | *0.520* | *+0.55* | *0.554* | *+0.19* [−0.05, +0.44] |

**How it does.**
- Against real coaches, maximizing EPA gains about 1.1–1.2 net points per half in both quarters, the most of any coach. That turns into +3.8 (Q2) and +2.4 (Q4) points of win probability.
- In Q2, maximizing EPA is almost the same as maximizing win probability. The EPA possession solver matches the win-probability solver against Empirical (0.538 vs 0.540), and one-snap EPA ties Lindsey (0.496).
- In Q4, it is not. The EPA coaches score more points but win less: 0.524 against Empirical, compared with 0.566 for the win-probability solver. Head to head, Lindsey beats one-snap EPA on win probability (0.533) while losing 1.24 points per half. The win-probability coach trades points for clock.
- The gap is what EPA cannot see. Per Q4 team-half, the EPA possession solver kneels 0.06 times (the win-probability solver kneels 0.71). It drains the clock 0.16 times (0.48) and calls 0.78 timeouts (0.67). It goes for two 0.29 times (0.09): two-point tries are worth 2 × 47.9% = 0.96 expected points against 0.95 for the extra point, a tie it breaks regardless of the score. Like the win-probability solvers, it throws far more screens and deep balls than real coaches.
- The cost lands mostly on leaders. Take the team that starts the scenario with the ball in Q4, counting a tie as half a win. When it leads, the EPA possession solver scores 95.6%, the same as real coaches (96.0%). The win-probability solver ends those halves by kneeling. When it trails, the EPA solver scores 25.6%, against 19.8% for real coaches. Outright wins are 23.0% against 17.1%. When behind, more expected points is close to more win probability.

Points per half are paired differences over the same scenarios and seeds. Their intervals are 95% bootstrap intervals over scenarios, like the scores. The behaviour counts pool every game a coach played in either tournament (`tournament-epa/games.jsonl` and `tournament/games.jsonl`).

## MCTS with expected points at the bottom

**Question.** Does Monte Carlo tree search do better with EP as its leaf heuristic instead of random rollouts?

**Coach** (`mcts-epa`, `EPAMCTSCoach` in `mcts.py`). Each decision searches the full simulator from scratch, opponent possessions included. There are no rollouts. Each trajectory descends the tree, expands one node and scores it with margin + EP. Pending tries and kicks use the EPA continuation, and a running-clock dead ball plays its clock decision before it is scored. Ends of the half are worth their points, as for the EPA coaches, so this coach maximizes expected net points, not win probability. Each side picks calls with UCB on its mean reward, which is the points gained since the root (14 points to a reward of 1). The mixed strategy is the visit frequencies. Exp3, which the original `mcts` coach uses, barely moved off uniform on gaps of a few points: on a synthetic field goal decision it chose the kick 15–31% of the time after 256–1,024 simulations, against 75–98% for UCB.

**Results** (`--quick`: 40 scenarios per quarter, 2 reps, both seats, solvers planned to 10 yards to go; 512 simulations per decision; all 960 games completed; `tournament-mcts-epa-quick/`). Quick intervals are wide; confirm with a full run before relying on them.

| X vs Y | Q2 score | Q2 points | Q4 score | Q4 points |
| --- | --- | --- | --- | --- |
| MCTS-EPA vs Empirical | 0.504 [0.488, 0.520] | +0.36 [−0.14, +0.85] | 0.503 [0.459, 0.547] | +0.59 [+0.07, +1.09] |
| MCTS-EPA vs EPA possession solver | 0.477 [0.462, 0.493] | −0.72 [−1.25, −0.19] | 0.466 [0.425, 0.509] | −1.09 [−1.66, −0.56] |
| MCTS-EPA vs WP possession solver | 0.483 [0.465, 0.501] | −0.38 [−0.93, +0.17] | **0.403** [0.356, 0.447] | +0.03 [−0.61, +0.70] |
| *MCTS (Exp3, rollouts, 256 simulations) vs Empirical* | *0.470* | | *0.438* | |
| *MCTS (Exp3, rollouts, 256 simulations) vs WP possession solver* | *0.424* | | *0.375* | |

**How it does.**
- It now plays real coaches even on wins and outscores them in Q4 by about half a point per half. The rollout version lost to real coaches in both quarters, although at half the simulation budget (italic rows, from PR #12's quick run).
- It does not reach the solver it approximates. The EPA possession solver outscores it by 0.7 (Q2) and 1.1 (Q4) points per half.
- Like the other EPA coaches, it loses Q4 wins to the win-probability solver (0.403) with no points edge: it does not value running out the clock.
- At about 2.5 seconds per decision on one CPU, the 960 games took an hour on a 24-CPU node.

## Tests the conjectures have survived (and where they are weakest)

**Win-probability leaf.** Fit on 2021–24 regular-season snaps (158,717) and scored on the untouched 2025 season (38,770 snaps):

| | log loss | Brier |
| --- | --- | --- |
| 2025, all snaps | 0.5044 | 0.1706 |
| 2025, final two minutes of a half | 0.4085 | 0.1367 |
| nflverse `wp` (no spread) on the same 2025 snaps | 0.5010 / 0.4134 late | 0.1689 / 0.1366 late |

The leaf is as good as nflverse's model and slightly better in the final two minutes, which is where it is used. Its weakest point is how it separates adjacent margins late in Q4 (see Tries above). The solver uses that separation at every possession end. Its calibration by decile is in `win_probability.json`. Monotone constraints encode what can never reverse: more lead, field position or own timeouts never hurt, opponent timeouts never help, and an earlier down or shorter distance never hurts. The down constraint was added after a test failed. Without it, the one-snap coach spiked away downs at 1st-and-goal, because the unconstrained fit barely separated 1st from 2nd down inside the 10. With it, the holdout score improved slightly (log loss 0.5048 → 0.5044).

**Planning model vs simulator.** The solver never sees penalties, plans on a 1-second clock and caps distance at 20. All three are tested at once by the tournament, which runs the full simulator. Despite them, the solver beats real behaviour from every quarter and seat. Planned timeout delays were checked directly against the simulator's conditional draw (test `test_timeout_delay_is_conditioned_below_the_boundary`).

**Prevent.** The shipped kernel makes Prevent nearly dominant for the defense in two-minute situations, so equilibrium defenses call it almost every snap. commanderjcc/football-mdp#106 and commanderjcc/football-mdp#108 show the Prevent cells rest on about 0.8% of snaps and are label-dependent. The no-Prevent row shows the offense-side gain does not depend on them. Defensive call mixtures below should still be read as "what the model's Prevent estimate implies", not advice.

**Not tested here.**

- Whether real coaches who play closer to the solver win more often. That would be the paper's Section 3 validation, and it needs mapping observed tempo and timeout decisions to the action set.
- Posterior uncertainty in the decisions. commanderjcc/football-mdp#108 does this for one-play games; repeating it per possession means solving the tables at many kernel draws.
- Overtime. A Q4 tie scores ½.

## Trying to beat the half solver

`half` (PR #13) solves every margin's possession together and plays the opponent's possession out. Three cheap ideas were tested against it on ORC (24-CPU node, 16 workers). All are opt-in coach names in `scripts/tournament.py`; `half` stays the default. Scores are X's score as in the tournament above, with both seats and 95% bootstrap intervals over scenarios. "All scenarios" is the whole 2024 pool (240 Q2, 193 Q4). An interval that covers 0.500 against `half` is a tie. The runs used this branch on top of c61d96e. The later merge of #17 only adds an opt-in `kick_at_zero` flag to `possession.py`, off for these coaches, so the `half` tables are unchanged.

**1. Prevent variants.** The kernel's Prevent cells rest on about 0.8% of snaps, and a no-Prevent possession solver did better in Q4. Variants:
- `half_no_prevent`: neither side plans for or calls Prevent.
- `half_shrunk`: Prevent's mechanism, gain and sack laws are moved halfway to the mean of the other three calls (`--prevent-shrink 0.5`).
- `half_robust`: its offense plans as if the defense had no Prevent, but its defense keeps the full tables.

| X vs `half` | Run | Q2 | Q4 |
| --- | --- | --- | --- |
| `half_no_prevent` | quick: 40 × 2, yards to go ≤ 10 | 0.487 [0.466, 0.507] | 0.522 [0.487, 0.559] |
| | all scenarios × 6, yards to go ≤ 10 | 0.499 [0.495, 0.503] | 0.502 [0.494, 0.510] |
| | 100 × 4, yards to go ≤ 20 | 0.502 [0.496, 0.509] | 0.494 [0.478, 0.508] |
| `half_shrunk` | quick | 0.509 [0.499, 0.520] | 0.491 [0.463, 0.519] |
| | all scenarios × 6, ≤ 10 | 0.500 [0.497, 0.504] | **0.488 [0.480, 0.495]** |
| | 100 × 4, ≤ 20 | 0.503 [0.495, 0.510] | 0.495 [0.479, 0.511] |
| `half_robust` | quick | 0.485 [0.467, 0.504] | 0.494 [0.469, 0.516] |

Every interval covers 0.500 except shrunk Q4 in one run, which is a loss. Against `empirical` the variants score the same as `half` within noise (`summary.json` in each directory). **Verdict: tie.** The no-Prevent possession solver's 0.595 came from a different scenario draw. Removing Prevent does not change how well `half` plays.

**2. Exploiting real coaches (`half_exploit`).** Every solver coach plays the equilibrium, which guards against any opponent. `half_exploit` keeps `half`'s solved values. At each snap, instead of the equilibrium mix, it plays the call that best answers `EmpiricalPolicy`'s observed mix for that down and distance (offense: the best row against the empirical defense mix; defense: the best column against the empirical offense mix). Clock, tries and kickoffs are `half`'s. The table gives the paired gain over `half`, both against `empirical`, from the same run (`scripts/paired_gain.py`, bootstrap over scenarios):

| Run | Gain over `half`, Q2 | Gain over `half`, Q4 | `half_exploit` vs `half`, Q2 / Q4 |
| --- | --- | --- | --- |
| all scenarios × 6, ≤ 10, opponent model = exploited model | +0.007 [+0.001, +0.013] | +0.015 [+0.001, +0.029] | 0.500 / 0.497 (tie) |
| same, opponent fit on 2024, exploit fit on 2021–23 | +0.007 [+0.001, +0.013] | +0.009 [−0.005, +0.023] | — |
| all scenarios × 4, ≤ 20, new seed | +0.003 [−0.004, +0.010] | +0.011 [−0.009, +0.030] | 0.496 [0.492, 0.501] / 0.502 [0.492, 0.512] |
| all scenarios × 12, ≤ 20, new seed | **+0.008 [+0.004, +0.012]** | +0.011 [−0.000, +0.023] | — |

In the 12-rep run `half_exploit` scores 0.550 [0.547, 0.553] in Q2 and 0.585 [0.572, 0.597] in Q4 against `empirical`; `half` scores 0.542 [0.539, 0.545] and 0.574 [0.562, 0.586]. **Verdict:** against real-coach behaviour, exploiting the observed call mix adds about 0.8 points in Q2. That gain holds at full fidelity and when the exploited model is fit on earlier seasons than the opponent. In Q4 the gain is about 1 point in every run. Its interval excludes zero only in the first, matched-model run; in the full-fidelity and held-out-model runs it reaches zero. Head to head, `half_exploit` ties `half`. A coach that knows the opponent can still be exploited in turn, so it stays opt-in. Against real coaches it is the best coach measured here. As an opponent-agnostic equilibrium coach, `half` remains the best.

**3. Not tried.** Planning with penalties folded into the laws needs penalty yardage, down and clock laws for each call. It did not fit the time box. The other known approximations (yards-to-go cap, margin cap, Q2 halftime leaf) had no cheap test with a clear expected gain.

## Whole game

The `half` solver plans only the last two minutes of a half and values Q2's end with the nflverse leaf. The opt-in `game` coach (`GameCoach`, `whole.py`) extends the same exact backward induction to all 1,800 seconds of each half. The first half ends at the solved second-half kickoff, so no leaf is used anywhere. The planner models the Q1/Q3 break (the clock stops and the same possession and timeouts resume) and out of bounds restarting on the ready signal before 2:00 of Q2 and 5:00 of Q4. Margins run to ±21, giving 129 tables and about 60 GB at half precision.

**Run.** ORC job 16436360 on one 128-core node took 3 h 1 min. Solving the second half took 25 min and the first half 40 min. The tournament took 40 min for 7,608 games, with both seats and 4 reps per scenario.

**Sanity check.** Inside Q4's last 2:00, the second-half tables should match the `half` tables, since only the margin cap differs. Over margins −8..8 the largest gap is 0.0005, which is half-precision rounding (`solve.json`).

| Start (2024 situations) | X vs Y | Score [95%] | Net points [95%] | Scenarios |
| --- | --- | --- | --- | --- |
| Opening kickoff | `game` vs `empirical` | **0.750 [0.719, 0.779]** | +4.23 [+3.42, +5.04] | 400 |
| Second-half kickoff | `game` vs `empirical` | **0.642 [0.625, 0.657]** | +1.00 [+0.59, +1.37] | 272 |
| Late Q4 | `game` vs `empirical` | 0.584 [0.567, 0.600] | +0.41 [+0.27, +0.55] | 193 |
| Late Q4 | `game` vs `half` | 0.500 [0.500, 0.501] | +0.01 [+0.00, +0.02] | 193 |
| Late Q4 | `half` vs `empirical` | 0.584 [0.567, 0.603] | +0.41 [+0.27, +0.55] | 193 |

Scores are X's win probability at the end of the game against Y from the same situation (ties count ½). **Verdict:** planning the whole game gains much more than planning the end of a half. From the opening kickoff, `game` wins 75% of games against replayed NFL behaviour. From the second-half kickoff it wins 64%. In the last two minutes `game` and `half` are indistinguishable, as the sanity check predicts.

![Win probability over the game and at halftime](whole-game/values.png)

**Win probability over the game.** The solver's value for 1st & 10 at the own 25 (solid) tracks the nflverse leaf (dashed) through the first half. At halftime it jumps to the second-half kickoff. In the second half the solver mostly values the leading team above the leaf and the trailing team below it. The solver's halftime curve (right) is a smooth version of the leaf. It gives a tied receiving team about 5 percentage points more (0.553 vs 0.503).

![Fourth-down choices](whole-game/fourth_down.png)

**Fourth down.** Tied with three timeouts each, the solver goes for it on 4th & 1 from anywhere on the field in every panel. Early in the game it goes for it on about 48% of the map, up to 4th & 7 to 8 between the 20s. At 5:00 of Q4 it goes for it on 71% and almost never punts. With 0:30 left it punts from its own half on all but short yardage, because a tie is worth ½ and overtime is not modelled.

![Offense tempo](whole-game/tempo.png)

**Tempo.** At 2nd & 6 at midfield, a trailing offense hurries for nearly the whole game, and a leading offense drains the clock. A tied offense plays at normal tempo early, and drains in the second half. Before halftime every margin hurries and then calls a timeout, as in the `half` two-minute drill.

**Caveats.** Everything rests on the shipped kernel and simulator, so these are gains against replayed coaching inside this model, not against real teams. Margins beyond ±21 are planned at ±21. Ties at the end of Q4 count ½ and there is no overtime. The kernel's play laws do not depend on the clock, so the plan cannot reflect, for example, defenses playing softer late in games. Yards to go are capped at 20, as in `half`.

## Reproduce

```sh
uv run python scripts/fit_win_probability.py                   # leaf + win_probability.json (~15 s)
OMP_NUM_THREADS=1 uv run python scripts/tournament.py \
    --season 2024 --scenarios 100 --reps 4 --workers 6              # tables (~45 min on 6 workers, cached) + 4,800 games
OMP_NUM_THREADS=1 uv run python scripts/tournament.py --no-prevent --pairs "possession|empirical" \
    --reps 2 --workers 6 --output reports/tournament-no-prevent
OMP_NUM_THREADS=1 uv run --with matplotlib python scripts/strategy_maps.py
uv run python scripts/fit_expected_points.py                    # EP model + expected_points.json (~5 s)
OMP_NUM_THREADS=1 uv run python scripts/tournament.py --pairs "epa|empirical,epa-possession|empirical,lindsey|epa" \
    --scenarios 100 --reps 4 --workers 24 --output reports/tournament-epa         # 38 min on 24 ORC CPUs
sbatch scripts/tournament.sbatch --quick --pairs "mcts-epa|empirical,mcts-epa|possession,mcts-epa|epa-possession" \
    --mcts-simulations 512 --mcts-depth 80 --output reports/tournament-mcts-epa-quick  # 1 h on 24 ORC CPUs
# Trying to beat half (ORC: sbatch with 24 CPUs, 180 GB, --workers 16; about 1 h cold, minutes warm)
V='half|empirical,half_no_prevent|half,half_no_prevent|empirical,half_shrunk|half,half_shrunk|empirical'
python scripts/tournament.py --quick --output reports/tournament-variants-quick --pairs "$V,half_robust|half,half_robust|empirical"
python scripts/tournament.py --max-to-go 10 --scenarios 250 --reps 6 --seed 7 --output reports/tournament-variants-allscen --pairs "$V"
python scripts/tournament.py --scenarios 100 --reps 4 --output reports/tournament-variants --pairs "$V"
python scripts/tournament.py --max-to-go 10 --scenarios 250 --reps 6 --seed 7 --output reports/tournament-exploit-allscen \
    --pairs 'half|empirical,half_exploit|empirical,half_exploit|half'
python scripts/tournament.py --max-to-go 10 --scenarios 250 --reps 6 --seed 7 --empirical-seasons 2024 \
    --exploit-seasons 2021-2023 --output reports/tournament-exploit-oos --pairs 'half|empirical,half_exploit|empirical'
python scripts/tournament.py --scenarios 250 --reps 4 --seed 11 --output reports/tournament-exploit \
    --pairs 'half|empirical,half_exploit|empirical,half_exploit|half'
python scripts/tournament.py --scenarios 250 --reps 12 --seed 13 --output reports/tournament-exploit-12reps \
    --pairs 'half|empirical,half_exploit|empirical'
uv run python scripts/paired_gain.py 'half_exploit|empirical' 'half|empirical' reports/tournament-exploit/games.jsonl.gz
# Whole game (ORC: 128 CPUs, 500 GB, about 3 h; tables about 60 GB)
sbatch scripts/whole_game.sbatch
```

Solved tables are cached as half-precision snap values under `data/game/tables/<fingerprint>/` (about 30 MB each; Git-ignored). The fingerprint covers the kernel parameters, the leaf, the planning code and the models' context. On this VM, scikit-learn's histogram trees must run with one OpenMP thread (`value.py` pins it), or they run about 100 times slower.

Files: `tournament/`, `tournament-no-prevent/`, `tournament-epa/` and `tournament-mcts-epa-quick/` (`summary.json`, every game in `games.jsonl`, `scenarios.csv`), the `tournament-variants*/` and `tournament-exploit*/` runs (games gzipped, `paired_gain.json` where computed), `strategy_maps.json` and figures, `win_probability.json`, and `whole-game/` (`solve.json`, `maps.json`, figures, `summary.json`, games gzipped).
