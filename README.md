# Eden

Eden is a personal knowledge and agent system in four modules. Each module works on its own; together they form
one system. Eden is meant to be usable by anyone, not only its first owner.

| # | Module | What it is | Status |
| --- | --- | --- | --- |
| 1 | [Raphael](raphael/README.md) | Second brain: an Obsidian vault template with a validator and importer | Built (phase 1) |
| 2 | [Gabriel](gabriel/README.md) | Telegram agent: captures text, links and voice into an inbox | Not built (phase 3) |
| 3 | [Mikael](https://github.com/gummms/mikael) | Harness: a method and tools to build software with agents | Built (phase 2); own repository, pinned in [angels.toml](angels.toml) |
| 4 | [Uriel](uriel/README.md) | Home server and workstation kit | Not built (phase 4) |

Modules never import each other's code. They meet through the contracts in [contracts/](contracts/README.md).

## Quick start

Not available yet. The root `eden` binary lives in [cli/](cli/README.md) and will run each chosen module's own
`install` script. Angels in their own repositories install with `eden angels sync`, run from Eden's root.

## For contributors and agents

Read [AGENTS.md](AGENTS.md), then [EDEN_GUIDE.md](EDEN_GUIDE.md). Requirements come from
[docs/plan/eden-plan.md](docs/plan/eden-plan.md). Decisions live in [docs/decisions/](docs/decisions/).

## License and credits

Code under MIT, prose under CC BY 4.0: see [LICENSE](LICENSE). Every upstream source is listed in
[CREDITS.md](CREDITS.md).
