# Credits

Eden is built on the work of others. This file is the single place that records every source: who made it,
under which license, what Eden took and what Eden changed. Update it in the same commit as any copied or
adapted material.

## Adapted into Eden

| Source | Authors | License | Taken into | What was taken | Changes |
| --- | --- | --- | --- | --- | --- |
| [Machina Gygax](https://github.com/gummms/machina_gygax) | Machina Gygax contributors | Code: MIT. Prose: CC BY 4.0 | Mikael, Gabriel, Uriel | ICM grammar, seven-step process, gates and receipts, tools, templates, skills, onboarding kit, Relay durable-inbox pattern, Caddy gateway kit | Reference commit `21b9591` (2026-11-27). In Mikael: tools and tests (MIT notice in `mikael/LICENSE-machina-gygax.md`), templates, skills, and the scaffold rewritten as `mikael_setup.py`. Decision-record layout from `templates/decision.md`. Per-file changes in `docs/fusion-log.md` and each file's header |
| theOffice | The Eden owner | The owner's own work, contributed under Eden's license | Mikael | Five-agent squad, build loop, UI check script, tooling and writing skills, setup script, token research | One-time import of the version of 15 Dec 2026; theOffice continues as a separate, independent repository. Roles split into a method file plus harness bindings, test anecdotes moved to lessons; details in `docs/fusion-log.md` |

## Used as dependencies (installed, not copied)

| Project | Authors | License | Used by |
| --- | --- | --- | --- |
| [omp (oh-my-pi)](https://github.com/can1357/oh-my-pi), a fork of Pi by Mario Zechner | can1357 and contributors | MIT | Mikael, Gabriel |
| Claude Code | Anthropic | Proprietary | Mikael (second harness adapter) |
| [intent](https://github.com/ghaida/intent) | ghaida (GitHub) and contributors | CC0-1.0 (checked 2026-12-15) | Mikael (design toolkit) |
| [impeccable](https://github.com/pbakaus/impeccable) | Paul Bakaus and contributors | Apache-2.0 | Mikael (design toolkit) |
| [graphify](https://github.com/Graphify-Labs/graphify) | Graphify-Labs and contributors | Apache-2.0 | Mikael (code graph) |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | ggml-org and contributors | MIT | Uriel (workstation) |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | ggml-org and contributors | MIT | Gabriel, Uriel |
| Qwen models | Qwen team, Alibaba | Apache-2.0 (per model card) | Uriel (workstation) |
| [teloxide](https://github.com/teloxide/teloxide) | teloxide contributors | MIT | Gabriel |
| Other Rust crates | Their authors | Listed per crate in `Cargo.lock`; checked by `cargo-deny` | `eden` CLI, Gabriel |
| Obsidian | The Obsidian team | Proprietary freeware | Raphael (installed by the user) |
| Templater, Dataview, Obsidian Git | Their contributors | AGPL-3.0, MIT, MIT | Raphael (configured only) |
| Debian | The Debian Project | DFSG free software | Uriel |
| Coolify | coolLabs | Apache-2.0 | Uriel |
| Traefik | Traefik Labs and contributors | MIT | Uriel (through Coolify) |
| Forgejo | Forgejo contributors | GPL-3.0-or-later | Uriel |
| Pangolin Community Edition | Fossorial | AGPL-3.0 | Uriel |
| WireGuard, NetBird | Their contributors | GPL-2.0; BSD-3 clients and AGPL-3.0 server | Uriel |
| Uptime Kuma | Louis Lam and contributors | MIT | Uriel |
| restic | restic authors | BSD-2-Clause | Uriel |
| TLP | TLP contributors | GPL-2.0 | Uriel |

Check each license again before vendoring anything; licenses change (graphify moved from MIT to Apache-2.0 in
July 2026, NetBird's server moved to AGPL-3.0 in 2025).
