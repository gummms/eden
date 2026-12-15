---
type: note
source: manual
captured: <% tp.date.now("YYYY-MM-DDTHH:mmZ") %>
human_check: approved
tags: [daily]
links: []
---

# <% tp.date.now("YYYY-MM-DD") %>

## Waiting in the inbox

```dataview
LIST
FROM "00-inbox"
WHERE human_check = "pending"
```

## Notes
