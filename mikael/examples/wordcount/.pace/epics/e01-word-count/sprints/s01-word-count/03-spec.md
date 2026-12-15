---
step: 03-spec
sprint: s01-word-count
status: done
human_check: done
---

# 03 — Spec

Source: `01-grilling.md` decisions 1 to 11 and `02-domain.md` (owner approval, 2026-12-15). [doc]

## Objective and users
A person counts the words of a text from a terminal (CLI) or from a desktop window (GUI) of the same program. Users: anyone with a text file or text to paste, on Windows. [doc: decisions 1 to 3, 10]

## Implementation target
- Root: for 00-lead.
- Runtime: for 00-lead (platform: Windows).
- Persistence: none.
- Toolchain: for 00-lead (build, test and smoke commands).
- Forbidden fallbacks: for 00-lead.
- Verification: for 00-lead; must run every proof below.

Below, `wordcount` stands for the program's launch command, which 00-lead names.

## Word rule
A word is a maximal run of non-whitespace characters. CLI and GUI use one counting rule. [doc: decisions 6 and 9]

## Acceptance criteria
1. One file. Proof: `wordcount a.txt` where `a.txt` holds `one two  three` and a newline → prints `3` (the file name may follow), exit code 0.
2. Punctuation stays in the word. Proof: `wordcount p.txt` where `p.txt` holds `hello, world -- !` → count `4`, exit code 0.
3. Several files. Proof: `wordcount a.txt b.txt`, `b.txt` holding `four five` → one count per file (`3` for `a.txt`, `2` for `b.txt`), each labelled by its path, exit code 0.
4. Stdin when no path. Proof: `echo alpha beta gamma | wordcount` → prints `3`, exit code 0.
5. Empty input. Proof: `wordcount empty.txt` with a zero-byte file → prints `0`, exit code 0; `type nul | wordcount` → prints `0`, exit code 0.
6. Whitespace only. Proof: a file holding only spaces, tabs and newlines → prints `0`, exit code 0.
7. Missing file. Proof: `wordcount missing.txt` → an error message naming `missing.txt` on stderr, nothing counted for it, exit code non-zero (the exact value is for 00-lead; it must differ from 0).
8. Missing file among several. Proof: `wordcount a.txt missing.txt b.txt` → counts for `a.txt` and `b.txt` are still printed, an error names `missing.txt`, exit code non-zero.
9. The report is words only. Proof: `wordcount a.txt` → the output holds the count `3` and no other number (no line count, character count or frequency).
10. GUI opens. Proof: launching with the GUI flag (name for 00-lead) or with no arguments and no piped stdin → a desktop window opens. Piped stdin with no arguments counts as in criterion 4 and opens no window; 00-lead states how a launch distinguishes the two.
11. GUI opens a file. Proof: in the window, choose `a.txt` with the file picker → the window shows the count `3`.
12. GUI pastes text. Proof: in the window, paste `one two three four` and trigger the count → the window shows `4`.
13. GUI shows an empty count. Proof: in the window, with no file chosen and no text, trigger the count → the window shows `0` and no error.
14. GUI and CLI agree. Proof: for `p.txt` of criterion 2, the window and `wordcount p.txt` both show `4`.
15. GUI missing or unreadable file. Proof: in the window, choose a file that cannot be read → an error message is shown, the window stays open and shows no count for it.

## For 15-design
The GUI's layout, wording, the control that triggers the count, the way the count and errors are displayed, and all visual values (size, colour, type) are open. Evidence: the owner asked only to "pick a file or paste text and show the count" [doc: decision 7]. Candidates are not picked here. Criteria 11 to 15 fix what is observable, not how it looks.

## For 00-lead
Language, runtime, framework, GUI toolkit, project structure, launch command, GUI flag name, exit code values, and the output format for several files.

## Decisions cited
- `docs/decisions/accepted/D001-word-definition.md` (to be filed by 00-lead; the owner approved the rule on 2026-12-15)

## Out of scope
- Lines, characters and frequency in the report.
- Live count while typing.
- File formats other than plain text (PDF, DOCX), network, accounts, history.
- Web or terminal-UI variants of the GUI; two separate executables.
- Platforms other than Windows (not required; 00-lead may choose otherwise).
