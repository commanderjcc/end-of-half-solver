---
name: byu-orc-software
description: >-
  Use when finding BYU ORC Lmod modules, resolving missing system libraries,
  choosing compiler, MPI or CUDA toolchains, or installing and compiling
  user-local software. For Python project dependencies, use byu-orc-python.
compatibility: Applies to BYU ORC HPC systems and assumes Lmod is available for module commands.
---

# Set up software on BYU ORC

1. Check `module avail`, then `module spider <software>` for versions and
   prerequisites and `module show <module>` for environment changes. Prefer
   a suitable module or the documented environment of an existing project.
2. If neither meets the requirements, prefer a language-specific environment
   in user-controlled storage. For Python dependencies and interpreters, use
   `byu-orc-python`. Consider a user-local source build if needed, or a
   supported container when isolation or compatibility calls for it.
3. Keep login-node compilation modest and use Slurm for expensive builds.
   Prepare downloads ahead of compute work when practical. For downloads or
   network access from compute nodes, use `byu-orc-slurm`.
4. Keep installs user-local. Obtain authorization before changing shared
   environments. Leave system libraries and OS-managed files alone, avoid
   `sudo` and system-wide installs, and review remote installers before
   executing them.

Allow for several seconds of Lmod startup in login shells when debugging
timeouts or apparent scheduler failures.
