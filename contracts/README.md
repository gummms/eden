# Contracts

The only shared code in Eden. Modules meet here and nowhere else. Each contract is versioned; a breaking change
bumps its major version and is recorded in [docs/decisions/](../docs/decisions/).

| Contract | Version | Owner | File | Used by |
| --- | --- | --- | --- | --- |
| C1 Vault | 0.3.0 (D015 study-note keys; D018 chat and term notes, `aliases`, no `links`) | Raphael | [vault.schema.json](vault.schema.json) | Gabriel, Mikael |
| C2 Inbox | 0.2.1 (D018: agents write in place, Git is the undo; the ingest list; distilled captures move to `90-archive/inbox/`) | Raphael | [c2-inbox.md](c2-inbox.md) | Gabriel (reads the ingest list), Mikael |
| C3 Model endpoint | 0.2.0 (stub; `EDEN_C3_<ALIAS>` maps an alias to a model) | Uriel | [c3-model-endpoint.md](c3-model-endpoint.md) | Gabriel, Mikael |
| C4 Deployable service | 0.1.0 (stub) | Uriel | [c4-deployable-service.md](c4-deployable-service.md) | Gabriel |
| C5 Method tree | 0.1.0 (stub) | Mikael (external, D017) | [c5-method-tree.md](c5-method-tree.md): a pointer to Mikael's spec at the pinned tag | Any project built with Mikael, including Gabriel |

Stubs hold the shape from [EDEN_GUIDE.md](../EDEN_GUIDE.md) §4 and the plan. The owning module's phase turns each
into a tested 1.0.0.
