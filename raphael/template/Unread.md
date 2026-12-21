---
type: note
source: manual
captured: 2026-01-01T00:00
human_check: approved
tags: [system]
---

# Unread

Notes the owner has not read yet. Agents write every note with `human_check: pending`; set it to `approved` once
you have read the note. This list is computed from frontmatter by Dataview; never type a status here.

```dataview
TABLE type, source, captured
FROM -"_templates" AND -"90-archive"
WHERE human_check = "pending"
SORT captured DESC
```
