#!/bin/bash
# Solve one half table set per array task: slot = task / 4, then Q2/Q4 x full/no-Prevent.
# Slot 0 is the fitted kernel: every slot's `half` plans on it and the control's insights use it,
# so it is solved here, once, instead of by 24 play workers at once on a cold cache.
# From the repository root, for K posterior draws (array 0..4K+3):
#   sbatch --array=0-67 scripts/kernel_uncertainty_solve.sbatch --k 16
# Q2 with all four calls is the slowest (up to about 1 h 50 min, 7 GB on one CPU).
#SBATCH --job-name=eoh-ku-solve
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=14G
#SBATCH --time=02:30:00
#SBATCH --output=slurm-%x-%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
task=${SLURM_ARRAY_TASK_ID}
quarters=(2 2 4 4)
calls=(full no_prevent full no_prevent)
.venv/bin/python scripts/kernel_uncertainty.py solve --slot $((task / 4)) \
  --quarter "${quarters[task % 4]}" --calls "${calls[task % 4]}" "$@"
