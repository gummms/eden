# Vault contract for agents

This vault is a second brain kept in plain Markdown. The owner is the only one who decides what a note means
and where it belongs. Built with Eden's Raphael module; the schema is Eden's C1 contract.

## Where each kind of fact lives

| Folder | Holds | Who writes |
| --- | --- | --- |
| `00-inbox/` | New captures waiting for review | Agents and the owner |
| `10-notes/` | Permanent notes, one idea each; one level of topic folders, deeper hierarchy through `up:` | Owner |
| `10-notes/_maps/` | One topic map per topic, listing its notes by `order` | Owner |
| `20-projects/` | Work with an end date | Owner |
| `30-areas/` | Ongoing responsibilities | Owner |
| `40-resources/` | Reference material | Owner |
| `50-decisions/` | Decisions; the subfolder is the status (`_proposed`, `accepted`, `_rejected`) | Owner |
| `60-journal/daily/` | Daily notes | Owner |
| `70-lessons/` | What failed, what changed | Owner |
| `90-archive/` | Finished or dropped material | Owner |
| `_templates/` | Note templates | Owner |
| `_system/` | Receipts, logs, import reports | Agents append; owner |
| `private/` | Optional; never read by agents | Owner |

## What agents may do

- Read every folder except `private/`.
- Create new notes in `00-inbox/` only, each with full frontmatter and `human_check: pending`.
- Append lines to files in `_system/` (for example `_system/receipts.jsonl`). Never rewrite earlier lines.

## What agents may not do

- Move, rename or delete any note.
- Set or change `human_check`. Moving a note out of the inbox is the owner's act.
- Write anywhere outside `00-inbox/` and `_system/`.
- Read or quote anything in `private/`.

## Frontmatter

Every note in `00-inbox/` carries these keys:

```yaml
---
type: capture         # capture | note | decision | project | lesson
source: telegram      # telegram | web | manual | import
captured: 2026-12-15T18:40-03:00
human_check: pending  # pending | approved | rejected
tags: []
links: []
---
```

Study notes may add `up` (parent topic map), `order`, `sources` and `articles`.

## Checks

`eden raphael validate <vault>` checks this contract and exits non-zero on any violation.
