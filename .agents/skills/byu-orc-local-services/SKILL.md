---
name: byu-orc-local-services
description: >-
  Use when running a notebook server, dashboard, or other local service on BYU ORC,
  configuring its authentication or secrets.
---

# Run local services and review processes on BYU ORC

- Treat localhost as a network reachability limit. Other users on the same
  host may be able to connect to a listening port. Enable application-level
  authentication where supported, such as a password or HTTP Basic
  authentication over a trusted local path. If a third-party application has
  limited controls, use the strongest practical protections and report any
  remaining unauthenticated access.
- Keep passwords out of command arguments when possible because process
  listings can expose them. Prefer supported credential stores, protected
  configuration files, an interactive prompt, or environment variables
  handled with care. Restrict secret-file permissions and keep credentials
  out of logs and output.
- Review only current-user processes. Identify stale remote editors, notebook
  servers, watchers, or other development processes before offering to stop
  them. Use `scancel` for Slurm jobs.
