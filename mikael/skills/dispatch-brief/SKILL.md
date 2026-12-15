---
name: dispatch-brief
description: Use when dispatching one subagent for one vertical slice, and you need a brief that names ownership, evidence, prohibitions and the return format without repeating standing rules.
---

# Dispatch brief

Adapted from Machina Gygax, skills/dispatch-brief/SKILL.md, CC BY 4.0. Changes: none; imported at commit 21b9591.

## Use when
- A ticket is authorized and you are about to dispatch one role.
- A reviewer needs a bounded input and a verdict format.
- A subagent returned an unusable report and you need to tighten the brief, not the prompt.

## Read
1. The ticket: `Owner`, `Covers`, `Done when`, `Blocked by`, `Files`.
2. The spec criteria the ticket covers.
3. The role file: tools, paths, prohibitions, return format.
4. The current gate and receipt freshness.

## Do
1. Write the brief in five sections: **Role**, **Owns**, **Criterion**, **Evidence required**, **Cannot**.
2. Name the exact files the role may write. If a file is needed by two roles, transfer it whole; do not split
   it.
3. Give the exact verification command and the expected observable result. If the command does not exist,
   the ticket is not ready.
4. State that build, lint, tests and formatters are skipped mid-flight; verification runs once, at the end.
5. State that questions go back to the coordinator, not to the owner.
6. State that a blocker is a valid return; improvising a fallback is not.

## Do not
- Paste the whole spec, the whole process or the whole role file. The role reads them; the brief points.
- Give the role a model or a provider. The model is environment.
- Give the role permission to approve, commit, or edit outside its files.
- Ask for a prose essay; ask for the structured return.
- Dispatch a ticket with no `Done when` or no file ownership.

## Output
```markdown
# Slice <id> — <title>

## Role
<id and one-line specialty>

## Owns
- <path>

## Criterion
<number and text>

## Evidence required
- `<command>` -> observed result
- files touched, what was left out, blockers

## Cannot
- edit <protected paths>
- commit, push, release
- change the verification command
- declare a criterion proven from reading only
```

## Check
Before sending: does the role have every path it needs and nothing else? Is every criterion covered by a
command or a user action? Is the return format unambiguous? If any answer is no, fix the brief.
