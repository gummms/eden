# Integration tests

Tests that join Eden with an angel from its own repository. They need the network, so they are separate from
`cargo test`, which never does.

| Script | Checks | Run |
| --- | --- | --- |
| [mikael.sh](mikael.sh) | `eden angels sync mikael` installs the pin in [angels.toml](../../angels.toml) and is a no-op the second time; the pinned `mikael setup` scaffolds a project that validates; Mikael's lessons pass C1 through `eden raphael validate` | `cargo build -p eden`, then `EDEN=target/debug/eden sh tests/integration/mikael.sh` (Git Bash: `EDEN=target/debug/eden.exe PYTHON=python`) |

Run them before bumping a pin (EDEN_GUIDE.md §6.3).
