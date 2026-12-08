---
name: byu-orc-performance
description: >-
  Use when profiling or speeding up a BYU ORC workload, diagnosing high memory
  or low CPU or GPU utilization, or tuning numerical code, CPU threads, multiprocessing,
  MPI, GPUs, or scaling across allocations.
---

# Improve workload performance on BYU ORC

1. Establish a representative baseline for runtime and relevant CPU, GPU,
   memory, or I/O use. Profile to locate the bottleneck while preserving
   correctness and reproducibility.
2. Prefer algorithm, data-structure, library, and I/O improvements before
   increasing parallelism. If large Python or other interpreted loops dominate,
   use suitable native-backed libraries or vectorized or compiled kernels.
3. Match the parallel model to the workload. Confirm the application can use
   the requested cores or GPUs. Use a compatible MPI module for communication
   across nodes. Cap process and library threads to fit the Slurm allocation,
   including nested parallelism. Check `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`,
   `MKL_NUM_THREADS`, and `NUMEXPR_NUM_THREADS` where applicable, and derive
   limits from the CPUs assigned to each task.
4. Rerun the representative case and compare measured results. Benchmark
   scaling before increasing the allocation substantially. Report results at
   the measured input sizes and resource counts.
