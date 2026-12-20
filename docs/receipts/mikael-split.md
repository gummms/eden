# Receipt: Mikael split into its own repository

Decision [D017](../decisions/accepted/D017-mikael-own-repository.md), carried out on 2026-12-20 following
[research/MIKAEL_SPLIT.md](../../research/MIKAEL_SPLIT.md) rev 3. Rollback point: Eden tag `pre-mikael-split`
(pushed). Mikael: <https://github.com/gummms/mikael>, tag `v0.1.0` at commit
`db85da10c1dfff2a2e191e7fdb03f6de886be8f5a775bfbf5a6e8c9600020f8c`, cloned at `C:\src\me\mikael`. Its own
receipt is `docs/receipts/split-from-eden.md` there.

| Check | Result | Evidence |
| --- | --- | --- |
| Eden without `mikael/` | fmt, clippy, deny and all tests pass | `[run]` Windows 11: `cargo fmt --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo deny check` → `advisories ok, bans ok, licenses ok, sources ok`; `cargo test --workspace` → 2 + 4 + 3 pass; `EDEN=target/debug/eden.exe sh raphael/tests/install.sh` → ok |
| Mikael alone | 44 tool tests, 17 sample tests (1 skipped: no tkinter), install, setup on both harnesses clean, no link leaves the repo | `[run]` WSL Debian 13, Python 3.13.5, fresh clone of `C:\src\me\mikael` (Mikael's receipt) |
| Together | Pinned tag syncs, is a no-op the second time, scaffolds a valid project; 12 lessons pass C1 | `[run]` Git Bash: `EDEN=target/debug/eden.exe PYTHON=python sh tests/integration/mikael.sh` → `ok: 14 notes checked`, `ok: pinned Mikael syncs …` |
| Pin guard | Refused; exit 1; nothing left in `.angels/` | `[run]` `angels.toml` with a wrong commit, against GitHub → `tag v0.1.0 is at commit db85…, but angels.toml pins 0b85…; refusing it`; test `refuses_a_tag_that_is_not_at_the_pinned_commit` (local bare repository) |
| No shell | Exit 1 with the POSIX-shell message, before any clone | `[run]` test `fails_clearly_without_a_shell` (empty `PATH`) |
| History | Kept | `[run]` in Mikael, `git log --oneline -- tools/icm_status.py` → `7fa257f Phase 2b: Mikael base adapted from Machina Gygax` |
| Links | No Eden Markdown link points into `mikael/`; the sample-cycle receipt links to Mikael at the pinned commit | `[run]` link check over every `.md` → `bad: 0` |
| Credits | Every source in Mikael's fusion log (Machina Gygax, theOffice, Eden) has a row in Mikael's `CREDITS.md`; Eden credits Mikael as an installed dependency | `[doc]` both `CREDITS.md` files |

## Changes from the split plan

- **Integration test ran in Git Bash, not WSL.** WSL Debian has no Rust toolchain, so it cannot build `eden`;
  Mikael's own tests ran in WSL as planned. The script is POSIX and takes `EDEN` and `PYTHON`.
- **Only one receipt link needed pinning.** The other Mikael receipts name `mikael/` paths in code spans, not
  links, and stay as history.
- **Added to Mikael:** `.gitattributes` (LF), because the shell scripts checked out with CRLF in a fresh clone;
  24 leftover `mikael/…` paths in comments and skills rewritten to Mikael's root.
- **Local layout (owner, 2026-12-20):** split angels live at `C:\src\me\<angel>`.
