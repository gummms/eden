# PROCESS — Word Count

One page. The normative grammar is [Machina Gygax `methodology/05-icm.md`](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/methodology/05-icm.md); this file names the local choices.

## Steps

| Step | Output | Gate | Who closes |
| --- | --- | --- | --- |
| 01-grilling | decisions, discards, open questions | the owner recognizes the decisions as theirs | the owner |
| 02-domain | ADRs + glossary | terms and consequences | the owner |
| 03-spec | numbered criteria + implementation target | scope, proof, forbidden fallbacks | the owner |
| 04-tickets | vertical slices + owners + edges | granularity and blocks | the owner |
| 05-implementation | code + evidence per criterion | the real path was exercised | the owner |
| 06-review | verdicts + handling | accepts the handling of findings | the owner |
| 07-handoff | passage without the conversation | resumable | the owner |

A step that does not apply keeps its file with `status: not-applicable` and one line of reason.

## Status
- epic: `proposed → in-progress → delivered`
- sprint: `conditional → open → in-progress → review → closed`
- step: `open → in-progress → review → done`, with `human_check: pending → done`
- issue: `open → in-progress → review → closed`

Only the owner turns `delivered`, `open|closed`, `human_check: done` and `closed`. The agent may move a step
to `review`.

## Decisions
`docs/decisions/_proposed/` → `accepted/` or `_rejected/`; the folder is the status. One decision per file.
A rejected decision keeps a `## Reason`; an accepted decision is superseded, never edited in its merit.

## Evidence
{The verification command for this project.} A criterion is proven by an executed command and its observed
result, or by a user action and its observed outcome. Reading is not execution.

## Status home
`.pace/` only. Do not mirror status in a second tracker.

## Escalation
If a tool, credential or decision is missing, block and name it. Do not substitute a different runtime or
widen the scope.

## Rigor and delivery

| Setting | Value |
| --- | --- |
| Rigor | standard |
| Steps in play | all seven |
| Receipts and judge | optional |
| Guard or hook | optional |
| Decisions in `docs/decisions/` | yes |
| Delivery type | desktop |
| What proves a delivery | the installed app, the real flow, IPC and persistence |
| What does not | "the build compiles" |
| Harness | claude-code |
| Roster | `00-lead`, `10-discovery`, `15-design`, `42-implementation`, `60-review` |

## Tools

| Tool | Use |
| --- | --- |
| Verifier | none bundled. `00-lead` records the project's own check command in `docs/ARCHITECTURE.md` |
| Code graph | `graphify` CLI, if installed (the `tooling` skill); otherwise `grep` |
| State and gates | `mikael status`, `mikael next`, `mikael gate --step NN` |

## Routing

- `mikael next` names the step; the role that owns its file does the work.
- One task, one fresh agent. Spawn prompts name the task and the files; never a decision the role owns.
- Step 05 runs as a bounded loop (the `build-loop` workflow (`.claude/workflows/build-loop.js`)): at most 4 rounds, inside 05 only, after the owner approves `04-tickets`. The owner's gates after `03-spec` and `06-review` stay.
- Lessons behind these rules: `docs/lessons/`.
