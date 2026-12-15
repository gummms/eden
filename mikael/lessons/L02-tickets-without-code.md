---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, tokens, tickets]
links: []
---

# Tickets say what and where, never the code

**What happened:** theOffice's planner wrote the code into iteration files (123 KB of fenced code; one 63 KB file was 59 KB code) and the coder copied it. An experiment rebuilt one iteration without code (19.9 KB → 8.9 KB: same goals, values, timings and blast radius, behaviour in words) and ran six fresh coders on it.

**What changes:** Tickets give Where, What, Values, Constraints and Done when, with no code blocks except a value that is itself code. The implementation role runs on a mid-size model at medium effort. Rule in: `00-lead`, `42-implementation`.

**Evidence:** `[run]` theOffice change-3 experiment: every model passed 17/17 behaviour metrics and 9/9 edge cases from the code-free spec; the mid model at medium effort used 253k input tokens against 299k when copying code. Higher effort or the largest model used 1.5–1.8× the input and bought nothing; the smallest model took 4× the tokens. Limit: one iteration, one run per setup.
