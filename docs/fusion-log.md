# Fusion log

Every import from Machina Gygax or theOffice gets one line here: source, commit or date, files, what changed.
Credits for each source live in [CREDITS.md](../CREDITS.md).

## Reference clones

| Source | Local path | Commit or date | Notes |
| --- | --- | --- | --- |
| Machina Gygax | `C:\src\me\machina_gygax` | `21b95911c4ffad3dfa378ec646f1698c33145b37` (2026-11-27, "Add the Coolify HTTPS gateway deploy kit") | Cloned 2026-12-15, read-only reference. Never edited from Eden |
| theOffice | `C:\src\me\theOffice` | `646702f1b6dfb0f29cc379c82ffcbc40a5a1cf2650698d667e598d0156f2e070` (2026-12-15, "check-ui: px units, image size checks, multi-page runs") | A Git checkout by the 2c import (it was not one when first read). The guide's original path `C:\src\me\claude` was wrong; corrected in EDEN_GUIDE.md. Never edited from Eden |

## Imports

| Date | Source | Commit or date | Files in Eden | Files at source | What changed |
| --- | --- | --- | --- | --- | --- |
| 2026-12-15 | Machina Gygax | `21b9591` | `docs/decisions/**/D*.md` (structure only) | `templates/decision.md` | Section layout reused for decision records; text is Eden's own |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/tools/{icm_status,icm_gate,omp_common,omp_doctor,omp_run,omp_session,omp_agents}.py`, `mikael/tools/tests/` | `tools/` (same names), `tools/tests/` | Attribution header added; code unchanged. `omp_learn.py` and its test left out (the learning path stays upstream) |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/tools/mikael_setup.py` | `onboarding/generate_reference.py` (`write_project_scaffold`) | Rewritten to fill the templates, follow the rigor matrix and record the delivery type; the reference-document generator was not imported |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/templates/` | `templates/` | `PROCESS.md` links the grammar at the pinned commit; `AGENTS.md` points to `mikael status`. Attribution in `mikael/templates/README.md`, not per file, so it is not copied into user projects |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/skills/` | `skills/` | Attribution line under each title; tool paths point to Mikael's copy |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/LICENSE-machina-gygax.md` | `LICENSE` | Unchanged copy, kept for the MIT notice |
| 2026-12-15 | theOffice | `646702f` | `mikael/roles/{00-lead,10-discovery,15-design,42-implementation,60-review}/` | `.claude/agents/{planner,answer,designer,coder,debugger}.md` | Each agent split into `method.md` (Machina Gygax role shape: position, owns, do, do not, toolkit, evidence, return format) and `bindings/{claude-code,omp}.md`. Paths follow the `.pace/` steps; models, tools, the Skill tool, graphify and `check-ui.mjs` moved out of the method text; test anecdotes replaced by lesson links |
| 2026-12-15 | theOffice | `646702f` | `mikael/bindings/claude-code/build-loop.js` | `.claude/workflows/build-loop.js` | Mikael role names; tickets in `04-tickets`; `done` replaces `shipped`; models filled from the bindings at install. On omp the lead runs the same loop with `task` |
| 2026-12-15 | theOffice | `646702f` | `mikael/bindings/claude-code/CLAUDE.md` | `CLAUDE.md` | Routing and session hygiene kept; the squad table and loop steps replaced by pointers to `AGENTS.md`, `docs/PROCESS.md` and `mikael next` |
| 2026-12-15 | theOffice | `646702f` | `mikael/skills/{tooling,writing,design-workflow}/` | `.claude/skills/{tooling,writing,design-workflow}/` | Role ids instead of agent names; `.pace/` paths; invocation for both harnesses; owner-specific reading mode removed. `content-and-motion` not imported (an empty per-project template) |
| 2026-12-15 | theOffice | `646702f` | `mikael/verifiers/check-ui.mjs` | `.claude/scripts/check-ui.mjs` | Usage path and one comment; copied into a project at `scripts/check-ui.mjs` for web delivery |
| 2026-12-15 | theOffice | `646702f` | `mikael/lessons/L01`–`L09` | `theOffice/research/test1_analysis.md`, `test1_findings.md`, `baseline.md` | Rewritten as Raphael lesson notes with the numbers kept; private paths and project names removed. Research scripts not imported |
| 2026-12-15 | theOffice | `646702f` | `mikael/tools/mikael_setup.py`, `mikael_roles.py` | `office-setup.sh` | Its jobs (copy the roster, `.graphifyignore`, tool checks, `PRODUCT.md` hint) folded into `mikael setup`; never overwrites instead of reporting differences |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/tools/omp_agents.py` | `tools/omp_agents.py` | A Claude Code model alias in `.claude/agents/` is not a finding |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/tools/icm_gate.py` | `tools/icm_gate.py` | An evidence row may list several criteria (`11, 12`); test added |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/templates/sprint.md` | `templates/sprint.md` | Status column removed from the steps table (status lives in each step's frontmatter) |
| 2026-12-15 | Eden | — | `mikael/install` | — | Writes a wrapper instead of `ln -s` (Git Bash copies; lesson L12); not an import |
