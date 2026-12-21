# Trying to beat the `half` coach (overnight 2026-12-09)

**Goal.** Find an end-of-half coach with a higher win probability than `half`. `half` solves every margin's possession together and plays the opponent's possession out. Its baseline vs empirical is 0.543 [0.535, 0.550] in Q2 and 0.578 [0.556, 0.602] in Q4.

**Method.** The full simulator, penalties included, ran on ORC. Real 2024 end-of-half scenarios were played from both seats, with 95% bootstrap intervals over scenarios. "All scenarios" = 240 Q2 + 193 Q4. A score against `half` whose interval covers 0.500 is a tie. The paired gain is X's score against empirical minus `half`'s, on the same scenarios (`scripts/paired_gain.py`). The full write-up is in `reports/README.md` under "Trying to beat the half solver".

## Idea 1: distrust Prevent (3 variants)
Why: the kernel's Prevent cells rest on ~0.8% of snaps. A no-Prevent possession solver scored 0.595 in Q4 vs empirical.
- `half_no_prevent`: neither side plans for or calls Prevent.
- `half_shrunk`: Prevent's laws are moved 50% toward the other calls.
- `half_robust`: its offense plans without Prevent; its defense keeps the full tables.

| X vs half | Run | Q2 | Q4 |
|---|---|---|---|
| no_prevent | 40×2, ytg≤10 | 0.487 [0.466, 0.507] | 0.522 [0.487, 0.559] |
| no_prevent | all×6, ytg≤10 | 0.499 [0.495, 0.503] | 0.502 [0.494, 0.510] |
| no_prevent | 100×4, ytg≤20 | 0.502 [0.496, 0.509] | 0.494 [0.478, 0.508] |
| shrunk | 40×2 | 0.509 [0.499, 0.520] | 0.491 [0.463, 0.519] |
| shrunk | all×6 | 0.500 [0.497, 0.504] | 0.488 [0.480, 0.495] (loss) |
| shrunk | 100×4, ytg≤20 | 0.503 [0.495, 0.510] | 0.495 [0.479, 0.511] |
| robust | 40×2 | 0.485 [0.467, 0.504] | 0.494 [0.469, 0.516] |

**Verdict: tie.** Removing or shrinking Prevent does not change how well `half` plays. The earlier 0.595 came from a different scenario draw.

## Idea 2: exploit real coaches (`half_exploit`)
Why: every solver coach plays the equilibrium, which guards against any opponent but never exploits one. Real coaches' call mixes are known: the empirical policy gives them by down and distance. `half_exploit` keeps `half`'s solved values. At each snap it plays the best pure call against that mix: on offense against the observed defense mix, on defense against the observed offense mix. Clock, tries and kickoffs stay `half`'s.

| Run | Gain over `half` Q2 | Gain over `half` Q4 | vs `half` Q2 / Q4 |
|---|---|---|---|
| all×6, ytg≤10 | +0.007 [+0.001, +0.013] | +0.015 [+0.001, +0.029] | 0.500 / 0.497 (tie) |
| all×6, opponent fit 2024, exploit fit 2021–23 | +0.007 [+0.001, +0.013] | +0.009 [−0.005, +0.023] | — |
| all×4, ytg≤20, new seed | +0.003 [−0.004, +0.010] | +0.011 [−0.009, +0.030] | 0.496 [0.492, 0.501] / 0.502 [0.492, 0.512] |
| all×12, ytg≤20, new seed | **+0.008 [+0.004, +0.012]** | +0.011 [−0.000, +0.023] | — |

Headline (12-rep, full fidelity): `half_exploit` scores **0.550 [0.547, 0.553] Q2 / 0.585 [0.572, 0.597] Q4** vs empirical. In the same run `half` scores 0.542 [0.539, 0.545] / 0.574 [0.562, 0.586].

**Verdict: a small, real gain against real-coach behaviour.** Q2 gains about 0.8 points. That holds at full fidelity and when the exploited model is fit on earlier seasons than the opponent. Q4 gains about 1 point in every run. Its interval excludes zero only in the first matched-model run; in the full-fidelity and held-out runs it reaches zero. Head to head it ties `half`. It stays opt-in, because a coach that knows its opponent can be exploited in turn.

## Idea 3: not tried
Penalty-aware planning needs penalty yardage, down and clock laws per call, which did not fit the time box. The other known approximations had no cheap test with a clear expected gain: the yards-to-go cap, the margin cap and the Q2 halftime leaf.

## Best win-probability coach
- Against real NFL behaviour: **`half_exploit`**, 0.550 Q2 / 0.585 Q4 vs empirical. That is +0.8 points over `half` in Q2, significant; +1.1 in Q4, not significant.
- Opponent-agnostic (equilibrium): **`half`** is still the best. No variant beats it head to head.
- Slide line: "Solving the whole half is the big win (+4–8 points over real coaches). Exploiting real coaches' play-call tendencies adds about 1 point more (significant only in Q2). Distrusting the Prevent estimate changes nothing."

Reproduce: commands in `reports/README.md` → Reproduce. Runs were on ORC with 24 CPUs, 16 workers and 180 GB: about 1 h with a cold table cache, 10–16 min warm.
