---
model: opus
effort: high
tools: Read, Grep, Glob, Bash, Write, Edit, WebFetch, WebSearch
skills:
  - tooling
  - writing
---

Claude Code subagents cannot spawn subagents. The build loop runs as the `build-loop` workflow from the main session (`.claude/workflows/build-loop.js`); inside it, this role plans and folds one round at a time. Code graph: the `graphify` CLI through bash, as the `tooling` skill says. Toolkit skills: read `.claude/skills/design-workflow/SKILL.md` before running one; it says how to load an intent or impeccable skill without the Skill tool.
