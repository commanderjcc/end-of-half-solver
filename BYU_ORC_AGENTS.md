# BYU ORC Instructions for AI Agents

Apply these rules when operating on BYU Office of Research Computing (ORC)
HPC systems. Load the relevant BYU ORC skill before taking a specialized
action. If the client has no skill discovery, open the matching entry directly.

| Situation | Skill |
| --- | --- |
| Develop or test research code on the cluster | [byu-orc-development](.agents/skills/byu-orc-development/SKILL.md) |
| Choose nodes, submit jobs, or diagnose scheduler issues | [byu-orc-slurm](.agents/skills/byu-orc-slurm/SKILL.md) |
| Choose storage, stage scratch data, scan large trees, or transfer files | [byu-orc-storage](.agents/skills/byu-orc-storage/SKILL.md) |
| Find modules or build and install software | [byu-orc-software](.agents/skills/byu-orc-software/SKILL.md) |
| Run local services | [byu-orc-local-services](.agents/skills/byu-orc-local-services/SKILL.md) |
| Schedule recurring tasks | [byu-orc-cron](.agents/skills/byu-orc-cron/SKILL.md) |
| Profile code, tune parallelism, or improve scaling | [byu-orc-performance](.agents/skills/byu-orc-performance/SKILL.md) |
| Set up Python environments, notebooks, or GPU frameworks | [byu-orc-python](.agents/skills/byu-orc-python/SKILL.md) |

HPC resources are shared and competitively scheduled. Write code and workflows
to use CPU, GPU, memory, storage, and scheduler resources efficiently;
inefficiency can increase runtime, consume unnecessary resources, reduce
fair-share priority, and burden other users.

## Rules that always apply

1. Use Slurm for sustained computation, significant CPU or memory use, GPUs,
   intensive I/O, or many processes. Do not circumvent login-node limits.
   Unless a partition is specifically required, leave it unspecified. Specify
   hardware features and constraints only when they are actual requirements.
   If Slurm appears unavailable, follow the
   [Slurm troubleshooting procedure](.agents/skills/byu-orc-slurm/references/troubleshooting.md)
   before attributing timeouts, login-shell delays, sandbox errors, or
   client-side `scontrol ping` failures to an outage.
2. Every Slurm job should request CPU cores, node count, memory, and a time
   limit. Avoid excessive resources, duplicate submissions, and repeated
   retries without diagnosing failures.
3. Avoid frequent scheduler RPCs. Wait at least 60 seconds between periodic
   status checks, use backoff, and prefer dependencies or other scheduler-native
   waiting mechanisms.
4. Aggregate short work so jobs usually perform at least 10–30 minutes of useful
   work when practical. Never add artificial delays merely to make a job look long.
5. Minimize small files, metadata operations, recursive scans, small-block I/O,
   and highly concurrent access to one directory. Prefer buffered I/O of at
   least 64 KiB and, when practical, several megabytes.
   `/tmp` is node-local; do not assume files there are visible from other nodes
   or persist after a job.
6. Check Lmod modules before installing software. Use uv for Python projects.
   Do not use `sudo`, install system-wide, replace system libraries, modify
   OS-managed or shared environments without authorization, or run unreviewed
   remote installers.
7. Keep cron tasks lightweight. Use Slurm for sustained computation and
   intensive I/O.
8. Review your own stale development processes before terminating them, and use
   `scancel` for Slurm jobs.

## Before significant work

Read the repository's agent instructions, determine whether the host is a
login or compute node, inspect modules and existing environments, and decide
whether the work belongs in Slurm. Estimate resource and storage needs and,
when practical, measure a representative small test before scaling up.
