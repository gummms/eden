# Mikael

A method and tools to build software with agents: Machina Gygax's folder grammar, seven steps, owner gates and
receipts, fused with theOffice's agent squad, build loop and design toolkit.

**Status:** built. Phase 2b (the Machina Gygax base) and phase 2c (theOffice's roles, loop, skills and lessons,
and one sample cycle end to end in [examples/wordcount](examples/wordcount)). Receipts:
[2b](../docs/receipts/phase-2b-mikael-base.md), [2c part 1](../docs/receipts/phase-2c-mikael-roles.md),
[2c part 2](../docs/receipts/phase-2c-mikael-sample-cycle.md).

## Standalone setup

Needs a POSIX shell and Python 3.10+ (standard library only).

```sh
mikael/install                                   # writes a mikael wrapper into ~/.local/bin
mikael setup ~/code/my-app --name "My app" --rigor standard --delivery web --harness claude-code
cd ~/code/my-app && mikael next                  # the next authorized act, derived from .pace/
```

## The method in one table

| Idea | Rule | Full text |
| --- | --- | --- |
| Folder = status, frontmatter = state | Status lives in `.pace/`; never in a table | [methodology/05-icm.md](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/methodology/05-icm.md) |
| Seven steps | `01-grilling` → `02-domain` → `03-spec` → `04-tickets` → `05-implementation` → `06-review` → `07-handoff` | [docs/05-process.md](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/docs/05-process.md) |
| One owner gate per step | Only the owner writes `human_check: done` | [methodology/gates/README.md](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/methodology/gates/README.md) |
| Deterministic checks first | `mikael gate` checks the mechanical half; a receipt records each run | [methodology/gates/04-receipts.md](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/methodology/gates/04-receipts.md) |
| Evidence | Reading is not running; tags `[doc]` `[code]` `[run]` `[INFERENCE]` | [CONTRIBUTING.md](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/CONTRIBUTING.md) |
| Rigor | light, standard or high, chosen at setup | [onboarding/03-assembly.md §2.2](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/onboarding/03-assembly.md) |

The links are pinned to the Machina Gygax commit Eden imported (`21b9591`).

## Roles

One source per role in [roles/](roles/): a portable `method.md` and one binding per harness. `mikael setup`
renders them into `.claude/agents/` (Claude Code) or `.omp/agents/` plus `.omp/config.yml` (omp).

| Role | From theOffice | Writes | Installed when |
| --- | --- | --- | --- |
| `10-discovery` | @answer | `01-grilling`, `02-domain`, `03-spec`, `docs/research/` | standard and high rigor |
| `15-design` | @designer | the sprint's `design.md` annex, `DESIGN.md` | web, desktop or game delivery |
| `00-lead` | @planner | `04-tickets`, `07-handoff`, `docs/ARCHITECTURE.md` | always |
| `42-implementation` | @coder | the ticket's files, `05-implementation` | always |
| `60-review` | @debugger | `06-review` | always |

Step 05 is a bounded build loop (pick a ticket → build → audit → fold, at most 4 rounds), started by the owner's
gate on `04-tickets`: the `build-loop` workflow on Claude Code, the lead's own `task` calls on omp. The rules
come with their evidence in [lessons/](lessons/).

The design role uses intent (CC0-1.0) and impeccable (Apache-2.0), which Eden installs rather than copies:
`claude plugin marketplace add ghaida/intent && claude plugin install intent@intent` and
`npx impeccable install --providers=claude --scope=global --no-hooks -y` for Claude Code; for omp, intent's
skills under `.omp/skills/` (D016).

## Rigor levels

| Level | Scaffold | Use for |
| --- | --- | --- |
| `light` | All seven step files; `02`, `04` and `06` carry a note that the owner may mark them `not-applicable` | Personal prototypes |
| `standard` | All seven steps | A real product, a client, a small team |
| `high` | All seven steps plus `.pace/gate/gates.json` for receipts and the judge | Production, sensitive data |

The delivery type (`web`, `api`, `cli`, `data`, `automation`, `desktop`, `game`, `other`) records what
proves a delivery in `docs/PROCESS.md`.

## Contents

| Path | What | Origin |
| --- | --- | --- |
| [bin/mikael](bin/mikael) | The command | Eden |
| [tools/](tools/) | `icm_status`, `icm_gate`, `omp_*` tools and their tests; `mikael_setup`, `mikael_roles` | Machina Gygax (MIT), adapted; `mikael_roles` is Eden's |
| [templates/](templates/) | Step, epic, sprint, decision, role and gate templates | Machina Gygax (CC BY 4.0) |
| [skills/](skills/) | `icm-conduct`, `dispatch-brief`, `evidence-review`, `omp-session-forensics` | Machina Gygax (CC BY 4.0) |
| [skills/](skills/) | `tooling`, `writing`, `design-workflow` | theOffice, adapted |
| [roles/](roles/) | Five roles: method plus Claude Code and omp bindings | theOffice agents in Machina Gygax's role shape |
| [bindings/claude-code/](bindings/claude-code/) | `build-loop.js` workflow, project `CLAUDE.md` | theOffice, adapted |
| [verifiers/](verifiers/) | `check-ui.mjs`: UI checks in headless Edge or Chrome, for web delivery | theOffice |
| [lessons/](lessons/) | L01–L11: the measured evidence behind the rules, as Raphael lesson notes | theOffice's test research; Mikael's own cycles |
| [examples/wordcount/](examples/wordcount/) | A sample project after one full cycle: CLI and desktop window | Eden |

## Tests

```sh
cd mikael/tools && python3 -m unittest discover -s tests     # on Linux or WSL (a fake omp is a shell script)
```

## Integrations

With Raphael, lessons and decisions become notes in the vault. With Uriel, local models serve the roles. See
[EDEN_GUIDE.md](../EDEN_GUIDE.md) §4.

## Credits

Built on [Machina Gygax](https://github.com/gummms/machina_gygax) by the Machina Gygax contributors: code under
MIT ([LICENSE-machina-gygax.md](LICENSE-machina-gygax.md)), prose under CC BY 4.0. Each adapted file names its
source and changes. The roles, loop, skills, verifier and lessons come from theOffice, the owner's own work,
imported once on 2026-12-15. See [CREDITS.md](../CREDITS.md) and [docs/fusion-log.md](../docs/fusion-log.md).
