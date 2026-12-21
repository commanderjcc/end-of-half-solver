# football-mdp: modeling research notes

Evidence checked: `commanderjcc/football-mdp` at the temporary read-only clone
`/tmp/football-mdp-ro`, its merged PR list, all listed issues, and the local
literature review. ORC was checked read-only: the documented `~/compute`
contains end-of-half-solver workspaces, but no `football-mdp` checkout was
found there. No jobs were run. Repository-relative paths below refer to the
clone unless otherwise specified.

## 1. Data, states, actions and filtering

- **Source:** nflverse play-by-play and participation snapshots; dataset build
  also uses FTN charting, Big Data Bowl (BDB) tracking / PFF coverage,
  Next Gen Stats (NGS), and film-reviewed Prevent labels. Sources and build
  instructions: `docs/core.md`, `docs/data.md`, PRs #1, #30, #65, #69, #70,
  #72.
- **Coverage:** regular season and playoffs, 2021–2025; 1,424 games and
  172,696 clean run/dropback snaps. Season rows (`reports/dataset/summary.md`):

  | Season | Games | Snaps | Split |
  |---|---:|---:|---|
  | 2021 | 285 | 34,968 | train dataset; excluded from kernel fit |
  | 2022 | 284 | 34,712 | kernel train |
  | 2023 | 285 | 34,874 | kernel train |
  | 2024 | 285 | 34,254 | validation |
  | 2025 | 285 | 33,888 | test |

- PR #72's first feature-freeze build described 172,696 snaps and split
  2021–23 / 2024 / 2025. The current kernel uses 2022–23 for fitting
  (69,545 snaps), 2024 for validation and 2025 for test (`docs/kernel.md`).
  Dropping 2021 improved 2024 score by 0.0099 nats/snap [0.0089, 0.0108],
  largely because 2021 lacks FTN and live-time labels.
- **MDP state:** game context includes down, yards to go, offense-relative
  field position, score differential, quarter/clock, timeouts and possession.
  Deterministic rules update the state after each sampled event. The learned
  scrimmage kernel deliberately only conditions on two calls and one of seven
  field bands; tactical state enters through controller action selection.
- **Offense actions:** `run`, `screen`, `short`, `deep` (long pass). Known
  designed runs include RPOs. Screens use FTN or an imputer. Short/deep are
  based on a latent first-read depth model with a 15-yard cutoff; untimed
  sacks/scrambles use event timing. Pass depth, sacks and scrambles therefore
  can inherit realized-outcome information. Source: `docs/core.md`,
  `docs/pass-depth.md`, PRs #33, #64, #69, #72.
- **Defense actions:** `Prevent`, `aggressive`, `balanced_man`,
  `balanced_zone`. Prevent detector uses late-half situation plus alignment
  (final 120 s of Q2 at least 35 yards out; final 120 s of Q4 at least
  25 yards out while defense leads). Other labels combine BDB chart/tracking,
  FTN/NGS and a portable three-class imputer. Sources: `docs/prevent-definition.md`,
  PRs #62, #65, #70.
- **Label evidence/derivation:** soft probabilities, not all observed play
  calls. BDB chart data covers 136 games, with 14,796 defensive charted snaps;
  NGS/PFF coverage helps assign man/zone, BDB/FTN chart and tracking identify
  rush/screen calls. Defensive imputer uses pre-snap personnel, formation,
  box, NGS rushers/coverage and game state, excluding outcomes. The four
  offensive labels are not equally direct: short/deep uses receiver depth at
  ball crossing LOS or event time and is retrospective. Issue #73 flags
  season-specific label-source drift (2021 depth, 2024–25 aggressive).
- **Filtering:** unique game/play keys; excludes deleted, aborted, nullified,
  penalty-flagged, kneel, spike, try and special-teams rows. Unknown endpoint
  and live-time rows remain in the cohort; endpoint model filters to known
  endpoints. Scrimmage clean-play outcome fitting excludes penalty plays.
  Source: `docs/core.md`, `docs/data.md`, PR #72.
- Row endpoint status: 2021 has 34,619 missing live time; 2022 3,931;
  2023 1,521; 2024 1,440; 2025 1,974 (`reports/dataset/summary.md`).

## 2. Imputation and its validation

- **Offense:** where charting is absent, boosted-tree probability imputer
  predicts screen mass; latent pass-depth model divides remaining pass mass
  short/deep. Designed run and known RPO precedence are explicit. The
  `offense_label_source` table records branch per season. PRs #30, #33, #64,
  #69, #72; reports `reports/playcall-imputation/`,
  `reports/pass-depth/`.
- **Defense:** chart/tracking labels are sparse (BDB 2022 weeks 1–6); a
  portable 3-class imputer fills the non-Prevent labels, then Prevent detector
  contributes its own probability. Missing chart/coverage data are not
  silently treated as observed ground truth. PRs #23, #58, #61, #65, #70.
- Earlier PR #30 explicitly estimated calls for 2021–24 from all-season
  fields; current dataset uses source-specific tiers and incorporates 2025.
  Do not present the 2021–24 metrics as validation of every current-season
  source tier.
- On held-out BDB 2022 weeks 7–9 (42 games), FTN defense labels: log loss
  0.353 vs 0.958 base rate, accuracy 85.8%, Brier 0.199, ECE 0.013.
  Offense: 0.620 vs 1.510, accuracy 63.6%, Brier 0.437, ECE 0.032.
  Source: `reports/playcall-imputation/results.md`, PR #30.
- Critical caveat: offense outcome-feature diagnostic improves log loss
  0.620→0.565, quantifying outcome dependence. Label definitions themselves
  use realized air yards/timing, so kernel's offense-call gain is not clean
  pre-snap predictive power. Sources: `docs/kernel.md`, PR #64, issue #41.
- Defense imputation reliability is weaker: mixing matrix condition number
  9.4 vs 1.6 for charted labels; estimated balanced-man own-evidence share
  0.20–0.48. Recovery simulations retain 53–76% of tested defense contrasts.
  Assumes calibrated weights and label evidence independent of outcomes given
  true call. Sources: `docs/kernel.md`, PR #74, issues #34, #35, #44, #77.
- Prevent detector film check: 82% precision, 74% recall on 40 selected plays;
  detector/chart agreement differs by source. Do not describe film labels as
  broad unbiased truth. Source: `reports/prevent-detection/`, PR #61, #106.
- Current Prevent training support: 579 weighted snaps (0.83%), with
  14 empty offense × field cells; only 36 weighted runs support run cells.
  PR #106. Dataset summary's season breakdown shows very few Prevent/run
  examples. This is the central sparse-cell caveat.

## 3. Bayesian transition kernel

- **Structure:** hierarchical Bayesian ANOVA fitted to weighted outcome
  counts. Factors are offense call `o`, defense call `d`, field band `f`;
  formula per outcome logit:
  `β + A_o + B_d + (AB)_od + (AF)_of + C_f`, then softmax.
  No defense × field or three-way interaction in the documented formula.
  Sources: `docs/kernel.md`, PR #74.
- **Mechanism likelihood:** categorical five-way result: ordinary play,
  incomplete, sack, interception, lost fumble. Ordinary play includes runs,
  completions and scrambles. Separate yardage law has 17 gain bins on an
  integer grid −99…+99; sack depth has five bins. Touchdowns/safeties are
  censored tails of latent gain distribution, not separate gain categories.
- **Yard bins:** ≤−11, −10…−6, −5…−2, −1, 0, 1, 2, 3, 4, 5–6, 7–9,
  10–14, 15–19, 20–29, 30–39, 40–59, 60+. Mass is spread evenly within
  bins except geometric decay for deepest-loss bin. At line `y`, TD if gain
  `G ≥ y`, safety if `G ≤ y−100` (`docs/kernel.md`).
- **Priors/partial pooling:** each ANOVA block gets per-category
  `Normal(0, σ²)` effects, with `σ ~ HalfNormal(1)`; field effects use a
  Gaussian random walk over ordered bands. Non-centered parameterization.
  Sparse matchups (especially Prevent) shrink toward main effects. This is
  regularization, not direct observations of empty cells.
- **Likelihood:** snap call labels are marginal soft weights; likelihood
  contribution sums over 4×4 pairs with `w_offense × w_defense`. Categorical
  weighted counts allow a compact tensor implementation. Source:
  `docs/kernel.md`, `core.dataset.expand_weighted`.
- **Fitting:** NumPyro NUTS, 4 chains × 1,000 warm-up + 1,000 posterior draws
  each = 4,000 draws; target acceptance 0.9. MAP fits with L-BFGS used for
  repeated model comparisons/recovery. `ScrimmageKernel.draw(i)` freezes one
  joint posterior sample for propagation. PR #74, `src/football_transition/kernel/`.
- **Convergence:** no divergences. R-hat ≤1.009 outside goal-line bands;
  up to 1.07 in nearest two bands, where long yardage bins collapse into TD
  mass. Fisher rank 779/800 likelihood-identifiable directions; 21 missing
  directions are censored long-gain bins near goal line. Sources:
  `reports/kernel/nuts_diagnostics.json`, `identifiability.json`, PR #74.
- **Output:** kernel samples physical snap result, OOB, live seconds and
  turnover consequence; NFL rules code maps event to next down, distance,
  score and possession. Penalties and special teams wrap around it in
  `transition.step`.

## 4. Side models and composition

| Component | Model and scope | Evidence/source |
|---|---|---|
| Field goals | Monotone distance-conditioned make probability for clean, unblocked attempts; regularized logistic curve. Environmental alternatives include none/roof/weather. Blocks and penalty administration are separate. | `core/field_goal.py`; PR #26; `reports/end-of-half-calibration/` |
| Punts | Historical joint donor law for endpoint, possession, points and clock; uses field position, weather, optional punter history. 8,261 penalty-free punts from 2021–24; punter history shrunk with `n/(n+80)`. | `kicking/PUNT.md`; `kicking/punt_model.json`; PR #27 |
| Kickoffs | Joint kick endpoint/possession model plus rule eras; declared onside from explicit narrative marker. Traditional 2021–23, dynamic 2024, dynamic 2025. 2025 deep touchback to receiving 35, landing-zone touchback remains 20. | `kicking/kickoff.py`; `reports/kickoff/`; PRs #28, #104; issue #101 |
| Extra point / two point | Beta-Binomial success models (`good`/failed/blocked; conversion success/fail), with separate try adapter. 2025 observed rates in benchmark: XP 95.8% (n=1,324); two-point 46.2% (n=130), versus model 94.8% and 48.2%. | `transition/tries.py`, `try_counts.json`, `reports/regulation-benchmark/README.md`, PR #74 |
| Penalties | Staged pre-snap/live foul occurrence and administration; fit on penalty-free scrimmage outcomes, penalty rules determine accept/decline consequences and clock. Penalty model coverage not complete for every foul/phase. | `penalty/README.md`, PR #63/#74; PR #105; issues #81, #86 |
| Between-play clock | Tempo choice hurry/normal/drain; conditional runoff, timeouts, warning and period ends, restart rule. Empirical clock policy for simulation; controller may choose tempo/timeouts. | `reports/between-play-clock/results.md`, PR #91/#105 |
| Live-play duration | Log seconds by mechanism × gain bin × offense call; Normal-Inverse-Gamma pooling, κ=ν=20, fit 2022–23. Distinct from between-play runoff. | `docs/kernel.md`, `kernel/conjugate.py` |
| Turnovers | Interception/lost-fumble mechanism in main categorical law; defensive TD probability by mechanism × zone × offense call (Beta); return yards categorical 5-yard bins with Dirichlet pooling. | `docs/kernel.md`, `kernel/conjugate.py` |
| Win probability | **UNVERIFIED in football-mdp clone:** this repo's latest checked code/docs do not describe the end-of-half-solver project's 2021–24 win-probability leaf. It may live only in the separate solver repository. | End-of-half solver `reports/README.md`; separate repo required for exact details |

- Clock validation: all-snap runoff CRPS 2.99 s (2024), 2.92 s (2025), versus
  placeholder 5.99 and 6.08. Final-three-minute running-clock CRPS 4.46/4.48 s.
  Q4 teams down 9–21 hurry more than training-era model; runoff is 1.7–4.5 s
  slow there. Source: `reports/between-play-clock/results.md`, PR #91.
- Penalty-clock update narrowed possession-start shortfalls. 2025 gaps moved
  16.64/15.26 s to 11.75/11.73 s; 2024 gaps 10.97/16.59 s to 6.98/12.48 s.
  Source: PR #105; `reports/regulation-benchmark/README.md`.
- Dynamic 2025 kickoff model fit on weeks 1–9 (1,218 clean resolved kicks,
  135 games) with remapped 2024 prior; assessed weeks 10–18. Benchmark used
  1,224 seeds / 137 games, 40 simulations per seed; post-kickoff starts were
  1.11–1.34 yards farther from own goal, central 80% coverage 71.2–71.8%.
  Source: PR #104; `reports/regulation-benchmark/README.md`.
- Field-goal calibration comparison trained 2018–23 and scored 1,165 attempts
  across 281 games in 2024 (19 blocks counted as misses): distance-only log
  loss 0.37897 / Brier 0.11883; distance+weather+kicker log loss 0.37698 /
  Brier 0.11798; observed make rate 84.21%. Adding clock worsened log loss
  by 0.00106 [−0.00136, +0.00330], so no clock gain was established. The
  bundled curve refit on 7,474 attempts from 2018–24. Source:
  `kicking/README.md`; PR #26.
- Onside is selected as a separate kick type and labeled only from explicit
  `onside` text in play description; eligibility/tactics and penalty/re-kick
  rules are separate from its clean-kick endpoint law. Source:
  `kicking/README.md`, `reports/kickoff/protocol.md`, PR #28.

## 5. Accuracy, calibration and known weaknesses

- **Kernel log score** (higher/less negative is better), mean nats/snap;
  targets include mechanism and yardage bin or TD/safety tail:

  | Holdout | Field only | + offense | Full (+ defense) |
  |---|---:|---:|---:|
  | 2024, 34,242 snaps / 285 games | −2.6133 | −2.3208 | −2.3165 |
  | 2025, 33,873 snaps / 285 games | −2.6051 | −2.3463 | −2.3412 |

  Defense adds 0.00427 [0.00345, 0.00509] in 2024 and 0.00511
  [0.00424, 0.00595] in 2025. Offense adds 0.293 and 0.259, but retrospective
  label leakage makes these gains optimistic as pre-snap prediction.
  Source: `reports/kernel/evaluation.json`, `test-2025/evaluation.json`, PR #74.
- **2025 event calibration / Brier:** incomplete predicted 0.1866 vs observed
  0.1788, Brier 0.1252; sack 0.0369 vs 0.0372, Brier 0.0290; interception
  0.0123 vs 0.0111, Brier 0.0109; offense TD 0.0415 vs 0.0401, Brier
  0.0307; gain ≥10 or TD 0.2232 vs 0.2181, Brier 0.1627. Sources:
  `reports/kernel/test-2025/evaluation.json`.
- 2024 corresponding rates: incomplete 0.1826 vs 0.1727, Brier 0.1211;
  sack 0.03875 vs 0.03814, Brier 0.03106; interception 0.01217 vs 0.01119,
  Brier 0.01095; offense TD 0.04212 vs 0.03992, Brier 0.02971; gain ≥10
  or TD 0.2219 vs 0.2256, Brier 0.1664. Source:
  `reports/kernel/evaluation.json`.
- NUTS posterior-predictive score indistinguishable from MAP: 2024 −2.31653
  vs −2.31650; 2025 −2.34149 vs −2.34118. Source: evaluation JSONs.
- The kernel is not uniformly calibrated in end-of-half windows. In final
  two minutes, observed incompletions exceed predictions: Q2 +1.9 pp (2024),
  +2.7 pp (2025); Q4 +2.2 and +3.6 pp. Q2 observed OOB among ordinary plays
  exceeds prediction +3.0 pp (2024), +1.6 pp (2025; CI includes zero).
  Source: `reports/end-of-half-calibration/README.md`, PR #107; clock-sensitive
  OOB follow-up issue #89.
- **Prevent weakness:** only ~0.8% of weighted training snaps, rare and
  label-dependent. Posterior intervals are much wider: e.g., midfield short
  pass incomplete interval width 8.3 pp vs 1.6 pp against balanced zone.
  PR #106 estimates training-window OOB Prevent association +5.98 pp
  [3.86, 8.03] but same-window control contrast −8.06 pp [−11.98, −4.00];
  neither is causal. Issues #36, #106, #108.
- **Sensitivity:** PR #109 varied priors and eight imputations. Aggregate
  score stable within ±0.001 nats/snap; run/Prevent advantage over zone not
  established. Imputation widens conversion intervals median 6.2% (range
  −1.7% to +26.9%).
- **Decision uncertainty:** PR #108 solves 4 one-play games for 4,000 draws.
  Equilibrium supports often flip; posterior-mean offense strategy 95th
  percentile regret <1.7 percentage points. This is a one-play analysis, not
  full-game policy uncertainty or validation of actual call effects.
- **Baselines / limits:** field-position-only is kernel baseline; posterior
  predictive vs MAP is shown. No nflverse full-state WP baseline in this repo.
  Independent policy-free held-out calibration and 2024 drive validation
  exist, but do not establish causal effects or full simulator fidelity.
  Issues #76, #77 flag validation and identifiability limits. `UNVERIFIED`:
  no single aggregate kernel Brier score or one global calibration table was
  found; outcome-specific Brier values are available above.
- Full transition validation also has gaps: first-drive “Other” endings
  11.25% simulated vs 7.40% observed; 2025 ≤1-yard 4th-down conversion
  72.6% vs 65.9%; 11+ yard conversion is underpredicted. Source:
  `reports/regulation-benchmark/README.md`.

## 6. Reusable figures already present

All paths below are absolute paths in the read-only clone; PNGs are available
and were listed in the repository. These are strong slide candidates:

1. `/tmp/football-mdp-ro/poster/figures/png/pipeline.png` — model pipeline.
2. `/tmp/football-mdp-ro/poster/figures/png/label_sources.png` — label-source
   coverage by side/season.
3. `/tmp/football-mdp-ro/reports/kernel/figures/calibration.png` — kernel
   calibration curves.
4. `/tmp/football-mdp-ro/poster/figures/png/prevent_support.png` — sparse
   Prevent evidence.
5. `/tmp/football-mdp-ro/poster/figures/png/recovery_slopes.png` — attenuation
   from imputed defense labels.
6. `/tmp/football-mdp-ro/poster/figures/png/prior_sensitivity.png` — which
   findings survive alternative priors/labels.

Other existing options: `/tmp/football-mdp-ro/reports/end-of-half-calibration/calibration.png`,
`/tmp/football-mdp-ro/reports/prevent-difficulty/confounding.png`,
`/tmp/football-mdp-ro/reports/prior-sensitivity/conversion_multiple_imputation.png`.

## Sources reviewed

- Code/docs: `docs/core.md`, `docs/data.md`, `docs/kernel.md`, `docs/features.md`,
  `docs/pass-depth.md`, `docs/prevent-definition.md`, `src/football_transition/`.
- Reports: `reports/dataset/summary.md`, `reports/kernel/`,
  `reports/playcall-imputation/`, `reports/end-of-half-calibration/`,
  `reports/between-play-clock/`, `reports/kickoff/`, `reports/penalty/`,
  `reports/regulation-benchmark/`.
- Merged PRs reviewed: #1, #26–#30, #33, #53, #58, #61–#74, #91, #104–#110.
- Issues reviewed, especially: #34–#45, #73, #76–#89, #99–#101, #106–#109.
- Local context: `/home/t3vm/end-of-half-solver/docs/literature-review.md`,
  `/home/t3vm/end-of-half-solver/reports/README.md`,
  `/home/t3vm/end-of-half-solver/docs/orc.md`.
