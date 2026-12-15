---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, tokens, routing]
links: []
---

# One task, one fresh agent

**What happened:** In theOffice's first test, the main session spawned each agent once and sent every later task to the same instance (36 follow-up messages). The reviewer audited seven iterations in one context, which grew to 366k tokens and was auto-compacted four times. Three rate-limit stops happened inside these long contexts.

**What changes:** Start every task with a new subagent. A finished agent never gets a new task; a message to a running agent only answers its question. State lives in files, so the old context buys nothing. Rule in: `00-lead`.

**Evidence:** `[run]` theOffice test 1 transcripts: the reused reviewer cost 8.4M input tokens per audit (58.9M for 7); a fresh one cost 4.4M for audit 8.
