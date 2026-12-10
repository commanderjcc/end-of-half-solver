#!/bin/bash
# Play half (fitted and oracle) against empirical, and recompute the Prevent insights, for one slot
# per array task (0 = posterior mean control, 1..K = posterior draws). From the repository root:
#   sbatch --wait --array=0-16 --dependency=afterok:<solve job> scripts/kernel_uncertainty.sbatch --k 16
#   .venv/bin/python scripts/kernel_uncertainty.py report --k 16
#SBATCH --job-name=eoh-ku-play
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=96G
#SBATCH --time=01:30:00
#SBATCH --output=slurm-%x-%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/kernel_uncertainty.py play --slot "${SLURM_ARRAY_TASK_ID}" \
  --workers "${SLURM_CPUS_PER_TASK}" "$@"
