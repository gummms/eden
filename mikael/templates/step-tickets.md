---
step: 04-tickets
sprint: s{NN}-{slug}
status: open
human_check: pending
---

# 04 — Tickets

One vertical slice per ticket. One writer per file. The graph is acyclic.

## s{NN}-t01 — {title}

- **Owner:** {role id}
- **Covers:** 1, 2
- **Done when:** {observable condition}
- **Blocked by:** —
- **Files:**
  - `{path}`
  - `{path}`

## s{NN}-t02 — {title}

- **Owner:** {role id}
- **Covers:** 3
- **Done when:** {observable condition}
- **Blocked by:** s{NN}-t01
- **Files:**
  - `{path}`

## Coverage check
| Criterion | Ticket |
| --- | --- |
| 1 | s{NN}-t01 |
| 2 | s{NN}-t01 |
| 3 | s{NN}-t02 |
