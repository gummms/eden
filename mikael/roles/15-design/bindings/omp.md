---
model_role: slow
tools: ["read", "grep", "glob", "bash", "write", "edit", "web_search"]
spawns: []
blocking: true
---

Toolkit skills load with `read skill://<name>` (intent's skills by name, e.g. `skill://journey`; `skill://impeccable`); follow `skill://design-workflow`. Needs at least 32K context. Install as in `mikael/README.md`. Code graph: the `graphify` CLI through bash, as the `tooling` skill says.
