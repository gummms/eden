# D002 — Build the program in Python 3.14 with the standard library only, and the window with tkinter

- **Date:** 2026-12-15
- **Origin:** `03-spec.md` § For 00-lead; owner constraint relayed with the 04 task (2026-12-15): no new
  dependency to install, standard library preferred; the machine has Python 3.14.7 with Tk 9.0.4
- **Status:** accepted by the owner at gate 07, 2026-12-15 (the folder is the status)

## Context
`03-spec` leaves language, runtime and GUI toolkit to `00-lead`. CLI and GUI are one program (grilling
decision 9). Nothing may be installed. Without a choice no ticket can name a file or a test command.

## Options considered
1. **Python 3.14, standard library, tkinter on Tk 9.0** — nothing to install, no build step, `unittest` tests
   the logic and drives the window without showing it. Cost: Tk 9.0 on Windows exposes no accessible names and
   no live region (probe 2026-12-15: every Tk widget is a nameless `TkChild` window), so annex § 4 names and
   announcements and fit check 7 cannot be met; no rounded corners.
2. **C# with WPF on the in-box .NET Framework 4.8, compiled by the in-box `csc.exe`** — nothing to install, full
   UI Automation with `LiveSetting`, rounded corners, DIP units. Cost: C# 5 compiler only, a build step, no test
   framework (a hand-written test runner), a toolchain Microsoft no longer develops.
3. **PowerShell with WinForms** — nothing to install. Cost: slow start, weak testing, partial UI Automation, and
   a CLI with PowerShell's argument rules instead of the platform's.

## Decision
Option 1: Python 3.14, standard library only, GUI in tkinter, tests in `unittest`.

## Non-goals
- Packaging as an `.exe`, an installer, or a `wordcount` command on `PATH`.
- Support for Python versions other than 3.14 or platforms other than Windows (not tested; not forbidden).

## Consequences
- Easier: one language, no build, the CLI never imports tkinter, every test runs with one command.
- Harder: a screen-reader user cannot use the window; the CLI is their accessible path to the same count.
  The owner accepts or rejects this gap at gate 04.
- Forbidden: `pip install`, any third-party package, any other GUI toolkit, any other Python.

## Supersedes / superseded by
None.
