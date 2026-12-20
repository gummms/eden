# D016 — The design toolkit runs on both harness bindings; install it, do not vendor it

- **Date:** 2026-12-15
- **Origin:** Phase 2a spike, [docs/receipts/phase-2a-toolkit-spike.md](../../receipts/phase-2a-toolkit-spike.md)
- **Status:** accepted (the folder is the status)

## Context
EDEN_GUIDE.md §6.3 left open whether omp can load intent and impeccable, whether Eden may copy them, and how
graphify runs under omp.

## Decision
- The design role gets its full toolkit on both bindings. On omp: impeccable from its own `.omp/skills/` build,
  intent's skills under `.omp/skills/`, graphify with `graphify install --project --platform agents`.
- intent is CC0-1.0, so copying is allowed, but Eden still installs it (like impeccable and graphify) instead of
  vendoring it, so upstream updates reach users. Vendoring any of them needs the owner's approval (§3 rule 7).
- Roles that use the design toolkit need a model context of at least 32K tokens and the bash tool.

## Non-goals
- Choosing the model for the design role. That is a phase 4 measurement.

## Consequences
- `mikael setup` installs the toolkit per harness; the omp binding lists the skill paths above.
- The prose-only fallback for the design role on omp is no longer needed.

## Supersedes / superseded by
Closes the open question in EDEN_GUIDE.md §6.3.

Copied to Mikael on 2026-12-20; Mikael's copy is the live one (D017).
