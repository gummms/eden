---
type: lesson
source: import
captured: 2026-12-15T12:00Z
human_check: pending
tags: [mikael, routing, design]
links: []
---

# Never hand a role a decision it owns

**What happened:** A vague request reached theOffice's designer already decided: the researcher picked the figure and capped it at one line (a design decision), and the main session's spawn prompt handed the designer the finished copy. The designer only placed it.

**What changes:** Spawn prompts name the task and the files to read; they never restate contents or pass on a decision the receiving role owns. Discovery lists candidates with evidence for the design role instead of picking one. Rule in: `00-lead`, `10-discovery`.

**Evidence:** `[run]` theOffice test 5: result was one line of copy plus 3 CSS values from an open-ended request.
