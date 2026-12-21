# Second brain, Telegram agent and Machina Gygax harness plan

Dec 10, 2026 · @Gustavo

> **Frozen on 15 Dec 2026, after a final sync with the repo.** The live plan is `docs/plan/eden-plan.md` in github.com/gummms/eden, and decisions live in its `docs/decisions/` folder. Make further changes there; this doc is kept as history.

## Summary

**Update 2026-12-20 (D018):** Raphael holds my notes **and** every AI conversation, as a linked tree. Agents write in place and Git is the undo; Gabriel tells me what is new. The key design rule and the observable result below are rewritten to match.

We build it in about six weeks. The Obsidian vault is the single source of truth: my notes and every conversation I have with an AI (claude.ai, Claude Code, omp, Gabriel), as notes whose words link to each other. The Telegram agent is a capture-and-ask interface onto it, and tells me what is new. Machina Gygax is how we build and run the agent. It works without a framework because most of the method is files.

**Observable result (the epic's test):** from my phone, I can send a thought, link or voice note to Telegram and see it filed in my vault's inbox within a minute. I can ask a question and get an answer that cites vault notes. A chat from any of the four sources appears as a chat note with linked term notes, and Gabriel sends me its title, brief and a link that opens it.

The three pieces map onto each other cleanly:

| Piece | Role in the system | Machina Gygax idea it borrows |
| --- | --- | --- |
| Obsidian vault | The tree. Folder = status, frontmatter = state, one fact per note | A1 *the structure is the orchestration*, A2 *one fact, one home* |
| Telegram agent | A durable teammate with an inbox and checkpoints. It captures, answers from the vault and tells me what is new; it never deletes a note | `methodology/04-durable-teams.md`, the Relay example |
| Harness method | omp as the agent runtime. The seven-step cycle, role files with closed tool lists, gates and receipts are used to build the agent | `docs/08-recipe.md`, `omp/`, `onboarding/`, `learning/` |

The key design rule (D018): **agents write in place, and Git is the undo.** Raw captures land in `00-inbox/` until ingest distills them. Ingest writes notes straight into their folders and commits each run as one Git commit, so any run can be reverted. `human_check` means I have read the note; it never blocks where a note goes. Agents never delete a note, never edit `50-decisions/accepted/` and never read `private/`.

## Eden: one repository, four modules

The whole plan is built as **Eden**: one open-source repository with four modules that each work alone and work best together. The build brief for Claude Code is `EDEN_GUIDE.md` in the repo. This doc stays the requirements source and is exported to `docs/plan/eden-plan.md`.

| # | Module | Covers in this plan | Works alone as |
| --- | --- | --- | --- |
| 1 | **Raphael** (second brain) | Phase 1: the vault | A ready Obsidian vault with a validator |
| 2 | **Gabriel** (Telegram agent) | Phase 3 and the bot's deployment in phase 4 | A capture bot that writes Markdown into any folder |
| 3 | **Mikael** (harness) | Phases 2 and 5: Machina Gygax fused with theOffice | A method and tools to build any project with agents |
| 4 | **Uriel** (home server) | Phase 4, the home server and the development workstation | A self-hosting kit for any small machine |

Modules never import each other's code. They meet through five contracts: the vault schema, the inbox rule, the model endpoint, the deployable service and the method tree.

**theOffice.** The Claude Code workflow at `C:\src\me\theOffice` (five agents, a build loop, UI checks, measured token lessons) fuses into Mikael. Machina Gygax provides the frame: an owner gate per step, status derived from files, receipts. theOffice provides the squad, the design toolkit and the lessons. Eden imports theOffice once, from the version of 15 Dec 2026. After that the two repositories are independent: theOffice continues on its own, and any further tailoring of the design role happens in Eden, on Mikael.

**License.** Code under MIT, prose under CC BY 4.0, as in Machina Gygax. Every source is credited in `CREDITS.md`. Copyleft tools (Forgejo, Pangolin, Templater) are installed and configured, never copied into Eden.

**Build order:** repo skeleton → Raphael → Mikael → Gabriel, built with Mikael → Uriel → integration. Each module is also tested with the others absent.

## Architecture

**Update 2026-12-20 (D018):** the human-gate arrow is gone. The flow is sources → archive → ingest → vault → Gabriel notifies.

*Diagram: chats and captures flow into the vault through the archive and ingest; Gabriel notifies (system architecture · D018)*

```text
claude.ai export ─┐
Claude Code      ─┤
omp sessions     ─┼─► redact ─► archive (brain-archive, private) ─┐
Gabriel chats    ─┘                                                 ├─► ingest ─► vault, one commit per run
Telegram capture ─────────────────────────► 00-inbox/ ─────────────┘     │
                                                                          └─► _system/ingest-<run>.json ─► Gabriel notifies
```

Chats from the four sources are redacted and kept verbatim in a private archive repository, outside the vault. Telegram captures land in `00-inbox/`. Ingest, on the desktop where the local model runs, distills new archive entries and captures into chat notes, term notes and updates, writes them in place and commits each run. Gabriel reads the run's ingest list and sends me each new note. There is no approval gate: Git is the undo, and `human_check` records what I have read. The Machina Gygax method sits above as the way the bot and its omp roles are built and governed, not as a runtime component.

## Decisions to make before starting

These choices shape everything after them. Each has a recommended default so we can start this week. Each answered one becomes the first file in `50-decisions/accepted/`.

| # | Decision | Options | Recommended default | Why |
| --- | --- | --- | --- | --- |
| D1 | Where the agent runs | Always-on home machine · VPS · Coolify server | **Decided:** two machines. The i5-7200U laptop is the server only. The Windows desktop does all development and runs the local language models. | The server stays small, stable and always on. Bursty work (agent sessions, builds, models) runs on the stronger machine. The laptop idles at about 5–10 W and its battery works as a small UPS. |
| D2 | How the vault syncs between devices and the agent | Obsidian Sync · Git (Obsidian Git plugin) · Syncthing | Git, with a private repo | It gives a diff for every agent write, which is the receipt trail. Obsidian Sync is simpler but the server would need a headless client. |
| D3 | How Telegram reaches the bot | Long polling · Webhook over HTTPS | Long polling | It needs no open port or certificate. Switch to a webhook later with the repo's `caddy-gateway` kit if needed. |
| D4 | Model provider and budget | Closed cloud models (Anthropic, OpenAI) · open-weight models (Qwen, Llama, DeepSeek) through a hosted API · local small models through llama.cpp (1–4B, for light roles), all routed by omp `modelRoles` | Hybrid. Qwen3.6-35B-A3B on the desktop's RTX 3060 for capture, tagging, search, review and `/ask`. A cloud model for coding until the local one passes your gates. A monthly cap, e.g. US$20. | The repo's rule: role files name an alias, never a concrete model. |
| D5 | Vault language and naming | English · Portuguese · mixed | **Decided (D005):** English for folder names and frontmatter keys; note bodies may be in any language | The gate checks frontmatter keys, so they must be stable. |
| D6 | What the bot does when the desktop is off | Queue in the durable inbox · fall back to a cloud model · small model on the laptop CPU | Queue, then fall back to cloud after a set delay (e.g. 6 hours) | Nothing is lost, most work stays local, and the server stays free of models. |
| D7 | How the work is packaged | Separate repos · one monorepo | Decided: one repo, Eden, with four standalone modules (Raphael, Gabriel, Mikael, Uriel) joined by contracts | One home for the system, while anyone can set up a single module. |
| D8 | Eden's license | MIT · Apache-2.0 · MIT for code plus CC BY 4.0 for prose | Decided: MIT for code, CC BY 4.0 for prose; credits in CREDITS.md | Matches Machina Gygax, so its material can be adapted with attribution. Copyleft tools are installed, never copied. |
| D9 | Programming languages | All Python · all Rust · by part | Decided: Rust for the eden CLI and Gabriel; Python (stdlib) for Mikael's imported Machina Gygax tools; shell and compose for Uriel; JavaScript where theOffice already uses it | Gabriel runs 24/7 on 8 GB, so a small Rust binary saves memory, and the CLI ships as one file. Gygax's tools already work and are tested, so rewriting them adds nothing. |
| D10 | Repository and license holder | Private or public repo · copyright line | Decided: public at github.com/gummms/eden; LICENSE reads "Copyright (c) 2026 Gustavo Mendes", "With the help of: every author and project listed in CREDITS.md" | Upstream credit is visible in the license itself, with CREDITS.md as the single list. Each push still needs the owner's go-ahead. |
| D11 | Harness for the first cycle; audience | omp · Claude Code · both | Decided: Claude Code runs Mikael's first full cycle (Gabriel s01); the omp adapter is still built and can be compared later. Eden and each module are built for anyone, e.g. as a Claude Code plugin | The omp spike is not done yet, and the design toolkit already loads on Claude Code. Installers must work on a clean machine with no owner-specific paths, IDs or names. |
| D12 | Python tooling | venv and pip · uv | Decided: uv runs and tests Mikael's Python tools | The tools stay standard-library only, so users without uv can run them with plain python3. |
| D13 | Release targets for the Rust binaries | Linux x86\_64 · Linux ARM64 · Windows x86\_64 · macOS | Decided: Linux x86\_64, Linux ARM64 and Windows x86\_64 now; macOS later | ARM64 covers Raspberry Pi-class servers. macOS waits for a Mac CI runner, and Gabriel never needs it. |

Open questions to settle during the first grilling (step `01-grilling`):

- [ ] Do voice notes need transcription in phase 1, or can it wait for sprint 3?
- [ ] Is anything in the vault too private to send to a cloud model? If so, it needs a `private/` folder the agent cannot read.
- [x] Answered by D011: Eden is built for anyone, so chat IDs, paths and names come from configuration.

## Phase 0: foundations (days 1–3)

By the end of phase 0, the tools are installed, the repos exist and the harness passes its health check.

**Status on 15 Dec 2026** (from `docs/receipts/phase-0-machine-setup.md`):

| Step | State |
| --- | --- |
| Machina Gygax cloned read-only to `C:\src\me\machina_gygax` | Done, commit `21b9591` |
| `eden` repository | Done, public at github.com/gummms/eden, with the Rust workspace stubs and `deny.toml` |
| WSL2 Debian | Done, Debian 13.5 |
| omp in WSL | Done, version 19.6.1 |
| Rust checks (fmt, clippy, cargo-deny 0.22.3) | Done, all pass on the stubs |
| `omp_doctor.py` | Done: 11 checks, 0 failures, 6 warnings (no config before the first login) |
| One `omp -p` call that returns an answer | Done with option A: a local Qwen3-4B on the RTX 3060 answered in 5.1 s, no login |
| Private `brain` repository | Done, at github.com/gummms/brain |
| Obsidian | Installed on the desktop. The `brain` vault comes from Raphael's installer in phase 1 |
| Laptop work (Debian, Obsidian on the laptop) | Moved to Phase 4 (D014) |
| Telegram bot | Done: `@eden_gabriel_bot`; token and chat ID kept by the owner outside any repo |
| BotFather `/setjoingroups` Disable; Start pressed once | Done, confirmed by the owner |

**Closing the omp check.** omp treats a local `llama-server` as a provider with an optional API key, so no login is needed. But no local model server runs yet; the real one (Qwen3.6-35B-A3B on the RTX 3060) is Uriel's workstation work in phase 4.

| Option | Time | Trade-off |
| --- | --- | --- |
| **A. Small local model now** (recommended) | About 20 min, mostly a 2–5 GB download | No login, and it tests the local path early. Install the llama.cpp CUDA build and `llama-server` on Windows, download a small Qwen model, point omp in WSL at it. Only a smoke test: the 35B model and its tuning stay in phase 4 |
| B. Cloud login now | 2 min | Fastest. D4 uses a cloud model for coding anyway, so it is needed eventually |
| C. Skip until phase 4 | 0 min | Phase 0 stays partly open. Gabriel `s01` doesn't need omp, because it runs on Claude Code (D011) |

1. Install Obsidian on the desktop and phone (the laptop in Phase 4, D014). The `brain` vault is created by Raphael's installer in phase 1.
2. Create two Git repos:
   - `brain`: the vault, plain Markdown.
   - `eden`: the Eden repository, public at github.com/gummms/eden, with all four modules, started from `EDEN_GUIDE.md`, `LICENSE` and `CREDITS.md`.
3. Clone Machina Gygax next to them as a read-only reference: `git clone https://github.com/gummms/machina_gygax`. We point to its files; we do not copy them (A2).
4. Install omp (oh-my-pi) on the desktop, inside WSL2, for development. The laptop gets it later only as the bot's runtime. The repo documents version 18.18.9, but omp has since moved to 19.x (MIT license), so expect some flags to differ. Confirm with `omp --version` and `omp read omp://`.
5. Store provider credentials in omp's credential store or environment variables. Never put them in `.omp/config.yml`, which gets committed.
6. Run the harness checks from the Machina Gygax folder (Python 3.10+, no dependencies):
   - `python3 tools/omp_doctor.py`: is the harness healthy?
   - `python3 tools/omp_run.py "summarize this repo" --json`: does a headless run work?
7. Create the Telegram bot with @BotFather. Save the token as an environment variable. Look up your own numeric chat ID; it becomes the bot's allowlist of one.

**Done when:** `omp_doctor.py` passes and one `omp -p` call returns an answer on the machine that will host the agent.

## Phase 1 · Raphael: the Obsidian vault (week 1)

**Update 2026-12-20 (D018):** `60-journal/chats/` and the `chat` and `term` templates are added; the frontmatter drops `links:` and gains `aliases:`; `Inbox review` becomes an `Unread` view; agents follow C2 0.2.0; a sync subsection is added.

The vault applies the repo's four-store knowledge-base design (`methodology/04-durable-teams.md` §4.6) to personal notes. Each top-level folder has one owner and one way in. A note's folder is its status.

```
brain/
  AGENTS.md              # contract for any agent working in the vault
  00-inbox/              # raw captures, waiting for ingest
  10-notes/              # permanent notes and term notes, one idea each
  20-projects/           # active projects with an end date
  30-areas/              # ongoing responsibilities (health, money, work)
  40-resources/          # reference material and research cards
  50-decisions/
    _proposed/  accepted/  _rejected/   # folder = status
  60-journal/daily/      # daily notes
  60-journal/chats/      # one short note per AI chat (ingest)
  70-lessons/            # how I work: what failed, what changed
  90-archive/
  _templates/            # capture, note, decision, project, daily, lesson, study-note, topic-map, chat, term
  _system/               # receipts.jsonl, agent logs (agent may append)
  private/               # never read by the agent (optional, see open questions)
```

**Frontmatter for every captured note** (the gate will check these keys):

```yaml
---
type: capture            # capture | note | decision | project | lesson | chat | term
source: telegram         # telegram | web | manual | import | claude | claude-code | omp
captured: 2026-12-10T18:40-03:00
human_check: pending     # pending until I read it; then approved or rejected
aliases: []              # optional: other names that link to this note
tags: []
---
```

Steps:

1. Create the folders and templates. Use the repo's `templates/decision.md` for `50-decisions/` notes.
2. Write `brain/AGENTS.md`, under about 60 lines, following `templates/AGENTS.md`. It states what the vault is, where each kind of fact lives, and the C2 rules (D018): agents read everything except `private/`; raw captures go to `00-inbox/`; ingest writes in place with one commit per run; agents never delete a note, edit `50-decisions/accepted/` or change `human_check`.
3. Install a small plugin set: Templater (templates), Dataview (views computed from frontmatter, so status is derived and never typed into a table; this matches axiom A4), and Obsidian Git (if D2 = Git).
4. Create one Dataview note called `Unread` that lists every note with `human_check: pending`: what I have not read yet. It is a projection, not a second source of truth.
5. Migrate a small sample of existing notes (20–30) to test the structure before moving everything.

**Done when:** a note created on the phone shows up on the laptop and in the Git repo, and `Unread` lists it.

**Sync.** Using the vault on more than one device needs a sync method: Obsidian Sync (paid) or a private Git repository (Eden's default, free; Syncthing is the no-server alternative). The vault repository is always private and separate from Eden. On phones, the Obsidian Git plugin runs through isomorphic-git, which its own docs call highly unstable, with no SSH and a limited repository size; keeping the chat archive out of the vault repository is what keeps the vault small enough for a phone. Raphael's README lists these options with their limits (D018 §7).

## Phase 1b · Raphael ingest: every chat becomes linked notes

**Update 2026-12-20 (D018):** new phase, between Raphael and Gabriel. It needs neither Gabriel nor the laptop. All of it is Rust inside the `eden` CLI (D009).

| Part | What it does |
| --- | --- |
| Archive | One redacted, compressed file per chat (`.jsonl.zst`) in a private archive repository next to the vault repository (default `brain-archive`). It never enters the vault repository, so phones and Obsidian never download or index it |
| Redaction | Raphael's own code removes API keys, tokens, passwords and e-mail addresses before anything is written to the archive or the vault. Synthetic tests only |
| `eden raphael archive` | Readers for the claude.ai data export, Claude Code session files, omp sessions and Gabriel's log. Idempotent: a chat archived twice stays one file |
| `eden raphael ingest` | Distils new archive entries and inbox captures through the C3 alias `curator` (the desktop's local model): one chat note per chat in `60-journal/chats/`, term notes with `aliases` in `10-notes/<topic>/`, updates to existing notes, and decisions and lessons where a chat holds one. Writes in place, one Git commit per run, and `_system/ingest-<run>.json`. Queues when the endpoint is down (D6) |
| Inline linker | Shared by the importer and ingest: links the first mention of each note title or alias in each note, never inside code, frontmatter, existing links or headings; the longest match wins. A link to a term with no note yet is allowed |

**Done when:** the whole chain on a synthetic chat yields a chat note, term notes with aliases, inline links, one commit and one ingest list, and no owner chat or note is in the public repository.

## Phase 2 · Mikael: learning and fusing the method (week 1–2, alongside phase 1)

We learn the method by doing its guided path, then use its onboarding kit to set up the agent project. The repo's own time estimates are in the table.

| Step | Command or file | Output | Time |
| --- | --- | --- | --- |
| Read the system | `README.md`, `docs/01-system.md` | The five layers: state, conduct, judgment, execution, guard and record | 30 min |
| See a full cycle | `examples/beacon/`, then `examples/pocket/` (light rigor) and `examples/relay/` (durable inbox) | Relay is the closest match to our Telegram agent | 2 h |
| Guided path | `python3 tools/omp_learn.py path`, lessons 00–07 | One artifact per lesson, each with a verify step | 1 week, part-time |
| Project reference | `python3 onboarding/generate_reference.py --quick` | `reference-gabriel.md`, a project-specific draft | 30 min |
| Scaffold | `generate_reference.py --answers answers.json --scaffold ../eden/gabriel` | `AGENTS.md`, `docs/PROCESS.md`, `.pace/`, first cards | 90 min |

Suggested answers for the onboarding questionnaire:

- **Name:** Gabriel
- **Observable result:** the sentence in the Summary.
- **Delivery type:** `automation` (integration, bot, operational agent).
- **Stack:** Rust with teloxide, omp invoked headlessly, SQLite state file, Docker (decision D9).
- **Rigor:** `standard` for the agent (like Beacon). The vault itself stays `light` (like Pocket): no judge and no receipts for ordinary notes.
- **Status home:** `.pace/` step cards `under eden/gabriel/`. Exactly one status home, never also a tracker.

The seven steps we will run for each sprint: `01-grilling` → `02-domain` → `03-spec` → `04-tickets` → `05-implementation` → `06-review` → `07-handoff`. Each has one artifact and one human gate. A step that does not apply keeps its file with `status: not-applicable` and a one-line reason.

**Fusing theOffice.** Learning Machina Gygax and fusing theOffice happen together, inside Eden's `mikael/` module. The mapping (theOffice's agents onto the seven steps), the conflict rules and the done-when test are in `EDEN_GUIDE.md` §6.3.

**Update 2026-12-20:** Mikael moved to its own repository, github.com/gummms/mikael (D017); Eden pins it in `angels.toml`.

Each theOffice agent is split into a portable method file and thin bindings for Claude Code and omp; Claude Code specifics (model names, the Skill tool, `skills:` frontmatter) move into the binding, and test anecdotes move into the lessons. The design role sits in `03-spec` (the experience and a design annex) and `06-review` (the pre-ship pass).

The first task is a spike: can omp load the intent and impeccable skills, and may Eden copy them? impeccable (Apache-2.0) lists Pi as a supported provider and omp is a Pi fork, so it may load; intent's license is unverified. If neither loads, the design role keeps its toolkit on Claude Code only, or runs on omp without the skills.

## Phase 3 · Gabriel: building the Telegram agent (weeks 2–5)

**Update 2026-12-20 (D018):** sprint `s04-review` becomes `s04-notify`, which reads the ingest list; Gabriel has no approve or reject buttons. The `10-capture` role writes raw captures to `00-inbox/` only.

The agent is one epic, `e01-gabriel`, delivered in four sprints. Each sprint is one full seven-step cycle and ends with a `07-handoff` that someone can resume without this conversation.

| Sprint | Observable result | Proof in `03-spec` (command or user action) | Week |
| --- | --- | --- | --- |
| `s01-capture` | A text or link sent to the bot becomes a note in `00-inbox/` with valid frontmatter, committed to Git | Send 3 messages; `git log` shows 3 commits; `icm_gate.py` passes; messages from a non-allowlisted chat are ignored | 2 |
| `s02-ask` | `/ask <question>` returns an answer that names the vault notes it used | 5 test questions with known answers; every reply cites at least one existing note path | 3 |
| `s03-durable` | The bot survives a restart mid-message without losing or duplicating a capture. Voice notes are transcribed. | Kill the process between steps; on restart, the effect log shows each capture applied once (the Relay test) | 4 |
| `s04-notify` | After each ingest run, Gabriel sends one Telegram message per new note (or one grouped message for a run with many): title, a one-line brief and an `obsidian://open?vault=<vault>&file=<path>` link that opens the note on the phone. Mikael's design role shapes the journey and copy: the first real test of its experience half. | Run ingest on a synthetic chat; one message arrives per new note in that run's `_system/ingest-<run>.json`, and its link opens the note | 5 |

**How a capture flows** (sprints 1 and 3):

1. The bot receives a Telegram update by long polling. It drops any chat ID not on the allowlist.
2. It writes the update to a durable inbox (a JSON or SQLite file), keyed by Telegram's `update_id`. That key makes retries idempotent.
3. A worker takes one item and calls omp headlessly: `omp -p --mode json --max-time 2m --max-cost 0.05`, with the vault as the working directory and the `capture` role.
4. It checkpoints after each step and records each side effect (file written, commit made, reply sent) in an effect log, as `examples/relay/relay.py` does.
5. It commits to Git, replies in Telegram with the new note's title, and appends a receipt to `_system/`.

**Agent roles** (role files in `eden/gabriel/.pace/agents/`, linked into `.omp/agents/`; each names a `modelRoles` alias, never a model):

| Role | Tools | May write | Purpose |
| --- | --- | --- | --- |
| `00-lead` | read, grep, task | proposals only | Plans the sprint and integrates results. Writes no product code. |
| `10-capture` | read, write | `00-inbox/` only | Turns a message into a raw capture with full frontmatter; ingest distills it later |
| `20-librarian` | read, grep, glob | nothing | Answers `/ask` from the vault and cites note paths |
| `30-curator` | read, grep | nothing (Raphael ingest writes) | The C3 alias ingest calls to distil chats and captures into notes, terms and aliases |
| `42-implementation` | read, write, edit, bash | the `gabriel/` code it is assigned | Builds the bot during sprints |
| `60-verifier` | read, bash | nothing | Runs the declared commands and reports exit codes and output |

**Bot commands:** plain message = capture · `/ask` · `/today` (today's daily note) · `/status` (output of `icm_status.py` and the last receipts).

We use the repo's skills while building: `skills/dispatch-brief` when briefing the implementation role, `skills/evidence-review` at `06-review`, and `skills/icm-conduct` to ask "where are we, what is next?".

## Phase 4 · Uriel: deploy and operate (week 6)

The bot runs as one Docker container next to a clone of the vault, restarted automatically, with a hard spend cap.

1. **Package:** one `Dockerfile` for the bot plus omp. Mount the vault clone as a volume. Pass secrets (Telegram token, provider key, Git deploy key) as environment variables only.
2. **Run:** `docker compose` with `restart: unless-stopped` on the D1 host. If the host is a Coolify server and we later want webhooks, use `development/deploy/caddy-gateway/` for HTTPS on a single open port.
3. **Restart limit:** add the crash-loop policy Relay leaves out. After 5 failed restarts in a row, stop and send one Telegram alert instead of spinning.
4. **Schedule:** Gabriel watches the vault for new `_system/ingest-<run>.json` files and notifies when one appears (D018). Ingest runs on the desktop, where the model is; while the desktop is off, captures wait in `00-inbox/` and nothing new is sent.
5. **Health:** a daily `omp_doctor.py` run (recipe 6.4 in `omp/06-recipes.md`). The result is posted to `/status`.
6. **Backups:** the Git remote is the backup of the vault. The bot's state file is rebuildable from Telegram plus the effect log, so a weekly copy is enough.
7. **Session forensics:** when something odd happens, use `tools/omp_session.py` and `skills/omp-session-forensics` to replay what the agent did. The session is evidence, not authority.

**Done when:** the bot has run unattended for 7 days, every capture has a commit and a receipt, and spend is under the D4 cap.

## Uriel: the home server

The i5-7200U laptop (2 cores, 4 threads, 8 GB RAM) runs Debian with Coolify. It hosts the bot, the vault's Git remote and several small sites. Public sites reach the internet through a tunnel. The vault, SSH and admin panels are reachable only over a private VPN.

*Diagram: Public sites go through a relay; private services stay on the VPN (home server layout · public, private and outbound paths)*

No port opens at home: the laptop dials out to the relay and to Telegram. Your devices reach the private services through the WireGuard hub on the VPS. Without CGNAT, the relay box is not needed.

**RAM budget** (approximate; RAM is the first limit you will hit, not CPU):

| Component | RAM |
| --- | --- |
| Debian, headless (no desktop) | 0.3–0.5 GB |
| Coolify with Traefik, Postgres and Redis | 1–1.5 GB |
| Gabriel bot plus omp during a run | 0.3–0.5 GB |
| Forgejo (vault and code repos) | 0.2–0.3 GB |
| whisper.cpp small model, only while transcribing | about 0.5 GB |
| Uptime Kuma | about 0.1 GB |
| Each static site or small app | 0.1–0.3 GB |
| Headroom for spikes and file cache | 2 GB or more |

It will not handle large local models (7B and up, alongside everything else), heavy apps (Java services, Elasticsearch) or building Docker images on the box. Images are built on another machine and pulled.

**Local models.** The laptop runs no language model. Its only model is whisper.cpp for voice notes, because transcription has to work while the desktop is off. Language models run on the desktop; see the next section.

**Setup steps:**

1. **Prepare the hardware.** Fit an SSD and use wired Ethernet. Add RAM to reach 16 GB if a DDR4-2133 SODIMM slot is free (check whether one module is soldered). Clean the fan.
2. **Protect the battery.** It acts as a small UPS, but 100% charge around the clock can make it swell. Cap charging at 60–80% in the BIOS or with TLP, or remove the battery.
3. **Install Debian 13 (trixie), minimal.** No desktop. Set `HandleLidSwitch=ignore` in `/etc/systemd/logind.conf`. SSH with keys only, password login off. Firewall denies everything inbound by default. Turn on `unattended-upgrades`.
4. **Check your connection before choosing how traffic gets in.** Many Brazilian ISPs use CGNAT, which blocks port forwarding. Look at the WAN address on your router: an address in 100.64.0.0/10 means CGNAT. A fixed public IPv4 is often offered only on business plans at extra cost; IPv6 is the cheaper way out where the ISP provides it.
   - Public IPv6, or a public IPv4 from your ISP: point a domain or DuckDNS at the laptop. If the ISP blocks ports 80 and 443, use the repo's `caddy-gateway` kit (DNS-01 certificates, one high port).
   - Behind CGNAT: rent a small VPS (about US$4–6 a month) as a relay. Run the Pangolin Community Edition on it for public sites; the laptop dials out over WireGuard, so no home port opens. Run a plain WireGuard hub on the same VPS for private access; WireGuard's own apps are open source on every platform.
5. **Install Coolify** and deploy through it: Forgejo, Gabriel, Uptime Kuma, then the sites. Coolify's documented minimum is 2 CPU cores and 2 GB RAM, so this laptop sits exactly at the CPU floor; that is another reason to keep builds off it.
6. **Build images off the box.** Run a Forgejo Actions runner on your main computer and push images to Forgejo's container registry. The laptop only pulls.
7. **Back up off the laptop.** restic every night to an external USB disk and to an off-site target (an SFTP folder on the VPS or a friend's machine, or an S3-compatible bucket). Back up Coolify's databases too. Test a restore once a month.

**Done when:** a test site loads publicly over HTTPS, the vault repo is reachable only over the VPN, and one restore from backup has worked.

## Uriel: the development workstation

All harness and development work happens on the Windows desktop. The laptop only serves, and it is the only machine on 24/7. The desktop is on only while you work, so everything always-on must run without it. Heavy, bursty work (agent sessions, image builds, local models) stays off the always-on server.

| Machine | Does | Does not |
| --- | --- | --- |
| Desktop (Windows, x64) | Machina Gygax learning path, the `eden` repo, every sprint's omp sessions, the `42-implementation` role, local language models, the Forgejo Actions runner that builds images, Obsidian desktop | Stay on 24/7, host public services, or hold the only copy of anything |
| Laptop server | Coolify, Forgejo, Gabriel and its headless omp roles, whisper.cpp, backups | Development, image builds, language-model inference |

**Setup steps:**

1. **Work inside WSL2 with Debian 13.** Tools, paths and shell then behave as on the server. omp runs natively on Windows too, but the Machina Gygax docs, tools and hooks assume a Unix shell.
2. **Install the dev tools in WSL2:** omp, the Rust toolchain (rustup), Python 3.10+ and Git. Clone Machina Gygax and `eden` (from Forgejo, over the VPN).
3. **Join the WireGuard network**, so the desktop reaches Forgejo and the laptop, and the laptop reaches the desktop's model server.
4. **Serve local models.** Run llama.cpp's `llama-server` (MIT) natively on Windows with CUDA (see the model notes below). It exposes an OpenAI-compatible API; bind it to the VPN address only.
5. **Route omp roles.** Add a `local` alias in `modelRoles` for capture, curator and reviewer roles. Keep a cloud alias for `42-implementation` until a local model passes your gates on real tickets.
6. **Run the Forgejo Actions runner here**, so images are built on the desktop and the laptop only pulls them.

**Local models on this desktop (RTX 3060 12 GB, 32 GB RAM, Ryzen 5 5600).** Speeds below come from published tests on the same GPU with llama.cpp at 4-bit; confirm yours with `llama-bench`.

| Model | How it fits | Speed on an RTX 3060 | Use |
| --- | --- | --- | --- |
| Qwen3.6-35B-A3B (MoE, 3B active, Apache-2.0) | About 21 GB at 4-bit: attention on the GPU, most experts in system RAM via `--n-cpu-moe` | About 14–34 tokens/s, depending on tuning | **Default for every local role:** capture, tagging, curator, review, `/ask`. First local candidate for coding. |
| A 14B dense model (e.g. Qwen3 14B) | About 9.4 GB, fully on the GPU; keep context at 16K or less | About 23–35 tokens/s | Option if the MoE's RAM use gets in the way |
| An 8B dense model (e.g. Qwen3 8B) | About 5–7 GB, fully on the GPU | About 42–65 tokens/s | Fast fallback, e.g. while video editing uses the RAM |

Run one model at a time; 12 GB of GPU memory cannot hold two. Run `llama-server` natively on Windows with CUDA rather than inside WSL2: WSL2 by default gets only half the host's RAM, and MoE offload needs that RAM. The dev tools still live in WSL2 and reach the server over localhost.

Coding stays on a cloud model at first. Switch `42-implementation` to the local model only after it passes your gates on a few real tickets.

**When the desktop is off** (decision D6): this is the normal state, overnight and whenever you are away. The bot keeps capturing: every note lands in the inbox with its raw text right away, and voice is transcribed on the laptop. Tagging and summaries that need the desktop's model wait in the durable inbox and run when it comes back, as in the Relay example. After a set delay they can fall back to a cloud model. Image builds also wait for the desktop, which is fine because you deploy while you work.

## Open-source stack

Every piece of software we run ourselves is open source. Three pieces are not: the Obsidian app, Telegram's servers and the cloud model. Each sits behind an open format or an alias, so it can be swapped out later.

| Layer | Choice | License |
| --- | --- | --- |
| Operating system | Debian 13 (trixie) | Free software (DFSG) |
| Deploy platform and proxy | Coolify, Traefik | Apache-2.0, MIT |
| Public tunnel (if CGNAT) | Pangolin Community Edition over WireGuard | AGPL-3.0 (the Enterprise Edition uses a commercial license), GPL-2.0 |
| Private VPN | Plain WireGuard hub on the VPS. NetBird if you later want a mesh with a dashboard. | GPL-2.0 and open-source apps; NetBird clients BSD-3, server AGPL-3.0 |
| Git hosting, CI and registry | Forgejo, Forgejo Actions | GPL-3.0-or-later |
| Monitoring | Uptime Kuma | MIT |
| Backups | restic | BSD-2 |
| Voice transcription | whisper.cpp | MIT |
| Local language models | llama.cpp running Apache-2.0 models such as IBM Granite or Qwen | MIT; check each model card. Gemma and Llama use their own licenses, not OSI open source. |
| Battery care | TLP | GPL-2.0 |
| Bot library | teloxide (Rust) | MIT |
| Vault sync and templates | Git, Obsidian Git plugin, Templater | GPL-2.0, MIT, AGPL-3.0 |
| Method and tools | Machina Gygax | MIT (code), CC BY 4.0 (prose) |
| Agent harness | omp (oh-my-pi) | MIT |

We dropped Headscale: it is open source, but Tailscale's own apps for Windows, macOS and iOS are closed source, so on those devices the VPN would not be fully open.

**The closed pieces, and the way out of each:**

| Piece | Why we keep it | Open alternative |
| --- | --- | --- |
| Obsidian app (free, closed source) | Best editor and mobile app for a Markdown vault. The vault is plain files, so leaving costs nothing. | Logseq (AGPL-3.0), or SilverBullet (MIT), which runs on the server and opens in any browser |
| Telegram servers (the clients are GPL) | Fast mobile capture, a mature bot API, and no server for us to run | Matrix with a self-hosted homeserver. Heavier on 8 GB; reconsider after a RAM upgrade. |
| Cloud model API | The desktop's RTX 3060 runs a 35B MoE model locally, enough for capture, search, review and /ask. A cloud model stays for coding until a local one passes your gates | Open-weight models (Qwen, Llama, DeepSeek) through a hosted API, swapped in by changing the omp `modelRoles` alias |

The VPS and DuckDNS are services, not software we depend on. Any provider works, and nothing in the setup is tied to one.

## Phase 5: grow the knowledge base and improve the harness (ongoing)

After launch, the system improves through two loops: a weekly review of the vault and a monthly review of the harness. Each loop has its own gate.

**Weekly vault review (30 min, Sunday):**

**Update 2026-12-20 (D018):** the review reads `Unread`; nothing waits for approval.

- Read what is in `Unread`; revert an ingest commit if a run went wrong.
- Promote anything that recurred into a permanent note in `10-notes/`.
- Write one `70-lessons/` note if something about the system went wrong or felt slow.

**Monthly harness review (Harness², `methodology/03-harness2.md`):** the harness, not the model, is the variable. Review the eight editable parts (system prompt, guardrails, memory, skills, tool guidance, scripts, subagents, plugins) against the receipts. Each adopted change is a decision file with its evidence.

**Candidate epics after e01**, in the repo's recommended order of usefulness (`docs/08-recipe.md` §8.7):

| Epic | What it adds | Precondition |
| --- | --- | --- |
| `e02-judge` | Re-scoped by D018: there is no approval dataset now. A small model could check each ingest run ("does every new term have a definition?", "did links land on the right notes?") with thresholds in one `gates.json`. | A labelled set of good and bad ingest runs, built from runs I reverted |
| `e03-memory` | Re-scoped by D018: chats and term notes are now the vault's raw memory. What remains is an admission gate for durable facts about me and my projects, kept apart from what a single chat said. | The repo warns not to build memory before the admission funnel is measured over the journal |
| `e04-proactive` | Scheduled research cards in `40-resources/` and stale-note alerts (link suggestions are covered by ingest, D018) | e02 calibrated, budget headroom |

What stays fixed as it grows: agents never delete a note, never edit accepted decisions and never read `private/`, whatever their uptime. Every run is one commit I can revert, and the reverted runs are what calibrates a future judge.

## Security and cost guardrails

**Update 2026-12-20 (D018):** redaction runs before the archive and the vault; the archive repository is private; ingest never deletes and never edits `50-decisions/accepted/`.

An agent with a shell has your permissions, so the boundaries are written down before the first line of code. These come from `omp/07-security-cost.md` and the durable-teams failure table.

| Risk | Guardrail |
| --- | --- |
| A stranger messages the bot | Allowlist of one chat ID. Every other update is dropped and logged, never answered. |
| Prompt injection from a captured web page ("ignore your rules and…") | Captured content is data. The capture role has no shell and can write only to `00-inbox/`. Injection attempts are reported to me, not handled quietly. |
| The agent rewrites or deletes notes | Ingest writes in place, but never deletes and never edits `50-decisions/accepted/`; each run is one Git commit, so a bad run is reverted whole. The capture role still writes only to `00-inbox/` |
| Secrets leak into the vault, the archive or a session log | Keys live only in environment variables or the credential store. Raphael's redaction removes keys, tokens, passwords and e-mail addresses before a chat reaches the archive or the vault. The archive repository is private and never enters the vault repository |
| Private notes sent to a cloud model | Optional `private/` folder, excluded from every role's read scope and from the working directory |
| Runaway spend | `--max-cost` on every call (exit status 3 when hit), `--max-time` on every call, and a monthly budget per role |
| Crash loop or duplicate captures | Idempotency key (`update_id`), effect log, restart limit of 5 |
| Memory poisoning (a wrong "fact" read forever) | No automatic memory until e03. Lessons need evidence and supersede old ones with a pointer. |

The repo's rule that covers all of these: **durability does not grant authority.** The bot can receive, process, resume and notify. It cannot delete a note or change an accepted decision.

## Timeline, checklist and sources

*Chart: The bot runs unattended from week 6, after four one-week sprints (plan by week · phases, sprints and go-live)*

The plan assumes about 6–8 hours a week. Phases 1 and 2 run together in the first two weeks; each sprint after that is one week.

**First-week checklist:**

- [ ] Answer D1–D5 and write them as decision files
- [ ] Install Obsidian, omp and Python 3.10+; clone Machina Gygax
- [ ] Pass `omp_doctor.py` on the host machine
- [ ] Create the bot with @BotFather; record my chat ID
- [ ] Create the vault folders, templates and `AGENTS.md`
- [ ] Read `docs/01-system.md` and the Relay and Pocket examples
- [x] Create the `eden` repo with `EDEN_GUIDE.md`, `LICENSE` and `CREDITS.md`, export this doc to `docs/plan/eden-plan.md`, and run the guide's phase 0
- [ ] Hold the first `01-grilling` for `e01-gabriel/s01-capture`

**Sources** (all from the Machina Gygax repository, read on 10 Dec 2026; I read these files but did not run the repo's tools):

- [README.md](https://github.com/gummms/machina_gygax/blob/main/README.md): the five layers, four axioms, seven steps
- [docs/08-recipe.md](https://github.com/gummms/machina_gygax/blob/main/docs/08-recipe.md): project recipe and what to automate next
- [methodology/04-durable-teams.md](https://github.com/gummms/machina_gygax/blob/main/methodology/04-durable-teams.md): durable teammates and the four-store knowledge base
- [examples/relay/README.md](https://github.com/gummms/machina_gygax/blob/main/examples/relay/README.md): durable inbox, checkpoint and resume
- [examples/pocket/README.md](https://github.com/gummms/machina_gygax/blob/main/examples/pocket/README.md): light rigor for personal projects
- [omp/README.md](https://github.com/gummms/machina_gygax/blob/main/omp/README.md), [omp/05-programming.md](https://github.com/gummms/machina_gygax/blob/main/omp/05-programming.md), [omp/07-security-cost.md](https://github.com/gummms/machina_gygax/blob/main/omp/07-security-cost.md): harness, headless use, security
- [onboarding/README.md](https://github.com/gummms/machina_gygax/blob/main/onboarding/README.md), [learning/README.md](https://github.com/gummms/machina_gygax/blob/main/learning/README.md): setup kit and guided path
- [methodology/03-harness2.md](https://github.com/gummms/machina_gygax/blob/main/methodology/03-harness2.md): the harness-improvement loop
- [development/deploy/caddy-gateway/SKILL.md](https://github.com/gummms/machina_gygax/blob/main/development/deploy/caddy-gateway/SKILL.md): HTTPS gateway for Coolify

**Checked on the web on 10 Dec 2026:**

- [oh-my-pi on MacPorts](https://ports.macports.org/port/oh-my-pi/): omp version 19.1.1, MIT license
- [Coolify self-hosting docs](https://coolify.io/docs/start-with-self-hosted): 2 CPU cores and 2 GB RAM minimum
- [Coolify philosophy](https://coolify.io/philosophy): Apache license, no paywalled features
- [Pangolin licensing (DigitalOcean listing)](https://docs.digitalocean.com/products/marketplace/catalog/pangolin): AGPL-3 and the Fossorial Commercial license
- [Headscale README](https://pkg.go.dev/github.com/juanfont/headscale@v0.29.0-beta.2): Tailscale's Windows, macOS and iOS apps and its control server are closed
- [NetBird license announcement](https://netbird.io/knowledge-hub/netbird-agpl-announcement): clients BSD-3, server components AGPL-3.0
- [Forgejo imprint](https://forgejo.org/imprint/): GPL v3+
- [Templater plugin page](https://community.obsidian.md/plugins/templater-obsidian): AGPLv3
- [Debian trixie release info](https://www.debian.org/releases/trixie/index.en.html): 13.8 released 21 Nov 2026
- [CGNAT in Brazil (SSD Nodes)](https://www.ssdnodes.com/learn/lang/pt/leaving-cgnat-in-brazil-public-ip-or-ipv6): diagnosing CGNAT from the router's WAN address

* [Local LLMs on CPU (bestllmfor.com)](https://bestllmfor.com/guide/llm-local-cpu-sans-gpu/): memory bandwidth caps CPU tokens/s; below 5 tokens/s chat feels slow
* [Small LLMs on an Intel i5 without a GPU (DEV)](https://dev.to/ymir/how-i-tested-5-small-llms-on-a-weak-pc-intel-i5-no-gpu-and-found-a-winner-55cm): a 1.2B model at about 13 tokens/s
* [Small fast local models (LocalClaw)](https://localclaw.io/use-case/fast.html): IBM Granite 2B, Apache 2.0, strong at tool calling and structured output

- [RTX 3060 12GB LLM benchmarks (Hardware Corner)](https://www.hardware-corner.net/gpu-llm-benchmarks/rtx-3060-12gb/): Qwen3 8B at 42–55 tokens/s, Qwen3 14B at 23–31 tokens/s
- [Best GPU under $500 for local AI (ComputingForGeeks)](https://computingforgeeks.com/?p=196858): Qwen3 14B at 9,363 MiB and 35.1 tokens/s fully on the GPU
- [Qwen 35B-A3B on a 12GB GPU (SpecPicks)](https://specpicks.com/reviews/qwen-35b-a3b-12gb-gpu-local-llm-2026): 12–18 tokens/s on an RTX 3060 with 32 GB DDR4
- [Qwen3 MoE CPU expert offload (AI Weekly)](https://aiweekly.co/alerts/qwen3-moe-cpu-expert-offload-doubles-decode-speed-on-12gb-vram): tuning `--n-cpu-moe` raised speed from 17 to 34 tokens/s on 12 GB
- [Qwen3.6-35B-A3B GGUF (Hugging Face)](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF): Apache-2.0 license

**Other inputs:**

- theOffice, the owner's Claude Code workflow at `C:\src\me\theOffice`: `CLAUDE.md`, the five agent files, `build-loop.js` and `theOffice/research/test1_analysis.md` (read on 15 Dec 2026)
- `EDEN_GUIDE.md`, `LICENSE` and `CREDITS.md`: the Eden repo's starting files, written from this plan
