"""mikael_setup scaffolds a valid tree at every rigor level and never overwrites."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent


def run(tool: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOLS / tool), *args], capture_output=True, text=True,
                          encoding="utf-8")


class MikaelSetupTest(unittest.TestCase):
    def scaffold(self, rigor: str) -> Path:
        root = Path(self.tmp.name) / rigor
        out = run("mikael_setup.py", str(root), "--name", "Sample Bot", "--rigor", rigor, "--delivery", "cli")
        self.assertEqual(out.returncode, 0, out.stderr)
        return root

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_each_rigor_validates_and_gates_block_only_on_blanks(self) -> None:
        sprint = ".pace/epics/e01-sample-bot/sprints/s01-sample-bot"
        for rigor in ("light", "standard", "high"):
            with self.subTest(rigor=rigor):
                root = self.scaffold(rigor)
                status = run("icm_status.py", "--root", str(root), "validate")
                self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
                gate = run("icm_gate.py", "--root", str(root), "--step", "03", "--json")
                findings = json.loads(gate.stdout)["findings"]
                self.assertTrue(findings, "a blank spec must not pass its gate")
                self.assertTrue(all("placeholder" in f["message"] or "missing" in f["message"]
                                    or "criteri" in f["message"] or "target" in f["message"] for f in findings),
                                findings)
                na = (root / sprint / "04-tickets.md").read_text(encoding="utf-8")
                self.assertEqual("> Light rigor:" in na, rigor == "light")
                self.assertIn("status: open", na)
                self.assertEqual((root / ".pace/gate/gates.json").exists(), rigor == "high")
                process = (root / "docs/PROCESS.md").read_text(encoding="utf-8")
                self.assertIn(f"| Rigor | {rigor} |", process)
                self.assertIn("a command with a real input and its exit code", process)

    def test_refuses_non_empty_target(self) -> None:
        root = self.scaffold("light")
        again = run("mikael_setup.py", str(root), "--name", "x", "--rigor", "light")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("not empty", again.stderr)


if __name__ == "__main__":
    unittest.main()
