---
step: 07-handoff
sprint: s01-word-count
status: done
human_check: done
---

# 07 — Handoff

## Where it stopped
Steps 03 to 06 are approved (receipts in `receipts.jsonl`). The last verified artifact is
`06-review.md` § Sprint review (final): P0 0, P1 0, one P2 that the owner accepted at gate 06.

What was delivered: one Python package, `wordcount/`. It counts words in files or stdin on the command line,
and in a picked file or pasted text in a Tk window. The commands are in `docs/ARCHITECTURE.md` § Commands.
Run them from the project root:

- Test (the project's verifier): `python -m unittest discover -s tests -v`
- Window fit checks: `python tests/fit_window.py` (exit 0 when all pass; no `mainloop`, no dialog)
- Smoke: `python -m wordcount tests\fixtures\a.txt`
- Window: `python -m wordcount --gui`

## What is proven
Every criterion is proven in `06-review.md` § Criteria check, apart from the window half of 10. The rows
below were re-run for this handoff.

| Criterion | Evidence | Date |
| --- | --- | --- |
| 1 to 15 (unit level) | `python -m unittest discover -s tests` → `Ran 30 tests ... OK` | 2026-12-15 |
| 10 to 15 (window fit) | `python tests/fit_window.py` → exit 0 | 2026-12-15 |
| 1, 9 | `python -m wordcount tests\fixtures\a.txt` → `3 tests\fixtures\a.txt`, exit 0 | 2026-12-15 |
| 4 | `echo alpha beta gamma \| python -m wordcount` → `3`, exit 0 | 2026-12-15 |
| 7 | `python -m wordcount missing.txt` → stderr `wordcount: cannot read missing.txt: No such file or directory`, exit 1 | 2026-12-15 |

## What is open
| Item | What would close it | Who |
| --- | --- | --- |
| Criterion 10, window half: no real `mainloop` launch was run | Eye check 1 in `06-review.md` § Checks left for the owner's eyes | owner |
| Eye checks 2 to 5 (Tab order, Aquatic contrast theme, the real file picker and its tooltip, the `icacls` deny-read case for criterion 15). The owner did not report them, so they are not evidence. | The owner runs them and reports what was seen | owner |
| The `icacls` case of criterion 15 was never run by an agent. Only missing and not-text files were checked. | Eye check 5 | owner |
| No accessible names, no live region, no Narrator (design fit check 7). Tk 9.0 cannot do this. Accepted at gate 04; the CLI is the accessible path. | A toolkit change, which supersedes D002 | owner |
| D001 and D002 are still in `docs/decisions/_proposed/` | The owner files them as accepted | owner |
| Gate 07 | Owner approval of this handoff | owner |

## Decisions
- Word rule: `docs/decisions/accepted/D001-word-definition.md`.
- Python 3.14, standard library only, tkinter: `docs/decisions/accepted/D002-python-tkinter.md`.
- Owner decisions on theme, minimum height (392 DIP), the Tk accessibility gap and the mapping of values Tk cannot render: `design.md` § Owner decisions.
- Focus ring on **Count text** accepted as is (P2, option a): `06-review.md` § Owner decision at gate 06.
- CLI contract, exit codes, how the program picks the window or stdin, and the Tk mapping: `docs/ARCHITECTURE.md`.

## Traps
- Launch limits (`docs/ARCHITECTURE.md` § GUI or stdin): in Git Bash's mintty, `python -m wordcount` with no arguments waits for stdin, so use `--gui`. `python -m wordcount < nul` opens the window, because Windows reports `NUL` as a console.
- In `cmd.exe`, `%errorlevel%` on the same line as the command shows a stale `0`. Use `cmd.exe /v:on /c "... & echo !errorlevel!"` (`05-implementation.md` § Evidence).
- `python -m wordcount` is the launch command. No `wordcount` executable is installed.
- `tests/fit_window.py` is not picked up by `unittest discover`, so run it on its own.
- Do not use `ttk` widgets: the Windows themes ignore custom fills and focus-ring colours (`docs/ARCHITECTURE.md` § GUI toolkit mapping).
- The whole input is read into memory. This is fine for text files; switch to streaming for inputs of hundreds of MB.

## Next concrete act
Owner: run eye checks 1 to 5 in `06-review.md`, record what was seen, and approve gate 07 if nothing fails.
If a check fails, open a fix ticket in a new sprint and leave this one unclosed.

Candidates for a next sprint, each one the owner's call:
- An accessible window: a toolkit with UI Automation names and a live region. This supersedes D002.
- A `wordcount` launcher on PATH, so the spec's bare `wordcount` command works.
- A distinct focus-ring colour on **Count text** (the P2 that was accepted).
- Streaming reads for large inputs.

## What not to do
- Do not record the eye checks as passed. They have no observed result.
- Do not close the sprint, set `human_check: done` or mark the epic delivered. Those are the owner's acts.
- Do not move D001 or D002 out of `_proposed/` without the owner.
- Do not fix the accessibility gap inside s01. It needs a new decision and a new sprint.

## Owner decisions at gate 07

1. Eye checks 1 to 5: approved with them recorded as not verified (option 1b). Owner, 2026-12-15.
2. D001 and D002 filed as accepted (option 2a). Owner, 2026-12-15.
