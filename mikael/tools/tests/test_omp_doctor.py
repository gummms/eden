# Adapted from Machina Gygax tools/tests/test_omp_doctor.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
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

import omp_doctor  # noqa: E402


class DoctorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.project = self.root / "project"
        (self.home / ".omp" / "agent").mkdir(parents=True)
        (self.home / ".omp" / "agent" / "sessions").mkdir(parents=True)
        (self.home / ".omp" / "agent" / "config.yml").write_text(
            "modelRoles:\n  default: test/model\n  task: '@smol'\n", encoding="utf-8"
        )
        (self.project / ".omp").mkdir(parents=True)
        (self.project / ".omp" / "config.yml").write_text("modelRoles:\n  default: '@default'\n", encoding="utf-8")
        (self.project / "AGENTS.md").write_text("# AGENTS\n", encoding="utf-8")
        (self.project / ".pace").mkdir()
        self.fake = self.root / "fake_omp.py"
        self.fake.write_text(
            (Path(__file__).resolve().parent / "fixtures" / "fake_omp.py").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.fake.chmod(self.fake.stat().st_mode | stat.S_IXUSR)

    def tearDown(self):
        self.tmp.cleanup()

    def test_json(self):
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"OMP_BIN": str(self.fake), "HOME": str(self.home)}), \
             contextlib.redirect_stdout(buf):
            code = omp_doctor.main(["--project", str(self.project), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertTrue(payload["ok"])
        names = {item["name"] for item in payload["checks"]}
        self.assertIn("model_roles", names)
        self.assertIn("icm_tree", names)

    def test_missing_omp_is_failure(self):
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"OMP_BIN": "", "HOME": str(self.home)}), \
             contextlib.redirect_stdout(buf):
            # Empty OMP_BIN causes find_omp to fall back to PATH; hide omp by using an empty PATH.
            with mock.patch.dict(os.environ, {"PATH": str(self.root)}):
                code = omp_doctor.main(["--project", str(self.project), "--json"])
        self.assertEqual(code, 1)
        payload = json.loads(buf.getvalue())
        self.assertFalse(payload["ok"])


if __name__ == "__main__":
    unittest.main()
