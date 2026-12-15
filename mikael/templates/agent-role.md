---
name: {id-role}
description: {One line, third person, verb + object.}
tools: ["read", "grep", "glob"]
spawns: []
blocking: true
---

# {id-role}

Read `AGENTS.md` and `docs/PROCESS.md` first. The shared rules apply in full; this file adds this role's
scope and refusals.

## Position
{Who it reports to, what input it receives, what it returns to whom.}

## Owns
{Paths it may write, or "none".}

## Do
{The smallest set of actions that delivers the slice.}

## Do not
- {The longest section. What it must never do to make progress.}
- Do not write outside the paths above.
- Do not commit, push or release.
- Do not approve a human gate.
- Do not declare a criterion proven from reading only.
- Do not change the verification command to make it pass.

## Evidence
Return the exact command and the observed result for every criterion. A partial result is not a pass.

## Return format
```text
status: ok | blocked
files: [paths touched]
evidence:
  - criterion: <id>
    command: <exact command>
    result: <observed result>
left out: <what was not done>
blockers: <what is missing>
```
