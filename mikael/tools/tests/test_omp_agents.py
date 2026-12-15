# Adapted from Machina Gygax tools/tests/test_omp_agents.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import omp_agents  # noqa: E402

ROLE = """---
name: 42-implementation-backend
description: Implements one backend slice with executed evidence.
tools: ["read", "grep", "glob", "bash", "edit", "write"]
spawns: []
blocking: true
---

# 42 — backend

## Position
Reports to the coordinator.

## Owns
- `app/server.py`
- `app/store.py`

## Do
- Implement the ticket.

## Do not
- Write outside the owned files.
- Commit or push.

## Return format
status: ok | blocked
files: [paths]
evidence: [command + result]
"""


class AgentToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.agents = self.root / ".pace" / "agents"
        self.agents.mkdir(parents=True)
        (self.agents / "42-implementation-backend.md").write_text(ROLE, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = omp_agents.main(["--root", str(self.root), *args])
        return code, buf.getvalue()

    def test_list(self):
        code, out = self.run_tool("list", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload[0]["name"], "42-implementation-backend")
        self.assertEqual(payload[0]["tools"][0], "read")

    def test_check_clean(self):
        code, out = self.run_tool("check", "--json")
        self.assertEqual(code, 0, out)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])

    def test_model_in_role(self):
        role = ROLE.replace("blocking: true", "blocking: true\nmodel: anthropic/claude-opus-5-5")
        (self.agents / "42-implementation-backend.md").write_text(role, encoding="utf-8")
        code, out = self.run_tool("check", "--json")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("model in the role" in f["message"] for f in payload["findings"]))

    def test_missing_prohibitions(self):
        role = ROLE.replace("## Do not\n- Write outside the owned files.\n- Commit or push.\n", "")
        (self.agents / "42-implementation-backend.md").write_text(role, encoding="utf-8")
        code, out = self.run_tool("check", "--json")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("Prohibitions" in f["message"] or "Do not" in f["message"] for f in payload["findings"]))

    def test_brief(self):
        code, out = self.run_tool("brief", "42-implementation-backend")
        self.assertEqual(code, 0)
        self.assertIn("app/server.py", out)
        self.assertIn("Write outside the owned files", out)
        self.assertIn("status: ok | blocked", out)


if __name__ == "__main__":
    unittest.main()
