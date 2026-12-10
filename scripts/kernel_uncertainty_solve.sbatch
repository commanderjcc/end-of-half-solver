#!/bin/bash
# Solve one oracle half table set per array task: slot = 1 + task / 4, then Q2/Q4 x full/no-Prevent.
# From the repository root, for K posterior draws (array 0..4K-1):
#   sbatch --array=0-63 scripts/kernel_uncertainty_solve.sbatch --k 16
# Q2 with all four calls is the slowest (about 80 min, 7 GB on one CPU).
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
.venv/bin/python scripts/kernel_uncertainty.py solve --slot $((1 + task / 4)) \
  --quarter "${quarters[task % 4]}" --calls "${calls[task % 4]}" "$@"
