#!/usr/bin/env python3
"""Tests for ensure_check_script.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "scaffold-app" / "scripts" / "ensure_check_script.py"


class TestEnsureCheckScript(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.package = self.root / "package.json"

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(self.root), *args], capture_output=True, text=True
        )

    def write_scripts(self, **scripts):
        self.package.write_text(json.dumps({"name": "app", "scripts": scripts}), encoding="utf-8")

    def check_script(self):
        return json.loads(self.package.read_text(encoding="utf-8"))["scripts"].get("check")

    def test_chains_existing_scripts_in_order(self):
        self.write_scripts(build="vite build", lint="eslint .", test="vitest")
        res = self.run_script()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.check_script(), "npm run lint && npm run test && npm run build")
        self.assertNotIn("NOTE", res.stdout)

    def test_missing_script_is_reported(self):
        self.write_scripts(test="vitest")
        res = self.run_script("--pm", "pnpm")
        self.assertEqual(self.check_script(), "pnpm run test")
        self.assertIn("not chained because the script is missing: lint, build", res.stdout)

    def test_package_manager_from_profile(self):
        self.write_scripts(test="vitest")
        profile = self.root / "profile.yaml"
        profile.write_text("stack:\n  package_manager: yarn\n", encoding="utf-8")
        self.run_script("--profile", str(profile))
        self.assertEqual(self.check_script(), "yarn run test")

    def test_unreadable_profile_falls_back_to_npm(self):
        self.write_scripts(test="vitest")
        self.run_script("--profile", str(self.root / "absent.yaml"))
        self.assertEqual(self.check_script(), "npm run test")

    def test_existing_check_needs_force(self):
        self.write_scripts(test="vitest", check="make check")
        self.assertIn("KEPT", self.run_script().stdout)
        self.assertEqual(self.check_script(), "make check")
        self.run_script("--force")
        self.assertEqual(self.check_script(), "npm run test")

    def test_dry_run_writes_nothing(self):
        self.write_scripts(test="vitest")
        before = self.package.read_bytes()
        self.assertIn("DRY RUN would set scripts.check = npm run test", self.run_script("--dry-run").stdout)
        self.assertEqual(self.package.read_bytes(), before)

    def test_errors(self):
        res = self.run_script()
        self.assertEqual(res.returncode, 1)
        self.assertIn("No package.json found", res.stderr)
        self.write_scripts(dev="vite")
        res = self.run_script()
        self.assertEqual(res.returncode, 1)
        self.assertIn("None of lint, test or build exist", res.stderr)


if __name__ == "__main__":
    unittest.main()
