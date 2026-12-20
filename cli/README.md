# eden CLI

The root `eden` binary (Rust, decision [D009](../docs/decisions/accepted/D009-languages-by-part.md)).

| Command | Status |
| --- | --- |
| `eden raphael validate <vault>` | Built (phase 1). Exit 0 when the vault follows C1 and C2, 1 with one line per problem |
| `eden raphael import --from <vault> --to <staging> --map <mapping.toml>` | Built (phase 1). See [raphael/README.md](../raphael/README.md) |
| `eden angels sync [name]` | Built (D017). From Eden's root: clones each angel in [angels.toml](../angels.toml) at its tag into `.angels/<name>/`, refuses a tag that is not at the pinned commit, and runs the angel's `install` into `.angels/bin/`. A no-op when already at the pin. Needs `git` and a POSIX shell (exit 1 without one) |
| `eden setup` | Not built. Will ask at most five questions and run each chosen module's installer, never overwriting files ([EDEN_GUIDE.md](../EDEN_GUIDE.md) §4) |

Exit code 2 means the command could not run (bad arguments, unreadable input, a staging folder that is not empty).
