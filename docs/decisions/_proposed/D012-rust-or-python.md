# D012 — Which modules are written in Rust and which in Python

- **Date:** 2026-12-15
- **Origin:** Owner answer to EDEN_GUIDE.md §10 question 5, 2026-12-15: "consider using Rust instead of Python"
- **Status:** proposed (the folder is the status)

## Context
The guide assumes stdlib Python (`raphael validate`, Machina Gygax's `icm_status` and `icm_gate`). Per
[D010](../accepted/D010-first-cycle-on-claude-code-and-built-for-anyone.md), Eden is to be installed by anyone,
so what users must install matters. Must be settled before phase 1 code is written.

## Options considered
1. **Python everywhere (uv)** — Machina Gygax's tools adapt with small diffs, so upstream credit and comparison
   stay easy. Users need Python or uv on their machine.
2. **Rust everywhere** — one static binary per platform, no runtime for users, lower memory for Gabriel on the
   8 GB server. Machina Gygax's tools must be rewritten rather than adapted, and releases need per-platform builds
   in CI.
3. **Split by audience** — Rust for what end users run (`eden` setup, `raphael`, Gabriel); Python with uv for
   Mikael's tools, which developers run and which adapt Machina Gygax's Python directly.

## Recommendation
Option 3 `[INFERENCE]`. End users of a vault or a bot get a single binary; Mikael keeps a close, credited
link to its upstream. Cost: contributors need both toolchains (both are installed on the owner's desktop `[run]`).

## Decision
Open: the owner chooses.

## Supersedes / superseded by
None.
