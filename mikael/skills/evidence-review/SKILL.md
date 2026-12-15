---
name: evidence-review
description: Use when reviewing a delivered artifact against its acceptance criteria and you need a verdict with evidence, not a rewrite. Read-only.
---

# Evidence review

Adapted from Machina Gygax, skills/evidence-review/SKILL.md, CC BY 4.0. Changes: none; imported at commit 21b9591.

## Use when
- A sprint step `05-implementation` or `06-review` is ready for an independent read.
- A delivery claims a criterion is proven and you need to check whether it was executed.
- A finding needs a `file:line` or a command before it can be repeated.

## Read
1. `AGENTS.md`, `docs/PROCESS.md` and the current spec.
2. The implementation record and the receipt log.
3. The diff or the files the ticket names.
4. The declared verification command.

## Do
1. For each criterion, find the claim and the evidence. Mark `execution` only when a command or user action
   and its observed result are present; otherwise mark `reading` or `unproven`.
2. Run the declared verification yourself when the environment allows it. Record the exact command and the
   observed result.
3. For each finding, write: `file:line` (or command), what is wrong, and how it was handled (`fixed`,
   `ticketed`, `rejected with reason`).
4. Return `agree`, `challenge` or `block` with one sentence of evidence.
5. If the spec and the code diverge, present the divergence with both paths. Do not choose silently.

## Do not
- Fix the code. Finding a defect does not authorize patching it.
- Approve a human gate.
- Weaken the verification command to make it pass.
- Repeat a finding as fact without opening the file or running the command.
- Accept "it works" as evidence.

## Output
```text
verdict: agree | challenge | block
findings:
  - criterion: <id>
    evidence: <file:line or command>
    issue: <what is wrong>
    outcome: <fixed | ticketed | rejected: reason>
unproven: <criteria with no execution evidence>
```
