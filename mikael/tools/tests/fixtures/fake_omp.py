#!/usr/bin/env python3
# Adapted from Machina Gygax tools/tests/fixtures/fake_omp.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
"""A fake omp executable for tests. It emits a small JSONL stream."""
import json
import sys

if "--version" in sys.argv:
    print("omp/9.9.9-test")
    raise SystemExit(0)

print(json.dumps({"type": "session", "version": 3, "id": "fake-session", "cwd": "."}))
print(json.dumps({"type": "agent_start"}))
print(json.dumps({"type": "turn_start"}))
print(json.dumps({"type": "message_end", "message": {"role": "user", "content": [{"type": "text", "text": "hi"}]}}))
print(json.dumps({"type": "message_end", "message": {
    "role": "assistant",
    "content": [
        {"type": "text", "text": "final answer"},
        {"type": "toolCall", "id": "c1", "name": "read", "arguments": {"path": "README.md"}},
    ],
    "provider": "fake",
    "model": "fake/model",
    "usage": {"input": 10, "output": 2, "totalTokens": 12, "cost": {"total": 0.0001}},
}}))
print(json.dumps({"type": "message_end", "message": {
    "role": "toolResult", "toolCallId": "c1", "toolName": "read",
    "content": [{"type": "text", "text": "# README"}], "isError": False,
}}))
print(json.dumps({"type": "turn_end", "message": {"role": "assistant"}, "toolResults": []}))
print(json.dumps({"type": "agent_end", "messages": [], "isTerminal": True, "yielded": True}))
raise SystemExit(0)
