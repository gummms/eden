---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, discovery]
links: []
---

# A remark may be a bug report

**What happened:** The owner's note about overflow on mobile was recorded as a constraint, not asked about. Measured later, no element left the viewport; the check script then gained a test for elements past the right edge.

**What changes:** When a remark could describe a defect, discovery asks the owner whether to fix it or keep it as a limit, instead of turning it into a constraint silently. Rule in: `10-discovery`.

**Evidence:** `[run]` theOffice test 5, measured on 8 screens at 360 and 390 px.
