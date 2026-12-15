# Phase 1 receipt: Raphael

Done-when from [EDEN_GUIDE.md](../../EDEN_GUIDE.md) §6.1, checked on the desktop (Windows, Rust 1.100) on
2026-12-15.

| Done-when | Result | Evidence |
| --- | --- | --- |
| `raphael/install <empty-folder>` creates a working vault | Pass; a second run into the same folder is refused | `[run]` `EDEN=target/debug/eden.exe sh raphael/tests/install.sh` → "ok: install creates a valid vault and refuses a non-empty folder" |
| `eden raphael validate` passes on a fresh vault | Pass | `[run]` test `fresh_vault_from_template_passes` |
| `eden raphael validate` fails on a broken sample | Pass: exit 1 with all seven expected problems | `[run]` test `broken_vault_fails_with_each_problem` |
| The importer passes on a synthetic sample vault in `raphael/tests/` | Pass: 4 notes, 1 attachment, 2 topic maps, 2 navigation blocks removed, 3 renames with links rewritten, share keys stripped, 1 duplicate section removed, skipped files listed, the source byte-for-byte unchanged, a second run refused | `[run]` test `import_converts_the_sample_vault` |
| Nothing else from Eden is needed | Pass: tests use only `raphael/`, `contracts/` and the `eden` binary | `[code]` `cli/tests/raphael.rs` |
| Code checks | `cargo fmt --check`, `cargo clippy --workspace --all-targets -D warnings`, `cargo deny check licenses` pass; release binary 3.0 MB | `[run]` |

Test output: `test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.08s `

## Not checked here

- Obsidian itself: the Dataview views and Templater templates were not opened in the app. `[INFERENCE]` They
  follow each plugin's documented syntax; the owner's first vault is the real check.
- Linux and ARM64 builds (D013): not built yet; release CI comes later.
- Phone-to-Git sync (the plan's phase 1 done-when) depends on the owner's devices and on Uriel (D014).

## Dependencies added (approved by the owner, 2026-12-15)

serde, yaml_serde, toml, clap, regex: all MIT or Apache-2.0, checked by `cargo deny`.
