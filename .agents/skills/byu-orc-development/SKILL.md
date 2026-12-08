---
name: byu-orc-development
description: >-
  Use when editing or validating research code, scripts, or workflows on BYU
  ORC, especially when choosing which checks belong on login nodes or how to
  scale a representative test on the cluster.
---

# Develop and validate code on BYU ORC

- Use login nodes for lightweight edits, source inspection, and modest checks.
  Use `byu-orc-slurm` to plan sustained or resource-intensive tests and
  benchmarks. For computational workflows, run a representative small case
  when practical, measure runtime and memory, then adjust before scaling up.
  Use expensive test results to diagnose or size the next run.
- Choose validation that fits the change. Prefer small regression or unit
  tests for reusable behavior when practical. Use a smoke test, lint, type
  check, or manual inspection when it fits the change.
- On shared storage, read known paths directly and scope searches, logs, and
  diffs to the task. Inspect the relevant parts of large outputs and keep
  unrelated data and generated artifacts out of the agent context.
- To extract relevant text from documents locally, consider MarkItDown or an
  equivalent converter. If network isolation is needed for sensitive inputs,
  verify that the converter works under a local wrapper such as `unshare -Unr`.
- Keep Git changes focused. Exclude credentials, generated data, and
  machine-specific paths. If maintaining a lessons-learned file, record
  standalone corrections that can guide future work.
