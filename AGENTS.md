# Agent instructions

Before work on BYU ORC, read [BYU_ORC_AGENTS.md](BYU_ORC_AGENTS.md),
[the solver connection guide](docs/orc.md), and the relevant topic skill.
The eight skills are available in `.agents/skills/` and `.claude/skills/`.

- Move sustained tests, solver runs, and benchmarks to ORC through Slurm.
- Use `#SBATCH --account=dg77` in every batch script.
- Use CPUs only for now: do not request GPUs, GPU GRES, or GPU QOS.
- Wait for command completion with the harness command wait/resume tool.
  Prefer `sbatch --wait` or scheduler dependencies; do not use sleep polling loops.
