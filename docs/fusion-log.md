# Fusion log

Every import from Machina Gygax or theOffice gets one line here: source, commit or date, files, what changed.
Credits for each source live in [CREDITS.md](../CREDITS.md).

## Reference clones

| Source | Local path | Commit or date | Notes |
| --- | --- | --- | --- |
| Machina Gygax | `C:\src\me\machina_gygax` | `21b95911c4ffad3dfa378ec646f1698c33145b37` (2026-11-27, "Add the Coolify HTTPS gateway deploy kit") | Cloned 2026-12-15, read-only reference. Never edited from Eden |
| theOffice | `C:\src\me\theOffice` | Version of 2026-12-15 | Not a Git checkout. The guide's original path `C:\src\me\claude` was wrong; corrected in EDEN_GUIDE.md. Never edited from Eden |

## Imports

| Date | Source | Commit or date | Files in Eden | Files at source | What changed |
| --- | --- | --- | --- | --- | --- |
| 2026-12-15 | Machina Gygax | `21b9591` | `docs/decisions/**/D*.md` (structure only) | `templates/decision.md` | Section layout reused for decision records; text is Eden's own |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/tools/{icm_status,icm_gate,omp_common,omp_doctor,omp_run,omp_session,omp_agents}.py`, `mikael/tools/tests/` | `tools/` (same names), `tools/tests/` | Attribution header added; code unchanged. `omp_learn.py` and its test left out (the learning path stays upstream) |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/tools/mikael_setup.py` | `onboarding/generate_reference.py` (`write_project_scaffold`) | Rewritten to fill the templates, follow the rigor matrix and record the delivery type; the reference-document generator was not imported |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/templates/` | `templates/` | `PROCESS.md` links the grammar at the pinned commit; `AGENTS.md` points to `mikael status`. Attribution in `mikael/templates/README.md`, not per file, so it is not copied into user projects |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/skills/` | `skills/` | Attribution line under each title; tool paths point to Mikael's copy |
| 2026-12-15 | Machina Gygax | `21b9591` | `mikael/LICENSE-machina-gygax.md` | `LICENSE` | Unchanged copy, kept for the MIT notice |
