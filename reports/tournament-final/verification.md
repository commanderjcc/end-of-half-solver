# Tournament verification

Checks ran on BYU ORC through CPU-only Slurm jobs using account `dg77`.

- Full test suite: **61 passed**, 810.53 seconds, job **16244422**.
- Current report regression tests after rebasing onto main with `half_exploit`:
  **9 passed**, plus **ruff passed**, job **16244658**.
- Real simulator/report smoke: five scenarios per quarter, two repetitions,
  both seats, empirical self-play, half self-play and half vs empirical;
  all **120 games complete**. The report recomputed the summary and rendered
  the forest plot. After the review fixes it also wrote `table.md` directly.
- A five-scenario, three-repetition empirical self-play run (**60 games**) and
  its two-scenario, one-repetition prefix (**8 games**) both completed. The
  saved scenario rows and shared repetition/seat seeds matched exactly.
- The completed EPA and `half_exploit` cohorts passed the report's full
  scenario, seed, settings, status, count and summary-reproduction audit in
  job **16244768** (**9,600 complete games**).

The initial 10-minute full-suite allocation expired while tests were running;
the longer replacement above passed. An initial Stage 2 submission began
before its environment finished installing and exited during import, before
playing any games. Its replacement completed all 3,200 games.

The complete Stage 1 report audit passed in job **16244426**: **19,520
complete games, zero failed and zero unsupported**. The Stage 2 report with
`half_exploit` passed in job **16244869**: **22,720 complete games, zero failed
and zero unsupported**. Both verified every saved game against the paired
scenario/repetition/seat grid and reproduced all score and points intervals.

## Sol-loop ledger

Reviews used **GPT 6.1 Sol, medium**, through the Codex provider. Account route
and token usage were not exposed by the review result.

| ID | Severity | Finding | Resolution |
| --- | --- | --- | --- |
| S1 | should | Duplicate input directory basenames overwrite runs | Reject them before loading; regression test |
| S2 | nit | Hardcoded season and sample-size labels | Derive labels from verified summaries |
| S3 | should | Renderer prints the table but does not save the promised file | Write `table.md`; real render checks the file exists |
| S4 | should | Exploited policy's training window is unchecked | Require the shared empirical window; accept/reject regression |

S1 and S2 were confirmed resolved in round 2. S3 and S4 were fixed after
round 2 and covered by the nine-test and rendering run above.

**Round 3: APPROVE.** Sol confirmed S1–S4 resolved with no new findings and
independently checked all 22,720 saved games, scenario prefixes, repetition/
seat grids, seat assignments, paired seeds, means, aggregate summaries and
final head-to-head claims. No findings were declined. Three review rounds;
usage was not returned. The tracked code/protocol diff grew from 355 added
lines to 436 added lines plus the final results and verification record;
the changes add report validation, direct table output and focused checks.
