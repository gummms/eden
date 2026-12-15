---
name: tooling
description: >
  How Mikael roles write and explore code: the smallest-change ladder, orienting in two batches of reads, and
  the code graph. TRIGGER when: reading unfamiliar code, searching the codebase, planning an implementation,
  or writing new code.
---

# Required tooling

Adapted from theOffice, `.claude/skills/tooling/SKILL.md` (MIT, Copyright (c) 2026 Gustavo Mendes). Changes:
theOffice agent names replaced by Mikael role ids; paths follow the `.pace/` tree.

## How code gets written

Apply the lazy-first ladder (YAGNI → reuse existing code → standard library → native platform feature →
already-installed dependency → one line → minimum code) before writing anything new. Never add an abstraction,
config knob or dependency the task doesn't need yet. A one-line, unambiguous fix doesn't need the ladder walked
out loud.

## Orient in two turns

Every turn re-sends your whole context, so reads cost turns, not bytes. Send every read you already know you
need in one message, as parallel tool calls (or one bash call joined with `;`):

1. **Batch 1:** the files your task names, heading lists (`grep -n '^#'`) of the docs you may need, and one
   code-graph query.
2. **Batch 2:** every section and code range batch 1 pointed to, all at once.

Read more later only when the work turns up something new. Lesson: `mikael/lessons/L05-orient-in-two-batches.md`.

## Windows shells

Run `cmd.exe` checks from PowerShell, not Git Bash: Git Bash rewrites `/c` into a path and `cmd.exe` then
waits for input. Read exit codes with delayed expansion: `cmd.exe /v:on /c "<command> & echo !errorlevel!"`;
a plain `%errorlevel%` is expanded before the command runs. Lesson: `mikael/lessons/L10-windows-shell-checks.md`.

## Code graph: explore through the graph, not by reading files

Roles call the **`graphify` CLI through bash**. Never load a graphify skill from a role: it costs more than
most queries save. Building the full graph with an LLM is the owner's call, not a role's.

If `graphify-out/graph.json` is missing, skip this section and fall back to `grep`.

| Command | Use it to | Who |
| --- | --- | --- |
| `graphify query "<question>" --budget 1500` | Get oriented on a feature before opening files | all |
| `graphify explain "<symbol>"` | See what one node is and what it touches | all |
| `graphify affected "<symbol>"` | List every caller or file a change reaches | 00, 42, 60 |
| `graphify path "<A>" "<B>"` | Trace how two parts connect | 00, 60 |
| `graphify god-nodes` | Find the hubs of a codebase you don't know yet | 10, 00 |
| `graphify cycles` | Catch circular imports | 60 |
| `graphify update .` | Refresh the graph after code changes. Code only, no LLM, free | 42, when a ticket is built |

Rules:

1. **Query before you read.** Open a file only after the graph points you to it, and read only the lines it
   cites (`source_location`).
2. **Keep the budget.** `--budget 1500` by default. Raise it only when the output says `TRUNCATED` and the
   answer is in the cut part.
3. **The graph covers code, not `.pace/` or `docs/`.** For steps and docs, list headings with
   `grep -n '^#' <file>` and read only the section you need. Keep them out with `.graphifyignore`.
4. **Exit code 3** means the name is ambiguous. Use the exact node name the output suggests.
5. **The graph can be stale.** If it contradicts the file, trust the file and say in your report that
   `graphify update .` is needed.
