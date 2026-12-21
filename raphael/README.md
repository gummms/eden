# Raphael

Second brain: an Obsidian vault template with a folder grammar, a frontmatter schema, templates, review views,
Git sync, a validator and an importer for existing vaults.

**Status:** built in phase 1 (see [docs/receipts/phase-1-raphael.md](../docs/receipts/phase-1-raphael.md)).

## Standalone setup

```sh
raphael/install ~/brain          # creates a new vault; refuses a folder that is not empty
eden raphael validate ~/brain    # optional: checks the vault (needs the eden binary)
```

Then open the folder in Obsidian and install the community plugins Dataview, Templater and Obsidian Git.

## Sync

Using the vault on more than one device needs a sync method. The vault repository is always private and separate
from Eden (D018).

| Method | Cost | Devices | Limits |
| --- | --- | --- | --- |
| Private Git repository with Obsidian Git (default) | Free | Desktop; phones through the plugin's mobile mode | On phones the plugin uses isomorphic-git, which its own docs call highly unstable: no SSH, and a limited repository size. Keep the vault small (chat transcripts stay in a separate archive repository) |
| Obsidian Sync | Paid | Desktop and phones | None for a vault of this size; not self-hosted |
| Syncthing | Free | Desktop and Android | No server needed; iOS needs a third-party app |

## What is in the vault

| Part | Where |
| --- | --- |
| Folder grammar and agent rules | [template/AGENTS.md](template/AGENTS.md) |
| Templates: capture, note, decision, project, daily, lesson, study-note, topic-map, chat, term | [template/_templates/](template/_templates/) |
| Unread notes, computed from `human_check: pending` | [template/Unread.md](template/Unread.md) |
| Schema | [contracts/vault.schema.json](../contracts/vault.schema.json) (C1), [contracts/c2-inbox.md](../contracts/c2-inbox.md) (C2) |

## Importing an existing vault

Import from a copy of the old vault that keeps file times: a note with no date in a heading gets its file's
modified time as `captured`, and a plain copy resets it to the copy's time.

```sh
cp -Rp <old-vault> <copy>                                   # Linux, WSL, macOS
robocopy <old-vault> <copy> /E /COPY:DAT /DCOPY:T           # Windows
```

```sh
eden raphael import --from <copy> --to <empty-staging-folder> --map <mapping.toml>
eden raphael validate <empty-staging-folder>
```

The importer only reads the old vault; files listed in `skip` are never opened. It turns hand-typed scaffolding
into frontmatter (navigation blocks into `up` + `order` and generated topic maps, bracket tags into `tags`, dates
in headings into `captured`, source callouts into `sources`, leading numbers in file names into `order`), removes
share keys, an emptied `Tags` heading and rules left framing nothing, and writes `_system/import-report.md`. A
note named like its folder (`Law/Law.md`) is that folder's topic note: the notes below it get `up` to it and it
lists them, so no separate map is generated. Container folders listed in `transparent` (such as `Categories`) are
skipped when finding a parent. The first mention of another note's title or alias in each note becomes a link
(`[[Phishing|phishing attack]]`), never inside code, links or headings; the longest name wins (D018). Every
imported note gets `human_check: pending`: unread until the owner reads it (D018). A commented example mapping is
[tests/sample-map.toml](tests/sample-map.toml), used with the synthetic vault in
[tests/sample-source/](tests/sample-source/).

## Tests

```sh
cargo test -p eden                              # validator and importer, from the repo root
EDEN=target/debug/eden sh raphael/tests/install.sh
```

## Integrations

With Gabriel, captures land in `00-inbox/` as schema-valid notes. With [Mikael](https://github.com/gummms/mikael), lessons and decisions become
notes. See [EDEN_GUIDE.md](../EDEN_GUIDE.md) §4.

## Credits

See [CREDITS.md](../CREDITS.md).
