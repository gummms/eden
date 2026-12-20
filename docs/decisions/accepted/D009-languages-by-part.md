# D009 — Languages by part: Rust for the eden CLI and Gabriel, Python for Mikael's Gygax tools

- **Date:** 2026-12-15
- **Origin:** Owner decision recorded in the plan (D9) and EDEN_GUIDE.md §8, 2026-12-15
- **Status:** accepted (the folder is the status)

## Context
Eden is meant to be installed by anyone ([D011](D011-first-cycle-on-claude-code-and-built-for-anyone.md)), and
Gabriel runs 24/7 on an 8 GB server.

## Options considered
1. **All Python** — Gygax tools adapt directly; users need a Python runtime.
2. **All Rust** — one binary per tool; Gygax's working, tested tools would be rewritten for no gain.
3. **By part** — Rust where users run it, Python where upstream code already works.

## Decision
Option 3. Rust for the `eden` CLI (setup, installers, Raphael's validator) and Gabriel; Python (standard library)
for Mikael's imported Machina Gygax tools; shell and compose for Uriel; JavaScript where theOffice already uses it.

## Consequences
- Rust code passes `cargo fmt`, `cargo clippy -D warnings` and `cargo deny check` (licenses against `deny.toml`).
- Porting a Gygax tool to Rust needs a concrete reason and its own decision.
- Release targets: [D013](D013-release-targets.md).

## Supersedes / superseded by
Supersedes the proposed D012 "Rust or Python" (never accepted).

Its Python part (Mikael's tools) is also recorded in Mikael since 2026-12-20 (D017); the Rust part stays live here.
