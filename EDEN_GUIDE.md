# Eden: build guide for Claude Code

This file is the brief for building **Eden**. Read all of it before you create, copy or change anything.
When this guide and a later instruction from the owner disagree, the owner wins; record the change in
`docs/decisions/`.

Eden unifies a personal second brain, a Telegram agent, an agent-harness method and a home server into one
open-source repository. It is built from existing work (Machina Gygax, theOffice, a written plan) plus new code,
and every original creator stays credited.

**Locations on the owner's desktop:** Eden at `C:\src\me\eden` (WSL: `/mnt/c/src/me/eden`). theOffice at
`C:\src\me\theOffice`. Machina Gygax is cloned read-only next to Eden at `C:\src\me\machina_gygax`
(commit in `docs/fusion-log.md`).

---

## 1. What Eden is

Four modules, ordered by technical difficulty for someone setting them up. Each works on its own. Together
they form one system.

| # | Module | Name | What it is | Works alone as |
| --- | --- | --- | --- | --- |
| 1 | Second brain | **Raphael** | An Obsidian vault template: folder grammar, frontmatter schema, templates, review views, sync setup, a validator | A ready vault for anyone who uses Obsidian |
| 2 | Telegram agent | **Gabriel** | A durable Telegram bot that captures text, links and voice into an inbox, answers questions from notes, and sends a daily digest | A capture bot that writes Markdown files into any folder |
| 3 | Harness | **Mikael** | The development method: Machina Gygax's grammar and gates fused with theOffice's agent squad and design toolkit | A method plus tools to build any software project with agents |
| 4 | Home server | **Uriel** | Scripts and docs that turn an old laptop into an always-on server (Debian, Coolify, Forgejo, VPN, backups), plus the workstation's local model server | A self-hosting kit for any small machine |

**Together:** Uriel hosts Gabriel 24/7 and serves the vault's Git remote. Gabriel writes into Raphael's inbox.
Mikael is the method Eden uses to build Gabriel and itself, and its lessons live in Raphael. The owner
approves everything that leaves an inbox.

---

## 2. Source material

| Source | Where | License | What Eden takes | How |
| --- | --- | --- | --- | --- |
| Machina Gygax | <https://github.com/gummms/machina_gygax> | Code MIT, prose CC BY 4.0 ("Machina Gygax contributors") | ICM folder grammar, seven-step process, gates, receipts, `tools/`, `templates/`, `skills/`, `onboarding/`, the Relay durable-inbox pattern, the Caddy gateway kit | Adapt into Mikael (and Gabriel, Uriel) with attribution |
| theOffice | The owner's local folder `C:\src\me\theOffice` (WSL: `/mnt/c/src/me/theOffice`) | The owner's own work | The five-agent squad, `build-loop.js`, `check-ui.mjs`, the `tooling` and `writing` skills, `office-setup.sh`, the token research in `theOffice/research/` | Adapt into Mikael. **One-time import of the version of 15 Dec 2026**, logged in `docs/fusion-log.md`. theOffice continues as a separate, independent repository; the two do not sync. Any later tailoring of the design role happens in Eden, on Mikael |
| The Eden plan | A Claude Doc titled "Second brain, Telegram agent and Machina Gygax harness plan" | The owner's own work | Decisions D1–D6, the vault design, Gabriel's sprints, the hosting stack, the model plan | The owner exports it to Markdown at `docs/plan/eden-plan.md`. Treat it as the requirements source |

**Dependencies: install them, never copy their code into Eden.**

| Tool | License | Used by |
| --- | --- | --- |
| omp (oh-my-pi), <https://github.com/can1357/oh-my-pi> | MIT | Mikael (harness), Gabriel (headless runtime) |
| Claude Code | Proprietary | Mikael (second harness adapter) |
| intent, <https://github.com/ghaida/intent> | CC0-1.0 (checked 2026-12-15, D016) | Mikael design toolkit (UX) |
| impeccable, <https://github.com/pbakaus/impeccable> | Apache-2.0 | Mikael design toolkit (UI) |
| graphify (`graphifyy`), <https://github.com/Graphify-Labs/graphify> | Apache-2.0 (relicensed from MIT in July 2026) | Mikael code graph |
| llama.cpp, whisper.cpp | MIT | Uriel workstation, Gabriel transcription |
| Qwen3.6-35B-A3B and other open-weight models | Apache-2.0 (check each model card) | Uriel workstation |
| teloxide (Rust Telegram bot framework), <https://github.com/teloxide/teloxide> | MIT | Gabriel |
| Rust crates in general | Checked by `cargo-deny` against an allowlist (MIT, Apache-2.0, BSD, ISC, Zlib, Unicode) | `eden` CLI, Gabriel |
| Obsidian | Proprietary freeware | Raphael (installed by the user) |
| Templater, Dataview, Obsidian Git | AGPL-3.0, MIT, MIT | Raphael (configured, not copied) |
| Debian, Coolify, Traefik, Forgejo, Pangolin CE, WireGuard, NetBird, Uptime Kuma, restic, TLP | Various (Coolify Apache-2.0, Forgejo GPL-3.0+, Pangolin CE AGPL-3.0, restic BSD-2, Uptime Kuma MIT) | Uriel (installed and configured) |

---

## 3. Licensing and credits: hard rules

Eden is licensed like Machina Gygax: **code under MIT, prose under CC BY 4.0** (see `LICENSE`). Both allow
free use, change and redistribution, including commercially, as long as credit is kept.

1. **Copy or adapt only MIT, BSD, Apache-2.0 or CC BY material.** Keep its notices:
    - MIT or BSD code: keep the original copyright line in the file header and list it in `CREDITS.md`.
    - Apache-2.0 code: keep its `LICENSE` and any `NOTICE` under `third_party/<name>/`, and mark changed files.
    - CC BY prose (Machina Gygax docs): add a line under the file's title, e.g.
      `Adapted from Machina Gygax, docs/05-process.md, CC BY 4.0. Changes: renamed steps, added the design annex.`
      CC BY requires stating that changes were made.
2. **Never copy code from GPL, AGPL or LGPL projects** (Forgejo, Pangolin, Templater).
   Depend on them, install them, or write configuration (compose files, settings) that runs them. Copying
   their code would force Eden's license to change.
3. **Unknown license = all rights reserved.** Do not copy anything whose license is not verified; depend on it
   as an installed plugin. (intent was verified as CC0-1.0 and is still installed, not copied: D016.)
4. **`CREDITS.md` is the single credits file.** Every module README ends with a "Credits" section that points to
   it. Update it in the same commit as any copied or adapted material.
5. **Names are not endorsements.** Upstream project names appear only to describe compatibility or origin.
6. **Rust dependencies are license-checked.** `cargo deny check licenses` runs in CI and fails on any license outside
   the allowlist in `deny.toml`.
7. **Ask the owner before** adding a dependency with a new license, vendoring any third-party file, or changing
   `LICENSE`.

---

## 4. Architecture: standalone modules, shared contracts

**Rule: no module imports another module's code.** Modules meet only through versioned contracts in
`contracts/`. Each module detects at runtime whether a partner is present and degrades gracefully when it is not.

| Contract | Owner | Shape | Used by |
| --- | --- | --- | --- |
| C1 Vault | Raphael | `contracts/vault.schema.json`: folder layout and frontmatter keys (`type`, `source`, `captured`, `human_check`, `tags`, `links`) | Gabriel writes notes that pass it. Mikael files lessons in `70-lessons/` |
| C2 Inbox | Raphael | Agents write only to `00-inbox/`, always with `human_check: pending`. Moving a note out is the owner's act | Gabriel, Mikael |
| C3 Model endpoint | Uriel | An OpenAI-compatible HTTP endpoint plus role aliases: `capture`, `librarian`, `curator`, `reviewer`, `implementation` | Gabriel, Mikael |
| C4 Deployable service | Uriel | Each service ships `compose.yaml`, `.env.example`, a healthcheck and a backup note | Gabriel (and any future service) |
| C5 Method tree | Mikael | `.pace/` tree, `gates.json`, role cards, receipts | Any project built with Mikael, including Gabriel |

**What each combination adds:**

| Together | Gain |
| --- | --- |
| Gabriel + Raphael | Captures land as schema-valid notes in the inbox. `/ask` searches the vault. The digest lists pending notes |
| Gabriel + Uriel | The bot runs 24/7 on the server. Voice is transcribed there. Captures queue while the desktop is off (D6) |
| Mikael + Raphael | Method lessons, decisions and receipts become searchable notes |
| Mikael + Uriel | Local models serve agent roles. Forgejo hosts repos and CI runs on the workstation |
| All four | The full system in `docs/plan/eden-plan.md` |

A root `eden` command (a single Rust binary, nothing else to install) asks at most five questions (which modules, project name, vault path, server or not,
language) and runs each chosen module's own installer. Fuse the ideas of theOffice's `office-setup.sh` (never
overwrite, report differences) and Machina Gygax's `onboarding/generate_reference.py` (guided questions,
refuse to overwrite, no network).

---

## 5. Repository layout

```text
eden/
  README.md               # what Eden is, the four modules, quick starts per module
  LICENSE                 # MIT (code) + CC BY 4.0 (prose)
  CREDITS.md              # every upstream source, license, what was taken, what changed
  AGENTS.md               # contract for agents working in this repo (short; points to this guide)
  CLAUDE.md               # Claude Code entry: "read AGENTS.md and EDEN_GUIDE.md"
  EDEN_GUIDE.md           # this file
  Cargo.toml              # Rust workspace: cli/ and gabriel/
  deny.toml               # cargo-deny license allowlist
  cli/                    # the `eden` binary: setup questions, module installers, `eden raphael validate`
  contracts/              # C1-C5 schemas and docs; the only shared code
  docs/
    plan/eden-plan.md     # exported plan (requirements source)
    decisions/            # _proposed/ accepted/ _rejected/  (folder = status)
    fusion-log.md         # what was imported from where, at which commit or date
  raphael/                # 1  second brain
  gabriel/                # 2  Telegram agent
  mikael/                 # 3  harness method
  uriel/                  # 4  home server and workstation
  third_party/            # only if something is vendored: <name>/LICENSE, NOTICE
```

Every module folder has the same skeleton: `README.md` (purpose, standalone setup, integrations, credits),
`AGENTS.md`, `install` script, `tests/`, and its own `.pace/` tree once it is built with Mikael.

---

## 6. The modules

### 6.1 Raphael: second brain (difficulty 1)

**Scope:** an Obsidian vault template and the tools around it.

- Folders: `00-inbox`, `10-notes`, `20-projects`, `30-areas`, `40-resources`, `50-decisions/{_proposed,accepted,_rejected}`,
  `60-journal/daily`, `70-lessons`, `90-archive`, `_templates`, `_system`, optional `private` (never read by agents).
- Vault `AGENTS.md` (under ~60 lines): agents read everything except `private/`, write only to `00-inbox/` and
  append to `_system/`, never move, rename, delete or set `human_check`.
- Templates for capture, note, decision, project, daily, lesson.
- An "Inbox review" Dataview note listing `human_check: pending` (a projection, never a status table).
- Sync: Git (Obsidian Git) as default; Syncthing documented as the no-server alternative.
- `eden raphael validate <vault>`: part of the Rust `eden` binary, checks C1 and C2, exits non-zero on violations.
- `eden raphael import --from <vault> --to <staging> --map <mapping.toml>` (D015): converts hand-typed
  scaffolding to Raphael's form. Copied navigation blocks become `up:` + `order:` plus generated topic maps;
  bracket pseudo-tags become `tags:`; dates in headings become `captured:`; repeated source callouts become
  `sources:`; leading numbers in file names become `order:`. It strips `share_link` / `share_updated` and lists
  those notes. It never edits the source vault, and writes a report: counts, renames, anomalies, unresolved
  links, skipped files.
- Optional study-note keys `up`, `order`, `sources`, `articles` in C1 (D015).
- Templates `study-note` (a "Definição" section, collapsed example callouts) and `topic-map` (a Dataview list of
  children sorted by `order`).
- Inside `10-notes/`, one level of topic folders; deeper hierarchy uses `up:`.
- Attachments (PDFs, images): the mapping file chooses per vault whether they are copied in or left where they
  are and linked. Eden ships no default for anyone's vault; a real import runs on the owner's own instance.

**Done when:** `raphael/install <empty-folder>` creates a working vault, `raphael validate` passes on it and
fails on a broken sample, the importer passes on a small synthetic sample vault in `raphael/tests/` (never a real
owner's vault), and nothing else from Eden is needed.

### 6.2 Gabriel: Telegram agent (difficulty 2)

**Scope:** the bot specified in the plan, sprints `s01`–`s04`. Written in Rust with teloxide; the durable inbox
lives in SQLite. One static binary in a small image, built on the workstation and pulled by the server.

- Long polling; allowlist of one chat ID; everything else dropped and logged.
- Durable inbox keyed by Telegram `update_id`, checkpoints and an effect log, following Machina Gygax's
  `examples/relay/`. Add what Relay leaves out: a restart limit (5, then one alert) and idempotent effects.
- Capture: raw note written immediately by code; the model only proposes title, tags and summary as JSON.
  The code writes the file (do not ask the model what code can do).
- `/ask` (cites note paths), `/today`, `/review` (inline Approve / Reject / Move; the tap is the owner's gate and
  is recorded as a receipt), `/status`.
- Voice: whisper.cpp on the server.
- Model access only through C3. When the endpoint is down (desktop off), queue the work; after a configurable
  delay (default 6 h), optionally fall back to a cloud endpoint (decision D6).
- Morning digest built by code from frontmatter; needs no model.
- Sprint `s04-review` (digest, Approve / Reject / Move buttons, the bot's replies) is journey and copy work with
  no visual surface. Run Mikael's design role on it in experience-only mode: it is the first real test of the
  role's intent half, which no theOffice run has exercised.
- Standalone mode: output folder can be any directory; without Raphael's schema it writes plain Markdown.
- Ships `compose.yaml` and `.env.example` (C4).

**Done when:** the four sprint proofs in the plan pass, and the standalone test (token + folder, no other
module) passes.

### 6.3 Mikael: harness method (difficulty 3)

**Scope:** fuse Machina Gygax and theOffice into one method with one role source and two harness adapters.

**Base (Machina Gygax):** the ICM grammar (folder = status, frontmatter = state), the seven steps
(`01-grilling` → `07-handoff`), one owner gate per step, state derived by code (`icm_status`), deterministic
gates and receipts (`icm_gate`), the optional judge, durable-teammate rules, evidence tags, rigor levels.
Machina Gygax's tools stay in **Python** (standard library only, as upstream), imported with their MIT notices;
port one to Rust only if a concrete need appears, and record that as a decision.

**Added from theOffice:**

| theOffice | Becomes in Mikael |
| --- | --- |
| @answer → `specs.md` | The discovery role, writing `01-grilling`, `02-domain`, `03-spec` |
| @designer → `design-N.md` (intent, impeccable) | A new design role, only for projects with a user-facing surface: the experience (journeys, structure, copy) and exact values as a **design annex** to `03-spec`, and the pre-ship taste pass in `06-review`. Its "Report" section becomes that step's artifact plus the owner's gate |
| @planner → `plan.md`, `iteration-N.md` | The lead/slicer role writing `04-tickets` |
| @coder | The implementation role (`42`) in `05-implementation` |
| @debugger → `audit-N.md` | The review role (`06-review`). `check-ui.mjs` becomes a verifier tool that measures |
| `build-loop.js` | The bounded loop inside step 05 (Machina Gygax `docs/08-recipe.md` §8.3), exit conditions in code |
| `tooling` skill, `writing` skill | Mikael skills, kept nearly as is |
| `theOffice/research/` token lessons | Lessons in `mikael/lessons/` and, with Raphael, the vault's `70-lessons/` |
| `office-setup.sh` | Part of the `eden` / `mikael setup` installer |

**Conflicts and how to resolve them:**

| Conflict | Resolution |
| --- | --- |
| theOffice keeps an iteration status table in `plan.md` | Drop it. Status is derived from the tree by `icm_status`; `plan.md` keeps architecture and decisions only |
| The build loop runs up to 4 rounds without the owner | Keep the loop inside step 05 only. Add owner gates after `03-spec` and `06-review` |
| Agent files name concrete models (`opus`, `sonnet`) | Roles name aliases only (`modelRoles`). Concrete models live in harness config |
| No receipts in theOffice | Every gate writes a receipt; the owner's decision is recorded beside it |
| theOffice is tied to Claude Code | Split every role into a portable **method file** and thin **runtime bindings** (see "Role files" below). Adapters render the bindings for Claude Code (`.claude/agents/`, workflows) and omp (`.omp/agents/`, `modelRoles`) |
| Test anecdotes sit inside agent files (e.g. "Edge took 37 turns", the 1100 × 648 example) | Move them to `mikael/lessons/`; role files keep only the rule, with a pointer to the lesson that justifies it |

**Role files: method plus binding.** Each role lives in `mikael/roles/<id>/`:

| File | Holds | Changes when |
| --- | --- | --- |
| `method.md` | Purpose, position in the seven steps, write scope, rules, quality floor, exact-value rules, toolkit table, evidence obligations | The method changes |
| `bindings/claude-code.md` | Model alias, tool list, `skills:` frontmatter, Skill tool, plugin installs (intent, impeccable) | Claude Code changes |
| `bindings/omp.md` | `modelRoles` alias, closed tool list, `spawns`, `blocking`, skill paths | omp changes |

Claude Code bindings found in theOffice's agent files that must leave the method text: `model:` names, the
`skills:` frontmatter, the Skill tool, and direct references to `check-ui.mjs`, graphify and the `tooling` skill.
`check-ui.mjs` and graphify stay in Mikael as **optional tools** declared per delivery type (`check-ui.mjs` only
for web UI; graphify for any codebase large enough to need it), not as role text.

**Settled by the phase 2 spike (D016, [receipt](docs/receipts/phase-2a-toolkit-spike.md)):** omp loads intent,
impeccable and graphify; intent is CC0-1.0; Eden installs all three instead of vendoring them. The table below
is what was known before the spike.

| Check | What is known (15 Dec 2026) | If it fails |
| --- | --- | --- |
| impeccable under omp | Apache-2.0. Its installer lists `pi` among its providers, and omp is a fork of Pi, so it may load. Unverified | Keep impeccable on the Claude Code binding only |
| intent under omp | Installs as SKILL.md files (`npx skills add ghaida/intent`); omp reads `.omp/skills/<name>/SKILL.md`. Unverified | Keep intent on the Claude Code binding only |
| intent license | Not verified | Install only, never copy |
| graphify under omp | Apache-2.0; supports `--platform pi`. Unverified for omp | Use the CLI from bash, which needs no harness support |

If neither design toolkit loads under omp, the design role still works: on the Claude Code binding with its full
toolkit, or on omp as a prose-only role that applies the method file's rules without the skills. Record the
outcome as a decision in `docs/decisions/`.

**Keep theOffice's measured rules:** one task, one fresh agent; short spawn prompts that name files instead of
restating them; never pass an agent a decision it owns; iterations and tickets contain no code; screenshots only
when a text check fails; orient in two batches of parallel reads; refresh the code graph without an LLM.

**theOffice after the import.** theOffice and Eden are independent repositories that do not communicate. After the
one-time import, Mikael evolves on its own: further tailoring of the design role (or any other role) happens in
Eden, on Mikael. There is no sync process.

**State of the design role at the first import (15 Dec 2026, from theOffice's measurements):** economy is done. @designer
went from 3.93M input tokens over 37 turns (test 3) to 0.62M over 12 turns (test 5); a whole feature with both
design passes costs about 1.5M. Quality is good for visual work, but the intent (experience) half has never run
in a real test. Gabriel's `s04-review` sprint is its first test (§6.2).

**Answer theOffice's open questions with rigor profiles, not separate offices:** one method, with a rigor level
(light, standard, high) and a delivery type (web, cli, automation, data, ...) chosen at setup. The design role
switches on only for UI work.

**Done when:** `mikael setup` scaffolds a project at each rigor level; `icm_status validate` and `icm_gate` pass on
the scaffold; both adapters render the same roles; a sample project completes one cycle end to end.

### 6.4 Uriel: home server and workstation (difficulty 4)

**Server profile (the always-on laptop, i5-7200U, 8 GB):**

The owner's hands-on steps come first (D014):

| Step | What the owner does |
| --- | --- |
| Installer USB | Debian 13 netinst (amd64) from debian.org, checked against SHA256SUMS, written with Rufus (GPT, UEFI) |
| Firmware | No inherited firmware password; USB first in boot order; "Restore on AC power loss" and any battery charge limit on; Secure Boot may stay on |
| Installer choices | Hostname `uriel`; root password left empty (the user gets sudo); guided, entire disk, one partition; **no disk encryption** (an encrypted server cannot reboot unattended); software: SSH server and standard utilities only, no desktop |
| Hand-off | `ssh-copy-id` from WSL on the desktop. Once key login works, Claude Code finishes the base setup over SSH (updates, lid switch, keys-only SSH, unattended upgrades, TLP cap, firewall) with receipts |

Then the scripted part:

- Debian 13, headless, lid switch ignored, SSH keys only, firewall deny-inbound, unattended upgrades,
  TLP battery cap 60–80%.
- CGNAT check script. With a public IP: domain or DuckDNS, plus Machina Gygax's `caddy-gateway` kit if ports 80
  and 443 are blocked. Behind CGNAT: a small VPS running Pangolin CE (public sites) and a plain WireGuard hub
  (private access; NetBird as the optional mesh).
- Coolify; then Forgejo, Uptime Kuma, Gabriel (via C4), sites.
- restic nightly to an external disk and an off-site target; monthly restore test.
- No language models on the server; whisper.cpp only.

**Workstation profile (the desktop: Windows, RTX 3060 12 GB, 32 GB RAM, Ryzen 5 5600):**

- WSL2 with Debian 13 for development tools.
- `llama-server` natively on Windows with CUDA (WSL2 gets only half the RAM by default; MoE offload needs it),
  bound to the VPN address, exposing C3.
- Default model Qwen3.6-35B-A3B with `--n-cpu-moe` tuned by `llama-bench`; 14B and 8B dense models as fallbacks.
- Forgejo Actions runner; images are built here, the server only pulls.

**Done when:** each profile installs idempotently on a clean machine, the healthchecks pass, and a restore test
succeeds.

---

## 7. Build order

Eden builds itself with Mikael as soon as Mikael exists.

| Phase | Work | Done when |
| --- | --- | --- |
| 0 | Skeleton: layout, `LICENSE`, `CREDITS.md`, `AGENTS.md`, `CLAUDE.md`, contract stubs, `docs/fusion-log.md`, exported plan. Clone Machina Gygax read-only to `C:\src\me\machina_gygax` and record its commit in the fusion log | The tree matches §5, `CREDITS.md` lists every source in §2, the Gygax commit is logged |
| 1 | Raphael | §6.1 done-when |
| 2 | Mikael: (a) the omp/toolkit spike from §6.3; (b) Machina Gygax base, adapted with attribution; (c) theOffice fused, with every role split into `method.md` plus bindings and test anecdotes moved to lessons | §6.3 done-when, and the spike's outcome recorded as a decision |
| 3 | Gabriel, built with Mikael under `gabriel/.pace/`, sprints `s01`–`s04` | §6.2 done-when |
| 4 | Uriel server and workstation profiles | §6.4 done-when |
| 5 | Integration: all four together, plus each module alone | Every row of the "What each combination adds" table is demonstrated, and every standalone test passes with the other modules absent |

---

## 8. Decisions already made (from the plan)

| # | Decision |
| --- | --- |
| D1 | Two machines: the laptop is the 24/7 server only; the desktop does all development and runs local models and is often off |
| D2 | Vault syncs with Git (private Forgejo repo once Uriel exists) |
| D3 | Telegram long polling, no webhook |
| D4 | Hybrid models: local Qwen3.6-35B-A3B for capture, tagging, search, review and `/ask`; a cloud model for coding until a local one passes the gates; monthly cap |
| D5 | Vault language: English (`docs/decisions/accepted/D005-vault-language-english.md`) |
| D6 | When the desktop is off: queue in the durable inbox, cloud fallback after a set delay (default 6 h) |
| D9 | Languages by part: **Rust** for the `eden` CLI (setup, installers, Raphael's validator) and Gabriel; **Python** (stdlib) for Mikael's imported Machina Gygax tools; **shell and compose** for Uriel; JavaScript stays where theOffice already uses it (`check-ui.mjs`, Claude Code workflows) |
| Stack | Open source wherever the owner runs it. Closed pieces kept on purpose: the Obsidian app, Telegram's servers, a cloud model (each has an open alternative documented) |

---

## 9. Working rules for Claude Code in this repo

- **Ask before:** deleting files, pushing, adding a dependency, vendoring third-party files, changing `LICENSE`,
  or deciding anything marked open in §8. theOffice may be imported without asking; log each import.
- **Never edit theOffice's own folder.** Read from `C:\src\me\theOffice`; write only inside Eden.
- **Evidence:** claims carry Machina Gygax's tags (`[doc]`, `[code]`, `[run]`, `[INFERENCE]`). Reading is not
  running. "Done when" means a command ran and its output is recorded.
- **Language rule (D9):** new code goes in the language D9 assigns to its part. Rust code passes `cargo fmt`,
  `cargo clippy -D warnings` and `cargo deny check`; Python tools use the standard library only.
- **Standalone first:** each module's tests run with the other modules absent before any integration test.
- **Secrets:** never in files. Only `.env.example` with placeholder names.
- **Style:** English; Machina Gygax's Markdown conventions (one `#` per file, relative links, tables for
  comparisons, fenced code with a language); one fact, one home: point to a path instead of copying a paragraph.
- **Token economy:** follow theOffice's measured rules in §6.3 for any subagent work.
- **Fusion log:** every import from Machina Gygax or theOffice gets a line in `docs/fusion-log.md`: source,
  commit or date, files, what changed.

---

## 10. Questions to ask the owner at the start (at most five)

1. GitHub (or Forgejo) owner and repository name, and public or private for now?
2. The copyright holder line for `LICENSE` (default: "Eden contributors")?
3. Which harness runs Mikael's first full cycle (Gabriel `s01`): omp, Claude Code, or both for comparison?
4. Vault language for folder names and frontmatter keys (D5)?
5. Release targets for the `eden` binary and Gabriel: Linux x86_64 and Windows x86_64 (default), anything else?

---

## 11. First prompt to give Claude Code

```text
Read EDEN_GUIDE.md fully. Then ask me the five questions in section 10, one message, numbered.
After I answer, do Phase 0 only (section 7) and stop with a list of files created and what to check.
```
