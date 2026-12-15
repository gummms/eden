---
step: 06-review
sprint: s01-word-count
status: done
human_check: done
---

# 06 — Review

## s01-t01 — CLI (audit of this round)

### Verdict
agree for s01-t01: every "Done when" check reproduced (`python -m unittest discover -s tests` gives `Ran 15 tests ... OK`; all cmd.exe checks match). The sprint verdict waits for s01-t02.

### Findings
Count by severity: P0 0, P1 0, P2 0, P3 2.

| # | Finding | Evidence (`file:line`, command or observation) | Outcome |
| --- | --- | --- | --- |
| 1 | P3. `--gui --gui` (repeated flag) is neither a window launch nor a usage error: it counts nothing, prints nothing, exits 0. `choose` compares `argv == ["--gui"]` on the raw list while argparse accepts the repeat. Fix proposal: have `choose` take `args.gui` and `args.paths` instead of raw `argv`, or reject the repeat. | `wordcount/cli.py:39` and `:64`; `python -m wordcount --gui --gui` printed nothing, exit 0 | fixed by ticket s01-t03 (folded by 00-lead; audit below) |
| 2 | P3. A directory as a path reports `cannot read tests: Permission denied` (Windows OS text for `open()` on a folder). It follows the ticket (reason is the OS error text) and exits 1, so it is correct; the wording is only unhelpful. Fix proposal: none required. | `python -m wordcount tests` printed that line, exit 1 | rejected by 00-lead: it follows s01-t01's rule that the reason is the OS error text; changing it is new scope for the owner |

Checked and clean: the choice function never imports `tkinter` or `wordcount.gui` on the counting path (import is inside the `window` branch, `wordcount/cli.py:66`); one counting function, `wordcount/__init__.py:6`; `read_text` neither prints nor exits (`__init__.py:25`); only the ticket's files exist under `wordcount/` and `tests/`; fixture bytes match the ticket exactly (`od -tx1`); stdlib only; non-ASCII path (`日本.txt`) prints and counts, exit 0. The unrequested choices named in `05-implementation.md` (`ValueError` for decode failure, `choose` returning a third value `"paths"`, argparse exits mapped to return codes) are sound.

### Criteria check
| Criterion | Proven? | Evidence |
| --- | --- | --- |
| 1 | yes | `python -m wordcount tests\fixtures\a.txt` printed `3 tests\fixtures\a.txt`, `ec=0` |
| 2 | yes | `p.txt` printed `4 tests\fixtures\p.txt`, `ec=0` |
| 3 | yes | `a.txt` and `b.txt` printed `3 ...a.txt`, `2 ...b.txt` (second run `a.txt missing.txt b.txt` also prints both) |
| 4 | yes | `echo alpha beta gamma \| python -m wordcount` printed `3`, `ec=0`, no window |
| 5 | yes | `empty.txt` printed `0 tests\fixtures\empty.txt`; `type nul \| python -m wordcount` printed `0`; `ec=0` |
| 6 | yes | `blank.txt` printed `0 tests\fixtures\blank.txt`, `ec=0` |
| 7 | yes | `wordcount: cannot read missing.txt: No such file or directory` on stderr, nothing counted; the missing-file exit is `1` (seen in the criterion 8 run) |
| 8 | yes | `a.txt missing.txt b.txt` printed both counts, the error naming `missing.txt`, `ec=1` |
| 9 | yes | every output line holds only the word count and the path |
| 10 | partly | CLI half proven (piped stdin opens no window, criterion 4 run); the window half is s01-t02 (`--gui a.txt` gives exit 2 with `--gui takes no paths`, `--bogus` gives exit 2) |
| 11 to 15 | not yet | s01-t02, not built |

### What the reviewer did not do
No code touched; the two findings are proposals for 00-lead. Graph reach was not run (new project, three files). The window path, criteria 10 (window half) to 15 and the final sprint verdict are left to the s01-t02 round.

## s01-t03 — Fix: decide window or stdin from the parsed arguments (audit of this round)

### Verdict
agree for s01-t03: finding 1 of s01-t01 is fixed and every "Done when" check reproduced. The sprint verdict still waits for s01-t02.

### Findings
Count by severity: P0 0, P1 0, P2 0, P3 0.

Checked and clean:
- `choose(gui, paths, stdin)` in `wordcount/cli.py` matches the ticket's rule; `main` passes `args.gui`, `args.paths`, `sys.stdin`. A direct call gave `choose(True, [], Pipe())` "window", `(False, [], Pipe())` "stdin", `(False, [], None)` "window", `(False, ["a.txt"], Pipe())` "paths".
- `python -m wordcount --gui --gui` now reaches the window branch: it fails on `ImportError: cannot import name 'gui'`, exit 1, which is the expected state until s01-t02 builds `wordcount/gui.py`. Before the fix it printed nothing and exited 0.
- Counting path still imports no `tkinter` or `wordcount.gui` (the only import is inside the window branch, `wordcount/cli.py:36`); stdlib only.
- Scope: `wordcount/` and `tests/` hold only the files named in s01-t01 plus the two the ticket allows; the diff against the ticket's "Do not touch" files was not run (no baseline copy), the reviewer saw no change in them by reading.

### Done when
| Check | Command | Observed |
| --- | --- | --- |
| Unit tests pass, `test_choose` updated | `python -m unittest discover -s tests` | `Ran 16 tests ... OK` |
| Bare `--` reads stdin | `cmd.exe /v:on /c "echo alpha beta \| python -m wordcount -- & echo ec=!errorlevel!"` | `2`, `ec=0` |
| s01-t01 checks still hold | rerun of `a`+`b`, mixed `a missing`, piped stdin, `--gui a.txt` | `3 ...a.txt` and `2 ...b.txt` `ec=0`; `missing.txt` error with `3 ...a.txt`, `ec=1`; piped `3`, `ec=0`; `--gui takes no paths`, `ec=2` |

Criterion 10: the CLI half stays proven and the "`--gui` repeated" gap is closed; the window half is s01-t02.

### What the reviewer did not do
No code touched. The window itself was not opened. The "Do not touch" files were not diffed (not a git baseline). Graph reach not run: one function and one caller.

## s01-t02 — The window (audit of this round)

### Verdict for the ticket
agree for s01-t02 with one P2 and one P3 for `00-lead` to fold. Every "Done when" check that does not need a person reproduced.

### Findings
Count by severity: P0 0, P1 0, P2 1, P3 1.

| # | Finding | Evidence | Fix proposal |
| --- | --- | --- | --- |
| 1 | P2. The keyboard focus ring on **Count text** has the same colour as the button fill, so no ring shows: only the button grows by 2 DIP on each side. The annex's floor is visible keyboard focus (`DESIGN.md` `focus-ring`; `design.md` § 5 check 6, "each with a visible 2 px `accent` ring or caret"). The change from unfocused (white edge) to focused (blue edge) is detectable at 6.7:1 against `bg`, so focus is not invisible and this is not P1. It is weak: the cue is a size change, with no contrast between ring and button, and it is the only cue (hover and pressed keep the resting colours). The same holds in high contrast (`accent` is `SystemHighlight` in both ring and fill). **Open file…** is fine: the ring is `accent` against a white button. | `wordcount/gui.py:147-149`: `highlightcolor=c.accent`, `bg=fill` with `fill=c.accent` for the primary button; probe: `highlightthickness` 1.5p on both buttons, ring colour equal to fill on `count_button`. The owner's own note at gate 05 item 2 says the same | For the primary button only, set `highlightcolor=c.text` (`#1F2328`, 15.8:1 on `bg`; its contrast against the `accent` fill was not measured, so the owner should look at it). This breaks the token `focus-ring = accent`, so it is the owner's call at gate 05, not a silent fix. A cheaper alternative inside the tokens: none (Tk cannot offset the ring, see `docs/ARCHITECTURE.md`) |
| 2 | P3. `<Control-O>` (Ctrl+Shift+O, or Ctrl+O with Caps Lock on) is also bound to the picker. Unrequested but harmless and needed so Caps Lock does not break Ctrl+O. Named only in the code (`wordcount/gui.py:136-140`), not in `05-implementation.md`. Fix proposal: none; list it under the unrequested choices | `wordcount/gui.py:136` | accepted as is |

Checked and clean:
- Values against `design.md` / `DESIGN.md`: colours, type sizes (12, 10.5, 18 pt), spacing (`6p`, `12p`, `18p`), 1 and 2 DIP (`0.75p`, `1.5p`), default 420 x 315 pt, minimum 270 x 294 pt (360 x 392 DIP, owner gate 04), title `Word Count`, copy, picker title and filters, high-contrast token map: all match (`wordcount/gui.py:12-24, 83-86`). The non-rendered values (radius, ring offset, line heights, accessible names, live region, Narrator) are the Tk gaps the owner accepted; not findings.
- The window counts and reads only through `count_words` and `read_text` (`gui.py:9, 219`); one rule for CLI and GUI.
- Unrequested choices named in `05-implementation.md` for this round: none are listed under s01-t02 there except the stubbed picker (`ask_path`), which is a test seam and sound. Other unrequested items found by reading: the tooltip is a borderless `Toplevel` (needed for the ticket's tooltip), row E wraps its two lines at its width (needed for the 82-character error at the minimum width; fit 1 shows the two-line state fits), the scroll bar has `takefocus=0` (keeps the Tab order of the annex). All sound.
- Resource leaks: the tooltip is destroyed on leave (fit 2 "tooltip gone after leave" passed); the file-label `<Configure>` handler only sets text.
- The ticket's minimum-size stop rule did not trigger: rows end at 330 of 392 px.

### Checks run
| Check | Command | Observed |
| --- | --- | --- |
| Unit tests | `python -m unittest discover -s tests` | `Ran 30 tests ... OK` |
| Fit checks | `python tests/fit_window.py` | every line `PASS`, final line `ALL PASSED`, exit 0: fit 1 rows end at 330 of 392, row C 89 px vs 72 needed; fit 2 label `a-very-long-fil…n-the-label.txt`, **Open file…** 117 x 49 not clipped, tooltip shown and gone; fit 3 `1000000 words` on one line; fit 4 at 200 % request 776 <= minimum 784; fit 5 only row C grows; fit 6 Tab order and Ctrl+Enter, Ctrl+O; fit 8 system colours resolve; fit 9 all five states and `1 word` |
| Button probe | one `python -c` building `App` on a withdrawn root | `highlightthickness` `1.5p` on both buttons; `count_button` ring colour = fill |
| GUI states by hand | `python -c` calling `open_path` and `on_count` on a withdrawn root | `p.txt` gives `('4 words', 'in p.txt')`; empty text gives `('0 words', 'in pasted text')` colour `#1F2328`; `bad.txt` gives the two S5 lines, window alive |

### What the reviewer did not do
No code touched. No `mainloop`, no dialog, no screenshot. Not seen by eyes: the focus ring on both buttons, real high-contrast rendering, the real picker, the tooltip position, the `icacls` case. `FindWindowW` for criterion 10 was not run. Graph reach not run: `gui.py` is a new leaf file called only by `cli.py`'s window branch.

## Sprint review (final)

### Verdict
agree. Every criterion that a command can prove is proven; the window half of 10, the real picker and the visual checks stay with the owner. One P2 (finding 1 of s01-t02: focus ring on **Count text**) needs an owner decision at gate 05: accept the size-change cue as the keyboard focus, or ask for a ticket that gives the ring a different colour. It does not block shipping, because focus is visible (a 2 DIP edge appears against white) and the keyboard path works (Tab order and Ctrl+Enter pass).

### Findings count
P0 0, P1 0, P2 1, P3 1 (this round); the earlier rounds' P3s are closed.

### Criteria check
| Criterion | Proven? | Evidence |
| --- | --- | --- |
| 1 | yes | `python -m wordcount tests\fixtures\a.txt` printed `3 tests\fixtures\a.txt`, exit 0 |
| 2 | yes | `p.txt` printed `4 tests\fixtures\p.txt`, exit 0 |
| 3 | yes | `a.txt b.txt` printed `3 ...a.txt` and `2 ...b.txt`, exit 0 |
| 4 | yes | `'alpha beta gamma' \| python -m wordcount` printed `3`, exit 0 |
| 5 | yes | `empty.txt` printed `0 tests\fixtures\empty.txt`, exit 0; `type nul` case covered by `test_cli` in `Ran 30 tests ... OK` |
| 6 | yes | `blank.txt` printed `0 tests\fixtures\blank.txt`, exit 0 |
| 7 | yes | `missing.txt` gave `wordcount: cannot read missing.txt: No such file or directory`, exit 1 |
| 8 | yes | `a.txt missing.txt b.txt` printed both counts and the error, exit 1 |
| 9 | yes | every output line holds the count and the path only (runs above) |
| 10 | partly | CLI half: stdin pipe opens no window (run 4), `--gui x` exit 2 `--gui takes no paths`. Window half: `App` builds and runs under the 30 tests and `fit_window.py`, but `run()` / `mainloop` was not launched (no blocking run allowed); owner check 1 |
| 11 | yes | `open_path` with `a.txt` shows `3 words` / `in a.txt` in the unit tests and `fit_window.py` S2; the real picker is the owner's check 4 |
| 12 | yes | text `one two three four` and `on_count` show `4 words` / `in pasted text` (unit test; `fit_window.py` S3 and Ctrl+Enter) |
| 13 | yes | empty text shows `0 words` / `in pasted text` in `#1F2328`, no error (my probe; `fit_window.py` S4) |
| 14 | yes | `open_path` on `p.txt` shows `4 words`, equal to `python -m wordcount tests\fixtures\p.txt` printing `4` (the subprocess comparison is in `test_gui`, 30 tests OK; my probe also shows `4 words`) |
| 15 | yes for missing and not-text | `missing.txt` and `bad.txt` show the two S5 lines, no digit, window alive (my probe; `fit_window.py` S5). The `icacls` case was not run (owner check 5) |

### Checks left for the owner's eyes
1. `python -m wordcount --gui`, then in an interactive `cmd.exe` `python -m wordcount`: a window titled `Word Count` opens (criterion 10).
2. Press Tab from launch: the ring appears on **Open file…**, the caret in the text area, then **Count text**. Decide finding 1: is the thicker blue button enough as focus?
3. Windows Settings > Accessibility > Contrast themes > Aquatic (or Desert), then start the window: controls, count and error stay visible (design check 8, real mode).
4. Choose `tests\fixtures\a.txt` with **Open file…**: `3 words` / `in a.txt`; hover the file name: the tooltip shows the full path (criterion 11, check 2).
5. `copy tests\fixtures\a.txt %TEMP%\u.txt` then `icacls %TEMP%\u.txt /deny %USERNAME%:R`; choose it: S5 lines for `u.txt`, no number, window stays open (criterion 15).
6. Design check 7 (Narrator) is not reachable in Tk 9.0 (D002); the owner accepted it at gate 04.

`human_check` stays `pending`: the gate is the owner's.

## Owner decision at gate 06

Finding 1 of s01-t02 (P2, focus ring on **Count text** the same colour as its fill): accepted as is, matching the `focus-ring = accent` token. Owner, 2026-12-15 (option a). The owner did not report the results of the eye checks listed above; they are not recorded as evidence.
