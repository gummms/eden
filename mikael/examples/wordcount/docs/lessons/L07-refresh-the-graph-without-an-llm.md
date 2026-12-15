---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, tokens, tooling]
links: []
---

# Refresh the code graph without an LLM

**What happened:** Twice the graph was rebuilt with graphify's LLM pass instead of its code-only update; the two commands differ by one character. The rebuilt graph also indexed the project's own docs, which roles read directly anyway.

**What changes:** Roles refresh with `graphify update .` (code only, no LLM, free) after each ticket. The full LLM build is the owner's call. Keep `.pace/`, `docs/` and the role files out of the graph with `.graphifyignore`. Rule in: the `tooling` skill, `42-implementation`.

**Evidence:** `[run]` theOffice tests 2 and 3: about 1.6M and 2.96M input tokens for the LLM rebuilds, 28% of test 3's own cost.
