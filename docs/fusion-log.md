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
| 2026-12-20 | Eden | `9d0ec26` | — | `mikael/` | Moved to [github.com/gummms/mikael](https://github.com/gummms/mikael) at Eden commit `9d0ec26` (D017), with its imports; Mikael's `docs/fusion-log.md` holds those rows now |
