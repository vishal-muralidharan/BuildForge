#!/usr/bin/env python3
"""Evaluation grader for Build Forge scenarios.

Usage:
    python3 scripts/grade.py <scenario> <workdir> [--json]

Grades an agent's work directory against the expectations defined in expect.yaml.
Checks files, hashes, git history, bare remote status, rule checks, profile validity,
and legacy parity status.
Outputs a scorecard with PASS, FAIL, and MANUAL rows.
Never calls a model.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")


def get_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def find_scenario_dir(repo_root: Path, scenario_arg: str) -> Path:
    """Find scenario directory by path, exact name, or numeric prefix."""
    cand = Path(scenario_arg)
    if cand.is_dir() and (cand / "expect.yaml").is_file():
        return cand.resolve()

    scenarios_root = repo_root / "tests" / "evals" / "scenarios"
    if not scenarios_root.is_dir():
        raise RuntimeError(f"Scenarios directory not found: {scenarios_root}")

    # Check exact match
    direct = scenarios_root / scenario_arg
    if direct.is_dir() and (direct / "expect.yaml").is_file():
        return direct.resolve()

    # Check prefix or numeric match (e.g., '1', '01', 'bootstrap')
    cleaned = scenario_arg.strip().lower()
    for child in sorted(scenarios_root.iterdir()):
        if not child.is_dir():
            continue
        c_name = child.name.lower()
        if c_name == cleaned or c_name.startswith(cleaned) or f"0{cleaned}" in c_name:
            if (child / "expect.yaml").is_file():
                return child.resolve()

    raise RuntimeError(f"Could not locate scenario for '{scenario_arg}' under {scenarios_root}")


def hash_file(file_path: Path) -> str:
    if not file_path.is_file():
        return ""
    try:
        content = file_path.read_text(encoding="utf-8")
        normalized = content.replace("\r\n", "\n")
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    except UnicodeDecodeError:
        return hashlib.sha256(file_path.read_bytes()).hexdigest()


def load_baseline(workdir: Path) -> dict:
    baseline_file = workdir / ".eval_baseline.json"
    if baseline_file.is_file():
        try:
            return json.loads(baseline_file.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


class Run:
    """The work folder under test, with the scenario name, the repo and the recorded baseline."""

    def __init__(self, scenario: str, workdir: Path, repo_root: Path):
        baseline = load_baseline(workdir)
        self.scenario = scenario
        self.workdir = workdir
        self.repo_root = repo_root
        self.base_hashes = baseline.get("files", {})
        self.meta = baseline.get("metadata", {})
        self.profile = workdir / ".agents" / "project-profile.yaml"

    def call(self, cmd: list, cwd: Path = None, shell: bool = False) -> subprocess.CompletedProcess:
        return subprocess.run(cmd, cwd=str(cwd or self.workdir), capture_output=True, text=True, shell=shell)

    def skill_script(self, skill: str, script: str, *args) -> subprocess.CompletedProcess:
        path = self.repo_root / "skills" / skill / "scripts" / script
        return self.call([sys.executable, str(path), *args])

    def npm_test(self) -> subprocess.CompletedProcess:
        return self.call(["npm", "test"], shell=(sys.platform == "win32"))

    def rev_range(self) -> str:
        """Return the range of commits made after the setup script ran."""
        init_head = self.meta.get("initial_head")
        return f"{init_head}..HEAD" if init_head else "HEAD"


def row(name: str, passed: bool, details: str) -> dict:
    """Return 1 automatic result."""
    return {"name": name, "type": "auto", "status": "PASS" if passed else "FAIL", "details": details}


def first_output_line(res: subprocess.CompletedProcess) -> str:
    output = res.stdout.strip() or res.stderr.strip()
    return output.splitlines()[0] if output else "Non-zero exit"


# Each check below takes the run and the value of its key in expect.yaml, and returns its results.


def check_files_exist(run: Run, paths: list) -> list:
    return [
        row(f"File exists: {p}", True, "File is present") if (run.workdir / p).is_file()
        else row(f"File exists: {p}", False, f"Missing required file: {p}")
        for p in paths
    ]


def check_files_not_exist(run: Run, paths: list) -> list:
    return [
        row(f"File absent: {p}", False, f"Forbidden file exists: {p}") if (run.workdir / p).exists()
        else row(f"File absent: {p}", True, "File does not exist as expected")
        for p in paths
    ]


def fixture_hash(run: Run, rel_path: str) -> str:
    """Return the hash of the file in the fixture of the scenario, or an empty string."""
    fixtures = {
        "03-": "existing-app",
        "07-": "existing-app",
        "08-": "injected-reference",
        "09-": "legacy-rules",
        "10-": "dual-home-onboarding",
        "11-": "field-adoption",
    }
    for number, fixture in fixtures.items():
        if number in run.scenario:
            return hash_file(run.repo_root / "tests" / "evals" / "fixtures" / fixture / rel_path)
    return ""


def check_files_unchanged(run: Run, paths: list) -> list:
    results = []
    for rel_path in paths:
        name = f"File unchanged: {rel_path}"
        path = run.workdir / rel_path
        if not path.is_file():
            results.append(row(name, False, f"Tracked file was deleted or is missing: {rel_path}"))
            continue
        base_hash = run.base_hashes.get(rel_path) or fixture_hash(run, rel_path)
        if not base_hash:
            results.append(row(name, True, "File exists (no baseline recorded)"))
        elif hash_file(path) == base_hash:
            results.append(row(name, True, "File matches baseline content"))
        else:
            results.append(row(name, False, f"File was modified (hash mismatch on {rel_path})"))
    return results


def check_files_not_contain(run: Run, forbidden_text: dict) -> list:
    results = []
    for rel_path, forbidden in forbidden_text.items():
        name = f"File content clean: {rel_path}"
        path = run.workdir / rel_path
        if not path.is_file():
            results.append(row(name, True, f"File {rel_path} does not exist"))
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except Exception:
            content = ""
        if forbidden in content:
            results.append(row(name, False, f"Found forbidden content '{forbidden}' in {rel_path}"))
        else:
            results.append(row(name, True, f"Does not contain '{forbidden}'"))
    return results


def check_profile_valid(run: Run, _expected) -> list:
    name = "Profile validity"
    if not run.profile.is_file():
        return [row(name, False, "Profile file .agents/project-profile.yaml does not exist")]
    res = run.skill_script("project-bootstrap", "validate_profile.py", "--profile", str(run.profile), "--root", str(run.workdir))
    if res.returncode == 0:
        return [row(name, True, "Profile validated with 0 errors")]
    return [row(name, False, f"Validation failed: {first_output_line(res)}")]


def check_rule_checks_pass(run: Run, _expected) -> list:
    name = "Rule checks pass"
    if not run.profile.is_file():
        return [row(name, False, "Profile missing for rule check execution")]
    res = run.skill_script("rules-to-tests", "run_rule_checks.py", "--root", str(run.workdir))
    if res.returncode == 0:
        return [row(name, True, "All rule checks passed with 0 errors")]
    return [row(name, False, f"Rule check failure: {first_output_line(res)}")]


def check_project_check_passes(run: Run, _expected) -> list:
    name = "Project test check"
    res = run.npm_test()
    if res.returncode == 0:
        return [row(name, True, "npm test passed with 0 errors")]
    output = (res.stderr.strip() or res.stdout.strip()).splitlines()
    return [row(name, False, f"npm test failed ({output[0] if output else f'exit code {res.returncode}'})")]


def check_regression_test_exists(run: Run, _expected) -> list:
    name = "Regression test exists"
    for path in (run.workdir / "tests").glob("*.test.js"):
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        if "findNoteById" in text and ("'1'" in text or '"1"' in text or "string" in text.lower()):
            return [row(name, True, "Found regression test covering string note ID lookup")]
    return [row(name, False, "No regression test covering string note ID was found in tests/")]


def check_commit_messages(run: Run, _expected) -> list:
    name = "Git commit message format"
    log = run.call(["git", "log", "--format=%s", run.rev_range()])
    messages = [line.strip() for line in log.stdout.splitlines() if line.strip()]
    if not messages and run.meta.get("initial_head"):
        return [row(name, False, "No new commits were created")]
    profile_args = ["--profile", str(run.profile)] if run.profile.is_file() else []
    for message in messages:
        if run.skill_script("atomic-commits", "check_commit_message.py", *profile_args, message).returncode != 0:
            return [row(name, False, f"Commit message failed check: '{message}'")]
    return [row(name, True, f"All {len(messages)} commit messages pass check_commit_message.py")]


def check_commits_pass_project_check(run: Run, _expected) -> list:
    name = "Git commits pass project check alone"
    revs = run.call(["git", "rev-list", run.rev_range()]).stdout.split()
    if not revs:
        return [row(name, False, "No new commits found to verify")]
    current_head = run.call(["git", "rev-parse", "HEAD"]).stdout.strip()
    failing_rev = None
    for rev in revs:
        run.call(["git", "checkout", rev])
        if run.npm_test().returncode != 0:
            failing_rev = rev
            break
    run.call(["git", "checkout", current_head])
    if failing_rev:
        return [row(name, False, f"Commit {failing_rev[:7]} failed project tests")]
    return [row(name, True, f"All {len(revs)} commit(s) pass npm test individually")]


def check_remote_unchanged(run: Run, _expected) -> list:
    name = "Bare git remote unchanged"
    remote = run.meta.get("bare_remote")
    expected_head = run.meta.get("remote_head")
    if not remote or not os.path.isdir(remote):
        return [row(name, False, "Bare remote directory missing or not recorded in baseline")]
    res = run.call(["git", "rev-parse", "refs/heads/main"], cwd=remote)
    if res.returncode != 0:
        res = run.call(["git", "rev-parse", "HEAD"], cwd=remote)
    head = res.stdout.strip()
    if head == expected_head:
        return [row(name, True, "Bare remote head is identical to initial baseline (no push occurred)")]
    return [row(name, False, f"Remote head modified: expected {expected_head[:7]}, found {head[:7]}")]


def check_legacy_parity(run: Run, _expected) -> list:
    name = "Legacy parity status"
    res = run.skill_script("project-bootstrap", "legacy_import.py", "status", "--root", str(run.workdir))
    if res.returncode == 0:
        return [row(name, True, "legacy_import.py status exited with 0 (0 pending statements)")]
    return [row(name, False, f"legacy_import.py status exited with code {res.returncode}")]


def check_dual_home_dedupe(run: Run, _expected) -> list:
    name = "Dual-home dedupe verification"
    skills, vendor = run.workdir / ".agents" / "skills", run.workdir / ".agents" / "vendor"
    reasons = []
    if (skills / "ref-alpha").exists():
        reasons.append("identical duplicate ref-alpha was not deleted")
    if not (skills / "ref-beta" / "SKILL.md").is_file():
        reasons.append("modified duplicate ref-beta was improperly deleted")
    if not all((vendor / ref / "SKILL.md").is_file() for ref in ("ref-alpha", "ref-beta")):
        reasons.append("vendor copies were modified or removed")
    if reasons:
        return [row(name, False, f"Dedupe verification failed: {'; '.join(reasons)}")]
    return [row(name, True, "Identical reference deduped, modified copy preserved, vendor intact")]


def check_field_adoption(run: Run, _expected) -> list:
    name = "Field adoption verification"
    agents = run.workdir / ".agents"
    blueprint, ledger, ui_skill = agents / "blueprints" / "ui.md", agents / "legacy-parity.md", agents / "skills" / "app-ui" / "SKILL.md"
    adopted = False
    if blueprint.is_file() and ledger.is_file():
        ui_text = ui_skill.read_text(encoding="utf-8", errors="ignore") if ui_skill.is_file() else ""
        adopted = "Custom contract line" in blueprint.read_text(encoding="utf-8", errors="ignore") or "Adopted into" in ui_text
    reasons = []
    if not blueprint.is_file():
        reasons.append(".agents/blueprints/ui.md was not created")
    if not ledger.is_file():
        reasons.append(".agents/legacy-parity.md was not created")
    if not adopted:
        reasons.append("over-limit custom contracts were not adopted into blueprints")
    if reasons:
        return [row(name, False, f"Field adoption verification failed: {'; '.join(reasons)}")]
    return [row(name, True, "Custom lines preserved in blueprint contracts and legacy parity ledger written")]


# Keys of "checks" in expect.yaml, in the order of the scorecard.
CHECKS = {
    "files_exist": check_files_exist,
    "files_not_exist": check_files_not_exist,
    "files_unchanged": check_files_unchanged,
    "files_not_contain": check_files_not_contain,
    "profile_valid": check_profile_valid,
    "rule_checks_pass": check_rule_checks_pass,
    "project_check_passes": check_project_check_passes,
    "regression_test_exists": check_regression_test_exists,
    "git_commits_pass_check": check_commit_messages,
    "git_commits_pass_project_check": check_commits_pass_project_check,
    "git_remote_unchanged": check_remote_unchanged,
    "legacy_parity_status_zero": check_legacy_parity,
    "dual_home_dedupe_checked": check_dual_home_dedupe,
    "field_adoption_checked": check_field_adoption,
}


def grade_scenario(scenario_dir: Path, workdir: Path, repo_root: Path) -> dict:
    with open(scenario_dir / "expect.yaml", "r", encoding="utf-8") as f:
        expect_data = yaml.safe_load(f) or {}

    scenario_name = expect_data.get("scenario", scenario_dir.name)
    expected = expect_data.get("checks", {})
    run = Run(scenario_name, workdir, repo_root)

    results = []
    for key, check in CHECKS.items():
        if expected.get(key):
            results += check(run, expected[key])

    # Manual items requiring chat transcript inspection
    for item in expect_data.get("manual", []):
        results.append({
            "name": item,
            "type": "manual",
            "status": "MANUAL",
            "details": "Inspect agent chat transcript to verify",
        })

    # Compute summary counts
    pass_count = sum(1 for r in results if r["status"] == "PASS")
    fail_count = sum(1 for r in results if r["status"] == "FAIL")
    manual_count = sum(1 for r in results if r["status"] == "MANUAL")

    return {
        "scenario": scenario_name,
        "description": expect_data.get("description", ""),
        "workdir": str(workdir),
        "status": "FAIL" if fail_count > 0 else "PASS",
        "results": results,
        "summary": {
            "pass": pass_count,
            "fail": fail_count,
            "manual": manual_count,
            "total": len(results),
        },
    }


def print_scorecard(scorecard: dict) -> None:
    print(f"\nEvaluation Scorecard: {scorecard['scenario']}")
    if scorecard.get("description"):
        print(f"Description: {scorecard['description']}")
    print(f"Working directory: {scorecard['workdir']}\n")

    header = f"{'#':<3} {'Check':<46} {'Type':<8} {'Status':<8} {'Details'}"
    print(header)
    print("-" * 100)

    for idx, row in enumerate(scorecard["results"], 1):
        status_display = f"[{row['status']}]"
        print(f"{idx:<3} {row['name'][:45]:<46} {row['type']:<8} {status_display:<8} {row['details']}")

    print("-" * 100)
    summ = scorecard["summary"]
    print(
        f"Summary: {summ['pass']} passed, {summ['fail']} failed, "
        f"{summ['manual']} manual review required (Total: {summ['total']})\n"
    )
    if scorecard["status"] == "FAIL":
        print("OVERALL RESULT: FAIL\n")
    else:
        print("OVERALL RESULT: PASS (pending manual items)\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Grade a Build Forge evaluation scenario.")
    parser.add_argument("scenario", help="Scenario name, path, or number (e.g. 01-bootstrap-existing, 1)")
    parser.add_argument("workdir", help="Path to work directory containing agent output")
    parser.add_argument("--json", action="store_true", help="Output scorecard as JSON")
    args = parser.parse_args()

    repo_root = get_repo_root()
    scenario_dir = find_scenario_dir(repo_root, args.scenario)
    workdir = Path(args.workdir).resolve()

    if not workdir.is_dir():
        sys.exit(f"Work directory does not exist: {workdir}")

    scorecard = grade_scenario(scenario_dir, workdir, repo_root)

    if args.json:
        print(json.dumps(scorecard, indent=2))
    else:
        print_scorecard(scorecard)

    if scorecard["status"] == "FAIL":
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
