# DESIGN — Word Count

The design system for the Word Count desktop window. Minimal: one window, one theme. Written by `15-design`
on 2026-12-15 without `PRODUCT.md`, intent or impeccable (none installed); values come from the owner's brief
(`01-grilling.md` decision 7) and the quality floor in `.claude/agents/15-design.md`.

## Units

The GUI toolkit is not chosen yet (`00-lead`). Every size is given in `rem` with its fixed equivalents, so it
maps to any toolkit.

| Unit | Equals | Use when the toolkit |
| --- | --- | --- |
| 1 rem | 16 px at 100 % display scaling = 16 DIP = 12 pt | supports `rem` (web-based toolkits) |
| DIP | device-independent pixel; scales with Windows display scaling | sizes in DIP or logical pixels |
| pt | 1/72 inch; 12 pt = 1 rem | sizes only in points |

Use `px` (DIP) only for borders and focus rings. A toolkit that cannot express `%` uses its "fill" or
"stretch" layout instead; the annex says which element stretches.

## Colour

One light theme. Contrast ratios are against `bg` (WCAG 2.2: text at least 4.5:1, borders and focus rings
at least 3:1). Ratios computed with the WCAG relative-luminance formula.

| Token | Hex | Use | Contrast on `bg` |
| --- | --- | --- | --- |
| `bg` | `#FFFFFF` | window and text area background | |
| `text` | `#1F2328` | body text, count | 15.8:1 |
| `text-muted` | `#57606A` | hint, file name, source line, placeholder | 6.4:1 |
| `border` | `#6E7781` | text area border, secondary button border | 4.5:1 |
| `accent` | `#0B5CAD` | primary button fill, focus ring | 6.7:1 |
| `on-accent` | `#FFFFFF` | text on `accent` | 6.7:1 on `accent` |
| `error` | `#B42318` | error text | 6.6:1 |

When Windows high-contrast mode is on, the toolkit's system colours replace every token above.

## Type

| Token | Font | Size | Weight | Line height |
| --- | --- | --- | --- | --- |
| `body` | system UI font (Segoe UI on Windows) | 1 rem / 16 DIP / 12 pt | regular | 1.5 |
| `small` | system UI font | 0.875 rem / 14 DIP / 10.5 pt | regular | 1.4 |
| `count` | system UI font, tabular figures where available | 1.5 rem / 24 DIP / 18 pt | semibold | 1.25 |

Sizes follow the Windows text-size setting where the toolkit supports it.

## Spacing and shape

| Token | rem | DIP | pt |
| --- | --- | --- | --- |
| `space-1` | 0.5 | 8 | 6 |
| `space-2` | 1 | 16 | 12 |
| `space-3` | 1.5 | 24 | 18 |
| `radius` | 0.25 | 4 | 3 |
| `border-width` | | 1 px | |
| `focus-ring` | | 2 px `accent`, offset 2 px | |

## Motion

None. No animation or transition anywhere, so reduced-motion settings need no special case.
