---
model_role: slow
tools: ["read", "grep", "glob", "bash", "write", "edit", "task", "todo", "web_search"]
spawns: ["10-discovery", "15-design", "42-implementation", "60-review"]
blocking: false
---

This role runs the build loop itself: one `task` call per round step, a fresh subagent each time, at most 4 rounds. Code graph: the `graphify` CLI through bash, as the `tooling` skill says. Toolkit skills: read `skill://design-workflow` before running one; load an intent or impeccable skill with `read skill://<name>`.
