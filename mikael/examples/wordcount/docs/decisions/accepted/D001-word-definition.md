# D001 — A word is a maximal run of non-whitespace characters, as in `wc -w`

- **Date:** 2026-12-15
- **Origin:** owner, 2026-12-15, answer to grilling question 3 (`.pace/epics/e01-word-count/01-grilling.md` decision 6); glossary entry "Word" in `02-domain.md`
- **Status:** accepted by the owner at gate 07, 2026-12-15 (the folder is the status)

## Context
The CLI and the GUI must report the same number for the same text (`03-spec` criterion 14). Without one
written rule, each entry point could split text its own way, and punctuation, dashes or non-breaking spaces
would give different counts.

## Options considered
1. **Runs of non-whitespace, as in `wc -w`** — simple, predictable, matches a tool people know; counts `--` and
   `!` as words.
2. **Letters-and-digits tokens** — closer to a reader's idea of a word; needs rules for apostrophes, hyphens and
   scripts without spaces.
3. **Language-aware segmentation** — best for prose in many languages; needs a dictionary or ICU, a new
   dependency.

## Decision
A word is a maximal run of non-whitespace characters, where whitespace is every character Python's
`str.isspace()` accepts, and punctuation stays part of the word.

## Non-goals
- Line, character or frequency counts.
- Stripping punctuation, joining hyphenated words, or any language rule.
- Guessing a text's encoding beyond the reader rule in `docs/ARCHITECTURE.md`.

## Consequences
- Easier: one function serves the CLI and the GUI, so they cannot disagree.
- Harder: `hello, world -- !` counts 4, which a reader may find surprising.
- Unicode whitespace (no-break space, ideographic space) separates words, so a count can differ from a
  `wc -w` run in the C locale on such text.
- Forbidden: a second counting function anywhere in the program.

## Supersedes / superseded by
None.
