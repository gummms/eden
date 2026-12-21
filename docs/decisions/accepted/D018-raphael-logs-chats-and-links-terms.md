# D018 — Raphael logs every chat and links terms inline; agents write in place and Gabriel notifies

- **Date:** 2026-12-20
- **Origin:** Owner, 2026-12-20 planning chat; `research/HANDOFF_2026-12-20.md`
- **Status:** accepted (the folder is the status)

## Context
Raphael was planned as a vault that receives what the owner captures by hand. The owner wants more: Raphael
must also hold every conversation the owner has with an AI (past and future) as a well-structured tree of
notes whose words link to each other, using Obsidian's graph. The owner's notes are one input among several.
At the same time, approving every note before it leaves `00-inbox/` would not scale to years of chats, and
Gabriel is meant to be a companion, not a review tool.

## Decision
1. **Chat archive, outside the vault.** Every chat is kept verbatim after redaction, compressed (one
   `.jsonl.zst` file per chat), in a private archive repository next to the vault repository (default name
   `brain-archive`). It never enters the vault repository, so phones and Obsidian never download or index it.
   Sources: the claude.ai data export, Claude Code session files, omp sessions, and Gabriel's conversations.
2. **Distillation into the vault.** `eden raphael ingest` reads new archive entries and, through the C3 alias
   `curator` (the desktop's local model by default), writes:
   - one short **chat note** per chat in `60-journal/chats/`: title, date, source, a brief, and the archive
     path of the full transcript;
   - **term notes** in `10-notes/<topic>/`: one note per concept, with a short definition and `aliases:`
     for variants (plural, other language, abbreviation), so every variant links to the same node;
   - updates to existing notes when a chat adds to them, plus decisions and lessons where a chat contains one.
3. **Terms are inline links.** The graph is built from `[[wikilinks]]` written inside note bodies, which is
   how Obsidian derives links, backlinks and its graph. Ingest and the importer both link the first mention
   of every existing note title or alias in each note they write. A link to a term that has no note yet is
   allowed; it shows in the graph until a note is written.
4. **`links:` leaves the schema.** Obsidian derives links from the body, so a `links:` list duplicates
   derived state (against A4). It is removed from C1 and every template; the validator stops requiring it.
5. **Agents write in place; Git is the undo.** The rule "the agent writes only to `00-inbox/`" is replaced, and
   C2 is rewritten to match (0.2.0):
   - `00-inbox/` stays as the landing place for raw captures (a Telegram message, a link) until ingest
     distills them;
   - ingest writes notes straight into their folders and commits each run as one Git commit, so any run can
     be reverted;
   - `human_check` stays in C1 but means "read by the owner": `pending` until the owner reads the note. It
     no longer blocks a note from being placed;
   - agents still never delete notes or edit `50-decisions/accepted/`, and `private/` stays unread;
   - each run writes `_system/ingest-<run>.json`, the list of notes it created or changed (path, title,
     brief). C2 fixes its shape; it is the only thing Gabriel reads to notify.
6. **Gabriel notifies.** After each ingest run, Gabriel sends one Telegram message per new note (or one grouped
   message for a run with many): title, a one-line brief, and an `obsidian://open?vault=<vault>&file=<path>`
   link that opens the note on the phone. Gabriel has no approve or reject buttons.
7. **Sync is explained.** Raphael's README states that using the vault on more than one device needs a sync
   method: Obsidian Sync (paid) or a private Git repository (Eden's default, free), and that the vault
   repository is always private and separate from Eden. It gives the phone options with their limits (see
   Consequences).

## Non-goals
- Reading or editing the archive from Obsidian.
- Gabriel features beyond capture, answering from the vault, and notifications (Gabriel can grow later).
- Any owner chat, note or archive entry in the public repository. Tests use synthetic chats only.

## Consequences
- C1 goes to 0.3.0: `type` gains `chat` and `term`; `source` gains `claude`, `claude-code`, `omp`; `aliases`
  becomes an optional key; `links` is removed.
- C2 goes to 0.2.0: the in-place rule above, the meaning of `human_check`, and the ingest list's shape.
- Ingest needs the C3 model endpoint, so it runs when the desktop is on; captures wait in `00-inbox/` until
  then (decision D6: queue, never fail).
- Until Gabriel exists, the ingest list is the only notification. Raphael works alone without it.
- Redaction is Raphael's own Rust code (D009), not `omp anonymize`: Raphael must work without omp.
- Redaction runs before anything is written to the archive or the vault, and has its own synthetic tests
  (API keys, tokens, passwords, e-mail addresses).
- Mobile sync: the Obsidian Git plugin works on Android and iOS through isomorphic-git, which its own docs
  call highly unstable, with no SSH and a limited repository size. Keeping the archive out of the vault
  repository is what keeps the vault small enough for a phone; the README lists the alternatives.
- Mikael (own repository, D017) keeps its own copy of C1, and its lesson template still writes `links:`. C1
  allows extra keys, so nothing breaks; Mikael drops `links:` in its own repository at its next release, and
  Eden bumps the pin after `tests/integration/mikael.sh` passes.
- Sprint `s04-review` (morning digest with Approve / Reject / Move) becomes `s04-notify`. Candidate epic
  `e02-judge` loses its approval dataset and is re-scoped or dropped.

## Supersedes / superseded by
Amends the plan's key design rule (agent writes only to `00-inbox/`), C2 (to 0.2.0) and D015's batch approval
for imported notes. Extends C1 to 0.3.0.
