# Adapted from Machina Gygax tools/tests/test_icm_gate.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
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

import icm_gate  # noqa: E402


CLEAN_SPEC = """---
step: 03-spec
sprint: s01-demo
status: open
human_check: pending
---

# 03 — Spec

## Implementation target
- Root: `app/`
- Runtime: `python3`
- Persistence: `sqlite`
- Toolchain: `python3 -m unittest`
- Forbidden fallbacks: none
- Verification: `python3 -m unittest`

## Acceptance criteria
1. Health returns 200. Proof: `python3 app/smoke.py` → 200.
2. Create returns 201. Proof: `python3 app/smoke.py` → 201.

## Out of scope
- none
"""

BAD_SPEC = CLEAN_SPEC.replace("2. Create returns 201. Proof: `python3 app/smoke.py` → 201.", "2. It looks good.")

CLEAN_TICKETS = """---
step: 04-tickets
sprint: s01-demo
status: open
human_check: pending
---

# 04 — Tickets

## s01-t01 — health

- **Owner:** 42
- **Covers:** 1
- **Done when:** health returns 200
- **Blocked by:** —
- **Files:**
  - `app/server.py`

## s01-t02 — create

- **Owner:** 42
- **Covers:** 2
- **Done when:** create returns 201
- **Blocked by:** s01-t01
- **Files:**
  - `app/store.py`
"""

DUP_TICKETS = CLEAN_TICKETS.replace(
    "  - `app/store.py`",
    "  - `app/store.py`\n  - `app/server.py`",
)

CLEAN_IMPL = """---
step: 05-implementation
sprint: s01-demo
status: review
human_check: pending
---

# 05 — Implementation

## Evidence
| Criterion | Command or action | Observed result | Date |
| --- | --- | --- | --- |
| 1 | `python3 app/smoke.py` | 200 | 2026-11-10 |
| 2 | `python3 -m unittest` | 12 passed | 2026-11-10 |
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class IcmGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.sprint = self.root / ".pace" / "epics" / "e01-demo" / "sprints" / "s01-demo"
        write(self.sprint / "03-spec.md", CLEAN_SPEC)
        write(self.sprint / "04-tickets.md", CLEAN_TICKETS)
        write(self.sprint / "05-implementation.md", CLEAN_IMPL)

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = icm_gate.main(["--root", str(self.root), *args])
        return code, buf.getvalue()

    def test_clean_spec(self):
        code, out = self.run_tool("--step", "03", "--json")
        self.assertEqual(code, 0, out)
        payload = json.loads(out)
        self.assertEqual(payload["verdict"], "no_findings")

    def test_bad_criterion(self):
        write(self.sprint / "03-spec.md", BAD_SPEC)
        code, out = self.run_tool("--step", "03", "--json")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual(payload["verdict"], "findings")
        self.assertTrue(any("criterion 2" in f["message"] for f in payload["findings"]))

    def test_tickets_cover_and_one_writer(self):
        code, out = self.run_tool("--step", "04", "--json")
        self.assertEqual(code, 0, out)
        write(self.sprint / "04-tickets.md", DUP_TICKETS)
        code, out = self.run_tool("--step", "04", "--json")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("owned by" in f["message"] for f in payload["findings"]))

    def test_implementation_evidence(self):
        code, out = self.run_tool("--step", "05", "--json")
        self.assertEqual(code, 0, out)
        write(self.sprint / "05-implementation.md", CLEAN_IMPL.replace("| 2 | `python3 -m unittest` | 12 passed | 2026-11-10 |", ""))
        code, out = self.run_tool("--step", "05", "--json")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertTrue(any("criterion 2" in f["message"] for f in payload["findings"]))

    def test_one_evidence_row_may_prove_several_criteria(self):
        rows = [line for line in CLEAN_IMPL.splitlines() if line.startswith("| 1 |") or line.startswith("| 2 |")]
        merged = CLEAN_IMPL.replace(rows[0] + "\n", "").replace(rows[1], rows[1].replace("| 2 |", "| 1, 2 (both) |", 1))
        write(self.sprint / "05-implementation.md", merged)
        code, out = self.run_tool("--step", "05", "--json")
        self.assertEqual(code, 0, out)

    def test_receipt_write_is_idempotent(self):
        code, out = self.run_tool("--step", "03", "--write", "--json")
        self.assertEqual(code, 0, out)
        payload = json.loads(out)
        receipt_file = self.sprint / "receipts.jsonl"
        self.assertTrue(receipt_file.is_file())
        lines = receipt_file.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 1)
        code, out = self.run_tool("--step", "03", "--write", "--json")
        self.assertEqual(code, 0)
        lines = receipt_file.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 1)

    def test_blocked_is_not_written(self):
        (self.sprint / "03-spec.md").unlink()
        code, out = self.run_tool("--step", "04", "--write", "--json")
        # 04 still exists, but without a spec the tickets check is blocked.
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual(payload["verdict"], "blocked")
        self.assertFalse((self.sprint / "receipts.jsonl").exists())

    def test_not_applicable_is_skipped(self):
        write(self.sprint / "06-review.md", "---\nstep: 06-review\nsprint: s01-demo\nstatus: not-applicable\nhuman_check: done\n---\n# 06\n\nNot applicable: one owner.\n")
        code, out = self.run_tool("--step", "06", "--json")
        self.assertEqual(code, 0, out)
        payload = json.loads(out)
        self.assertEqual(payload["verdict"], "no_findings")
        self.assertTrue(payload["skipped"])


if __name__ == "__main__":
    unittest.main()
