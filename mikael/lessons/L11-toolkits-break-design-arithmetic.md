---
type: lesson
source: manual
captured: 2026-12-15T19:00Z
human_check: pending
tags: [mikael, design, review]
links: []
---

# A stated fit check catches what design arithmetic misses

**What happened:** In the sample cycle, the design annex set a minimum window height from its row values (300). The lead added the rows up before building and found they needed about 360; the owner raised the minimum to 368. The built window then requested 375, because the toolkit's classic button is 8 px taller than its values. The implementation role stopped at the fit check instead of shrinking an approved value.

**What changes:** Keep fit requirements as measurable checks with a stop rule in the ticket, and move the measuring script into the project so review and owner can rerun it. Expect a toolkit to differ from the design values; settle the measured value under the owner's earlier decision when it stays within that decision, otherwise ask. Confirms L04.

**Evidence:** `[run]` sample `wordcount`, s01-t02: fit check 1 failed at 375 > 368 px and passed at 392 DIP (`tests/fit_window.py`, `ALL PASSED`).
