# D017 — Mikael moves to its own repository; Eden pins a Mikael tag and its commit

- **Date:** 2026-12-15
- **Origin:** Owner request, 2026-12-15 planning chat
- **Status:** accepted (the folder is the status)

## Context
Mikael's tuning (method, roles, token economy) is a different kind of work from unifying the angels, and its
audience is wider: anyone building software with agents. It has the fewest contract ties: it owns C5 and only
consumes C1 for lessons. The plan's D7 chose one repository.

## Decision
- Mikael lives at github.com/gummms/mikael (public), with its history, credits, decisions and receipts.
- Eden installs Mikael at a pinned tag and its commit, both recorded in `angels.toml`; a tag that no longer
  points to the pinned commit is refused. Eden never edits Mikael's code.
- C5 (method tree) moves to Mikael as its own specification. Eden keeps a pointer with the pinned version.
- Raphael, Gabriel and Uriel stay in Eden until the first plan is done or C1–C4 reach 1.0.0.

## Consequences
- A Mikael change reaches Eden only by bumping the pin, after Eden's integration test passes.
- Mikael's tuning work runs in its own repository, ideally with its own `.pace/` tree (Mikael built with Mikael).

## Supersedes / superseded by
Supersedes the plan's D7 for Mikael only.
