#!/bin/bash
# Run the tournament on one BYU ORC CPU node. From the repository root:
#   sbatch scripts/tournament.sbatch --quick          # about 20 min from a cold table cache
#   sbatch scripts/tournament.sbatch --scenarios 100  # the full tournament
# Arguments pass through to scripts/tournament.py; --workers defaults to the allocated CPUs.
#SBATCH --job-name=eoh-tournament
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=96G
#SBATCH --time=03:00:00
#SBATCH --output=slurm-%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1  # one process per CPU
.venv/bin/python scripts/tournament.py --workers "${SLURM_CPUS_PER_TASK}" "$@"
