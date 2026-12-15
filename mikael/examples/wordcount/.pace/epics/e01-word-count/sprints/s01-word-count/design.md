# Design annex — s01-word-count

Annex to `03-spec.md` § For 15-design. Covers the desktop window only (criteria 10 to 15); the CLI has no
design surface. Tokens are in `DESIGN.md` at the project root and are cited by name here.

**Method note.** `PRODUCT.md` and `DESIGN.md` did not exist, and the intent and impeccable toolkits are not
installed. This annex is prose-only: no skill output, no wireframe tool, no screenshots. Sources are
`03-spec.md`, `01-grilling.md` decision 7 ("pick a file or paste text and show the count") and the role's
quality floor. `DESIGN.md` was written in this pass.

## 1. What triggers a count

| Input | Trigger | Counts |
| --- | --- | --- |
| File | choosing a file in the picker (no extra click) | the file's contents |
| Text | the **Count text** button, or Ctrl+Enter anywhere in the window | the text area's contents only |

- The file and the text are separate inputs. Choosing a file does not put its contents in the text area, and
  **Count text** never counts the file. Reason: criterion 11 shows the count right after choosing; criterion 12
  needs a trigger for pasted text; one input per trigger leaves nothing ambiguous. [doc: 03-spec 11 to 13]
- No live count while typing (03-spec § Out of scope).
- Editing the text area returns the result region to the idle hint (state S1), so a shown count never
  describes text that has since changed. The file label is kept.
- Cancelling the file picker changes nothing.

## 2. Layout

One column, top to bottom, inside window padding `space-3`. Gap between rows: `space-2`.

| Row | Content | Width | Height |
| --- | --- | --- | --- |
| A. File | **Open file…** button (secondary), then `space-1`, then the file label (`small`, `text-muted`) | button natural; label fills the rest | natural |
| B. Text label | "Or paste text" (`small`, `text`) | 100 % | natural |
| C. Text area | multi-line, plain text, word wrap on, vertical scroll bar when needed, spell check off, border `border-width` `border`, radius `radius`, inner padding `space-1`, font `body` | 100 % | stretches to fill all spare height; minimum 4.5 rem (72 DIP, 54 pt), three lines of `body` |
| D. Action | **Count text** button (primary), right-aligned | natural | natural |
| E. Result | count line (`count`, `text`) and source line (`small`, `text-muted`); or the error (two lines, `body` and `small`, both `error`) | 100 % | fixed minimum 4.5 rem (72 DIP, 54 pt) so the layout never jumps between states |

Only row C stretches. A toolkit without `%` uses "fill horizontally" for 100 % widths and "fill remaining
space" for row C.

Buttons: padding `space-1` vertical, `space-2` horizontal, radius `radius`, font `body`.
- Primary (**Count text**): fill `accent`, text `on-accent`.
- Secondary (**Open file…**): fill `bg`, text `text`, border `border-width` `border`.
- Both: focus ring `focus-ring` when focused from the keyboard; never removed.

Window:

| Property | Value |
| --- | --- |
| Title | `Word Count` |
| Default size | 35 × 26.25 rem = 560 × 420 DIP = 420 × 315 pt |
| Minimum size | 22.5 × 24.5 rem = 360 × 392 DIP = 270 × 294 pt |
| Resizable | yes; only row C grows or shrinks |
| Background | `bg` |

## 3. States

S1 is the launch state. Arrows are the only transitions.

| # | State | File label (row A) | Result region (row E) | Next |
| --- | --- | --- | --- | --- |
| S1 | Idle | `No file chosen`, or the last file name | `Open a file or paste text, then count.` (`small`, `text-muted`) | pick → S2 or S5; Count → S3 or S4 |
| S2 | File counted | file name, e.g. `a.txt` | count line `3 words`; source line `in a.txt` | edit text → S1; pick → S2 or S5; Count → S3 or S4 |
| S3 | Text counted | unchanged | count line `4 words`; source line `in pasted text` | edit text → S1; pick → S2 or S5 |
| S4 | Empty or whitespace-only text counted | unchanged | count line `0 words`; source line `in pasted text`; no error styling | same as S3 |
| S5 | File cannot be read | the chosen file name | line 1 `Can't read "a.txt".`; line 2 `The file may be missing, locked, or not open to your account. Choose another file.`; no number shown | edit text → S1; pick → S2 or S5; Count → S3 or S4 |

Copy rules:
- Count line: the number, a space, then `word` when the number is 1, otherwise `words` (`0 words`, `1 word`,
  `12345 words`). Digits only, no thousands separator, so the window shows the same digits as the CLI
  (criterion 14).
- File names in the label, source line and error are the base name only (`a.txt`). The file label shows the
  full path as its tooltip. A name too long for the label is cut in the middle with `…`.
- The error line 1 starts with `Can't read`, so the state is clear without colour.
- A file `00-lead`'s reader rejects as not text uses S5 with the same copy.

File picker: title `Open a text file`; filters `Text files (*.txt)` (default) and `All files (*.*)`.

## 4. Keyboard and assistive technology

| Need | Value |
| --- | --- |
| Tab order | **Open file…** → text area → **Count text** |
| Tab inside the text area | moves focus to the next control; it does not insert a tab character |
| Shortcuts | Ctrl+O opens the file picker; Ctrl+Enter counts the text |
| Accessible names | `Open file`, `Text to count`, `Count text`; row E is named `Result` |
| Announcements | row E is a polite live region (UI Automation `LiveSetting` = Polite, or the toolkit's equivalent): its new text is read after every S2 to S5 change |
| Focus after an action | stays on the control that triggered it |

## 5. Fit and behaviour checks for "Done when"

Each check is a person's action or a UI test step, at 100 % Windows display scaling unless stated.

1. Window at its minimum size (360 × 392 DIP): rows A to E are all visible without scrolling the window, and
   row C is at least 72 DIP tall.
2. Window at its minimum size, file named `a-very-long-file-name-used-to-test-truncation-in-the-label.txt`
   chosen: the label shows `…` in the middle, **Open file…** is not clipped, and the tooltip shows the full path.
3. Window at its minimum size, a file holding 1000000 words (`a ` repeated) chosen: the count line
   `1000000 words` fits on one line without clipping.
4. Window at default size, display scaling 200 %: check 1 holds, and every text is legible without clipping.
5. Window resized from minimum to 1200 × 900 DIP: only row C grows; rows A, B, D and E keep their heights.
6. Keyboard only, from launch: Tab reaches **Open file…**, the text area and **Count text** in that order, each
   with a visible 2 px `accent` ring or caret; Ctrl+Enter with `one two three four` in the text area shows
   `4 words` / `in pasted text`.
7. Narrator on: after Count with `one two` in the text area, Narrator reads `2 words in pasted text` without
   the focus moving.
8. Windows high-contrast theme on: every control, the count and the error text use system colours and stay
   visible.
9. Each state S1 to S5 shows exactly the copy in § 3, character for character, including `1 word` (singular)
   for a one-word text.

## Decisions taken

1. A file pick counts at once; **Count text** counts only the text area (§ 1).
2. Editing the text returns the result to idle instead of keeping a stale count (§ 1, S1).
3. One light theme from `DESIGN.md`, system UI font, no motion.
4. Count shown as plain digits plus `word`/`words`, matching the CLI's digits (criterion 14).
5. Unreadable file: two-line error with the file name, no number, window stays open (criterion 15).

## Owner decisions

1. Theme: (a) one light theme, high-contrast mode respected. Approved by the owner with gate 03, 2026-12-15.
2. Minimum height raised from 300 to 368 DIP (23 rem): rows A to E need about 360 DIP. Owner, gate 04, 2026-12-15 (00-lead's decision 1a, "at least 23 rem").
   Built and measured in round 3: Tk's classic button is 8 px taller than its values, so rows A to E request 375 px at 100 % and 388 DIP at 200 %. Minimum set to 392 DIP (24.5 rem) under the same decision.
3. Python and tkinter accepted with no accessible names and no live region (§ 4, fit check 7 not reachable in Tk 9.0); the CLI is the accessible path to the same count. Owner, gate 04, 2026-12-15 (decision 2a, D002).
4. Values Tk cannot render (radius, focus-ring offset, line heights, the "Make text bigger" setting) take the mapping in `docs/ARCHITECTURE.md`. Owner, gate 04, 2026-12-15 (decision 3a).
