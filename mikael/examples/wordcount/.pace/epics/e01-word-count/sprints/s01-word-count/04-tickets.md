---
step: 04-tickets
sprint: s01-word-count
status: done
human_check: done
---

# 04 — Tickets

One vertical slice per ticket. One writer per file. The graph is acyclic.

Read first: `docs/ARCHITECTURE.md` (stack, layout, commands, CLI contract, toolkit mapping), D001 and D002 in
`docs/decisions/_proposed/`. Every path below is relative to the project root
`C:\src\me\eden\mikael\examples\wordcount`; run every command from there. No code exists yet, so the blast
radius of each ticket is the new files it lists.

## s01-t01 — Count words of files and stdin from the command line

- **Owner:** 42-implementation
- **Covers:** 1, 2, 3, 4, 5, 6, 7, 8, 9
- **Blocked by:** —
- **Where:**
  - `wordcount/__init__.py`: the word rule and the reader. Callers: `wordcount/cli.py` now, `wordcount/gui.py` in s01-t02.
  - `wordcount/cli.py`: the entry function, called by `wordcount/__main__.py` with the process arguments; returns the exit code.
  - `wordcount/__main__.py`: one call to the CLI, then exit with its code.
  - `tests/test_cli.py` and `tests/fixtures/`: tests and sample files.
- **What:**
  1. Word rule (D001): the count is the number of maximal runs of non-whitespace characters, whitespace being what `str.isspace()` accepts. One function; it takes text and returns an integer.
  2. Reader: takes a path, or the raw bytes of stdin, and returns text. Decode order: UTF-8 BOM, then UTF-16 BOM (LE or BE), else strict UTF-8. An open or read failure raises the OS error; a decode failure raises an error whose message is `not UTF-8 or UTF-16 text`. `wordcount/gui.py` calls this same reader in s01-t02, so it must not print or exit.
  3. CLI, in argument order: count each path and print its line; on an unreadable path print the error line to stderr and go on to the next path. With no paths and redirected stdin, read stdin as bytes, decode with the reader and print the stdin line. After all inputs, return the exit code.
  4. GUI-or-stdin choice: open the window when `--gui` is the only argument, or when there are no arguments and stdin is `None` or an interactive console (`isatty()` true). Opening means importing `wordcount.gui` at that moment and calling its `run()` (signature `run() -> None`, built in s01-t02). Never import `tkinter` or `wordcount.gui` on the counting path. Make the choice a function that a test can call with a fake stdin object. Until s01-t02 lands, the window path fails on import; that is expected.
  5. Fixtures and tests (below). Tests run the real program as a subprocess with `sys.executable -m wordcount` and the project root as working directory, feeding stdin through a pipe.
- **Values:**
  - Line per file: the count, one space, the path exactly as typed: `3 tests\fixtures\a.txt`. Same format for one file and for several. No total line.
  - Line for stdin: the count only: `3`.
  - Error line on stderr: `wordcount: cannot read <path>: <reason>`. `<reason>` is the OS error's text (`No such file or directory` for a missing file), or `not UTF-8 or UTF-16 text`. For stdin `<path>` is `stdin`.
  - Exit codes: `0` when every input was counted; `1` when at least one input was unreadable; `2` for a usage error (an unknown option, or `--gui` with paths), with the `argparse` message on stderr.
  - Fixtures, exact bytes, LF line endings:
    - `tests/fixtures/a.txt`: `one two  three` (two spaces before `three`), then a newline.
    - `tests/fixtures/b.txt`: `four five`, then a newline.
    - `tests/fixtures/p.txt`: `hello, world -- !`, then a newline.
    - `tests/fixtures/empty.txt`: zero bytes.
    - `tests/fixtures/blank.txt`: bytes `20 20 09 0A 09 0A` (spaces, tab, newline, tab, newline).
    - `tests/fixtures/bad.txt`: bytes `80 81 82 0A` (not UTF-8, no BOM).
- **Constraints:**
  - Python 3.14 standard library only (D002); no third-party package, no `pip install`. Reason: the owner's no-install rule.
  - One counting function for the whole program (D001). Reason: criterion 14, CLI and GUI must agree.
  - Never print a line count, character count or any number other than the word count (criterion 9).
  - Do not create files under `wordcount/` or `tests/` other than those listed; `wordcount/gui.py` and `tests/test_gui.py` belong to s01-t02.
- **Done when:** `python -m unittest discover -s tests -v` passes with one test per row below, and each `cmd.exe` command below shows the stated result.
  - `python -m unittest discover -s tests -v`: every test passes, and the run includes tests for: criteria 1 to 9 through the subprocess; UTF-8 BOM and UTF-16 LE BOM files (written by the test to a temporary folder) counting the same as the plain file; `bad.txt` giving the `not UTF-8 or UTF-16 text` error and exit `1`; `--gui a.txt` giving exit `2`; the GUI-or-stdin function returning "window" for `["--gui"]`, for no arguments with stdin `None`, and for no arguments with a console stdin, and "stdin" for no arguments with a piped stdin.
  - `python -m wordcount tests\fixtures\a.txt` prints `3 tests\fixtures\a.txt`; `echo %errorlevel%` prints `0` (criteria 1, 9).
  - `python -m wordcount tests\fixtures\p.txt` prints `4 tests\fixtures\p.txt`, exit `0` (criterion 2).
  - `python -m wordcount tests\fixtures\a.txt tests\fixtures\b.txt` prints `3 tests\fixtures\a.txt` then `2 tests\fixtures\b.txt`, exit `0` (criterion 3).
  - `echo alpha beta gamma | python -m wordcount` prints `3`, exit `0`, no window (criteria 4, 10 second half).
  - `python -m wordcount tests\fixtures\empty.txt` prints `0 tests\fixtures\empty.txt`; `type nul | python -m wordcount` prints `0`; both exit `0` (criterion 5).
  - `python -m wordcount tests\fixtures\blank.txt` prints `0 tests\fixtures\blank.txt`, exit `0` (criterion 6).
  - `python -m wordcount missing.txt` prints nothing on stdout, `wordcount: cannot read missing.txt: No such file or directory` on stderr, exit `1` (criterion 7).
  - `python -m wordcount tests\fixtures\a.txt missing.txt tests\fixtures\b.txt` prints the `a.txt` and `b.txt` lines, the `missing.txt` error on stderr, exit `1` (criterion 8).
- **Files:**
  - `wordcount/__init__.py`
  - `wordcount/cli.py`
  - `wordcount/__main__.py`
  - `tests/test_cli.py`
  - `tests/fixtures/a.txt`
  - `tests/fixtures/b.txt`
  - `tests/fixtures/p.txt`
  - `tests/fixtures/empty.txt`
  - `tests/fixtures/blank.txt`
  - `tests/fixtures/bad.txt`

## s01-t02 — Count a picked file or pasted text in a desktop window

- **Owner:** 42-implementation
- **Covers:** 10, 11, 12, 13, 14, 15
- **Blocked by:** s01-t01
- **Where:**
  - `wordcount/gui.py`: `run() -> None`, called by the GUI-or-stdin choice in `wordcount/cli.py` (s01-t01). It calls the word rule and the reader in `wordcount/__init__.py`; it does not count or decode on its own.
  - `tests/test_gui.py`: tests that build the window on a withdrawn root (never shown) and drive it.
- **What:**
  1. Window and layout: before Tk starts, declare the process system DPI aware (Windows `SetProcessDpiAwareness(1)` through `ctypes`; ignore a failure). Build the window, rows A to E and the two buttons with the values below, translated per `docs/ARCHITECTURE.md` § GUI toolkit mapping. At launch, if Windows high contrast is on, use the high-contrast colours below instead of the hex tokens. The launch state is S1.
  2. File flow: **Open file…** and Ctrl+O open the picker. Choosing a file reads it with the shared reader and shows S2, or S5 when the reader fails (missing, locked, no permission, not text). Cancelling changes nothing. The file label shows the base name, cut in the middle with `…` when it does not fit, recomputed when the window is resized; while the pointer is over the label, a tooltip shows the full path. The picker never fills the text area.
  3. Text flow: **Count text** and Ctrl+Enter (anywhere in the window) count only the text area's contents and show S3, or S4 when the count is 0. Ctrl+Enter inside the text area does not insert a newline. Any change to the text area's contents (typing, paste, cut, delete) returns row E to the S1 hint and keeps the file label. Nothing counts while typing.
  4. Keyboard and focus: Tab order **Open file…** → text area → **Count text**, Shift+Tab reverses. Tab and Shift+Tab inside the text area move focus and insert no tab character. A keyboard-focused button shows the focus ring; the text area shows its caret. After a pick, a cancel or a count, focus returns to the widget that had it before.
  5. Structure for tests: the copy (count line with singular and plural, source line, error lines, idle hint) comes from plain functions or constants testable without Tk. The window exposes the handlers the picker and the button call, so a test passes a path straight to the file handler instead of opening the picker, and reads back the label and row E texts.
- **Values:** copied from `design.md` and `DESIGN.md`.
  - Window: title `Word Count`; default size 420 × 315 pt (560 × 420 DIP); minimum size 270 × 294 pt (360 × 392 DIP); resizable, only row C grows or shrinks; background `bg`.
  - Layout: one column, window padding `space-3` (18 pt), gap between rows `space-2` (12 pt).
    - Row A: **Open file…** button (secondary), then `space-1` (6 pt), then the file label (`small`, `text-muted`) filling the rest.
    - Row B: `Or paste text` (`small`, `text`), full width.
    - Row C: text area, full width, multi-line plain text, word wrap on, vertical scroll bar when needed, border `border-width` (1 DIP) `border`, inner padding `space-1` (6 pt), font `body`; takes all spare height; minimum height 54 pt (72 DIP).
    - Row D: **Count text** button (primary), right-aligned.
    - Row E: count line (`count`, `text`) above source line (`small`, `text-muted`); or the error, line 1 `body` and line 2 `small`, both `error`; full width; fixed minimum height 54 pt (72 DIP).
  - Buttons: padding `space-1` (6 pt) vertical, `space-2` (12 pt) horizontal, font `body`. Primary: fill `accent`, text `on-accent`. Secondary: fill `bg`, text `text`, border 1 DIP `border`. Focus ring `focus-ring`: 2 DIP `accent`, never removed. Hover and pressed keep the resting colours (the annex defines no other).
  - Colours: `bg` `#FFFFFF`; `text` `#1F2328`; `text-muted` `#57606A`; `border` `#6E7781`; `accent` `#0B5CAD`; `on-accent` `#FFFFFF`; `error` `#B42318`.
  - High contrast: `bg` → `SystemWindow`; `text`, `text-muted`, `border`, `error` → `SystemWindowText`; `accent` → `SystemHighlight`; `on-accent` → `SystemHighlightText`.
  - Type: `body` Segoe UI 12 pt regular; `small` Segoe UI 10.5 pt regular; `count` Segoe UI Semibold 18 pt.
  - Copy, character for character:
    - Row B label: `Or paste text`. Buttons: `Open file…`, `Count text`.
    - S1: file label `No file chosen` (or the last file name); row E `Open a file or paste text, then count.` (`small`, `text-muted`).
    - S2: file label `a.txt`; count line `3 words`; source line `in a.txt`.
    - S3: file label unchanged; count line `4 words`; source line `in pasted text`.
    - S4: file label unchanged; count line `0 words`; source line `in pasted text`; no error styling.
    - S5: file label `a.txt`; line 1 `Can't read "a.txt".`; line 2 `The file may be missing, locked, or not open to your account. Choose another file.`; no number shown.
    - Count line: the number, a space, then `word` when the number is 1, otherwise `words` (`0 words`, `1 word`, `12345 words`). Digits only, no thousands separator.
    - File names in the label, source line and error: base name only. Ellipsis character: `…` (U+2026).
  - Picker: title `Open a text file`; filters `Text files (*.txt)` (default) and `All files (*.*)`.
  - Shortcuts: Ctrl+O opens the picker; Ctrl+Enter counts the text.
  - Tooltip on the file label: the full path, font `small`, `text` on `bg`, border 1 DIP `border`; shown while the pointer is over the label; none in S1 before any pick.
- **Constraints:**
  - Classic `tkinter` widgets, standard library only (D002 and `docs/ARCHITECTURE.md`). Reason: the owner's no-install rule; Windows ttk themes drop the fills and the ring colour.
  - Count and read only through `wordcount/__init__.py` (D001). Reason: criterion 14.
  - Tk 9.0 cannot render `radius`, the focus-ring offset, line heights, accessible names or the `Result` live region (`docs/ARCHITECTURE.md` § GUI toolkit mapping). Do not imitate them with canvas drawing or images; leave them out and list them under Left out in `05-implementation.md`.
  - Minimum height is 392 DIP (owner, gate 04, "at least 23 rem"; measured in round 3: rows A to E request 375 px at 100 % and 388 DIP at 200 %). If rows A to E still do not fit at 360 × 392 DIP, stop at fit check 1 and report the measured row heights.
  - No motion or animation anywhere (`DESIGN.md` § Motion).
  - Do not edit `wordcount/cli.py`; if the GUI-or-stdin choice is wrong, stop and report it.
- **Done when:** `python -m unittest discover -s tests -v` passes with the tests below, and each window action below shows the stated result.
  - `python -m unittest discover -s tests -v`: every test passes, including these, on a withdrawn root: the launch state shows `No file chosen` and the S1 hint; the file handler with `tests\fixtures\a.txt` shows `3 words` / `in a.txt` and label `a.txt` (criterion 11); with `tests\fixtures\p.txt` shows `4 words`, the same number `python -m wordcount tests\fixtures\p.txt` prints in a subprocess (criterion 14); text `one two three four` and the count handler show `4 words` / `in pasted text` (criterion 12); an empty text area shows `0 words` / `in pasted text` in `text` colour (criterion 13); a missing path and `tests\fixtures\bad.txt` each show the S5 lines with no digit in row E and the window still exists (criterion 15); editing the text after a count restores the S1 hint; a cancelled pick changes nothing; `1 word` for a one-word text; the Tab order is **Open file…**, text area, **Count text**.
  - Test or manual: `python -m wordcount --gui` opens a top-level window titled `Word Count` (a test may find it with `FindWindowW` and close it); `python -m wordcount` typed in an interactive `cmd.exe` opens the same window (criterion 10).
  - In the window: **Open file…**, choose `tests\fixtures\a.txt` → row E shows `3 words` / `in a.txt` (criterion 11).
  - In the window: paste `one two three four`, click **Count text** → `4 words` / `in pasted text` (criterion 12).
  - In a fresh window: click **Count text** with nothing chosen and no text → `0 words` / `in pasted text`, no error styling (criterion 13).
  - In the window: choose `tests\fixtures\p.txt` → `4 words`; in `cmd.exe`, `python -m wordcount tests\fixtures\p.txt` → `4 tests\fixtures\p.txt` (criterion 14).
  - In the window: choose a copy of `a.txt` made unreadable with `icacls <copy> /deny %USERNAME%:R` → S5 lines for that name, no number, window stays open (criterion 15).
  - Annex `design.md` § 5 fit checks 1, 2, 3, 4, 5, 6, 8 and 9, each done and its result recorded. Check 7 (Narrator) is recorded as not reachable in Tk 9.0.
- **Files:**
  - `wordcount/gui.py`
  - `tests/test_gui.py`
  - `tests/fit_window.py` (the fit checks as a script, so `60-review` and the owner can rerun them; added in round 4)

## s01-t03 — Fix: decide window or stdin from the parsed arguments

From the s01-t01 audit, finding 1 (P3).

- **Owner:** 42-implementation
- **Covers:** 10
- **Blocked by:** —
- **Where:**
  - `wordcount/cli.py`: `choose`, and its one caller `main`. Today `choose` compares the raw argument list, so arguments that `argparse` reads as "`--gui`, no paths" or "no paths" but that are not literally `["--gui"]` or `[]` fall to "paths" and count nothing.
  - `tests/test_cli.py`: `test_choose` and the subprocess tests.
- **What:**
  1. `choose` decides from the parsed arguments, not the raw list. New signature: `choose(gui, paths, stdin)`, where `gui` is the parsed `--gui` flag and `paths` the parsed path list. `main` passes `args.gui`, `args.paths` and `sys.stdin`.
  2. Rule: `gui` true (paths are already refused as a usage error before the choice) → "window". `gui` false and no paths → "window" when stdin is `None` or `isatty()` is true, else "stdin". Otherwise → "paths".
  3. So `--gui --gui` opens the window like `--gui`, and a bare `--` with no paths behaves like no arguments (stdin when piped).
  4. Update `test_choose` to the new signature, same five cases, and add `choose(True, [], Pipe())` → "window".
- **Values:** none new. Exit codes, output lines and error lines stay as in s01-t01.
- **Constraints:** same as s01-t01 (stdlib only, no `tkinter` or `wordcount.gui` import on the counting path). Do not touch `wordcount/__init__.py`, `wordcount/__main__.py` or the fixtures.
- **Done when:**
  - `python -m unittest discover -s tests -v`: every test passes, including the updated `test_choose`.
  - `echo alpha beta | python -m wordcount --` prints `2`, exit `0`.
  - Every s01-t01 `cmd.exe` check still shows its stated result.
- **Files:**
  - `wordcount/cli.py`
  - `tests/test_cli.py`

## Coverage check
| Criterion | Ticket |
| --- | --- |
| 1 | s01-t01 |
| 2 | s01-t01 |
| 3 | s01-t01 |
| 4 | s01-t01 |
| 5 | s01-t01 |
| 6 | s01-t01 |
| 7 | s01-t01 |
| 8 | s01-t01 |
| 9 | s01-t01 |
| 10 | s01-t02 (the choice itself is built in s01-t01, fixed in s01-t03) |
| 11 | s01-t02 |
| 12 | s01-t02 |
| 13 | s01-t02 |
| 14 | s01-t02 |
| 15 | s01-t02 |
