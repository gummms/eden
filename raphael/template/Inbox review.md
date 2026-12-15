---
type: note
source: manual
captured: 2026-01-01T00:00
human_check: approved
tags: [system]
links: []
---

# Inbox review

Notes waiting for the owner's decision. This list is computed from frontmatter by Dataview; never type a status
here.

```dataview
TABLE type, source, captured
FROM "00-inbox"
WHERE human_check = "pending"
SORT captured ASC
```
