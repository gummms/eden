# Adapted from Machina Gygax tools/tests/test_omp_session.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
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

import omp_session  # noqa: E402

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "session.jsonl"


class SessionToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.sessions = Path(self.tmp.name) / "sessions"
        self.sessions.mkdir()
        self.session = self.sessions / "2026-11-01T10-00-00-000Z_01a1test-0000-7000-8000-000000000001.jsonl"
        self.session.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = omp_session.main(["--sessions-dir", str(self.sessions), *args])
        return code, buf.getvalue()

    def test_list_json(self):
        code, out = self.run_tool(["list", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(len(payload), 1)
        self.assertEqual(payload[0]["title"], "Fixture session")

    def test_show_json(self):
        code, out = self.run_tool(["show", "01a1test", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["messages"], 4)
        self.assertEqual(payload["summary"]["tool_calls"][0]["name"], "read")
        self.assertEqual(payload["messages"][-1]["text"], "The docs index lists the system, process and lessons.")

    def test_tail(self):
        code, out = self.run_tool(["tail", "01a1test", "--n", "2"])
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 3)  # header + 2 entries

    def test_last(self):
        code, out = self.run_tool(["last", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["id"], "01a1test-0000-7000-8000-000000000001")

    def test_export_copy(self):
        out_dir = Path(self.tmp.name) / "export"
        code, out = self.run_tool(["export", "01a1test", "--out", str(out_dir)])
        self.assertEqual(code, 0)
        copied = out_dir / self.session.name
        self.assertTrue(copied.is_file())
        self.assertEqual(copied.read_text(encoding="utf-8"), self.session.read_text(encoding="utf-8"))

    def test_missing(self):
        code, _ = self.run_tool(["show", "does-not-exist"])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
