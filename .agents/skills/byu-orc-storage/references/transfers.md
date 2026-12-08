# Transfer and archive ORC data

## Tape Storage

BYU ORC Tape Storage is a paid archival service for large datasets that need
long-term retention but are not accessed regularly. It is inexpensive and
heavily subsidized for BYU research needs. Transfers use Globus; bundle many
small files into larger archives whenever possible; keep them separate only
when the workflow requires it. Globus may handle POSIX permissions and
ownership differently from other transfer utilities, so do not assume they
will be preserved identically.

## Transfers

BYU ORC filesystems are not directly mounted or exported outside the HPC
environment. Use an approved transfer path based on the task:

- **Globus** — Usually the best choice for large or long-running transfers,
  cross-institution transfers, and transfers involving many files. Use the
  Globus web interface or command line. **Globus Connect Personal** is licensed
  for BYU use and can connect personal or departmental computers to Globus for
  transfers to and from ORC.
- The Globus CLI may be useful for shell-based or scripted transfers when its
  asynchronous tasks, batching, checksums, and monitoring are valuable. Its
  authentication and consent setup may be more involved, and preservation of
  Unix permissions or other metadata may differ from SSH-based tools, so
  consider it selectively rather than as a general replacement. Use the
  Globus API or SDK primarily for application integration and specialized
  automation.
- **SSH-based tools** — `scp`, `sftp`, `rsync`, and similar tools are useful for
  direct, scripted, or repeatable transfers. `rclone` is especially useful for
  cloud-storage workflows.

SSHFS is permitted but is less reliable than direct transfer tools and is not
generally recommended. Do not configure it to auto-reconnect: after a
disconnect it cannot answer the second-factor prompt, may retry repeatedly, and
can cause the user's IP address to be blocked.

For transfers initiated from outside ORC, SSH and Globus are supported inbound
access paths. Other transfer methods may generally be
used when initiated from ORC systems, provided they comply with BYU ORC usage
policies and the policies of the remote site. Large or long-running transfers
should use verification and resume support where available.
