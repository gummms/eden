# Adapted from Machina Gygax tools/tests/test_common.py (MIT, Copyright (c) 2026 Machina Gygax contributors; full notice in mikael/LICENSE-machina-gygax.md). Changes: none; imported at commit 21b9591.
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import omp_common as common  # noqa: E402


class FrontmatterTests(unittest.TestCase):
    def test_parses_scalars_and_inline_lists(self):
        text = "---\nname: test\ntools: [read, grep]\nblocking: true\ncount: 3\n---\n# Body\n"
        data, body = common.parse_frontmatter(text)
        self.assertEqual(data["name"], "test")
        self.assertEqual(data["tools"], ["read", "grep"])
        self.assertIs(data["blocking"], True)
        self.assertEqual(data["count"], 3)
        self.assertIn("# Body", body)

    def test_no_frontmatter(self):
        data, body = common.parse_frontmatter("# Body\n")
        self.assertEqual(data, {})
        self.assertEqual(body, "# Body\n")

    def test_section(self):
        text = "# Title\n\n## Do not\n- a\n- b\n\n## Next\n- c\n"
        self.assertEqual(common.get_section(text, "Do not"), "- a\n- b")
        self.assertTrue(common.has_section(text, "Next"))
        self.assertFalse(common.has_section(text, "Missing"))


class JsonlTests(unittest.TestCase):
    def test_skips_bad_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.jsonl"
            path.write_text('{"a":1}\nnot json\n{"b":2}\n', encoding="utf-8")
            self.assertEqual(common.read_jsonl(path), [{"a": 1}, {"b": 2}])

    def test_append_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.jsonl"
            common.append_jsonl(path, {"a": 1})
            common.append_jsonl(path, {"b": 2})
            self.assertEqual([x["a"] if "a" in x else x["b"] for x in common.read_jsonl(path)], [1, 2])


class SessionTests(unittest.TestCase):
    def test_summary(self):
        fixture = Path(__file__).resolve().parent / "fixtures" / "session.jsonl"
        header, entries = common.read_session(fixture)
        self.assertIsNotNone(header)
        self.assertEqual(header["id"], "01a1test-0000-7000-8000-000000000001")
        summary = common.summarize_session(header, entries)
        self.assertEqual(summary["messages"], 4)
        self.assertEqual(summary["tool_calls"][0]["name"], "read")
        self.assertEqual(summary["usage"]["totalTokens"], 250)
        self.assertAlmostEqual(summary["usage"]["cost"], 0.003)
        self.assertEqual(summary["models"], ["test/model"])

    def test_resolve_by_id_prefix(self):
        fixture = Path(__file__).resolve().parent / "fixtures" / "session.jsonl"
        with tempfile.TemporaryDirectory() as tmp:
            sessions = Path(tmp) / "sessions"
            sessions.mkdir()
            target = sessions / "2026-11-01T10-00-00-000Z_01a1test-0000-7000-8000-000000000001.jsonl"
            target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
            resolved = common.resolve_session("01a1test", sessions)
            self.assertEqual(resolved, target)


class TableTests(unittest.TestCase):
    def test_table(self):
        table = common.format_table(["a", "bb"], [["1", "2"]])
        self.assertIn("a", table)
        self.assertIn("bb", table)
        self.assertIn("1", table)


if __name__ == "__main__":
    unittest.main()
