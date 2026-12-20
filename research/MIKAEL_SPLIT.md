# Splitting Mikael into its own repository

Instructions for Claude Code. Read all of it before acting. Ask the owner before creating the GitHub repository,
before every push, and before deleting anything from Eden.

**Goal:** Mikael moves to `github.com/gummms/mikael` with its history, credits, decisions and receipts. Eden keeps
only what unifies the angels and installs Mikael at a pinned version. Mikael's tuning then happens in its own
repo, and Eden takes a new version only when it passes Eden's integration test.

**Revision 3 (15 Dec 2026):** Mikael's installer writes a wrapper (`exec "<path>/bin/mikael" "$@"`) instead of a
symlink, done in Eden before the split (lesson L12); Eden links into `mikael/` are rewritten to the pinned commit;
`eden angels sync` fails clearly without a POSIX shell; D017 pins a tag and its commit. Preconditions 2 and 5 are
met (owner, 15 Dec 2026).

**Revision 2 (15 Dec 2026):** gaps 1–5 from Claude Code's review are folded into the steps below: an `eden
angels` command to install the pinned Mikael (§4), the existing SHA-256 repository (§2.2), `git subtree split`
instead of filter-repo (§2.3), tests outside Windows (§2.8), and D009 plus `raphael/README.md` added to the lists.

**Later splits:** Raphael, Gabriel and Uriel stay in Eden until the first plan is done (or contracts C1–C4 reach
1.0.0). This document is the template for those splits.

---

## 0. Preconditions: do not start until all are true

| # | Condition | How to check |
| --- | --- | --- |
| 1 | The current Mikael test is finished: `mikael/examples/wordcount` has gone through one full cycle with the owner passing each gate. This is the last open item in `docs/receipts/phase-2c-mikael-roles.md` | A receipt for the cycle exists (phase 2c part 2), and `mikael status` in the example shows `07-handoff` done |
| 2 | Lessons from the test are written into `mikael/lessons/` (L10, L11 from the cycle; L12 from the split review) | Met: owner confirmed, 15 Dec 2026 |
| 3 | No step is in flight anywhere (no half-done `.pace/` step in Eden or the example) | `mikael status` in each `.pace/` tree |
| 4 | Eden's working tree is clean and pushed, including this file at `research/MIKAEL_SPLIT.md` | `git status`, `git log origin/main..` |
| 5 | The owner approved decision D017 (section 1) | Met: approved 15 Dec 2026; filed in `docs/decisions/accepted/` |

---

## 1. Decision D017 (write it first, as `_proposed`; move to `accepted` on the owner's OK)

```markdown
# D017 — Mikael moves to its own repository; Eden pins a Mikael tag and its commit

- **Date:** <date>
- **Origin:** Owner request, 2026-12-15 planning chat
- **Status:** accepted (the folder is the status)

## Context
Mikael's tuning (method, roles, token economy) is a different kind of work from unifying the angels, and its
audience is wider: anyone building software with agents. It has the fewest contract ties: it owns C5 and only
consumes C1 for lessons. The plan's D7 chose one repository.

## Decision
- Mikael lives at github.com/gummms/mikael (public), with its history, credits, decisions and receipts.
- Eden installs Mikael at a pinned tag and its commit, both recorded in `angels.toml`; a tag that no longer
  points to the pinned commit is refused. Eden never edits Mikael's code.
- C5 (method tree) moves to Mikael as its own specification. Eden keeps a pointer with the pinned version.
- Raphael, Gabriel and Uriel stay in Eden until the first plan is done or C1–C4 reach 1.0.0.

## Consequences
- A Mikael change reaches Eden only by bumping the pin, after Eden's integration test passes.
- Mikael's tuning work runs in its own repository, ideally with its own `.pace/` tree (Mikael built with Mikael).

## Supersedes / superseded by
Supersedes the plan's D7 for Mikael only.
```

---

## 2. Build the Mikael repository (in a scratch clone; Eden is untouched)

1. **Tag Eden first:** `git tag pre-mikael-split` and push the tag (ask). This is the rollback point.
2. **The repository already exists:** the owner created `github.com/gummms/mikael`. It uses **SHA-256**, like
   Eden (checked with `git ls-remote`: `object-format=sha256`), and holds one commit, `627eb4d` "Initial commit",
   with a starter `README.md` and an MIT `LICENSE` naming Gustavo Mendes. So history can carry over. Keep the
   owner's initial commit, as in phase 0: join the split history to it with
   `git merge --allow-unrelated-histories`, and resolve `README.md` and `LICENSE` in favour of Mikael's versions
   (the license keeps "Copyright (c) 2026 Gustavo Mendes"). Do not use `gh repo create`.
3. **Extract with history,** in a fresh clone under the scratch folder, never in `C:\src\me\eden`. Use git's
   built-in `git subtree split --prefix=mikael -b mikael-split`; `git filter-repo` is not installed and isn't
   worth a new tool. Then add, in one commit that names their Eden paths and the Eden commit: the Mikael receipts
   (`docs/receipts/phase-2a-*`, `phase-2b-*`, `phase-2c-*`, including `phase-2c-mikael-sample-cycle.md`), the
   decisions D009, D011, D012 and D016, and `contracts/c5-method-tree.md`.
4. **Lay out the new root:**

```text
mikael/
  README.md            from mikael/README.md, links fixed (step 5)
  LICENSE              same text as Eden's: MIT (code) + CC BY 4.0 (prose), "Copyright (c) 2026 Gustavo Mendes",
                       "With the help of: every author and project listed in CREDITS.md"
  LICENSE-machina-gygax.md   unchanged
  CREDITS.md           new, section 3
  AGENTS.md            short contract for agents working on Mikael (Eden's rules that apply: licenses, evidence,
                       secrets, built for anyone, one fact one home)
  CLAUDE.md            "read AGENTS.md"
  bin/ install tools/ roles/ bindings/ skills/ templates/ verifiers/ lessons/ examples/
  spec/c5-method-tree.md     C5, now owned here; version 0.1.0 until Mikael hardens it
  docs/
    decisions/         D009, D011, D012, D016 copied with their Eden IDs and a line "Imported from Eden at <commit>";
                       new Mikael decisions use M001, M002, ... (M001 = this split, mirroring D017)
    receipts/          phase 2a, 2b, 2c and the cycle receipt
    fusion-log.md      the reference clones and every Mikael row from Eden's fusion log
  .gitignore           .venv/, __pycache__/, graphify-out/
```

5. **Fix every link that pointed into Eden:** `../docs/...` → `docs/...`; `../CREDITS.md` → `CREDITS.md`;
   `../EDEN_GUIDE.md §4` → a sentence plus a link to Eden's README ("Mikael is one of Eden's four angels; with
   Raphael, lessons become vault notes; with Uriel, local models serve the roles"). Check with
   `grep -rn '\.\./' --include=*.md .` and fix every hit that leaves the repo.
6. **Contract C1 from Eden:** the lessons are Raphael notes. Keep a copy of Eden's `contracts/vault.schema.json`
   at `tests/fixtures/vault.schema.json`, with its Eden version and commit recorded next to it in
   `tests/fixtures/README.md` (JSON has no comments), and test the lessons against it in Python. Mikael must not
   need the `eden` CLI to pass its own tests. This needs a small checker written with the standard library only
   (D009, D012): required keys, the allowed values of `type` and `human_check`, and list types. About 40 lines plus
   a test; new code, not a copy. Don't add a JSON Schema library.
7. **Remove committed build artifacts** if any came along (`tools/__pycache__/`).
8. **Run Mikael's checks in the new layout, in WSL Debian** (the tool tests use a fake omp written as a shell
   script, so they need Linux or WSL; `uv run` on Windows is not the reference):
   - first, make the sample's GUI tests skip cleanly when `tkinter` is missing
     (`@unittest.skipUnless(importlib.util.find_spec("tkinter"), "tkinter not installed")`), since Debian has no
     tkinter by default; record in the sample's README that its GUI tests need tkinter
   - `cd tools && python3 -m unittest discover -s tests`: all pass (42 at the time of review)
   - `install` into a temp folder, then `mikael setup <tmp> --rigor standard --delivery web --harness claude-code`
     and `--harness omp`; `mikael agents check` and `mikael validate` clean on both
   - the link check from step 5 finds nothing
9. **Publish (ask first):** set the remote to `https://github.com/gummms/mikael`, push `main` (the owner's
   initial commit, then the split history, then the merge and layout commits), then tag `v0.1.0` and push the tag.
   The tag's commit is the one Eden pins.

---

## 3. Credits in Mikael

`CREDITS.md` in Mikael lists what Mikael took, using the same table shape as Eden's:

| Source | License | Taken into |
| --- | --- | --- |
| Machina Gygax (Machina Gygax contributors), commit `21b9591` | Code MIT, prose CC BY 4.0 | tools and tests, templates, skills, the setup scaffold |
| theOffice (the owner), commit `646702f` | The owner's own work, contributed under Mikael's license | roles, build loop, `check-ui.mjs`, tooling, writing and design-workflow skills, lessons |
| Eden (where Mikael was born) | MIT + CC BY 4.0 | the history up to the split, at Eden commit `<sha>` |

Dependencies, installed and never copied: omp (MIT), Claude Code (proprietary), intent (CC0-1.0), impeccable
(Apache-2.0), graphify (Apache-2.0).

---

## 4. Update Eden (on a branch; push only after the owner's OK)

| File | Change |
| --- | --- |
| `mikael/` | Removed (ask before deleting) |
| `angels.toml` (new, root) | The single pin: `[mikael] repo = "https://github.com/gummms/mikael"`, `tag = "v0.1.0"`, `commit = "<sha256>"`. Later angels are added here when they split |
| `cli/` | New subcommand `eden angels sync [name]`: reads `angels.toml`, clones the pinned tag with `git clone --depth 1 --branch <tag>` into `.angels/<name>/` (git-ignored), **refuses to continue unless `git rev-parse HEAD` equals the pinned commit** (tags can move), then runs the angel's own installer with a project-local bin folder: `.angels/<name>/install .angels/bin`. The installer is a POSIX shell script: before running it, `sync` looks for `sh` on PATH and, when there is none, **fails with a clear message** ("Mikael's installer needs a POSIX shell: install Git for Windows (Git Bash) or run in WSL") and exit code 1. Re-running is a no-op when the pin hasn't changed. It shells out to `git` through `std::process::Command`: no new crates. Tests use a local bare repository as the remote, never the network |
| `.gitignore` | Add `.angels/` |
| `contracts/c5-method-tree.md` | Replaced by a pointer: "C5 is owned by Mikael: `spec/c5-method-tree.md` at the pinned tag in `angels.toml`" |
| `contracts/README.md` | C5 row: owner Mikael (external), link to the pinned spec |
| `CREDITS.md` | The theOffice row and Mikael's parts of the Machina Gygax row move to Mikael. Machina Gygax stays for what Eden still takes (decision layout, Relay pattern for Gabriel, Caddy kit for Uriel). New row: Mikael, github.com/gummms/mikael, MIT + CC BY 4.0, installed at the pinned tag |
| `docs/fusion-log.md` | Mikael's rows replaced by one line: "Moved to github.com/gummms/mikael at Eden commit `<sha>`" |
| `docs/decisions/accepted/` | D017 added. D011, D012 and D016 stay as history, each with a line "Copied to Mikael on <date>; Mikael's copy is the live one". D009 stays live in Eden (its Rust half is Eden's) with a line "Its Python part is also recorded in Mikael" |
| `docs/receipts/` | Mikael receipts stay as history; new receipt `mikael-split.md` (section 5) |
| `EDEN_GUIDE.md` §6.3 | Body replaced by: where Mikael lives, the pin, how to bump it (section 6), and that Gabriel is built with the pinned Mikael. §5 layout: `mikael/` removed, `angels.toml` added. §7 phase 2: done, with a pointer to the split |
| `README.md` | Mikael row links to github.com/gummms/mikael; status "own repository, pinned in `angels.toml`" |
| Links into `mikael/` | `README.md` and every Mikael receipt in `docs/receipts/` link to the Mikael repository **pinned to the `v0.1.0` commit** (`https://github.com/gummms/mikael/blob/<sha256>/...`), not the tag and not `main`. Each edited receipt gets a last line: "Links updated after the split (D017)." |
| `raphael/README.md` | Its mention of Mikael (lessons as vault notes) now links to the Mikael repository instead of `../mikael/` |
| `AGENTS.md` | Add: "Never write inside `../mikael`. Changes to Mikael happen in its own repository." |
| `docs/plan/eden-plan.md` | One line under the Eden section: Mikael moved to its own repository (D017) |
| `tests/integration/` (new) | One test that runs `eden angels sync mikael`, scaffolds a project with `.angels/bin/mikael setup`, and validates Mikael's lessons with `eden raphael validate`. It runs in WSL and needs the network (it fetches the pinned tag), so it is separate from `cargo test`. This replaces the cross-module check that lived in Mikael's receipt |

---

## 5. Verify, then record

| Check | Pass when |
| --- | --- |
| Eden without `mikael/` | `cargo fmt --check`, `cargo clippy -D warnings`, `cargo deny check`, `cargo test` and Raphael's tests all pass |
| Mikael alone | Section 2 step 8 passes in a fresh clone of github.com/gummms/mikael |
| Together | Eden's integration test passes against the pinned tag |
| Pin guard | `eden angels sync` fails when the pinned commit is changed to a wrong value |
| No shell | `eden angels sync` with no `sh` on PATH exits 1 with the POSIX-shell message |
| History | `git log --oneline -- tools/icm_status.py` in Mikael shows commits from before the split (or the fallback commit names the Eden commit) |
| Links | No Eden file links into `mikael/`; no Mikael file links to `../` outside itself |
| Credits | Every source in Mikael's fusion log has a row in Mikael's `CREDITS.md` |

Write `docs/receipts/mikael-split.md` in Eden and `docs/receipts/split-from-eden.md` in Mikael with these results
and `[run]` evidence. Then ask the owner to approve pushing Eden.

---

## 6. After the split

- **Local layout:** Mikael lives at `C:\src\me\mikael` (WSL: `/mnt/c/src/me/mikael`). Tuning sessions run there,
  not in Eden. Every angel that splits later goes next to it, at `C:\src\me\<angel>` (owner, 2026-12-20).
- **Bumping the pin:** tag a Mikael release → in Eden, change the tag and commit in `angels.toml` → run
  `eden angels sync mikael` and the integration test → commit with the old and new tags in the message. Never
  point Eden at Mikael's `main`.
- **Gabriel (phase 3) after the split:** its `.pace/` tree is scaffolded with `.angels/bin/mikael setup`, using the
  pinned Mikael. Without `eden angels sync`, phase 3 would be blocked.
- **Carrying theOffice changes:** as before, only when the owner asks for a comparison. It now happens in Mikael's
  repository.
- **Rollback:** before Eden's push, drop the branch. After it, revert to the `pre-mikael-split` tag; the Mikael
  repository can stay as it is.
