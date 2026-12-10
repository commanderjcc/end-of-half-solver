#!/bin/bash
# From the staged repository root: sbatch --wait --array=0-9 scripts/tournament_large.sbatch
# Optional positional arguments: output directory, scenario cap per quarter, repetitions.
# A cap of 272 includes the whole usable 2024 regular-season pool.
#SBATCH --job-name=eoh-tournament-large
#SBATCH --account=dg77
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=72G
#SBATCH --time=06:00:00
#SBATCH --output=slurm-%x-%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

pairs=(
  'half|empirical'
  'possession|empirical'
  'epa-possession|empirical'
  'half_exploit|empirical'
  'half_no_prevent|empirical'
  'rl|empirical'
  'possession|half'
  'half_exploit|half'
  'half_no_prevent|half'
  'rl|half'
)
pair=${pairs[SLURM_ARRAY_TASK_ID]}
output="${1:-data/tournament-large}/${pair/|/-vs-}"
scenario_cap=${2:-272}
reps=${3:-24}
rl_args=()
if [[ "$pair" == rl\|* ]]; then
  rl_args=(--rl-model data/rl/q.joblib --rl-margin 0.01)
fi

.venv/bin/python scripts/tournament.py \
  --season 2024 --seed 852724 --paired-seeds --scenarios "$scenario_cap" --reps "$reps" \
  --max-to-go 20 --empirical-seasons 2021-2023 --exploit-seasons 2021-2023 \
  --workers "$SLURM_CPUS_PER_TASK" --pairs "$pair" --output "$output" "${rl_args[@]}"
