---
step: 01-grilling
epic: e01-word-count
status: done
human_check: done
---

# 01 — Grilling

## Context and sources

- Owner input, whole request so far: "A word-count CLI with an extra: a GUI." [doc: owner request]
- `AGENTS.md`, `docs/PROCESS.md`, `.pace/epics/e01-word-count/README.md` (scaffold placeholders only, no product facts). [doc]
- No code, no mockups, no legacy docs exist. [run: folder listing]

## Decisions
| # | Decision | Origin | Consequence |
| --- | --- | --- | --- |
| 1 | The product counts words. | "A word-count CLI" | Counting is the core capability. |
| 2 | It is a command-line program. | "CLI" | A person can run it from a terminal. |
| 3 | It also has a graphical interface. | "an extra: a GUI" | A second way to reach the same counting; "extra" implies the CLI comes first. [INFERENCE] |
| 4 | The CLI takes one or more file paths, and reads stdin when none is given. | Owner, 2026-12-15 (question 1, "approve all") | Same shape as `wc`. |
| 5 | The report is the word count only. | Owner, 2026-12-15 (question 2) | No lines, characters or frequency. |
| 6 | A word is a run of non-whitespace characters, as in `wc -w`. | Owner, 2026-12-15 (question 3) | No punctuation stripping, no language rules. |
| 7 | The GUI picks a file or takes pasted text and shows the count. | Owner, 2026-12-15 (question 4) | No live count while typing. |
| 8 | The GUI is a desktop window. | Owner, 2026-12-15 (question 5) | No web page, no terminal UI. |
| 9 | CLI and GUI are one program; a flag or a no-argument launch opens the GUI. | Owner, 2026-12-15 (question 6) | One counting rule serves both. |
| 10 | Language, runtime and platforms are left to `00-lead`; Windows is assumed. | Owner, 2026-12-15 (question 7) | `00-lead` fixes them in `03-spec` and the ADRs. |
| 11 | CLI and GUI both ship in s01. | Owner, 2026-12-15 (question 8) | s01 is one slice with both entry points. |

## Discards
| # | What was discarded | Why |
| --- | --- | --- |
| 1 | Lines, characters and word frequency in the report. | Owner chose words only. |
| 2 | A web page or terminal UI for the GUI; two executables. | Owner chose a desktop window in one program. |
| 3 | Punctuation stripping and language-aware words. | Owner chose the `wc -w` rule. |

## Open questions
None. The eight questions were closed by the owner on 2026-12-15 ("approve all").

## Non-goals
- Anything not in the owner's sentence: no file-format parsing (PDF, DOCX), no network, no accounts, no history, until the owner says otherwise. [INFERENCE: smallest scope]
