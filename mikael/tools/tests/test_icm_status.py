# Adapted from Machina Gygax tools/tests/test_icm_status.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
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

import icm_status  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_tree(root: Path, sprint_status="in-progress", step3_status="open", step3_human="pending") -> None:
    epic = root / ".pace" / "epics" / "e01-demo"
    sprint = epic / "sprints" / "s01-demo"
    write(epic / "README.md", "---\nepic: e01-demo\ntitle: Demo\nstate: in-progress\n---\n# e01\n")
    write(epic / "01-grilling.md", "---\nstep: 01-grilling\nepic: e01-demo\nstatus: done\nhuman_check: done\n---\n# 01\n")
    write(epic / "02-domain.md", "---\nstep: 02-domain\nepic: e01-demo\nstatus: done\nhuman_check: done\n---\n# 02\n")
    write(sprint / "CONTEXT.md", f"---\nsprint: s01-demo\ntitle: Demo\nepic: e01-demo\nstatus: {sprint_status}\ncondition: -\nblocked_by: -\n---\n# s01\n")
    write(sprint / "03-spec.md", f"---\nstep: 03-spec\nsprint: s01-demo\nstatus: {step3_status}\nhuman_check: {step3_human}\n---\n# 03\n")
    for name, status in [("04-tickets", "open"), ("05-implementation", "open"), ("06-review", "open"), ("07-handoff", "open")]:
        write(sprint / f"{name}.md", f"---\nstep: {name}\nsprint: s01-demo\nstatus: {status}\nhuman_check: pending\n---\n# {name}\n")


class IcmStatusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = icm_status.main(["--root", str(self.root), *args])
        return code, buf.getvalue()

    def test_valid_tree_and_position(self):
        make_tree(self.root)
        code, out = self.run_tool("validate")
        self.assertEqual(code, 0)
        self.assertIn("clean", out)
        code, out = self.run_tool("next", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["epic"], "e01-demo")
        self.assertEqual(payload["sprint"], "s01-demo")
        self.assertEqual(payload["step"], "03")

    def test_done_without_human_check_fails(self):
        make_tree(self.root, step3_status="done", step3_human="pending")
        code, out = self.run_tool("validate")
        self.assertEqual(code, 1)
        self.assertIn("requires human_check", out)

    def test_closed_sprint_with_unfinished_step_fails(self):
        make_tree(self.root, sprint_status="closed")
        code, out = self.run_tool("validate")
        self.assertEqual(code, 1)
        self.assertIn("closed sprint has unfinished steps", out)

    def test_all_delivered_is_a_human_act(self):
        make_tree(self.root)
        (self.root / ".pace" / "epics" / "e01-demo" / "README.md").write_text(
            "---\nepic: e01-demo\ntitle: Demo\nstate: delivered\n---\n# e01\n",
            encoding="utf-8",
        )
        code, out = self.run_tool("next", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertTrue(payload["human_act"])

    def test_empty_tree(self):
        code, out = self.run_tool("next", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertFalse(payload["human_act"])
        self.assertIn("no epics", payload["note"])


if __name__ == "__main__":
    unittest.main()
