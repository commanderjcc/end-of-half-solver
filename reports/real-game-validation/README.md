# Do real play calls that agree with `half` do better?

**Question.** When an NFL offense's real end-of-half call is closer to what the `half` solver recommends, does the play go better? This is the football version of the validation in Melville, Mott, Archibald and Grimsman (SSAC 2025). Across 2,296 real 2023 games, the manager whose decisions were closer to their model's won 52.7% of the time (p = 0.0045).

**Answer.** Regret against `half` is associated with a smaller nflverse WP change on the play. Each WP point a real call gives up against `half`'s equilibrium is associated with a **0.47 [0.32, 0.62]**-point smaller nflverse WP change. That holds after controlling for the pre-snap state, with game-clustered intervals. The association comes largely from **4th-down and clock decisions**. Fourth downs are 11% of snaps but carry 50% of the residual covariance. **For run and pass call types, the evidence is weak and depends on how the call labels are built.** With explicitly charted labels only, the run/pass slope is −0.08 [−0.23, +0.08]. A whole-game comparison like the baseball paper's is too noisy to confirm anything: the closer team won 54.1% [49.6, 58.4] of Q4 games (p = 0.08).

## Data and scoring

- **Snaps.** These are 2021–2025 regular-season plays with 1–120 seconds left in Q2 or Q4: every run, pass, kneel, spike, field goal and punt on downs 1–4. This matches "the first snap at 2:00 or less and every snap after it." [`score_counts.json`](score_counts.json) accounts for every play:

  | Step | Plays |
  | --- | ---: |
  | In the window | 24,358 |
  | − run/pass plays without a football-mdp label | 324 |
  | − outside the solver's scope (margin beyond ±14 in Q2 or ±16 in Q4, timeouts or yardline out of range) | 3,502 |
  | = in scope | 20,532 |
  | − real action the model rules out at that state (for example, a spike) | 11 |
  | **= scored, all with nflverse WP before and after** | **20,521** (1,288 games) |

  The solver plans yards-to-go up to 20, so 232 snaps with longer distances are looked up at 20.
- **Equilibrium.** For each snap, `half`'s tables give the equilibrium value V\*, the offense mixture π\* over run, screen, short, deep, kneel, spike, field goal and punt, and the defense mixture σ\*. They are looked up at that exact clock second, yardline, down, distance, both teams' timeouts, margin and (in Q2) second-half receiver. These are the final-tournament tables: fingerprint `0c1ebafe4cddf002`, all four defense calls, max-to-go 20. [`manifest.json`](manifest.json) records the fit seasons and the SHA-256 of every fitted input and source file. The kernel was fit on **2022–23** and the win-probability leaf on **2021–24**.
- **Regret** is V\* − u(call, σ\*), the win probability the observed call gives up against `half`'s defense. It is zero, up to float16 table precision (minimum −1e−6), for any call in the equilibrium support. For soft labels, regret is averaged over the label probabilities. σ\* comes from the pre-snap state and the fitted laws only. Lookup never uses the scored snap's realized defense or outcome.
- **Outcome.** The outcome is the offense's nflverse `home_wp_post − home_wp` on that play. nflverse leaves `home_wp_post` empty only on kneels (1,551). Those use the next row's `home_wp`, keeping the source order. The outcome is nflverse's WP model, not a ground truth.

Mean regret is 0.36 WP points per snap: 0.27 in Q2 and 0.51 in Q4. 42% of snaps have zero regret and the 99th percentile is 5.0 points. Of the 301 snaps with regret above 4 points, **164 (54.5%) are 4th downs**: 77 field goals, 39 punts and 48 go-for-it plays.

## Design

**Primary analysis (snap level).** OLS of the play's nflverse WP change on the call's regret. The controls are:
- cubics in both nflverse WP and `half`'s V\*
- clock, with its square and a Q4 interaction
- yardline, with its square
- down and log distance
- both teams' timeouts
- margin bins with Q4 interactions
- the point spread and a constant

Standard errors are clustered by game, with CR1 degrees of freedom from the design rank. The call is made after the state is known, so the controls are pre-treatment. The slope is an association, not the causal value of a call.

**Why the slope need not be −1.** A one-for-one slope would require nflverse's expected post-snap WP to equal `half`'s action value for that state and call. That needs three things: compatible continuation values, labels that capture the intended call, and defenses that play σ\*. None holds exactly. `half` values optimized play to the end of the half. nflverse values the next recorded state under historical behaviour, including the next clock state. Both metrics also take the same state inputs. The linear WP and V\* controls absorb the direct difference, but nonlinear state and team effects can remain. So a slope between 0 and −1 shows the direction is right, not that `half` is calibrated.

## Results

Signed slopes are the nflverse WP change per WP point of regret. Intervals are 95% and game-clustered.

**Headline and label sensitivity.** "Explicit" labels are designed runs, FTN-charted screens and known RPOs, all of which are recorded before the snap. Other screen/short/deep labels rely on target depth, release or trajectory evidence, or how long a non-throw lasted. Those features can encode what happened on the snap. Sacks, completions and clock use move them and the WP change together, in a direction that cannot be signed. The "pre-snap pass-subtype mix" keeps each row, its run/dropback split and special calls fixed. It replaces only the screen/short/deep weights, using a random forest on pre-snap state fitted on the other seasons, then reapplies the solver's per-call regrets.

| Sample | Snaps | Published labels | Pre-snap pass-subtype mix |
| --- | ---: | ---: | ---: |
| **All snaps** | 20,521 | **−0.474 [−0.623, −0.325]** | |
| Explicit labels plus kicks and clock calls | 8,030 | −0.568 [−0.770, −0.366] | |
| Explicit labels, run/pass only | 4,115 | −0.075 [−0.227, +0.077] | |
| Run/pass | 16,606 | −0.283 [−0.455, −0.110] | −0.246 [−0.421, −0.071] |
| Downs 1–3 run/pass | 15,975 | −0.230 [−0.357, −0.103] | −0.135 [−0.263, −0.006] |
| 2025, all calls | 4,104 | −0.490 [−0.717, −0.264] | −0.432 [−0.673, −0.191] |
| 2025, run/pass | 3,317 | −0.247 [−0.524, +0.029] | −0.086 [−0.383, +0.211] |

With a constant pass-subtype mix instead, downs 1–3 run/pass gives −0.136 [−0.282, +0.009].

**Which decisions carry it.**

| Sample | Snaps | Slope |
| --- | ---: | ---: |
| Q2 | 12,492 | −0.417 [−0.542, −0.293] |
| Q4 | 8,029 | −0.479 [−0.656, −0.302] |
| Contested states (WP 10–90%) | 15,862 | −0.494 [−0.650, −0.337] |
| No kneels | 18,970 | −0.460 [−0.613, −0.307] |
| No field goals or punts | 18,470 | −0.341 [−0.511, −0.171] |
| Downs 1–3 only | 18,210 | −0.371 [−0.525, −0.217] |
| Run/pass only | 16,606 | −0.283 [−0.455, −0.110] |

| Subset | Share of snaps | Share of residual regret × WP-change covariance |
| --- | ---: | ---: |
| 4th downs | 11.3% | 50.0% |
| Not run/pass (kneel, spike, field goal, punt) | 19.1% | 54.5% |
| Kneels | 7.6% | 5.4% |

The two groups overlap: 4th-down field goals and punts are in both.

**Other outcomes and checks.**

| Check | n | Slope |
| --- | ---: | ---: |
| Spread-informed nflverse WPA (`vegas_home_wp`), all | 20,521 | −0.324 [−0.486, −0.163] |
| Spread-informed WPA, 2025 | 4,104 | −0.175 [−0.458, +0.107] |
| Spread-informed WPA, run/pass | 16,606 | −0.309 [−0.504, −0.113] |
| Placebo: the immediately preceding snap's WP change, same drive | 15,177 | −0.058 [−0.139, +0.024] |
| Drive WP change on the drive's mean regret (post-treatment, descriptive) | 5,187 drives | −1.138 [−1.784, −0.491] |
| Agree (π\* on the call), per SD (0.42) | 20,521 | +0.34 [+0.24, +0.44] WP points |

- **The 2025 split** is out of sample for the kernel (2022–23) and the leaf (2021–24) only. Its labels come from the same football-mdp pipeline, so the same-snap labeling pathway is unchanged, and the 2025 headline row covers all calls.
- **The placebo interval is compatible with zero.** It does not rule out bad-drive confounding, because current pre-snap WP already contains the lagged outcome. It also does not test same-snap label leakage.

**Paired comparison, as in the baseball paper.** These are game-halves in which both teams ran in-scope scrimmage plays. The closer team is the one with lower mean regret over non-kneel snaps. Intervals are Wilson. Games without a recorded result and tied games drop out of the raw Q4 test. The pooled row would treat a game's Q2 and Q4 pairs as independent, so it is not reported.

| | Pairs | Closer team did better | p |
| --- | ---: | ---: | ---: |
| Q4, won the game (raw) | 492 | 54.1% [49.6, 58.4] | 0.08 |
| Q2, beat its state-expected WP | 920 | 52.1% [48.8, 55.3] | 0.22 |
| Q4, beat its state-expected WP | 495 | 50.5% [46.1, 54.9] | 0.86 |

![nflverse WP change by regret bin](regret_vs_wp.png)

The bin effects are estimated jointly with the state controls and are relative to zero-regret plays, with game-clustered 95% intervals. The gray dashes mark a one-for-one benchmark, each bin's mean regret relative to the zero bin. That benchmark is not expected to hold (see Design). The 4+ bin sits at −4.24 [−5.68, −2.80] points against a benchmark of −8.05.

## What it supports and what it doesn't

- **Supported:** across the combined decision set, real calls with higher regret against `half` go with smaller nflverse WP changes from the same state. This holds in Q2, Q4, contested states and 2025, and without kneels.
- **Mostly 4th-down and clock decisions.** Fourth downs alone carry half the residual covariance. Dropping field goals and punts cuts the slope to −0.34.
- **Run and pass call types are not established.** With explicit labels only, the run/pass slope is −0.08 [−0.23, +0.08]. In 2025 the explicit run/pass slice is 764 designed runs with no charted screens or RPOs. Replacing the outcome-informed pass subtypes with a pre-snap estimate leaves −0.09 [−0.38, +0.21] for 2025 run/pass. The pooled run/pass association is real but could partly be label leakage.
- **Not causal.** Regret is not randomized. The controls do not cover what the play-caller sees, such as personnel, matchups, the defense's look or injuries. The tests here also do not separate `half` from generic late-game rules of thumb that a simpler model might share.
- **The outcome is a model.** nflverse WP is fitted from historical play. Its spread-informed variant gives a smaller pooled slope (−0.32), and its 2025 interval includes zero.
- **Defense calls are not tested**, because their labels are mostly inferred.
- **Whole-game outcomes are too noisy.** The paired tests can only detect effects of roughly 3 to 4 percentage points or more. The raw Q4 comparison points the same way as the baseball paper's 52.7% but is not significant, and game state confounds it.

## What this means for the talk

When real coaches make the 4th-down and clock calls that `half` says give up win probability, those plays tend to go worse by nflverse's own WP model, from the same situation. That is evidence the solver's game-management advice carries signal outside its own model. Real data can't yet confirm the play-call mixtures, or show that following `half` wins more games.

## Reproduce

1. **`score`** needs the solved `half` tables (about 4 CPU-hours to build, or reuse a cache). It used 5 GB and took 15 minutes as ORC Slurm job 16258319 (CPU only, account `dg77`).
2. **`table`** joins the scored snaps with nflverse play-by-play and writes the committed [`snaps.csv.gz`](snaps.csv.gz) and [`manifest.json`](manifest.json).
3. **`analyze`** reads only `snaps.csv.gz` and `score_counts.json`, and reproduces every number here in seconds.

```bash
uv run python scripts/real_game_validation.py score    # writes data/validation/snaps.parquet
uv run python scripts/real_game_validation.py table
uv run --with matplotlib python scripts/real_game_validation.py analyze
```

`snaps.csv.gz` has one row per scored snap. Columns:
- state, spread and label provenance (`offense_label_source`)
- label probabilities `p_*`, equilibrium mixture `pi_*` and per-call regrets `regret_*` for all eight calls, plus V\*
- nflverse and spread-informed WP before and after the play
- the previous snap's id, the drive's closing WP and the game result

[`summary.json`](summary.json) holds every estimate above. The pre-snap mix uses scikit-learn's random forest (100 trees, minimum leaf 150, seed 28).
