---
name: omp-session-forensics
description: Use when you need to reconstruct what an omp session actually did — models, tool calls, cost, failures, and the final answer — from the session JSONL rather than the chat summary.
---

# omp session forensics

Adapted from Machina Gygax, skills/omp-session-forensics/SKILL.md, CC BY 4.0. Changes: tool paths point to Mikael's copy; imported at commit 21b9591.

## Use when
- A run's result is disputed and you need the recorded evidence.
- You need the cost, token usage or model that produced a verdict.
- A subagent failed and you need its transcript, not the parent's summary.
- You are writing a handoff or a review and need exact commands and outputs.

## Read
1. The session file path: `~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<sessionId>.jsonl`.
2. The session header (`type: "session"`), then the entries.
3. The relevant `message` entries: `user`, `assistant`, `toolResult`, `bashExecution`.
4. The `model_usage` and `custom` entries for cost and replay state.
5. Subagent files in the session's artifact directory, when the parent delegates.

## Do
1. Prefer `python3 <eden>/mikael/tools/omp_session.py show <session> --messages 20` and `tail` over reading the raw file.
2. Report the header facts: cwd, title, session id, models observed, message counts, tool calls, duration.
3. For a disputed claim, quote the exact tool call and its result. Do not paraphrase a command.
4. Report cost and token usage only when the session records them; otherwise say `not recorded`.
5. If a session was truncated or moved to a sibling file, say so.

## Do not
- Treat the assistant's prose as evidence of a tool result.
- Assume `agent_end.messages` is the complete transcript; use the streamed messages.
- Read a session that another live process owns, or write to it.
- Include secrets, credentials or personal data in a report.
- Equate "the model said it ran" with "the command ran".

## Output
```text
session: <id> · <title>
cwd: <path>
models: <list>
turns: <n> · tool calls: <n> · duration: <n>
cost: <usd or "not recorded">
evidence:
  - <tool call> -> <observed result>
failures: <list or none>
```
