---
step: 02-domain
epic: e01-word-count
status: done
human_check: done
---

# 02 — Domain

## Decisions proposed
| Id | Title | Path | Status |
| --- | --- | --- | --- |
| D001 | What counts as a word (owner approved 2026-12-15) | `docs/decisions/accepted/D001-word-definition.md` | proposed |

No ADR file is written in this step: `docs/decisions/` is outside the discovery role's paths. `00-lead` files D001; the owner answered question 3 on 2026-12-15.

## Glossary
| Term | Definition | Not this |
| --- | --- | --- |
| Word | A maximal run of non-whitespace characters, as in `wc -w`; punctuation stays part of the word. [doc: grilling decision 6] | A line, a character, or a letters-and-digits token. |
| Count | The number of words found in one input. | A frequency table of each word. |
| Input | The text being counted: a file's contents, piped text, or text given in the GUI (grilling decisions 4 and 7). | The program's own arguments. |
| CLI | The terminal entry point of the program. | The GUI. |
| GUI | The graphical entry point; the owner's "extra". | A replacement for the CLI. [INFERENCE] |

## Data contracts

Not applicable: no stored data is stated; the count is computed per run and not persisted. [INFERENCE]

## Consequences

- Easier: one counting rule can serve both CLI and GUI, so the two cannot disagree. [INFERENCE]
- Harder: the GUI forces a platform and toolkit choice the CLI alone would not. [INFERENCE]
- Forbidden in this step: choosing the language, runtime or GUI toolkit (`00-lead`), or the GUI's experience (`15-design`).
