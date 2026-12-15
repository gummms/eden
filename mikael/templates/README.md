# Mikael templates

Adapted from Machina Gygax, `templates/`, CC BY 4.0 (Machina Gygax contributors), commit `21b9591`. Changes:
`PROCESS.md` links the grammar at the pinned upstream commit; `AGENTS.md` points to `mikael status`. All other
templates are unchanged. `mikael setup` fills them; the attribution sits here instead of in each file so that it
is not copied into every project.

| Template | Becomes |
| --- | --- |
| `AGENTS.md` | the project's routing file |
| `PROCESS.md` | `docs/PROCESS.md` |
| `epic.md`, `sprint.md` | `.pace/epics/eNN-slug/README.md`, `.../sprints/sNN-slug/CONTEXT.md` |
| `step-*.md` | the seven step cards |
| `decision.md` | `docs/decisions/_proposed/DNNN-slug.md` |
| `agent-role.md` | a new role's `method.md`, when a project adds one beyond `mikael/roles/` |
| `gates.json` | `.pace/gate/gates.json` at high rigor |
| `handoff.md` | `.pace/handovers/YYYY-MM-DD-subject.md` |
