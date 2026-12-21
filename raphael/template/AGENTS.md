# Vault contract for agents

This vault is a second brain kept in plain Markdown: the owner's notes and every AI chat, linked by the words
inside them. Built with Eden's Raphael module; the schema is Eden's C1 contract, the agent rules its C2.

## Where each kind of fact lives

| Folder | Holds | Who writes |
| --- | --- | --- |
| `00-inbox/` | Raw captures (a message, a link) waiting for ingest | Agents and the owner |
| `10-notes/` | Permanent notes and term notes, one idea each; one level of topic folders, deeper hierarchy through `up:` | Owner and ingest |
| `10-notes/_maps/` | One topic map per topic, listing its notes by `order` | Owner |
| `20-projects/` | Work with an end date | Owner |
| `30-areas/` | Ongoing responsibilities | Owner |
| `40-resources/` | Reference material | Owner |
| `50-decisions/` | Decisions; the subfolder is the status (`_proposed`, `accepted`, `_rejected`) | Owner |
| `60-journal/daily/` | Daily notes | Owner |
| `60-journal/chats/` | One short note per AI chat; the full transcript stays in the archive repository | Ingest |
| `70-lessons/` | What failed, what changed | Owner |
| `90-archive/` | Finished or dropped material | Owner |
| `_templates/` | Note templates | Owner |
| `_system/` | Receipts, logs, import reports | Agents append; owner |
| `private/` | Optional; never read by agents | Owner |

## What agents may do

- Read every folder except `private/`.
- Write raw captures to `00-inbox/`, each with full frontmatter and `human_check: pending`.
- Ingest: write chat notes, term notes and updates in place, move each distilled capture to `90-archive/inbox/`,
  and commit each run as one Git commit. Write the run's list of created or changed notes to
  `_system/ingest-<run>.json`.
- Append lines to files in `_system/` (for example `_system/receipts.jsonl`). Never rewrite earlier lines.

## What agents may not do

- Delete any note. Git is the undo for everything else.
- Edit anything in `50-decisions/accepted/`.
- Set `human_check` to anything but `pending`: it means the owner has read the note.
- Read or quote anything in `private/`.

## Frontmatter

Every note in `00-inbox/` carries these keys; other notes may omit some:

```yaml
---
type: capture         # capture | note | decision | project | lesson | chat | term
source: telegram      # telegram | web | manual | import | claude | claude-code | omp
captured: 2026-12-15T18:40-03:00
human_check: pending  # pending until the owner reads it; then approved or rejected
tags: []
---
```

Any note may add `aliases` (other names that link to it). Study and term notes may add `up` (parent topic),
`order`, `sources` and `articles`.

## Checks

`eden raphael validate <vault>` checks this contract and exits non-zero on any violation.
