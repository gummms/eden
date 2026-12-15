---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, tokens, tooling]
links: []
---

# Orient in two batches of parallel reads

**What happened:** Agents oriented with one read per turn. Every turn re-sends the whole context, so reads cost turns, not bytes.

**What changes:** Batch 1: the named files, heading lists and one code-graph query. Batch 2: every section and code range batch 1 pointed to, at once. Rule in: the `tooling` skill and every role.

**Evidence:** `[run]` theOffice test 4: orientation was 1.24M of 3.42M subagent input (36%), 31 of 75 turns; the designer used about 10 read-only turns per run. Tests 5 and its pre-ship pass: 30% and 26%.
