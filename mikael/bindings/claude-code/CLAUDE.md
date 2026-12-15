# Claude Code entry

Read [AGENTS.md](AGENTS.md) and [docs/PROCESS.md](docs/PROCESS.md) first. The main session routes work between
the roles in `.claude/agents/` and never does a role's job itself.

## Routing

- Start with `mikael next`. It names the step; the step's owner role does the work.
- **One task, one fresh agent.** Never send a finished agent a new task with SendMessage. SendMessage is only for
  answering a running agent's question.
- **Short spawn prompts.** Name the task and the files to read. Never pass on a decision the agent owns.
- Step 05 runs as the saved workflow: when the owner approves `04-tickets`, end your reply with
  "Next: type `/build-loop`." Spawn `00-lead`, `42-implementation` or `60-review` by hand only when the owner
  asks to watch each round.
- Never use intent's own agents; their roles are fused into this roster.

## Session hygiene (for the owner)

- When a sprint closes, `/rename` the session, then `/clear`. All state is on disk.
- `/usage` shows each agent's share of the tokens.
- Never type the `/graphify` slash command: it rebuilds with an LLM. Refresh with `! graphify update .`.

# Compact instructions

Keep: the current epic, sprint and step, open owner decisions, and the next action. Drop: agent reports
already acted on, and file contents (they are on disk).
