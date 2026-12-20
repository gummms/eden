# Raphael test, 18 Dec 2026: findings for Claude Code

Tested Eden at commit `9d0ec26` in a Linux workspace: Raphael's own tests, the broken vault, the synthetic sample
import, and a real import of 30 notes from the owner's previous vault (kept outside the repo; no personal content
in this file). Fix the findings in order, adding each regression case to `raphael/tests/` as a synthetic file.

## Passed

| Check | Result |
| --- | --- |
| `cargo test -p eden` | 5 tests pass |
| `raphael/tests/install.sh` | A new vault validates; a non-empty folder is refused |
| Broken vault | `validate` exits 1 with 18 problems: missing folders, missing keys, an inbox note not `pending`, bad `type`, bad `captured`, bad `tags`, a 2-level topic folder |
| Sample import | Validates; navigation blocks, bracket tags, heading date, source callout, share keys and a duplicated section handled; skip list never opened |
| Real import (30 notes, accents in folder and file names, nested folders, images) | Finished in under 1 s and validates. Correct: navigation blocks with nested numbered lists removed; Portuguese heading dates (`01/06/2026 às 17h30`) parsed with the `-03:00` offset; bracket tags with a trailing comma; `art. 12` → `articles: [12]`; a typo rename with its links updated; leading numbers stripped; exact duplicate sections removed; an image in a nested folder copied to `_attachments/` |

## Findings, most severe first

| # | Severity | Finding | Fix | Regression case |
| --- | --- | --- | --- | --- |
| 1 | **Blocker** | `--to stage` (a bare relative name) hangs forever at 100% CPU before writing anything. `./stage` and absolute paths work. In `check_inputs`, the parent of `stage` is the empty path, which never exists, and its parent falls back to the empty path again | Make `to` absolute first (`std::path::absolute`), or stop the walk at the current directory | `--to stage` under a 5 s timeout |
| 2 | Major | Source callouts written without a space after `>` (`>[!abstract] **[[x.pdf\|APOSTILA]]**`) are not recognized. Every note in the real vault uses this form, so its callouts stay in the body and `sources` stays empty. The check is `starts_with("> [!")` | Accept optional spaces: `^>\s*\[!` | A callout with no space after `>` |
| 3 | Major | `up = "{parent}"` gives wrong parents for a folder-note layout, where a topic is a folder holding a note with the same name plus its subtopics: **(a)** generic container folders (e.g. a `Categories/` folder inside several topics) merge unrelated subtopics into one map; **(b)** the folder note gets `up` pointing to itself; **(c)** a generated map and the real topic note compete as the topic's index | **Folder-note rule:** a note whose name (after number stripping) equals its folder's name is that folder's topic note. Its children get `up` to it, its own `up` goes to the next topic above, and no separate map is generated; the topic note gets the children query appended under a "Subtopics" heading. **Transparent folders:** a mapping option `transparent = ["Categories", ...]`, skipped when finding a parent. (Later, optionally: derive `up` and `order` from the navigation block itself, which already encodes the hierarchy) | A topic folder with a folder note, a `Categories/` subfolder, and a second topic with its own `Categories/` |
| 4 | Medium | An empty `Tags` heading is left behind when the bracket line under it becomes frontmatter, and horizontal rules that framed removed blocks remain (`---` pairs with nothing between) | Drop a heading whose section is empty after conversion when its title matches a `tags_heading` setting (default `Tags`); collapse rules left adjacent or at the top of the body | A note with `##### Tags` + a bracket line between two `---` |
| 5 | Medium | `order` mixes types: `1` is written as a number, `"1.1"` as a string. Dataview's `SORT order ASC` then mixes numbers and strings, and `"1.10"` sorts before `"1.2"` | Always write `order` as a string with zero-padded segments (`"01"`, `"01.02"`, `"01.10"`), so text order equals numeric order. Update the topic-map template to match | Notes `1.2` and `1.10` sort in that order |
| 6 | Medium | Tag slugs keep `/`, which Obsidian reads as a nested tag (`lei-nº-9-826/74` becomes tag `74` under a parent), and keep `º`/`ª` while other accents are removed | Replace `/` with `-`; transliterate `º` → `o`, `ª` → `a` | A bracket tag `[Law nº 9.826/74]` |
| 7 | Low | Generated maps get `captured` in UTC (`Z`) at import time, ignoring `utc_offset` | Use `utc_offset` | — |
| 8 | Procedure | Notes without a heading date fall back to the file's modified time. Copying the vault before importing (as the import brief says) resets that time unless the copy preserves it | In Raphael's README and the import brief: copy with `cp -p` (Linux/WSL) or `robocopy <src> <dst> /E /COPY:DAT /DCOPY:T` (Windows) | — |

## Not bugs (by design)

- Stray text that is not an exact duplicate (one note ends with a stray word) stays in the body. The importer
  doesn't rewrite content; the owner reviews it after the import.
- `eden raphael validate` passes on all of the above. It checks the schema, not import quality, so the report and
  the owner's side-by-side review remain the gate.

## Done when

Findings 1–7 fixed with their regression cases; `cargo fmt --check`, `cargo clippy -D warnings`,
`cargo deny check`, `cargo test` and `raphael/tests/install.sh` pass; README and the import brief updated for
finding 8. The owner then re-runs the real import from a time-preserving copy.
