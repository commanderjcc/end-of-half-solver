---
name: byu-orc-storage
description: >-
  Use when choosing where BYU ORC data should live, staging scratch or temporary
  files, handling file-heavy workloads or large directory scans, moving data with
  Globus or SSH tools, or archiving datasets to tape.
compatibility: Applies to BYU ORC storage and data-transfer services.
---

# Choose storage and move data on BYU ORC

1. Check the [current ORC storage documentation](https://rc.byu.edu/wiki/?id=Storage)
   for capacity, purge schedules, persistence, and backups before choosing a
   filesystem. Put temporary or high-I/O intermediates on storage intended for
   that purpose.
2. Use node-local `/tmp` for job-specific data when appropriate. It shares
   capacity with other jobs on that node. Stage inputs to each node that needs
   them and copy outputs that must survive the job or be visible elsewhere to
   suitable shared storage.
3. Estimate the scope before recursive operations. Narrow scans to the relevant
   subtrees and reuse inventories. Repeated `find`, `du -a`, or `ls -lR` on
   large shared trees can create substantial metadata load. Limit concurrency
   within a directory and buffer shared-filesystem I/O in blocks of at least
   64 KiB, preferably several MiB when practical.
4. For many small files, default to larger archives when the files are read or
   transferred together. For independent or concurrent reads, choose a layout
   that fits the access pattern, such as HDF5, appropriately laid-out Zarr,
   SQLite, Parquet, LMDB, or separate files when required by the tooling.

For transfers between ORC and another system, or for long-term archiving,
read [transfer and tape guidance](references/transfers.md).
