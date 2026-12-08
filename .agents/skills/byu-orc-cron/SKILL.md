---
name: byu-orc-cron
description: >-
  Use when setting up, changing, or troubleshooting a recurring task on BYU ORC.
---

# Schedule recurring work on BYU ORC

- Reserve `cron` for lightweight tasks. Put sustained computation, intensive
  I/O, and other workloads needing an allocation in Slurm. Avoid frequent
  scheduler queries and large recursive filesystem scans from cron.
- For periodic work that belongs in Slurm, suggest `scrontab`. As a starting
  point, schedule daily when practical and consider intervals shorter than six
  hours only when the task warrants the added load. Use `byu-orc-slurm` to
  size jobs.
- Inspect existing entries before editing and preserve unrelated tasks.
