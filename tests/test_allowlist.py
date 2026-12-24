#!/usr/bin/env python3
"""Each allowlist guard in scripts/ci_check.py reports a skill that is not in ALLOWED_SKILLS."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import ci_check


class TestAllowlist(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def assert_guard(self, check, allowed, unlisted):
        errors = []
        check(allowed, errors)
        self.assertEqual(errors, [])
        check(unlisted, errors)
        self.assertIn("third-party-skill", " ".join(errors))

    def test_skills_folder(self):
        for folder, names in (("good", ["atomic-commits"]), ("bad", ["atomic-commits", "third-party-skill"])):
            for name in names:
                (self.root / folder / name).mkdir(parents=True)
        self.assert_guard(ci_check.check_allowlist_skills, str(self.root / "good"), str(self.root / "bad"))

    def test_integrity_manifest(self):
        paths = []
        for name in ("atomic-commits", "third-party-skill"):
            path = self.root / f"{name}.json"
            path.write_text(json.dumps({f"skills/{name}/SKILL.md": "abc123"}), encoding="utf-8")
            paths.append(str(path))
        self.assert_guard(ci_check.check_allowlist_integrity, *paths)

    def test_npm_pack_output(self):
        outputs = [
            json.dumps([{"files": [{"path": f"skills/{name}/SKILL.md"}]}]) for name in ("atomic-commits", "third-party-skill")
        ]
        self.assert_guard(ci_check.check_allowlist_pack_output, *outputs)


if __name__ == "__main__":
    unittest.main()
