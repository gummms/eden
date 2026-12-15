# C5 Method tree

Stub 0.1.0. Owner: Mikael.

A project built with Mikael carries a `.pace/` tree. Folder = status, frontmatter = state; status is derived by
code (`icm_status`), never typed into a table.

| Part | Holds |
| --- | --- |
| `.pace/` steps | `01-grilling` to `07-handoff`, one owner gate per step |
| `gates.json` | Deterministic gate definitions checked by `icm_gate` |
| Role cards | One per role: a portable `method.md` plus harness bindings |
| Receipts | One per gate run, with the owner's decision beside it |

The exact layout is fixed in phase 2 from Machina Gygax's grammar.
