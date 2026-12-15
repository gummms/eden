# Mikael

A method and tools to build software with agents: Machina Gygax's folder grammar, seven steps, owner gates and
receipts, fused with theOffice's agent squad and design toolkit (the fusion is phase 2c).

**Status:** phase 2b built: the Machina Gygax base. Receipt:
[docs/receipts/phase-2b-mikael-base.md](../docs/receipts/phase-2b-mikael-base.md).

## Standalone setup

Needs a POSIX shell and Python 3.10+ (standard library only).

```sh
mikael/install                                   # links mikael into ~/.local/bin
mikael setup ~/code/my-app --name "My app" --rigor standard --delivery web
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
| [tools/](tools/) | `icm_status`, `icm_gate`, `omp_*` tools and their tests; `mikael_setup` | Machina Gygax (MIT), adapted |
| [templates/](templates/) | Step, epic, sprint, decision, role and gate templates | Machina Gygax (CC BY 4.0) |
| [skills/](skills/) | `icm-conduct`, `dispatch-brief`, `evidence-review`, `omp-session-forensics` | Machina Gygax (CC BY 4.0) |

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
source and changes. See [CREDITS.md](../CREDITS.md).
