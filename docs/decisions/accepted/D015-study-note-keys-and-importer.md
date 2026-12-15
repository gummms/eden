# D015 — Optional study-note keys in C1, and a generic vault importer

- **Date:** 2026-12-15
- **Origin:** Owner handoff, `research/HANDOFF_2026-12-15.md` §4
- **Status:** accepted (the folder is the status)

## Context
Owners arrive with existing vaults whose navigation, tags, dates and sources were typed by hand into every note.
Raphael should turn that scaffolding into frontmatter and generated maps, without knowing any one vault.

## Decision
- [contracts/vault.schema.json](../../../contracts/vault.schema.json) gains optional keys: `up` (wikilink to the
  parent topic map), `order` (position among siblings), `sources` (wikilinks to source files), `articles`
  (law article numbers). `source` also accepts `import`.
- `eden raphael import --from <vault> --to <staging> --map <mapping.toml>` converts that scaffolding. It never
  edits the source vault and writes an import report.
- Inside `10-notes/`, one level of topic folders is allowed; deeper hierarchy uses `up:`.
- Imported notes get `human_check: pending`. The importer is a tool the owner runs, not an agent; the owner
  approves a batch at the gate, and only then marks it approved.

## Non-goals
- Any vault-specific mapping or real import. Those live in the owner's private vault repository.

## Consequences
- Templates `study-note` and `topic-map` join Raphael's set.
- The importer is tested only on a synthetic sample vault in `raphael/tests/`.

## Supersedes / superseded by
Extends C1 (vault schema) to 0.2.0.
