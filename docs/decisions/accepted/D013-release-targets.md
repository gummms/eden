# D013 — Rust binaries ship for Linux x86_64, Linux ARM64 and Windows x86_64; macOS later

- **Date:** 2026-12-15
- **Origin:** Owner answer to EDEN_GUIDE.md §10 question 5, 2026-12-15
- **Status:** accepted (the folder is the status)

## Decision
The `eden` CLI and Gabriel are released for `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu` and
`x86_64-pc-windows-msvc`. macOS (`aarch64-apple-darwin`) is added later.

## Consequences
- Linux ARM64 covers Raspberry Pi class servers and ARM VPSs, so Uriel and Gabriel are not tied to x86 machines.
- Release CI must cross-compile or run an ARM64 runner.

## Supersedes / superseded by
None. Completes [D009](D009-languages-by-part.md).
