---
name: byu-orc-slurm
description: >-
  Use when deciding where a BYU ORC workload should run, writing a batch script,
  requesting CPUs, memory or GPUs, submitting, monitoring or canceling Slurm
  jobs, or diagnosing pending jobs, timeouts or controller errors.
compatibility: Applies to BYU ORC HPC systems. Running the examples requires access to the site's Slurm installation.
---

# Run and troubleshoot BYU ORC jobs

## Choose where to run

Use login nodes for lightweight editing, inspection, job preparation, and modest
compilation. Use Slurm for sustained computation, significant CPU or memory use,
GPUs, intensive I/O, or many processes. Respect login-node limits and keep server
processes off login nodes. If a job needs Internet access or downloads, read
[network access](references/network.md).

## Size and submit

1. Request CPUs, nodes, memory, and wall time. Request GPUs and node features
   only if required. Leave the partition unset unless a real requirement calls
   for a specific one. The `ib` feature can make sense for a multi-node job
   that benefits from InfiniBand.
2. When practical, measure runtime and memory on a representative small run.
   Allow some wall-time margin while testing and tighten the request after
   measuring. Stay within partition and QOS limits.
3. For large batches, prefer job arrays and group short tasks into array
   elements or a common allocation. Aim for 10–30 minutes of useful work per
   job when practical. Keep submission rates low and skip artificial delays.
4. Use the `standby` QOS only if the user accepts preemption. Consider
   checkpoint-and-restart for jobs expected to take a day or more or exceed
   available time limits. Prefer application-aware checkpoints where supported.

## Inspect and wait

- Read synchronized local files under `/run/slurm/conf/` for static configuration.
  Reserve controller RPCs such as `squeue`, `sacct`, `scontrol`, `sinfo`, `sprio`,
  and `sshare` for dynamic information.
- If you need a specific partition, compare the output of
  `sacctmgr -nP list assoc where user="$USER" format=QOS` with `AllowQOS` in
  `/run/slurm/conf/partitions.conf`. Check any additional restrictions.
  Among otherwise suitable GPU partitions, compare `TRESBillingWeights` for
  `GRES/gpu` there if fair-share cost matters.
- For periodic polling, space requests at least 60 seconds apart, back off for
  long or pending jobs, and use one monitoring loop. Prefer dependencies,
  `scontrol wait_job`, `sbatch --wait`, output/error files, or workflow-managed
  waiting as appropriate.
- Check job state or logs before retrying. A pending job needs time or diagnosis.
  A failed job needs a diagnosed cause before resubmission.
- Use `scancel` to cancel a job instead of signaling its processes directly.
- For an apparent controller failure, a command that hangs, or Slurm commands
  missing from the shell, follow [Slurm troubleshooting](references/troubleshooting.md)
  before concluding there is an outage.
