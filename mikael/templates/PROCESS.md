# PROCESS — {project}

One page. The normative grammar is [Machina Gygax `methodology/05-icm.md`](https://github.com/gummms/machina_gygax/blob/21b95911c4ffad3dfa378ec646f1698c33145b37/methodology/05-icm.md); this file names the local choices.

## Steps

| Step | Output | Gate | Who closes |
| --- | --- | --- | --- |
| 01-grilling | decisions, discards, open questions | the owner recognizes the decisions as theirs | {owner} |
| 02-domain | ADRs + glossary | terms and consequences | {owner} |
| 03-spec | numbered criteria + implementation target | scope, proof, forbidden fallbacks | {owner} |
| 04-tickets | vertical slices + owners + edges | granularity and blocks | {owner} |
| 05-implementation | code + evidence per criterion | the real path was exercised | {owner} |
| 06-review | verdicts + handling | accepts the handling of findings | {owner} |
| 07-handoff | passage without the conversation | resumable | {owner} |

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
