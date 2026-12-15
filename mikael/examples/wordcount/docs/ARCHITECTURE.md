# Architecture

Written by `00-lead` from `03-spec`: the current architecture and binding decisions only. Status lives in `.pace/`.

## Stack
- Python 3.14 (`python` on `PATH`, 3.14.7 on the reference machine), standard library only. [D002]
- GUI: `tkinter` on Tk 9.0, classic Tk widgets. Tests: `unittest`.
- Platform: Windows 11. Shells for the proofs: `cmd.exe` and PowerShell.
- Forbidden fallbacks: `pip install`, any third-party package, any other GUI toolkit or Python version. If
  `tkinter` is missing, block and name it; the CLI must still work, because only the GUI path imports it.

## Layout
All paths are relative to the project root `C:\src\me\eden\mikael\examples\wordcount`.

| Path | Holds |
| --- | --- |
| `wordcount/__init__.py` | the word rule and the text reader, shared by CLI and GUI |
| `wordcount/cli.py` | argument parsing, output, exit codes, the GUI-or-stdin choice |
| `wordcount/__main__.py` | calls the CLI and exits with its code |
| `wordcount/gui.py` | the window; imported only when the GUI is chosen |
| `tests/test_cli.py`, `tests/test_gui.py` | `unittest` tests |
| `tests/fixtures/` | the spec's sample files |

## Commands
Run every command from the project root.

| Purpose | Command |
| --- | --- |
| Launch (the spec's `wordcount`) | `python -m wordcount [path ...]` |
| Open the window | `python -m wordcount --gui`, or `python -m wordcount` with no arguments in an interactive `cmd.exe` or PowerShell |
| Test (the project's verifier) | `python -m unittest discover -s tests -v` |
| Smoke | `python -m wordcount tests\fixtures\a.txt` prints `3 tests\fixtures\a.txt` and exits 0 |

No build step.

## Word rule and reader
- A word is a maximal run of non-whitespace characters; whitespace is what `str.isspace()` accepts. [D001]
  One function implements it; the CLI and the GUI both call it.
- The reader reads a file or stdin as bytes and decodes them in this order: UTF-8 with a UTF-8 BOM, UTF-16 when
  a UTF-16 BOM (LE or BE) is present, otherwise strict UTF-8. Bytes that fail to decode are "not text".
  Reason: Windows PowerShell 5.1 writes UTF-16 with `>`; Notepad writes UTF-8.
- A file that cannot be opened or read (missing, locked, a folder, no permission) or is not text is an
  unreadable input. The CLI and the GUI handle both the same way.
- The whole input is read into memory. Shortcut: fine for text files; stream it if inputs reach hundreds of MB.

## CLI contract
| Item | Rule |
| --- | --- |
| Arguments | zero or more file paths; `--gui`; `-h`/`--help` from `argparse` |
| One line per file | the count, one space, the path exactly as given: `3 tests\fixtures\a.txt`. Same for one file and many. |
| Stdin | only the count: `3` |
| Order | lines in argument order; no total line |
| Unreadable input | stderr `wordcount: cannot read <path>: <reason>`; `<reason>` is the OS error text (e.g. `No such file or directory`) or `not UTF-8 or UTF-16 text`; for stdin `<path>` is `stdin`. The other files are still counted. |
| Exit codes | `0` every input counted; `1` at least one input unreadable; `2` usage error (unknown option, or `--gui` with paths), message from `argparse` on stderr |

## GUI or stdin
The window opens when `--gui` is the only argument, or when there are no arguments and stdin is an
interactive console (`sys.stdin` is `None`, or `sys.stdin.isatty()` is true). With no arguments and stdin
redirected (a pipe or a file), the CLI counts stdin and opens no window.

Known limits: Git Bash's default terminal (mintty) gives Python a pipe, not a console, so there `python -m
wordcount` waits for stdin; use `--gui`. Windows reports the `NUL` device as a console, so `python -m wordcount
< nul` opens the window; `type nul | python -m wordcount` counts `0`.

## GUI toolkit mapping
Binding translation of `DESIGN.md` and the s01 annex to Tk. Values not listed are used as written.

| Annex value | In Tk |
| --- | --- |
| Sizes and spacing | Tk distances in points, from the `pt` column of `DESIGN.md` (`6p`, `12p`, `18p`); window sizes converted to pixels with Tk's own point conversion |
| Borders and focus ring (DIP) | 1 DIP = `0.75p`, 2 DIP = `1.5p` |
| Display scaling | the process declares itself system DPI aware before Tk starts, so points follow Windows display scaling |
| Fonts | family `Segoe UI`; `count` uses `Segoe UI Semibold`; sizes as negative pixel sizes converted from points (`12p`, `10.5p`, `18p`), because Tk point sizes are integers only |
| Colours | the hex values of `DESIGN.md`; in Windows high contrast (checked at launch) every token takes a Tk system colour instead |
| Widgets | classic `tkinter` widgets, not `ttk`: the Windows ttk themes ignore custom fills and focus-ring colours |

Annex values Tk 9.0 cannot render (owner decision at gate 04):
- `radius`: no rounded corners; buttons and the text area are square.
- `focus-ring` offset: the 2 DIP ring sits against the control, offset 0.
- Line heights: labels use the font's own line spacing (about 1.33 for Segoe UI).
- Text size from the Windows "Make text bigger" setting is not followed; display scaling is.
- Accessible names, the `Result` live region and fit check 7 (Narrator): Tk 9.0 exposes none of them. [D002]
