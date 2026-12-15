# C2 Inbox

Stub 0.1.0. Owner: Raphael.

| Rule | Detail |
| --- | --- |
| Agents write only to `00-inbox/` | Plus append-only writes to `_system/` (receipts, logs) |
| Every agent-written note has `human_check: pending` | Shape per [vault.schema.json](vault.schema.json) |
| Agents never move, rename, delete or set `human_check` | Moving a note out of the inbox is the owner's act |
| Agents never read `private/` | The folder is optional |
