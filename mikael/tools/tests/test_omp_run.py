# Adapted from Machina Gygax tools/tests/test_omp_run.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
from __future__ import annotations

import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import omp_run  # noqa: E402


class OmpRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.fake = self.root / "fake_omp.py"
        self.fake.write_text(
            (Path(__file__).resolve().parent / "fixtures" / "fake_omp.py").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.fake.chmod(self.fake.stat().st_mode | stat.S_IXUSR)

    def tearDown(self):
        self.tmp.cleanup()

    def test_json_result(self):
        out = self.root / "receipt.json"
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"OMP_BIN": str(self.fake)}), contextlib.redirect_stdout(buf):
            code = omp_run.main([
                "--json", "--cwd", str(self.root), "--out", str(out), "hello",
            ])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["text"], "final answer")
        self.assertEqual(payload["tool_calls"][0]["name"], "read")
        self.assertEqual(payload["usage"]["totalTokens"], 12)
        self.assertTrue(out.is_file())
        receipt = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(receipt["type"], "omp_run")
        self.assertEqual(receipt["exit_code"], 0)

    def test_dry_run_does_not_invoke(self):
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"OMP_BIN": str(self.fake)}), contextlib.redirect_stdout(buf):
            code = omp_run.main(["--dry-run", "hello"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertIn("command", payload)
        self.assertIn("-p", payload["command"])

    def test_no_prompt(self):
        with mock.patch.dict(os.environ, {"OMP_BIN": str(self.fake)}):
            with mock.patch("sys.stdin.isatty", return_value=True):
                code = omp_run.main([])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
