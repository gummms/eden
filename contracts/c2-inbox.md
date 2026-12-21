# C2 Inbox

0.2.1 (D018; distilled captures move to `90-archive/inbox/`, owner 2026-12-20). Owner: Raphael.

| Rule | Detail |
| --- | --- |
| Raw captures land in `00-inbox/` | A Telegram message, a link: written with `human_check: pending` and full C1 frontmatter, and kept there until ingest distills them |
| Ingest moves each distilled capture to `90-archive/inbox/` | The capture is kept, never deleted; the note distilled from it links to it (owner, 2026-12-20) |
| Ingest writes in place | Chat notes in `60-journal/chats/`, term notes and updated notes in their own folders. Each run is one Git commit, so any run can be reverted |
| `human_check` means "read by the owner" | `pending` until the owner has read the note. Agents write `pending`; only the owner changes it. It never blocks where a note is placed |
| Agents never delete a note or edit `50-decisions/accepted/` | Git keeps every earlier version |
| Agents never read `private/` | The folder is optional |
| Each ingest run writes `_system/ingest-<run>.json` | The notes it created or changed, in the shape below. It is the only thing Gabriel reads to notify |

## Ingest list

`<run>` is the run's start time in UTC, `YYYYMMDD-HHMMSS`, so the file names sort in run order.

```json
{
  "run": "20261220-213000",
  "notes": [
    {
      "path": "60-journal/chats/2026-12-20 Planning Raphael ingest.md",
      "title": "Planning Raphael ingest",
      "brief": "Chats become notes; terms link inline; Gabriel notifies.",
      "change": "created"
    }
  ]
}
```

| Field | Holds |
| --- | --- |
| `run` | Same as `<run>` in the file name |
| `notes[].path` | Vault-relative path with `/`, as Obsidian's `file=` parameter takes it |
| `notes[].title` | The note's title |
| `notes[].brief` | One line saying what the note holds or what changed |
| `notes[].change` | `created` or `changed` |

A run that changed nothing writes no list and makes no commit.
