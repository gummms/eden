---
step: 05-implementation
sprint: s01-word-count
status: done
human_check: done
---

# 05 — Implementation

## Summary
s01-t01 is built: the word rule and reader in `wordcount/__init__.py`, the CLI and the GUI-or-stdin choice in `wordcount/cli.py`, the entry in `wordcount/__main__.py`, six fixtures and `tests/test_cli.py` (15 tests). s01-t03 fixed `choose`. s01-t02 (the window, criteria 10 to 15) is built; with the minimum at 360 x 392 DIP every measurable fit check passes (see s01-t02 below).

## Evidence
All runs on 2026-12-15, from the project root, Python 3.14. `cmd.exe` runs used `cmd.exe /v:on /c` so `!errorlevel!` is read after the command; a plain `%errorlevel%` on one line is expanded before the command runs and shows a stale `0`.

| Criterion | Command or action | Observed result | Date |
| --- | --- | --- | --- |
| 1, 9 | `python -m wordcount tests\fixtures\a.txt & echo errorlevel=!errorlevel!` | `3 tests\fixtures\a.txt`, `errorlevel=0` | 2026-12-15 |
| 2 | `python -m wordcount tests\fixtures\p.txt` | `4 tests\fixtures\p.txt`, exit `0` | 2026-12-15 |
| 3 | `python -m wordcount tests\fixtures\a.txt tests\fixtures\b.txt` | `3 tests\fixtures\a.txt` then `2 tests\fixtures\b.txt`, exit `0` | 2026-12-15 |
| 4, 10 (second half) | `echo alpha beta gamma \| python -m wordcount` | `3`, exit `0`, no window | 2026-12-15 |
| 5 | `python -m wordcount tests\fixtures\empty.txt`; `type nul \| python -m wordcount` | `0 tests\fixtures\empty.txt`; `0`; both exit `0` | 2026-12-15 |
| 6 | `python -m wordcount tests\fixtures\blank.txt` | `0 tests\fixtures\blank.txt`, exit `0` | 2026-12-15 |
| 7 | `python -m wordcount missing.txt 2>nul & echo errorlevel=!errorlevel!` and `... 1>nul ...` | stdout empty, `errorlevel=1`; stderr `wordcount: cannot read missing.txt: No such file or directory` | 2026-12-15 |
| 8 | `python -m wordcount tests\fixtures\a.txt missing.txt tests\fixtures\b.txt` | stdout `3 tests\fixtures\a.txt`, `2 tests\fixtures\b.txt`; stderr the `missing.txt` error; `errorlevel=1` | 2026-12-15 |
| 1 to 9, BOM, bad.txt, `--gui a.txt`, choice function | `python -m unittest discover -s tests -v` | `Ran 15 tests ... OK` (tests 1 to 9, UTF-8 BOM, UTF-16 LE and BE BOM, `bad.txt`, bad stdin, `--gui` with a path exit 2, unknown option exit 2, `choose` for `["--gui"]`, no args with `None`, console, pipe) | 2026-12-15 |

Criteria 10 (window half) to 15: pending in s01-t02.

### s01-t03 (fix: choose from the parsed arguments)
| Criterion | Command or action | Observed result | Date |
| --- | --- | --- | --- |
| 10 | `python -m unittest discover -s tests -v` | `Ran 16 tests ... OK`: `test_choose` on the new signature (`choose(True, [], Pipe())`, `(False, [], None)`, `(False, [], Console())` give "window"; `(False, [], Pipe())` gives "stdin"; `(False, ["a.txt"], Console())` gives "paths"), plus the new `test_bare_double_dash_reads_stdin` | 2026-12-15 |
| 10 | `cmd.exe /v:on /c "echo alpha beta \| python -m wordcount -- & echo errorlevel=!errorlevel!"` | `2`, `errorlevel=0` | 2026-12-15 |
| s01-t01 checks | the nine s01-t01 `cmd.exe /v:on` commands above, rerun (from PowerShell) | same results as the table above: `3 tests\fixtures\a.txt`, `4 ...p.txt`, `a`+`b` lines, `3` from stdin, `0` lines for `empty.txt`, `type nul` and `blank.txt`, `missing.txt` error with `errorlevel=1`, mixed run with `errorlevel=1`; all `errorlevel=0` otherwise | 2026-12-15 |

s01-t03 files: `wordcount/cli.py` (`choose(gui, paths, stdin)`; `main` passes `args.gui`, `args.paths`, `sys.stdin`), `tests/test_cli.py`. Not run: `--gui --gui` through the window (the window is s01-t02); it follows from `choose(True, ...)` returning "window".


### s01-t02 (the window)
Files: `wordcount/gui.py`, `tests/test_gui.py`, `tests/fit_window.py`. All runs 2026-12-15, from the project root, PowerShell, Python 3.14. Fit checks: `python tests/fit_window.py` (exit 0 when all pass); it builds the window, uses `update()`, measures, simulates actions, destroys it; no `mainloop`, no dialog (the picker is stubbed with a function returning a path).

| Criterion or check | Command or action | Observed result |
| --- | --- | --- |
| all unit tests | `python -m unittest discover -s tests -v` | `Ran 30 tests ... OK` after the minimum change (15 + 1 CLI, 14 GUI/copy: launch state, `a.txt` 3 words / `in a.txt`, `p.txt` 4 words equal to the subprocess count, text `one two three four` 4 words / `in pasted text`, empty text 0 words in `text` colour, `missing.txt` and `bad.txt` S5 with no digit and the window alive, edit restores hint and keeps label, cancelled pick, picked file, `1 word`, Tab order) |
| 11, 12, 13, 14, 15 | the unit tests above (file handler and count handler called directly) | pass, as listed |
| fit 9 (states S1 to S5, `1 word`) | section 9 | S1 `No file chosen` / `Open a file or paste text, then count.`; S2 `3 words` / `in a.txt`; S3 `4 words` / `in pasted text`; S4 `0 words` / `in pasted text`, colour `#1F2328`; S5 `Can't read "missing.txt".` / `The file may be missing, locked, or not open to your account. Choose another file.`; `1 word` |
| fit 1 | `python tests/fit_window.py`, section 1, window at its minimum 360 x 392 px (270 x 294 pt) at scaling 1.3333 | PASS: rows A 51, B 19, C 89 box (needs 72 = 54 pt), D 49, E 34 idle / 59 in the two-line error state (fits); body request + 2 x 18 pt padding = 375 <= 392; rows end at 330 of 392 |
| fit 2 | section 2 (file named `a-very-long-file-name-used-to-test-truncation-in-the-label.txt` in a temp folder, window at 360 x 392) | PASS: label `a-very-long-fil…n-the-label.txt` fits its column; **Open file…** 117 x 49 = its request (not clipped); tooltip shows the full path; tooltip gone after leave |
| fit 3 | section 3 (`a ` x 1000000) | PASS: `1000000 words` / `in big.txt`; text 160 px in a 312 px label, label height 32 = one line |
| fit 4 | section 4 (`tk scaling` 2.6667, default size 1120 x 840) | PASS: rows A to E visible and nothing clipped at default size; request 776 <= minimum 720 x 784; at the minimum rows end at 662 of 784 |
| fit 5 | section 5 (360 x 392 px to 900 pt = 1200 DIP wide) | PASS: only row C changes (144 to 429 px at 200 %); rows A 115, B 38, D 111, E 53 constant |
| fit 6 | section 6 (shown window, `event_generate`) | PASS: Tab order from **Open file…**: text area, **Count text**; Tab in the text area inserts no tab and moves to **Count text**; Shift+Tab from the text area inserts no tab and moves to **Open file…**; Ctrl+Enter in the text counts `4 words`, adds no newline, focus stays; Ctrl+Enter from a button counts; the button counts and focus stays; Ctrl+O in the text runs the (stubbed) picker, adds no newline, focus returns to the text |
| fit 8 (partial) | section 8 (window built with the high-contrast tokens) | the system colour names resolve (`SystemWindow` white, `SystemHighlight`, `SystemHighlightText`, `SystemWindowText`); the real mode was not run |
| fit 7 | none | not reachable in Tk 9.0 (D002) |

Not run: `python -m wordcount --gui` through a person's eyes; criterion 10 window half by `FindWindowW`; criterion 15 with `icacls` (the unit test uses a missing file and `bad.txt`).

For the owner at gate 05 (needs a person):
1. `python -m wordcount --gui`, then in an interactive `cmd.exe` `python -m wordcount`: a window titled `Word Count` opens (criterion 10).
2. Press Tab from launch: a 2 DIP blue ring appears on **Open file…**, the caret in the text area, the ring on **Count text** (the ring on **Count text** is the same blue as its fill, so it shows as a thicker button).
3. Windows Settings > Accessibility > Contrast themes > Aquatic (or Desert), then start the window: every control, the count and the error stay visible, using system colours.
4. Choose `tests\fixtures\a.txt` with **Open file…**: `3 words` / `in a.txt`; hover the file name: the tooltip shows the full path.
5. `copy tests\fixtures\a.txt %TEMP%\u.txt` then `icacls %TEMP%\u.txt /deny %USERNAME%:R`; choose it: S5 lines for `u.txt`, no number, window stays open.

## Files changed
- `wordcount/__init__.py`
- `wordcount/cli.py`
- `wordcount/__main__.py`
- `tests/test_cli.py`
- `tests/fixtures/a.txt`, `b.txt`, `p.txt`, `empty.txt`, `blank.txt`, `bad.txt`
- `wordcount/gui.py`, `tests/test_gui.py`, `tests/fit_window.py` (s01-t02)

## Left out
- Not rendered, by the ticket (Tk 9.0): `radius`, the focus-ring offset, line heights, accessible names, the `Result` live region, Narrator (fit 7), the Windows "Make text bigger" setting.

## Blockers
- None.

## Notes
Choices the ticket did not spell out: `read_text` accepts a path or `bytes`; decode failures raise `ValueError("not UTF-8 or UTF-16 text")`; the CLI catches `OSError` and `ValueError` per input; `choose(argv, stdin)` (changed in s01-t03 to `choose(gui, paths, stdin)`) returns `"window"`, `"stdin"` or `"paths"`; UTF-16 uses the `utf-16` codec, which reads the BOM; argparse usage errors are turned into the return code 2; stdin is read as `sys.stdin.buffer`. Code graph refreshed with `graphify update .`.
