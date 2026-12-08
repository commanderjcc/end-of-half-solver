# Solver compute on BYU ORC

T3VM has a shared authenticated SSH master for `orc` (`jcc01@ssh.rc.byu.edu`).
All solver threads running as `t3vm` can reuse it without a separate login:

```sh
ssh -O check orc
ssh -o BatchMode=yes orc 'hostname'
```

The existing T3VM SSH configuration uses `ControlMaster auto`,
`ControlPersist yes`, and `ControlPath ~/.ssh/master-%r@%h:%p.socket`.
Always use the `orc` alias and that shared socket. Do not close the master
(`ssh -O exit`/`stop`), override its ControlPath, or change its configuration
while other threads use it. If the master expires or the network disconnects,
stop and request interactive authentication through the secure credential UI;
never store passwords or MFA codes in the repository or scripts. Multiplexing
reuses a live connection; it cannot survive every network outage or reboot.

## Stage each thread separately

Choose a distinct directory for each branch/thread on ORC shared scratch after
checking current storage policy. Transfer that thread's source and required
inputs with `rsync`/`scp` using `orc:`. Include uncommitted changes when needed;
exclude `.venv`, caches, and unrelated outputs. Never overwrite another
thread's checkout or artifacts. Build a fresh ORC environment with `uv sync`
from `pyproject.toml` and `uv.lock`; do not copy a T3VM virtual environment.
Read the Python and storage skills for environment setup and placement.

Login nodes are for lightweight preparation. Run sustained computation through
Slurm. Non-login SSH shells may lack Slurm on PATH; use binaries under
`/apps/slurm/latest/bin/`, or allow enough startup time for a login shell.

## Submit CPU work and wait

Account `dg77` was verified for `jcc01` on 2026-12-08. Every batch script must
specify it. Use CPUs only until the owner changes this restriction: no GPU
requests, GPU GRES, or GPU QOS. Leave the partition unset unless required.

Save a script like this inside your staged project directory, replacing the
Python command with the intended test, benchmark, or solver invocation:

```bash
#!/bin/bash
#SBATCH --job-name=solver-cpu
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:15:00
#SBATCH --output=slurm-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK}"
export OPENBLAS_NUM_THREADS="${SLURM_CPUS_PER_TASK}"
export MKL_NUM_THREADS="${SLURM_CPUS_PER_TASK}"
.venv/bin/python -m pytest tests/test_your_change.py
```

Request resources to match measured needs; aggregate short work when practical
without artificial delays. From T3VM, submit from your remote project directory:

```sh
ssh -o BatchMode=yes orc 'cd /your/thread/project && /apps/slurm/latest/bin/sbatch --wait job.sbatch'
```

Use the harness command wait/resume tool while that command runs. Do not replace
waiting with `sleep` or a polling loop. Use scheduler dependencies for follow-on
jobs. Inspect job output/state before any retry. For occasional manual status
checks, follow the Slurm skill's RPC spacing rules. Cancel only your own jobs
with `scancel`; never signal Slurm processes directly.
