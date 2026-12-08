---
name: byu-orc-python
description: >-
  Use when setting up BYU ORC Python projects or notebook environments,
  managing dependencies with uv, running Python in a Slurm allocation, or
  resolving interpreter, package, or GPU framework compatibility on ORC.
compatibility: Applies to BYU ORC. Uses uv for project environments and Lmod when a module-provided interpreter is required.
---

# Prepare Python environments on BYU ORC

1. In an existing uv project, use `uv sync` with its `pyproject.toml` and
   `uv.lock`. For a new project, use `uv init` and add the needed dependencies
   with `uv add`. Track `pyproject.toml` and `uv.lock` in version control.
2. Let uv discover an available compatible interpreter. If a specific version
   is needed, use commands such as `uv python install 3.12` and
   `uv python pin 3.12`. For a required module-provided interpreter, inspect
   `module avail python` and `module spider python`, then load the matching
   module and verify with `python --version`.
3. For interactive runs, use `uv run python my_script.py` or
   `.venv/bin/python`. Point a notebook kernel at the project's interpreter
   when its imports need that environment. Keep unrelated environments and
   user-local packages out of the project interpreter's import path. Keep
   credentials out of project files and leave system Python intact.

For Slurm jobs or GPU frameworks, read [running Python in an allocation](references/slurm-runtime.md).
For scientific Python bottlenecks or thread oversubscription, use
`byu-orc-performance`. For placing a large or temporary environment, use
`byu-orc-storage`.
