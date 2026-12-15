---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, tokens, review]
links: []
---

# Text checks before screenshots

**What happened:** theOffice's reviewer ran 237 shell commands driving a browser and read 58 screenshots into its context. Images stay in context and are re-sent every turn. It took 54% of the build's input tokens, and several audits still found no P0 or P1.

**What changes:** The reviewer runs the ticket's checks and the project's verifier first. A screenshot only when a text check fails, at most 5 per audit, never viewed twice. For web projects the verifier is `check-ui.mjs`: one command for overflow at three widths, control names, focus, reduced motion and console errors. Rule in: `60-review`.

**Evidence:** `[run]` theOffice test 1: reviewer 63.4M of 117.5M input. Test 4, after the change: reviewer 0.43M over two audits with 0 screenshots (test 3: 0.92M, 5 screenshots).
