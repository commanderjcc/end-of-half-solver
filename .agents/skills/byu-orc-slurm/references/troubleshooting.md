# Troubleshoot Slurm client failures

Do not conclude that Slurm is down from a timeout or from `scontrol ping`
reporting both controllers as `DOWN`. Agent tools may start login shells whose
Lmod initialization takes several seconds; a short outer timeout can expire
before the Slurm command runs. Sandboxing can also block the client from
reaching the controller.

For a diagnostic probe, prefer a non-login shell and the absolute Slurm
binaries, for example:

```text
/apps/slurm/latest/bin/scontrol ping
/apps/slurm/latest/bin/squeue -h -u "$USER"
```

If a login shell is unavoidable, allow at least 15 seconds for startup. Check
`type squeue sinfo scontrol`: site shell functions may add a 15-second cache
layer, so absolute paths are preferable when current state matters. Do not run
many login-shell probes concurrently. If the direct probe works only outside
the sandbox, treat that as an execution-context problem and obtain the
appropriate approved execution context; do not report a Slurm outage or retry
rapidly.
