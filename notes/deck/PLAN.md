# Deck plan (due 11:00 MST 2026-12-10)

## Timeline (MST)
- 21:45  merged #13 (half coach). Launched: #17 rebase+merge (Sol), modeling notes (Luna), baseball notes (Luna),
         improvement experiments (Opus, PR by 05:00), Prevent/passing insights (Sol, PR by 04:30), Beamer tooling + anti-slop (Terra).
- ~00:00 deck draft starts (Opus med) once notes exist; placeholders for final numbers.
- ~05:00 final round-robin of all coaches incl. best variant (Sol), PR merged by ~07:30.
- ~07:45 numbers + figures folded into deck.
- ~08:15 council (Opus / GPT Sol / Gemini, high): accuracy, presentation quality, anti-slop.
- ~10:15 fixes done, deck PR merged; final PDF path reported.

## Outline
1. Problem: optimal end-of-half (Q2/Q4) coaching as a 2-coach zero-sum game.
2. Inspiration: Melville, Mott, Grimsman, Archibald (SSAC 2025) baseball extensive-form game + matchup model.
3. Modeling (football-mdp): dataset, imputation, hierarchical Bayesian ANOVA kernel, side models (kicks etc.), accuracy/calibration.
4. Why the baseball EFG can't be copied.
5. Less successful ideas: Lindsey one-snap, possession+leaf, MCTS (rollouts), EPA coaches, MCTS-EPA, (Opus attempts).
6. Best coach (half solver / improved variant) and tournament.
7. Insights: Prevent defense, passing efficiency, clock, kicks.

## External track (not my delegate)
- RL track from user's thread 25d4057f-2bc6-434b-8685-e8df59db9643: one round of approximate policy iteration on top of `half`
  (MC returns vs empirical in true simulator, 2021–23 starts; GBM Q-hat; conservative `rl` coach falls back to `half`).
  Branch t3/reinforcement-learning-mdp-solver; results by 05:00 MST. Include `rl` in final round-robin if it lands; add to "ideas" frames either way.

## Progress
- 22:xx #17 merged (9e9cb81); #12/#14 auto-marked merged.
- 23:20 #19 insights merged (9f0f6f1). Prevent 59.6% Q2 / 68.2% Q4 in equilibrium vs 3.2%/5.6% NFL; worth +0.15/+0.35 WP pts. Screens 26.4% vs 3.8% (Q2 61–90s); deep 56.1% vs 23.6% (Q4 last 30s).
- 23:25 final tournament launched (Sol): stage 1 all coaches vs empirical & half, full settings; stage 2 adds improvement winner + rl ~05:00–06:00; merge by 07:00.
- Deck draft PR #18 (draft). Fill placeholders after 07:00, then council.
- 23:34 final-tournament Sol 6.2 hit usage limit → continued on 6.1 Sol in same worktree (t3-bf62af40), ORC jobs 16244232–35 kept.
- 23:45 #20 merged (60845a5): Prevent variants tie half; half_exploit +0.8pp Q2 vs empirical (opt-in). Told tournament agent to add half_exploit.
- 23:50 deck agent (Opus) filling frames 19/22/23/24 + RL placeholder on PR #18 worktree t3-b6e37bf5; due 02:30.
- Council R1 (early, pre-final numbers): Opus 7 / Sol 7.3 / Gemini 7.5 overall. Fix agent (Opus) applying; response in council/r1-response.md. Due 04:00.
- Council table so far: | Claude Opus | 7/10 | ; | GPT Sol | 7.3/10 (6.5 acc) | ; | Gemini | 7.5/10 |
- 00:15 USER FEEDBACK: still too sloppy. No em-dashes, semicolons, big-number slides; short titles; less text; poster design; subtle field background. Redesign agent (Opus) running, due 04:30. Council brief updated with these rules.
- 00:38 #21 final tournament merged (60c28f0). Council R2: Gemini 8.3, Opus 8.5, Sol pending.
- 01:04 #18 deck merged (1674b77). Council done: Opus 9 / Sol 9.4 / Gemini 9.5, all ready. Remaining: RL PR #22 (delegate).

## Day 2 (new deadline 09:00 MST 2026-12-11), planned 11:55 MST 12-10
State: main d6ef256. main.pptx (canonical, notes) + main.pdf (Beamer mirror for phone), both = council-approved content. Issue #26 (CI timeout).
Tracks (PRs by 02:00 MST):
- A  Kernel uncertainty (Opus med): evaluate half vs empirical (+ Prevent usage/value) in simulators from posterior kernel draws. Answers "everything conditional on fitted simulator".
- B  Big tournament (Sol med): key pairings at many more scenarios/reps to tighten Q4 CIs (half vs empirical, vs WP possession, exploit/no-Prevent/rl vs half).
- C  Real-game validation (Opus med): baseball-style test: do NFL offenses whose end-of-half calls are closer to half's do better? Observational, controls for state.
- D  CI #26 (Terra): make default PR test run < 5 min.
Then: 02:30–05:00 deck integration (Opus med, pptx + Beamer mirror), 05:00–06:30 council, fixes, merge by 08:30.
- 12:30 C done: PR #28 real-game validation. 20,521 real snaps 2021–25. WP lost per unit regret 0.47 [0.32,0.62] (−1 if half exact); 2025-only 0.49; confident labels 0.61; run/pass only 0.28 [0.11,0.46]; placebo 0.06 n.s.; baseball-style Q4 closer team wins 54.1% [49.6,58.4] p=0.08. Caveat: some labels inferred partly from play result (leakage risk). Sol high review running → council/pr28-review.md.
- 13:20 #27 merged (CI ~4 min), closes #26.
- 13:45 PR #28 review (Sol high): merge after fixes. Signal mostly 4th-down/clock calls (4th downs 11% of snaps, ~50% of covariance). Explicit-label scrimmage only −0.075 [−0.227,+0.077]; 2025 run/pass with pre-snap subtype mix −0.086 [−0.383,+0.211]. Talk line: "associated with smaller nflverse WP change, mostly via 4th-down and clock decisions; run/pass signal weak + label-sensitive". Fixes sent to author, due 15:30.
- 12:35 GPT 6.2 Sol usage limit (resets Dec 12 12:34) → large tournament continued on 6.1 Sol med in worktree t3-772d4d4c (10 ORC jobs, 433 starts × 24 reps). Use 6.1 Sol (not 6.2) for remaining GPT work incl. council.
- PR #28 merged after re-check (council/pr28-recheck.md). Talk line: regret ↔ 0.47 [0.32,0.62] smaller nflverse WP change; mostly 4th-down + clock; run/pass weak, label-sensitive (explicit-label scrimmage −0.075 [−0.227,+0.077]). Supports game-management advice, not call mixes or "wins more games" (Q4 closer team 54.1% p=0.08).
- 14:27 B done: PR #29 large tournament, 207,840 games, 433 starts × 24 reps. half vs emp Q2 0.543 [0.540,0.546] Q4 0.580 [0.570,0.591]. vs half: possession Q2 0.489 L, Q4 0.4937 [0.4895,0.4976] L (net pts −0.008, ~0); exploit Q2 0.498 T, Q4 0.498 T (was L); no-Prevent Q2 0.496 L (was T), Q4 0.498 T; rl T/T. exploit vs emp Q2 0.548 Q4 0.582. Opus high review running → council/pr29-review.md.
- 14:28 A done: PR #30 kernel uncertainty. 16 NUTS draws (cells.npz, fitted = posterior mean). half(fitted plan) vs emp in true=draw: pooled Q2 0.550 [0.543,0.557] Q4 0.584 [0.565,0.605]; 16/16 draws > 0.5. Oracle re-plan − fitted: Q2 −0.28pp [−0.69,+0.16], Q4 +0.56pp [−0.33,+1.46] (tie). Prevent share NOT robust: 59.6/68.1% fitted vs 16.5–90.6% / 12.5–89.0% across draws; value −0.01..+0.38 (Q2), −0.01..+1.00 (Q4) WP pts; always > NFL 3–6%. Talk: keep headline; drop or qualify 60/68% Prevent. Sol 6.1 high review → council/pr30-review.md.
- PR #29 review (Opus high): no bugs, protocol matches, report byte-identical. Starts = all eligible: 240 Q2 + 193 Q4. Wording fixes applied by me (db36deb). Deck: possession Q4 = "small but detectable score loss, no points difference"; exploit Q4 loss was an unlucky draw → REMOVE "exploit loses Q4" claim; earlier 0.550 was a high draw.
- 14:40 #29 merged (f158523). PR #30 review: merge after fixes (cold-cache workflow, pooled-CI estimand, no oracle equivalence claim, Prevent scoping; swing NOT an equilibrium-selection artifact). Fixes sent to author.
- 14:45 Deck integration (Opus med) started early, worktree from f158523; PR due 19:00. Then council (Opus / 6.1 Sol / Gemini) ~19:30, fixes, merge by ~23:00 (buffer to 09:00).
- 14:52 #30 merged after re-check (council/pr30-recheck.md). All day-2 computation merged (#27 #28 #29 #30). Deck agent told to rebase.
- 14:55 PR #31 (deck day-2, head 959337d, 25 slides) open. Council day-2 launched: Opus high, 6.1 Sol high, Gemini high → council/day2-*.md.
- 15:02 Council day-2: Gemini 9, Opus 9, Sol 9.3 — all ready. Must-fix: slide 24 'nflverse WP change', slide 17 footnote wording. Fixes + nice-to-haves sent to deck author.
- 15:11 #31 merged. Deck DONE for 09:00 2026-12-11. Council day-2: Gemini 9 / Opus 9 / Sol 9.3.
