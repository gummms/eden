# D014 — All laptop setup moves to Phase 4 with Uriel

- **Date:** 2026-12-15
- **Origin:** Owner handoff, `research/HANDOFF_2026-12-15.md` §3
- **Status:** accepted (the folder is the status)

## Context
The plan's Phase 0 put Obsidian on the laptop. The laptop's real job is the always-on server, set up by Uriel.

## Decision
All laptop work (Debian install, Obsidian on the laptop, base hardening) happens in Phase 4. The owner's hands-on
steps (installer USB, firmware, installer choices, SSH key hand-off) are listed in EDEN_GUIDE.md §6.4.

## Consequences
- Phase 0 closes on the desktop alone.
- Disk encryption stays off on the server, so it can reboot unattended.

## Supersedes / superseded by
Changes the plan's Phase 0 step 1.
