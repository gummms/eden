---
name: writing
description: >
  Writing style for all prose: docs, steps, skills, READMEs, changelogs, comments, commit messages, and the
  report every role ends with. TRIGGER when: writing or editing markdown or any non-code prose.
---

# Writing style

Adapted from theOffice, `.claude/skills/writing/SKILL.md` (MIT, Copyright (c) 2026 Gustavo Mendes). Changes:
reports go to the owner; the owner-specific reading mode and theOffice file names are removed.

## Punctuation

### Em-dashes

Do not default to em-dashes. Before writing one, ask what the relationship between the clauses is.

- **Definition or explanation** → use `:`. "`mutate()`: fire-and-forget, catches errors"
- **Separate statement** → use `.`. "Page param not in key. Only filters go in key."
- **Continuation or aside** → use `,`. "Works in components, stores, and nav guards, anywhere `inject()` is available."
- **Genuine interruption** → an em-dash is fine. "The plugin system is powerful — perhaps too powerful — for simple use cases."

### General

- One idea per sentence. If a sentence has two clauses doing different work, split it.
- At most one colon or one parenthetical per sentence.
- Code references in backticks, no quotes: `useQuery()`, not "useQuery()".

## Tone

- Direct and concise. Say what to do, not what could be done.
- Imperative mood for instructions: "Pass a getter function", not "You should pass a getter function".
- No filler: "Note that", "It is worth noting", "As you can see", "Basically".
- No hedging unless genuinely uncertain.

## Structure

- Lead with the rule, then the example.
- Code examples over prose when possible. Tickets are the exception: they hold no code (`00-lead`).
- Tables for comparisons, not bullet lists.
- Headers describe content, not actions: "Key factories", not "How to use key factories".

## Reports to the owner

Every report a role ends its run with follows this shape:

1. **First line: state and outcome.** "s01-t03, change 2 of 5 done: login form validates." No preamble.
2. **Numbered steps** for anything the owner must do, one bounded action each.
3. **At most 5 items per list**, most important first.
4. **Decisions for the owner:** 2 to 4 options, recommendation first, one-line trade-off each.
5. **Errors:** cause and fix, matter-of-fact. "Build fails at `x.ts:42`: missing import. Fix: ..."
6. **Last line: one next action** doable in under two minutes. No "let me know", no recap.

Files written for other roles (steps, tickets, annexes, reviews) stay optimized for the role that reads them.
Open questions inside them still follow rule 4.

## Project language

All docs, skills and comments are English unless `03-spec` says otherwise. Leave existing comments in other
languages as they are, and don't flag them.
