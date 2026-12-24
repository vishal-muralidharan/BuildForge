#!/usr/bin/env python3
"""Tests for check selection, parallel runs and the workflow check in scripts/ci_check.py."""
import contextlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import ci_check


def run_main(*argv):
    """Run ci_check.main and return its exit code, stdout and stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            ci_check.main(list(argv))
        except SystemExit as exc:
            return exc.code, out.getvalue(), err.getvalue()
    return None, out.getvalue(), err.getvalue()


def crash(repo_root, errors):
    raise RuntimeError("boom")


class TestCiCheckSelection(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def record(name, error=None):
            def check(repo_root, errors):
                self.calls.append(name)
                if error:
                    errors.append(error)
            return check

        structure = {"one": record("one"), "two": record("two", "two is broken")}
        tests = {"three": record("three"), "four": record("four", "four is broken"), "five": crash}
        for name, table in (("STRUCTURE_CHECKS", structure), ("TEST_CHECKS", tests)):
            patcher = mock.patch.object(ci_check, name, table)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_only_runs_the_named_checks(self):
        code, _, _ = run_main("--only", "one,three")
        self.assertEqual(code, 0)
        self.assertEqual(sorted(self.calls), ["one", "three"])

    def test_structure_and_fast_run_no_tests(self):
        for flag in ("--structure", "--fast"):
            self.calls.clear()
            code, _, _ = run_main(flag)
            self.assertEqual(code, 1)
            self.assertEqual(self.calls, ["one", "two"])

    def test_full_run_reports_every_failure_and_crash(self):
        for jobs in ("1", "4"):
            self.calls.clear()
            code, out, _ = run_main("--jobs", jobs)
            self.assertEqual(code, 1)
            self.assertEqual(sorted(self.calls), ["four", "one", "three", "two"])
            self.assertIn("failed with 3 error(s)", out)
            positions = [out.index(s) for s in ("- two is broken", "- four is broken", "RuntimeError: boom")]
            self.assertEqual(positions, sorted(positions))

    def test_unknown_or_empty_name_is_an_error(self):
        for value in ("one,nope", ","):
            code, _, err = run_main("--only", value)
            self.assertEqual(code, 2)
            self.assertIn("unknown check in --only", err)
        self.assertEqual(self.calls, [])


class TestTestFiles(unittest.TestCase):
    """Every tests/test_*.py file has a check, and a failure shows the file name and its output."""

    def test_every_test_file_has_a_check(self):
        for path in (REPO_ROOT / "tests").glob("test_*.py"):
            self.assertIn(path.stem.replace("_", "-"), ci_check.TEST_CHECKS)
        self.assertEqual(set(ci_check.STRUCTURE_CHECKS) & set(ci_check.TEST_CHECKS), set())

    def test_failure_shows_the_file_and_its_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "tests").mkdir()
            (Path(tmp) / "tests" / "test_vet.py").write_text("print('some output')\nraise SystemExit('some error')\n", encoding="utf-8")
            errors = []
            ci_check.TEST_CHECKS["test-vet"](tmp, errors)
        self.assertEqual(len(errors), 1)
        for text in ("tests/test_vet.py failed", "some output", "some error"):
            self.assertIn(text, errors[0])

    def test_pycache_test_does_not_start_itself(self):
        errors = []
        with mock.patch.dict("os.environ", {"_BF_PYCACHE_TESTING": "1"}):
            ci_check.TEST_CHECKS["test-pycache-tolerance"]("/absent", errors)
        self.assertEqual(errors, [])


class TestWorkflowFiles(unittest.TestCase):
    """check_feature_delivery_workflows covers every file in references/workflows/."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.skills = Path(self.tmp.name) / "skills"
        self.skill = self.skills / "feature-delivery"
        shutil.copytree(REPO_ROOT / "skills" / "feature-delivery", self.skill)

    def errors(self):
        errors = []
        ci_check.check_feature_delivery_workflows(str(self.skills), errors)
        return errors

    def replace(self, rel_path, old, new):
        path = self.skill / rel_path
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_current_files_pass(self):
        self.assertEqual(self.errors(), [])

    def test_missing_link(self):
        self.replace("SKILL.md", "references/workflows/incident-to-rule.md", "nowhere")
        self.assertRegex(" ".join(self.errors()), "not linked: .*incident-to-rule.md")

    def test_missing_section(self):
        self.replace("references/workflows/incident-to-rule.md", "## Stop conditions", "## Other")
        self.assertRegex(" ".join(self.errors()), "incident-to-rule.md' missing required section 'Stop conditions'")

    def test_missing_file(self):
        (self.skill / "references" / "workflows" / "branch-mode.md").unlink()
        self.assertRegex(" ".join(self.errors()), "branch-mode.md' is linked .* but does not exist")


class TestNoNestedFullRun(unittest.TestCase):
    def test_no_test_starts_a_full_run(self):
        """A test that starts ci_check.py must pass --only, --structure or --fast."""
        pattern = re.compile(r"\[\s*sys\.executable,[^\[\]]*(?:ci_script|\"ci_check\.py\")[^\[\]]*\]")
        found = 0
        for path in sorted((REPO_ROOT / "tests").glob("test_*.py")):
            for call in pattern.findall(path.read_text(encoding="utf-8")):
                found += 1
                self.assertRegex(call, r"--(?:only|structure|fast)", f"{path.name} starts a full ci_check.py run")
        self.assertGreaterEqual(found, 2, "the pattern no longer finds the known calls")


if __name__ == "__main__":
    unittest.main()
