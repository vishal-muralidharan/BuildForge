#!/usr/bin/env python3
"""Tests for check_legal_placeholders.py."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "legal-and-settings-pages" / "scripts" / "check_legal_placeholders.py"


class TestLegalPlaceholders(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, rel_path, text):
        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def check(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root), *args], capture_output=True, text=True
        )

    def test_clean_project(self):
        self.write("src/Privacy.jsx", "<h1>Privacy</h1>\n<p>Done.</p>\n")
        res = self.check("--strict")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("0 unresolved marker(s) in 0 file(s)", res.stdout)

    def test_markers_are_listed_with_their_section(self):
        self.write("src/Terms.jsx", "<p>[TODO: owner]</p>\n<h2 id=\"x\">Contact</h2>\n<p>[CONFIRM: email] [TODO: phone]</p>\n")
        self.write("docs/privacy.md", "## Cookies\n\n[TODO: list]\n")
        self.write("node_modules/x/a.md", "[TODO: ignored]\n")
        self.write("src/Terms.test.jsx", "[TODO: ignored]\n")

        res = self.check()
        self.assertEqual(res.returncode, 0, res.stderr)
        for line in (
            "src/Terms.jsx", "[(no heading above)] [TODO: owner]", "[Contact] [CONFIRM: email]",
            "[Contact] [TODO: phone]", "docs/privacy.md", "[Cookies] [TODO: list]",
            "4 unresolved marker(s) in 2 file(s)",
        ):
            self.assertIn(line, res.stdout)
        self.assertNotIn("ignored", res.stdout)
        self.assertEqual(self.check("--strict").returncode, 1)

    def test_config_values(self):
        self.write(".agents/legal-config.yaml", "company:\n  name: TODO\n  city: Oslo\ncontacts:\n  - CONFIRM with owner\n")
        res = self.check("--strict")
        self.assertEqual(res.returncode, 1)
        self.assertIn("[company.name] TODO", res.stdout)
        self.assertIn("[contacts[0]] CONFIRM with owner", res.stdout)
        self.assertIn("2 unresolved marker(s) in 1 file(s)", res.stdout)


if __name__ == "__main__":
    unittest.main()
