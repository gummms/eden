---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, tokens, design]
links: []
---

# State fit as a check; don't prove it in a browser

**What happened:** theOffice's designer prototyped candidate CSS in a headless browser at four viewports to prove one block fits. The first pass took 37 turns and 3.93M input tokens, 37% of the run, and an overflow still got through.

**What changes:** The design role writes each fit requirement as a check the lead copies into "Done when" (viewport, element, condition), and measures a build-dependent value once with the verifier. Building and checking is the implementation and review roles' job. Rule in: `15-design`.

**Evidence:** `[run]` theOffice test 3: designer 3.93M over 37 turns. Test 5, after the change: 0.62M over 12 turns; a whole feature with both design passes about 1.5M.
