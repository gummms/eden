# Phase 2c receipt, part 1: theOffice fused into Mikael

theOffice at commit `646702f` imported once into `mikael/` on 2026-12-15. Imports are listed in
[docs/fusion-log.md](../fusion-log.md).

| Check | Result | Evidence |
| --- | --- | --- |
| Both adapters render the same roles | For all 5 roles, name, description and method body are identical on Claude Code and omp; only the harness frontmatter and notes differ; omp files carry no model | `[run]` `test_same_roles_on_both_harnesses` |
| Rendered rosters lint clean | `mikael agents check` → `5 agent(s): clean` on both harnesses | `[run]` WSL: `mikael setup p-<harness> --rigor standard --delivery web --harness <harness>` |
| Lesson links resolve in a project | Every lesson link in every rendered role points to a file under `docs/lessons/` | `[run]` `test_installed_rosters_lint_clean_and_links_resolve` |
| Scaffolds still validate | `validation: clean` with the roster installed, both harnesses | `[run]` `mikael validate` |
| Roster follows rigor and delivery | light cli → 3 roles; standard web → 5; no design role for data | `[run]` `test_roster_follows_rigor_and_delivery` |
| Lessons are vault notes | 9 lessons pass the C1 schema | `[run]` `eden raphael validate` on a fresh vault with the lessons in `70-lessons/` → `ok: 11 notes checked` |
| Build loop renders | Models filled from the Claude Code bindings; the script parses as a workflow body | `[run]` Node: parsed as an async function body → `loop parses` |
| Tool tests | 41 pass | `[run]` WSL: `python3 -m unittest discover -s tests` → `Ran 41 tests ... OK` |

## Conflicts resolved (EDEN_GUIDE.md §6.3)

| Conflict | Done |
| --- | --- |
| Iteration status table in `plan.md` | Gone. `00-lead` keeps `docs/ARCHITECTURE.md` (architecture and decisions only); status comes from `mikael status` |
| Loop runs 4 rounds without the owner | The loop runs inside 05 only, after the owner's gate on `04-tickets`; gates after `03-spec` and `06-review` stay; new criteria inside the loop go to the owner |
| Concrete models in agent files | omp roles carry an alias in `.omp/config.yml`; Claude Code keeps its own aliases (`opus`, `sonnet`) in the binding |
| No receipts in theOffice | Roles run `mikael gate`; receipts come from `icm_gate --write` |
| Tied to Claude Code | Method plus two bindings per role |
| Anecdotes in agent files | Moved to `mikael/lessons/`; roles keep the rule and a link |

## Not done yet

- **A sample project through one full cycle** (the last done-when item). Next session: scaffold a small project,
  run the roles on Claude Code, and have the owner pass each gate.
- The omp loop runs as the lead's own `task` calls; its exit conditions are prose in the role, not code.
  `[INFERENCE]` acceptable until a real omp cycle shows otherwise.
- Claude Code agent names starting with digits (`00-lead`) are untested in a live session. If Claude Code
  rejects them, rename in the bindings only.
- High rigor still installs 5 roles; Machina Gygax's matrix suggests 8 or more (an independent decision
  reviewer `01`, for one). Add when a high-rigor project needs them.
