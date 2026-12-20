# D012 — Eden's Python code is managed with uv

- **Date:** 2026-12-15
- **Origin:** Owner answer to EDEN_GUIDE.md §10 question 5 (first version), 2026-12-15
- **Status:** accepted (the folder is the status)

## Decision
Where Eden uses Python (Mikael's imported Machina Gygax tools, per [D009](D009-languages-by-part.md)), it is run
and tested with `uv`. The tools themselves stay standard-library only, so users without uv can run them with
plain `python3`.

## Supersedes / superseded by
None.

Copied to Mikael on 2026-12-20; Mikael's copy is the live one (D017).
