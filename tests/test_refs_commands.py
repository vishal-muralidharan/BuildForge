#!/usr/bin/env python3
"""Tests for the refs.py commands that fetch, install, update, remove, restore and migrate references.

The sources are local git repositories in temp folders. No test uses the network.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
REFS_PY = REPO_ROOT / "skills" / "extend-pipeline" / "scripts" / "refs.py"
SKILL = "---\nname: helper\ndescription: A helper skill.\n---\n\n# Helper\n\nRead the docs first.\n"


class RefsCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name, "project")
        self.source = Path(tmp.name, "source")
        self.skill = self.source / "helper"
        self.skill.mkdir(parents=True)
        self.root.mkdir()
        self.vendor = self.root / ".agents" / "vendor" / "helper"
        self.git("init", "-q", "-b", "main")
        self.first = self.commit("SKILL.md", SKILL)
        self.url = self.source.as_uri()

    def git(self, *args):
        cmd = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args]
        return subprocess.run(cmd, cwd=self.source, capture_output=True, text=True, check=True).stdout.strip()

    def commit(self, name, text):
        (self.skill / name).write_text(text, encoding="utf-8", newline="\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"add {name}")
        return self.git("rev-parse", "HEAD")

    def refs(self, *args, code=0, answer=None):
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        res = subprocess.run([sys.executable, str(REFS_PY), *args], cwd=self.root, capture_output=True, text=True, input=answer, env=env)
        self.assertEqual(res.returncode, code, f"{args}\n{res.stdout}{res.stderr}")
        return res.stdout + res.stderr

    def add(self, *extra, code=0, name="helper", url=None):
        return self.refs(
            "add", "--name", name, "--source", url or self.url, "--subpath", "helper", "--category", "security",
            "--purpose", "Test", "--used-by", "audit", "--approved", *extra, code=code,
        )

    def entry(self):
        data = yaml.safe_load((self.root / ".agents" / "references.yaml").read_text(encoding="utf-8"))
        return data["references"][0] if data["references"] else None

    def lock(self):
        return json.loads((self.root / ".agents" / "references.lock.json").read_text(encoding="utf-8"))


class TestFetchAndAdd(RefsCase):
    def test_fetch_from_git_at_a_commit(self):
        self.commit("later.md", "Later\n")
        out = self.root / "inspect"
        self.assertIn(self.first, self.refs("fetch", self.url, "--ref", self.first, "--out", str(out)))
        self.assertTrue((out / "helper" / "SKILL.md").is_file())
        self.assertFalse((out / "helper" / "later.md").exists())

    def test_fetch_errors(self):
        out = str(self.root / "inspect")
        self.assertIn("does not exist", self.refs("fetch", self.url, "--subpath", "absent", "--out", out, code=1))
        missing = (self.source.parent / "absent").as_uri()
        self.assertIn("Fetch failed", self.refs("fetch", missing, "--out", out + "2", code=1))

    def test_add_pins_the_commit(self):
        self.add("--paths", "src/**", "--keywords", "login")
        self.assertEqual(self.entry()["pinned_commit"], self.first)
        self.assertEqual(self.lock()["helper"]["commit"], self.first)
        self.assertEqual((self.vendor / "SKILL.md").read_text(encoding="utf-8"), SKILL)
        listing = self.refs("list")
        self.assertRegex(listing, r"helper\s+security\s+installed\s+advisory")
        self.assertIn("SKILL.md (mode: advisory", self.refs("due", "--stage", "audit", "--keywords", "Login"))
        self.assertEqual(self.refs("due", "--stage", "audit", "--keywords", "colors"), "")

    def test_add_refuses_bad_input(self):
        args = ["add", "--name", "helper", "--source", self.url, "--purpose", "x"]
        good = ["--category", "security", "--used-by", "audit"]
        for extra, message in (
            (good, "requires explicit user approval"),
            ([*good, "--approved", "--name", "Bad_Name"], "must be kebab-case"),
            (["--category", "nope", "--used-by", "audit", "--approved"], "Category 'nope'"),
            (["--category", "security", "--used-by", "nope", "--approved"], "must contain valid stages"),
            ([*good, "--approved", "--mode", "nope"], "Mode 'nope'"),
            ([*good, "--approved", "--activation", "nope"], "Activation 'nope'"),
            ([*good, "--approved", "--subpath", "absent"], "does not exist or is not a directory"),
        ):
            with self.subTest(message):
                self.assertIn(message, self.refs(*args, *extra, code=1))
        self.assertFalse(self.vendor.exists())

    def test_add_refuses_an_existing_name_or_folder(self):
        self.add()
        self.assertIn("already exists", self.add(code=1))
        (self.root / ".agents" / "vendor" / "other").mkdir()
        self.assertIn("Target installation folder", self.add(name="other", code=1))
        self.assertIn("Collision detected", self.add("--activation", "native", name="other", code=1))


class TestUpdate(RefsCase):
    def test_preview_changes_nothing_and_approval_installs(self):
        self.add()
        second = self.commit("extra.md", "Extra\n")
        preview = self.refs("update", "helper")
        self.assertIn("Changes: 1 added, 0 removed, 0 changed.", preview)
        self.assertIn("+ extra.md", preview)
        self.assertFalse((self.vendor / "extra.md").exists())
        self.assertEqual(self.entry()["pinned_commit"], self.first)

        self.refs("update", "helper", "--approved")
        self.assertTrue((self.vendor / "extra.md").is_file())
        self.assertEqual(self.entry()["pinned_commit"], second)
        self.assertEqual(self.lock()["helper"]["commit"], second)
        self.assertIn("Verify ok", self.refs("verify"))

    def test_changed_and_removed_files_are_listed(self):
        self.commit("old.md", "Old\n")
        self.add()
        self.git("rm", "-q", "helper/old.md")
        self.commit("SKILL.md", SKILL + "More.\n")
        preview = self.refs("update", "helper")
        self.assertIn("- old.md", preview)
        self.assertIn("* SKILL.md", preview)

    def test_errors(self):
        self.assertIn("not found", self.refs("update", "helper", code=1))
        self.add()
        self.source.rename(self.source.with_name("moved"))
        self.assertIn("Error fetching update", self.refs("update", "helper", "--approved", code=1))
        self.assertTrue((self.vendor / "SKILL.md").is_file(), "a failed update must keep the installed files")


class TestRemove(RefsCase):
    def test_remove_asks_first(self):
        self.assertIn("not found", self.refs("remove", "helper", code=1))
        self.add()
        self.assertIn("Removal cancelled", self.refs("remove", "helper", answer="no\n"))
        self.assertTrue(self.vendor.is_dir())
        self.refs("remove", "helper", answer="yes\n")
        self.assertFalse(self.vendor.exists())
        self.assertIsNone(self.entry())
        self.assertNotIn("helper", self.lock())


class TestRestore(RefsCase):
    def test_restore_uses_the_pinned_commit(self):
        self.add()
        self.commit("SKILL.md", SKILL + "Changed upstream.\n")
        (self.vendor / "SKILL.md").write_text("broken\n", encoding="utf-8")
        self.assertIn("modified file: SKILL.md", self.refs("verify", code=1))
        self.assertIn("restored and verified", self.refs("restore"))
        self.assertEqual((self.vendor / "SKILL.md").read_text(encoding="utf-8"), SKILL)

    def test_failed_clone_keeps_the_files(self):
        self.add()
        self.source.rename(self.source.with_name("moved"))
        self.assertIn("Restore failed cloning", self.refs("restore", code=1))
        self.assertTrue((self.vendor / "SKILL.md").is_file())


class TestMigrate(RefsCase):
    def migrate(self, profile, code=0):
        path = self.root / ".agents" / "project-profile.yaml"
        path.parent.mkdir(exist_ok=True)
        path.write_text(yaml.safe_dump(profile), encoding="utf-8")
        return self.refs("migrate", code=code)

    def test_migrate(self):
        self.assertIn("Project profile not found", self.refs("migrate", code=1))
        self.assertIn("No external_references", self.migrate({"project": {"name": "x"}}))
        profile = {"external_references": [{"name": "helper", "repo": self.url, "purpose": "Test", "used_by": ["verify"]}, {"purpose": "no name"}]}
        self.assertIn("Migrated 1 reference(s)", self.migrate(profile))
        entry = self.entry()
        self.assertEqual((entry["source"]["url"], entry["used_by"]), (self.url, ["verify"]))
        self.assertEqual((entry["status"], entry["approved"]), ("declared", False))
        self.assertIn("Migrated 0 reference(s)", self.migrate(profile))
        self.assertIn("No installed references found", self.refs("verify"))


if __name__ == "__main__":
    unittest.main()
