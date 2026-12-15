---
type: lesson
source: manual
captured: 2026-12-15T19:00Z
human_check: pending
tags: [mikael, windows, evidence]
links: []
---

# Run cmd.exe checks from PowerShell, with delayed expansion

**What happened:** In Mikael's first sample cycle, two agents' `cmd.exe` checks hung: Git Bash rewrote `/c` into a path, so `cmd.exe` started interactive and waited for input. Earlier, a `%errorlevel%` check reported exit 0 for a missing file, because `cmd.exe` expands it before the command runs. One reviewer then tried to kill every `cmd.exe` process; the harness's permission check blocked it.

**What changes:** Roles run `cmd.exe` checks from PowerShell and read exit codes with `cmd.exe /v:on /c "<command> & echo !errorlevel!"`. A role stops only processes it started, by their own id. Rule in: the `tooling` skill.

**Evidence:** `[run]` sample `wordcount`, s01: the stale reading was corrected by the implementation role itself (`05-implementation.md`); the hang recurred until the brief named PowerShell, then did not.
