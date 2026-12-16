#!/bin/bash
# From the staged repository root, after caching Matplotlib on the login node with
# `uv run --locked --with matplotlib python -c 'import matplotlib'`:
#   sbatch scripts/whole_game.sbatch
# Solves both halves' tables (about 60 GB on disk at half precision), draws the maps and
# plays the tournament into reports/whole-game. Solving uses node-local shared memory.
#SBATCH --job-name=eoh-whole-game
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=128
#SBATCH --mem=500G
#SBATCH --time=08:00:00
#SBATCH --output=slurm-%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 UV_OFFLINE=1
scratch="/dev/shm/eoh-whole-${SLURM_JOB_ID}"
trap 'rm -rf "$scratch"' EXIT
uv run --locked --with matplotlib python scripts/whole_game.py \
  --workers "$SLURM_CPUS_PER_TASK" --scratch "$scratch" --output reports/whole-game "$@"
