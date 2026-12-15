---
name: design-workflow
description: >
  How Mikael roles run intent (UX) and impeccable (UI): invocation per harness, spec mode, no interviews,
  token cost. TRIGGER when: a role is about to run an intent skill or the impeccable skill.
---

# Running intent and impeccable

Adapted from theOffice, `.claude/skills/design-workflow/SKILL.md` (MIT, Copyright (c) 2026 Gustavo Mendes).
Changes: invocation for both harnesses; theOffice paths and agent names replaced by Mikael's.

Each role's file lists the commands it owns. This skill holds the rules they share. Eden installs intent
(CC0-1.0) and impeccable (Apache-2.0); it does not copy them.

## Invocation

| Harness | intent | impeccable |
| --- | --- | --- |
| Claude Code, role with the Skill tool (`15-design`) | Skill `intent:<skill>`, args = the target | Skill `impeccable`, args `<command> <narrow target>` |
| Claude Code, role without it | read the newest `~/.claude/plugins/cache/intent/intent/*/skills/<skill>/SKILL.md` and follow it | read `~/.claude/skills/impeccable/SKILL.md` (or the project's `.claude/skills/impeccable/`) |
| omp | `read skill://<skill>` and follow it | `read skill://impeccable` and follow it |
| Any, detector only | — | bash: `npx impeccable detect <paths>` (free, no LLM; exit 2 = findings, 1 = scan failed) |

The skill file's folder is the skill's base directory. Reading the file on demand costs less than the Skill
tool's per-turn listing for roles that use a toolkit skill rarely.

## Rules

1. **Spec mode for impeccable.** Only `42-implementation` edits code. Every impeccable command that would
   change files gets this suffix in its args: "Spec mode: do not edit any file. Return each change as file,
   selector or component, property, old value → new value." Write the result into your own file. `critique`,
   `audit` and `shape` don't edit files, so they need no suffix.
2. **No interviews.** Subagents can't ask the owner. When a command wants to interview (impeccable `shape`,
   `init`), answer from `03-spec`, `PRODUCT.md` and `DESIGN.md`. Label every inferred answer "inferred", and
   list the real questions in your report as decisions.
3. **Narrow targets, one move per pass.** "the pricing cards", not "the site". One steering command, then look
   at the result before the next.
4. **Budget.** intent skills cost 4k–16k tokens each per run (`wireframe` ~16k, `journey` ~11k, `organize`
   ~11k). Never load `intent:intent` (~18k): it is the catalog the other skills draw on.
5. **Never use intent's own agents.** Their roles are fused into Mikael's roster.
6. **Never run `impeccable live`.** It writes straight to source; only the owner runs it, outside the loop.
   `00-lead` records the result afterwards.
7. **Context files live at the project root:** `PRODUCT.md` (from `impeccable init` at setup) and `DESIGN.md`
   (from `15-design`'s `document`). Read them before any command.

## Quality floor (with or without these tools)

Responsive down to mobile, visible keyboard focus, reduced motion respected, accessible contrast, no CSS
specificity collisions, no manipulative patterns. The owner's brief and existing brand tokens win over any tool
suggestion. List each conflict as a decision for the owner.
