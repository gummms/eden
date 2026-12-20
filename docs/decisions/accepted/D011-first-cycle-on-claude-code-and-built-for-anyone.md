# D011 — Mikael's first full cycle runs on Claude Code; Eden and its modules are built for anyone to use

- **Date:** 2026-12-15
- **Origin:** Owner answer to EDEN_GUIDE.md §10 question 3, 2026-12-15: "theOffice will eventually turn into a
  plugin to be used by anyone, not just us. Same for Eden."
- **Status:** accepted (the folder is the status)

## Context
Gabriel `s01` is Mikael's first full cycle. omp support for the design toolkit is still an unverified spike
(EDEN_GUIDE.md §6.3).

## Options considered
1. **omp** — open runtime, but the spike is not done.
2. **Claude Code** — theOffice already runs on it; the full design toolkit loads.
3. **Both** — a comparison, at twice the cost.

## Decision
Claude Code runs the first cycle. The omp adapter is still built in phase 2 and can be compared later.

## Consequences
- Eden, and each module, is packaged to be installed by people other than the owner (for example as a Claude
  Code plugin). Module code carries no owner-specific paths, chat IDs or names; these come from configuration.
- Installers must work on a clean machine with no knowledge of the owner's setup.

## Supersedes / superseded by
None.

Copied to Mikael on 2026-12-20; Mikael's copy is the live one (D017).
