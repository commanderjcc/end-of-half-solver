# Do real play calls that agree with `half` do better?

**Question.** When an NFL offense's real end-of-half call is closer to what the `half` solver recommends, does the play go better? This is the football version of the validation in Melville, Mott, Archibald and Grimsman (SSAC 2025). Across 2,296 real 2023 games, the manager whose decisions were closer to their model's won 52.7% of the time (p = 0.0045).

**Answer.** Yes, on a play-by-play basis. Each WP point a real call gives up against `half`'s equilibrium costs **0.47 [0.32, 0.62]** points of realized nflverse win probability on that play. That holds after controlling for the pre-snap state, and the interval comes from game-clustered errors. The effect has the predicted sign in every subset, holds in 2025 (out of sample for both the kernel and the leaf), and a placebo is null. A baseball-style whole-game comparison is too noisy to confirm it: the closer team won 54.1% [49.6, 58.4] of Q4 games (p = 0.08).

## Data and scoring

- **Snaps.** These are 2021–2025 regular-season plays with 1–120 seconds left in Q2 or Q4. Every run, pass, kneel, spike, field goal and punt on downs 1–4 counts, which is "the first snap at 2:00 or less and every snap after it." A play is in the solver's scope when it has a yardline of 1–99, timeouts of 0–3 and a margin within ±14 (Q2) or ±16 (Q4). Of 24,358 plays in the window, 20,521 were scored, from 1,288 games ([`score_counts.json`](score_counts.json)). The drops are 3,502 out of scope (mostly large margins), 324 run/pass plays without a football-mdp label, and 11 real actions the model rules out at that state (for example, a spike).
- **Equilibrium.** For each snap, `half`'s tables give the equilibrium value V\*, the offense mixture π\* over run, screen, short, deep, kneel, spike, field goal and punt, and the defense mixture σ\*. These are the final-tournament tables (fingerprint `0c1ebafe4cddf002`, all four defense calls, max-to-go 20) at that exact clock second, yardline, down, distance, both teams' timeouts, margin and (in Q2) second-half receiver.
- **Agreement.** The primary measure is **regret** = V\* − u(call, σ\*): the win probability the observed call gives up against `half`'s defense. It is 0 for any call in the equilibrium support and is never negative. For soft labels (screen versus short, and calls inferred from latent evidence), regret is averaged over the label probabilities. The secondary measure is **agree**, the probability π\* puts on the observed call.
- **Outcome.** The outcome is the offense's nflverse `home_wp_post − home_wp` on that play. For kneels, which have no `wp_post`, the next row's `home_wp` is used. The nflverse WP model is independent of `half`.

Mean regret is 0.36 WP points per snap: 0.27 in Q2 and 0.51 in Q4. 42% of snaps have zero regret, the median is 0.04 points and the 99th percentile is 5.0 points. Large regrets are mostly passes, field goals and punts. 4th-down calls make up about 40% of snaps with regret above 4 points.

## Design

**Primary analysis (snap level).** The design is OLS of the play's WP change on the call's regret. The controls are cubics in both nflverse WP and `half`'s V\*, clock (with its square and a Q4 interaction), yardline (with its square), down, log distance, both teams' timeouts, margin bins (with Q4 interactions), the point spread, and a constant. Standard errors are clustered by game. The call is chosen after the state is known, so these controls are all pre-treatment. If `half` were exactly right and NFL defenses played σ\*, the slope would be −1. A real defense that is not playing σ\* can make it shallower or steeper.

**Robustness checks.**
1. **Placebo.** The same regression uses the *previous* play's WP change on the same drive. A call cannot change the play before it, so the slope should be 0.
2. **Drive level.** This regresses the drive's WP change, from its first in-scope snap to its last play, on mean regret with start-of-drive controls. Later snaps' states depend on earlier outcomes, so this is post-treatment and descriptive only.
3. **Baseball-style paired comparison.** This uses game-halves in which both teams ran in-scope scrimmage plays. Each team's regret is its mean regret over non-kneel snaps. The raw version asks whether the closer team won the game (Q4 only, ties dropped). The adjusted version asks whether the closer team gained more WP than its pre-snap states predicted, summing controls-only residuals.

## Results

Slope is realized WP lost per WP point of regret (the model predicts about 1). "Per SD" is the change in WP points on the play per standard deviation of regret. Intervals are 95% and game-clustered.

| Sample | WP lost per point of regret | Per SD of regret (WP points) | Snaps | Games |
| --- | ---: | ---: | ---: | ---: |
| **Primary: all snaps** | **0.47 [0.32, 0.62]** | **−0.59 [−0.78, −0.41]** | 20,521 | 1,288 |
| Q2 only | 0.42 [0.29, 0.54] | −0.27 [−0.35, −0.19] | 12,492 | 1,255 |
| Q4 only | 0.48 [0.30, 0.66] | −0.87 [−1.20, −0.55] | 8,029 | 1,029 |
| Run/pass calls only (no kneel, spike, FG, punt) | 0.28 [0.11, 0.46] | −0.31 [−0.51, −0.12] | 16,606 | 1,280 |
| Hard labels only (label probability ≥ 0.99) | 0.61 [0.43, 0.80] | −0.75 [−0.98, −0.53] | 12,657 | 1,279 |
| Contested states (WP 10–90%) | 0.49 [0.34, 0.65] | −0.67 [−0.88, −0.46] | 15,862 | 1,233 |
| 2025 only (out of sample for kernel and leaf) | 0.49 [0.26, 0.72] | −0.61 [−0.89, −0.33] | 4,104 | 260 |
| *Placebo: previous play's WP change* | *0.06 [−0.02, 0.14]* | *−0.08 [−0.19, +0.03]* | 15,334 | 1,274 |
| *Drive WP change on mean regret* | *1.14 [0.49, 1.78]* | *−0.94 [−1.47, −0.41]* | 5,187 drives | 1,288 |

With the **agree** measure, each SD of π\*(call) (0.42) is worth +0.34 [0.24, 0.44] WP points on the play.

**Paired comparison** (the closer team is the one with lower mean regret; Wilson intervals):

| | Pairs | Closer team did better | p |
| --- | ---: | ---: | ---: |
| Q4, won the game (raw, as in the baseball paper) | 492 | 54.1% [49.6, 58.4] | 0.08 |
| Q2, beat its state-expected WP | 920 | 52.1% [48.8, 55.3] | 0.22 |
| Q4, beat its state-expected WP | 495 | 50.5% [46.1, 54.9] | 0.86 |

![WP change on the play by regret bin](regret_vs_wp.png)

The dots show the state-adjusted WP change on the play by regret bin, with 95% intervals that are not clustered. The gray dashes show where each bin would sit if every point of regret were lost one-for-one. Up to about 1 point of regret the data track the one-for-one line. Beyond that, real plays lose less than `half` predicts.

## What it supports and what it doesn't

- **Not causal.** Regret is not randomized. The controls cover the state `half` sees plus the spread, but not what the play-caller sees: personnel, matchups, the defense's pre-snap look, injuries, or the quarterback. A team that chooses badly may also execute badly. The null placebo rules out the simplest form of this (teams that are "having a bad drive"), but not confounders specific to the play.
- **Shallower than −1.** Real defenses do not play σ\*, and the kernel and leaf are fitted, so a slope of 0.47 is consistent with `half`'s regrets being directionally right but overstated, particularly the largest ones. It does not show that `half` is calibrated.
- **Soft labels attenuate.** Screen versus short, and some run/pass splits, are inferred. Measurement error in the call biases the slope toward 0, which fits the larger slope on hard labels (0.61). Some labels use the play's own evidence (air yards, live time), so a label error that is correlated with the outcome cannot be fully ruled out. The hard-label subset reduces that risk but does not remove it.
- **Much of the signal is in 4th-down and clock calls.** Restricted to run/pass calls, the slope falls to 0.28 [0.11, 0.46]. It stays clearly negative, but the 4×4 play-call game alone is the weaker part of the evidence.
- **Defense calls are not tested.** Defense labels are mostly inferred, so only offense calls are scored.
- **Whole-game outcomes are too noisy.** A half's result depends on far more than its end-of-half calls. The paired tests can only detect effects of roughly 3 to 4 percentage points or more, and none clears that bar. The Q4 raw comparison points the same way as the baseball paper's 52.7% but does not reach significance, and leaders who kneel confound it.

## What this means for the talk

On real NFL plays, calls that `half` says give up win probability really do lose it: about half a point of real WP per point of regret, out of sample in 2025 too. This is evidence that the solver's recommendations carry real signal rather than reflecting only its own model. It is not proof that following `half` would win more games, because whole-game comparisons like the baseball paper's are too noisy here to confirm it.

## Reproduce

Stage 1 needs the solved `half` tables (about 4 CPU-hours to build, or reuse a cache), 5 GB of memory and about 15 minutes. It ran on ORC as Slurm job 16258319 (CPU only, account `dg77`). Stage 2 runs locally in seconds.

```bash
uv run python scripts/real_game_validation.py score    # writes data/validation/snaps.parquet
uv run --with matplotlib python scripts/real_game_validation.py analyze
```

Committed outputs: [`summary.json`](summary.json) (every estimate), [`snaps.csv.gz`](snaps.csv.gz) (each scored snap with π\*, V\*, regret and nflverse WP), [`score_counts.json`](score_counts.json) and [`regret_vs_wp.png`](regret_vs_wp.png).
