#!/bin/bash
# Collect Q^half samples for the RL coach on one BYU ORC CPU node. From the repository root:
#   sbatch scripts/rl_collect.sbatch --minutes 100 --seed 1 --out data/rl/shard1.npz --max-to-go 10
#SBATCH --job-name=eoh-rl-collect
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=120G
#SBATCH --time=02:15:00
#SBATCH --output=slurm-%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python scripts/rl_collect.py --workers "${SLURM_CPUS_PER_TASK}" "$@"
