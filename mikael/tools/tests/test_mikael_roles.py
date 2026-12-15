"""Both adapters render the same roles; installed rosters lint clean and their lesson links resolve."""

import re
import tempfile
import unittest
from pathlib import Path

import mikael_roles
import mikael_setup
import omp_agents


def parts(text: str) -> tuple[dict, str]:
    _, head, body = text.split("---\n", 2)
    data = dict(line.split(":", 1) for line in head.splitlines() if ":" in line and not line.startswith(" "))
    return data, body.split("\n## Harness notes")[0]


class RolesTest(unittest.TestCase):
    def test_same_roles_on_both_harnesses(self) -> None:
        roles = mikael_roles.all_roles()
        self.assertEqual(roles, ["00-lead", "10-discovery", "15-design", "42-implementation", "60-review"])
        for role in roles:
            with self.subTest(role=role):
                cc, cc_body = parts(mikael_roles.render(role, "claude-code"))
                omp, omp_body = parts(mikael_roles.render(role, "omp"))
                self.assertEqual(cc_body, omp_body)
                self.assertEqual((cc["name"], cc["description"]), (omp["name"], omp["description"]))
                self.assertIn("model", cc)
                self.assertNotIn("model", omp)
                self.assertNotIn("model_role", omp)

    def test_installed_rosters_lint_clean_and_links_resolve(self) -> None:
        for harness in mikael_roles.HARNESSES:
            with self.subTest(harness=harness), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                mikael_setup.scaffold(root, "Web Thing", "standard", "web", "the owner", harness)
                agents = omp_agents.discover(root)
                self.assertEqual(len(agents), 5)
                for agent in agents:
                    self.assertEqual([f for f in omp_agents.lint(agent) if f["severity"] == "finding"], [])
                    for link in re.findall(r"\]\(([^)]+\.md)\)", agent["body"]):
                        self.assertTrue((agent["path"].parent / link).is_file(), f"{agent['source']}: {link}")
                self.assertTrue((root / "scripts/check-ui.mjs").is_file())
                extra = root / (".claude/workflows/build-loop.js" if harness == "claude-code" else ".omp/config.yml")
                self.assertTrue(extra.is_file())

    def test_roster_follows_rigor_and_delivery(self) -> None:
        self.assertEqual(mikael_setup.roster("light", "cli"), ["00-lead", "42-implementation", "60-review"])
        self.assertEqual(len(mikael_setup.roster("standard", "web")), 5)
        self.assertNotIn("15-design", mikael_setup.roster("high", "data"))


if __name__ == "__main__":
    unittest.main()
