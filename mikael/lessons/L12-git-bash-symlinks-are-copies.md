---
type: lesson
source: manual
captured: 2026-12-15T20:00Z
human_check: pending
tags: [mikael, windows, install]
links: []
---

# Git Bash `ln -s` makes a copy; install with a wrapper

**What happened:** Mikael's installer linked `bin/mikael` into a folder on PATH with `ln -s`. Under Git Bash on
Windows, `ln -s` silently made a copy. The copied launcher then looked for `tools/` beside itself and failed:
`cd: .../bin/../tools: No such file or directory`. WSL and Linux made a real link, so the tests there passed.

**What changes:** the installer writes a two-line wrapper, `exec "<path>/bin/mikael" "$@"`, with the full path
quoted. It keeps the never-overwrite rule: a wrapper pointing to this Mikael is "already installed", anything else
is refused. Test installers on every release target, Windows included (D013).

**Evidence:** `[run]` Git Bash on Windows 11: `mikael/install <tmp>/bin` then `<tmp>/bin/mikael validate` failed
with the copy, and passed with the wrapper; WSL Debian passed both times.
