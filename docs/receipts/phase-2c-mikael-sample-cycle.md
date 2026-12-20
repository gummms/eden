# Phase 2c receipt, part 2: one sample cycle end to end

The last item of Mikael's done-when (EDEN_GUIDE.md §6.3): a sample project completes one cycle. Sample:
[`mikael/examples/wordcount`](https://github.com/gummms/mikael/tree/db85da10c1dfff2a2e191e7fdb03f6de886be8f5a775bfbf5a6e8c9600020f8c/examples/wordcount), a word-count CLI with a desktop window, scaffolded
with `mikael setup --rigor standard --delivery desktop --harness claude-code` and run on 2026-12-15.

| Check | Result | Evidence |
| --- | --- | --- |
| Claude Code loads the rendered roles | All five, digit-led names included | `[run]` headless `claude -p --model haiku` in the sample listed `00-lead, 10-discovery, 15-design, 42-implementation, 60-review` |
| Every step passed its gate and the owner's | 7 of 7 steps `done / done`; 7 receipts (2 epic, 5 sprint) | `[run]` `icm_gate --step NN --write`; `icm_status validate` → clean; sprint `closed`, epic `delivered` |
| The product works | 30 tests pass; fit script passes; CLI counts, exits 1 on a missing file | `[run]` `python -m unittest discover -s tests` → `Ran 30 tests ... OK`; `python tests/fit_window.py` → `ALL PASSED`, exit 0 |
| Tests elsewhere | Mikael tools: 42 pass in WSL. Sample in WSL: the 17 CLI tests pass; the GUI tests cannot import `tkinter` (Debian has no `python3-tk`; the sample targets Windows, D002) | `[run]` WSL Debian 13.5, Python 3.13 |
| The bounded loop held | 4 rounds, 3 tickets (one a fix ticket from a P3); one stop at a fit check, resumed under the owner's decision; final review `agree`, P0 0, P1 0 | `[doc]` the sample's `05-implementation.md`, `06-review.md` |
| Roles stayed in scope | No role wrote another role's file or a gate; the implementation role stopped twice instead of changing approved values | `[doc]` the step files; `[run]` `icm_status validate` clean after every step |

## Who did what

| Step | Role (model) | Owner act |
| --- | --- | --- |
| 01, 02 | `10-discovery` (sonnet), 2 runs | answered 8 questions ("approve all") |
| 03 | `10-discovery` spec, `15-design` annex (opus) | approved; theme 3a |
| 04 | `00-lead` (opus): architecture, D001, D002, tickets | approved; 3 decisions (minimum height, Tk accessibility gap, Tk value mapping) |
| 05 | loop: `42-implementation` (sonnet) ×4, `60-review` (sonnet) ×3, `00-lead` fold ×1 | — |
| 06 | `60-review` final verdict | approved; focus-ring P2 accepted |
| 07 | `00-lead` handoff | approved; eye checks not verified; D001, D002 accepted |

13 role runs, about 0.92M subagent tokens as reported by the harness, 2 to 10 minutes each. `[run]` task
notifications.

## Deviations from the method

- **The loop ran by hand**, one fresh agent per step, from the main session, not as the `build-loop` workflow:
  the session ran from Eden's root, so the sample's `.claude/workflows/` was not loaded. The workflow script is
  still unexercised; only its parse was checked (part 1 receipt).
- **One plan call skipped**: after round 2's clean audit, nothing was to fold and one ticket was left.
- **Owner gates written by the main session** on the owner's explicit reply in the conversation, each with a
  receipt; the owner did not edit the files.
- **The main session filled the epic README and sprint CONTEXT** (no role owned them), and set the measured
  minimum height (392 DIP) under the owner's gate-04 decision "at least 23 rem" when round 3 measured 375 px.
- **Decision links relinked** in approved steps 02, 03 and 07 when D001 and D002 moved to `accepted/`.

## Not verified

- The window on screen: eye checks 1 to 5 in the sample's `06-review.md`. The owner approved gate 07 with them
  recorded as not verified.
- The unreadable-file (`icacls`) case of criterion 15; Narrator (not reachable in Tk 9.0, accepted at gate 04).
- The omp harness: no cycle ran on omp.

## What the cycle changed in Mikael

| Found | Fix |
| --- | --- |
| No role owned the epic README or sprint CONTEXT | `00-lead` owns their descriptive text; the owner keeps `state` and `status` |
| The sprint template kept a status column | Removed |
| `icm_gate` rejected one evidence row proving several criteria | Accepts `11, 12, 13`; new test (fusion log) |
| `icm_gate --write` crashed printing `→` on a Windows console | `bin/mikael` sets `PYTHONIOENCODING=utf-8` |
| `cmd.exe` checks hung under Git Bash; `%errorlevel%` read stale | Lesson L10, rule in the `tooling` skill |
| Design arithmetic missed the toolkit's real button height | Lesson L11 |
| Build output left untracked | `mikael setup` writes a `.gitignore` |

Links updated after the split (D017).
