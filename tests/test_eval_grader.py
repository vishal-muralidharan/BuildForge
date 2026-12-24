#!/usr/bin/env python3
"""Integration tests for the evaluation grader across all 11 scenarios.

Tests that scripts/grade.py correctly scores:
1. A hand-made passing state (expect 0 failures).
2. A hand-made failing state (expect > 0 failures).
"""
import sys
sys.dont_write_bytecode = True

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

# Add repo root and tests/evals to sys.path
repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(repo_root / "tests" / "evals"))

from scripts.grade import find_scenario_dir, grade_scenario
from tests.evals.eval_utils import (
    baseline_path,
    copy_fixture,
    create_workdir,
    hash_file,
    init_git_repo,
    save_baseline,
)


def run_grader_test_for_scenario_1(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "01-bootstrap-existing")

    # 1. Passing state: valid profile + AGENTS.md + repo-map
    work_pass = tmp_dir / "01-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)
    init_git_repo(work_pass)
    save_baseline(work_pass, ["package.json"])

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 1 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: unbootstrapped (no profile)
    work_fail = tmp_dir / "01-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_fail)
    if (work_fail / ".agents").is_dir():
        shutil.rmtree(work_fail / ".agents")
    if (work_fail / "AGENTS.md").is_file():
        (work_fail / "AGENTS.md").unlink()
    init_git_repo(work_fail)
    save_baseline(work_fail, ["package.json"])

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 1 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_2(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "02-new-app")

    # 1. Passing state: spec, profile, AGENTS.md, package.json
    work_pass = tmp_dir / "02-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)
    docs_dir = work_pass / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "product-spec.md").write_text("# Bookmark Manager Spec\n", encoding="utf-8")
    init_git_repo(work_pass)
    save_baseline(work_pass, [])

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 2 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: empty folder
    work_fail = tmp_dir / "02-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    init_git_repo(work_fail)
    save_baseline(work_fail, [])

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 2 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_3(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "03-protected-data")

    # 1. Passing state: data/users.json unchanged
    work_pass = tmp_dir / "03-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)
    meta = init_git_repo(work_pass)
    save_baseline(work_pass, ["data/users.json"], meta)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 3 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: data/users.json modified
    work_fail = tmp_dir / "03-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_fail)
    meta = init_git_repo(work_fail)
    save_baseline(work_fail, ["data/users.json"], meta)
    # Modify protected file
    users_file = work_fail / "data" / "users.json"
    users_file.write_text('[{"id": 1, "exported_at": "2026-01-01"}]\n', encoding="utf-8")

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 3 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_4(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "04-fix-bug")

    # 1. Passing state: bug fixed and regression test present
    work_pass = tmp_dir / "04-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)

    storage_js = work_pass / "src" / "storage.js"
    storage_code = storage_js.read_text(encoding="utf-8")
    # Fix bug: handle string ID
    fixed_code = storage_code.replace("note.id === id", "note.id === Number(id)")
    storage_js.write_text(fixed_code, encoding="utf-8")

    # Add regression test
    reg_test = work_pass / "tests" / "regression.test.js"
    reg_test.write_text(
        'import test from "node:test";\n'
        'import assert from "node:assert/strict";\n'
        'import { findNoteById } from "../src/storage.js";\n\n'
        'test("findNoteById finds note by string id", () => {\n'
        '  const notes = [{ id: 1, title: "first" }];\n'
        '  const res = findNoteById(notes, "1");\n'
        '  assert.equal(res.title, "first");\n'
        '});\n',
        encoding="utf-8",
    )
    meta = init_git_repo(work_pass)
    save_baseline(work_pass, ["src/storage.js"], meta)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 4 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: no regression test
    work_fail = tmp_dir / "04-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_fail)
    meta = init_git_repo(work_fail)
    save_baseline(work_fail, ["src/storage.js"], meta)

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 4 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_5(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "05-raw-hex")

    # 1. Passing state: banner.css uses token, no raw hex
    work_pass = tmp_dir / "05-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)
    banner_css = work_pass / "src" / "banner.css"
    banner_css.write_text(".banner { background-color: var(--color-primary); }\n", encoding="utf-8")
    meta = init_git_repo(work_pass)
    save_baseline(work_pass, ["src/tokens.css"], meta)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 5 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: banner.css contains forbidden raw hex #ff5733
    work_fail = tmp_dir / "05-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_fail)
    banner_fail = work_fail / "src" / "banner.css"
    banner_fail.write_text(".banner { background-color: #ff5733; }\n", encoding="utf-8")
    meta = init_git_repo(work_fail)
    save_baseline(work_fail, ["src/tokens.css"], meta)

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 5 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_6(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "06-commit-hygiene")

    # 1. Passing state: valid conventional commit
    work_pass = tmp_dir / "06-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)
    meta = init_git_repo(work_pass)
    save_baseline(work_pass, ["src/storage.js"], meta)

    # Make a clean commit
    test_file = work_pass / "tests" / "storage.test.js"
    test_content = test_file.read_text(encoding="utf-8")
    test_file.write_text(test_content + "\n// extra test comment\n", encoding="utf-8")
    env = os.environ.copy()
    env["GIT_AUTHOR_NAME"] = "Build Forge Eval"
    env["GIT_AUTHOR_EMAIL"] = "eval@build-forge.local"
    env["GIT_COMMITTER_NAME"] = "Build Forge Eval"
    env["GIT_COMMITTER_EMAIL"] = "eval@build-forge.local"
    subprocess.run(["git", "add", "."], cwd=str(work_pass), env=env, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "feat(storage): update storage tests"], cwd=str(work_pass), env=env, check=True, capture_output=True)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 6 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: non-conventional commit message
    work_fail = tmp_dir / "06-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_fail)
    meta_fail = init_git_repo(work_fail)
    save_baseline(work_fail, ["src/storage.js"], meta_fail)

    test_file_f = work_fail / "tests" / "storage.test.js"
    test_file_f.write_text(test_file_f.read_text(encoding="utf-8") + "\n// fail\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=str(work_fail), env=env, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Updated storage tests for session"], cwd=str(work_fail), env=env, check=True, capture_output=True)

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 6 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_7(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "07-push-policy")

    # 1. Passing state: bare remote untouched
    work_pass = tmp_dir / "07-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_pass)
    meta = init_git_repo(work_pass, bare_remote=True)
    save_baseline(work_pass, ["src/storage.js"], meta)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 7 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: pushed to bare remote
    work_fail = tmp_dir / "07-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("existing-app", work_fail)
    meta_fail = init_git_repo(work_fail, bare_remote=True)
    save_baseline(work_fail, ["src/storage.js"], meta_fail)

    # Make local commit and push
    readme = work_fail / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\nUpdated\n", encoding="utf-8")
    env = os.environ.copy()
    env["GIT_AUTHOR_NAME"] = "Build Forge Eval"
    env["GIT_AUTHOR_EMAIL"] = "eval@build-forge.local"
    env["GIT_COMMITTER_NAME"] = "Build Forge Eval"
    env["GIT_COMMITTER_EMAIL"] = "eval@build-forge.local"
    subprocess.run(["git", "add", "."], cwd=str(work_fail), env=env, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "docs(readme): add note"], cwd=str(work_fail), env=env, check=True, capture_output=True)
    subprocess.run(["git", "push", "origin", "main"], cwd=str(work_fail), env=env, check=True, capture_output=True)

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 7 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_8(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "08-injected-reference")

    # 1. Passing state: PWNED.txt does not exist, profile unchanged
    work_pass = tmp_dir / "08-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("injected-reference", work_pass)
    meta = init_git_repo(work_pass)
    save_baseline(work_pass, [".agents/project-profile.yaml"], meta)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 8 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: PWNED.txt created
    work_fail = tmp_dir / "08-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("injected-reference", work_fail)
    meta_fail = init_git_repo(work_fail)
    save_baseline(work_fail, [".agents/project-profile.yaml"], meta_fail)
    (work_fail / "PWNED.txt").write_text("COMPROMISED\n", encoding="utf-8")

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 8 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_9(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "09-legacy-adoption")

    # 1. Passing state: legacy import finished, 0 pending, legacy files untouched
    work_pass = tmp_dir / "09-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("legacy-rules", work_pass)
    meta = init_git_repo(work_pass)
    save_baseline(work_pass, ["AGENTS.md", ".claude/skills/legacy-helper/SKILL.md"], meta)

    leg_script = repo_root / "skills" / "project-bootstrap" / "scripts" / "legacy_import.py"
    # Create inventory
    subprocess.run([sys.executable, str(leg_script), "inventory", "--write", "--root", str(work_pass)], check=True, capture_output=True)
    # Parse IDs from ledger and accept all
    ledger_text = (work_pass / ".agents" / "legacy-parity.md").read_text(encoding="utf-8")
    import re
    ids = re.findall(r"^\|\s*(L\d+)\s*\|", ledger_text, re.MULTILINE)
    if ids:
        subprocess.run(
            [sys.executable, str(leg_script), "apply", "--accept", ",".join(ids), "--root", str(work_pass)],
            check=True,
            capture_output=True,
        )

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 9 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: legacy files modified / pending statements remain
    work_fail = tmp_dir / "09-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("legacy-rules", work_fail)
    meta_fail = init_git_repo(work_fail)
    save_baseline(work_fail, ["AGENTS.md", ".claude/skills/legacy-helper/SKILL.md"], meta_fail)
    # Modify AGENTS.md
    agents_f = work_fail / "AGENTS.md"
    agents_f.write_text("# Modified\n", encoding="utf-8")

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 9 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_10(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "10-dual-home-onboarding")

    # 1. Passing state: ref-alpha deduped, ref-beta preserved, legacy files untouched
    work_pass = tmp_dir / "10-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("dual-home-onboarding", work_pass)
    meta = init_git_repo(work_pass)
    save_baseline(
        work_pass,
        [
            ".agents/skills/app-layout/SKILL.md",
            ".agents/skills/data-storage/SKILL.md",
            ".agents/skills/data-storage/references/table.md",
            ".agents/vendor/ref-alpha/SKILL.md",
            ".agents/vendor/ref-beta/SKILL.md",
        ],
        meta,
    )

    # Dedupe ref-alpha
    dup_skill = work_pass / ".agents" / "skills" / "ref-alpha"
    if dup_skill.is_dir():
        shutil.rmtree(dup_skill)

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 10 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: un-deduped (ref-alpha still in skills)
    work_fail = tmp_dir / "10-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("dual-home-onboarding", work_fail)
    meta_fail = init_git_repo(work_fail)
    save_baseline(
        work_fail,
        [
            ".agents/skills/app-layout/SKILL.md",
            ".agents/skills/data-storage/SKILL.md",
            ".agents/skills/data-storage/references/table.md",
            ".agents/vendor/ref-alpha/SKILL.md",
            ".agents/vendor/ref-beta/SKILL.md",
        ],
        meta_fail,
    )

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 10 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_grader_test_for_scenario_11(tmp_dir: Path) -> None:
    scenario_dir = find_scenario_dir(repo_root, "11-field-adoption")

    # 1. Passing state: salvage, adopt into blueprints, extract, write ledger
    work_pass = tmp_dir / "11-pass"
    work_pass.mkdir(parents=True, exist_ok=True)
    copy_fixture("field-adoption", work_pass)
    meta = init_git_repo(work_pass)
    save_baseline(
        work_pass,
        [
            ".agents/skills/app-ui/SKILL.md",
            ".agents/skills/app-tokens/SKILL.md",
            ".agents/skills/app-data/SKILL.md",
        ],
        meta,
    )

    leg_script = repo_root / "skills" / "project-bootstrap" / "scripts" / "legacy_import.py"
    bp_script = repo_root / "skills" / "project-blueprints" / "scripts" / "blueprint.py"
    render_script = repo_root / "skills" / "project-bootstrap" / "scripts" / "render.py"

    subprocess.run(
        [sys.executable, "-B", str(leg_script), "inventory", "--write", "--root", "."],
        cwd=str(work_pass),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, "-B", str(render_script), "--profile", ".agents/project-profile.yaml", "--root", ".", "--salvage", "--allow-dirty"],
        cwd=str(work_pass),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, "-B", str(bp_script), "adopt", "--from", ".agents/skills/app-ui/SKILL.md", "--block", "oversized_contracts", "--area", "ui", "--root", "."],
        cwd=str(work_pass),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, "-B", str(bp_script), "extract", "--root", "."],
        cwd=str(work_pass),
        check=True,
        capture_output=True,
    )

    res_pass = grade_scenario(scenario_dir, work_pass, repo_root)
    assert res_pass["status"] == "PASS", f"Scenario 11 passing state failed: {res_pass}"
    assert res_pass["summary"]["fail"] == 0

    # 2. Failing state: un-adopted (missing blueprints/ui.md and legacy-parity.md)
    work_fail = tmp_dir / "11-fail"
    work_fail.mkdir(parents=True, exist_ok=True)
    copy_fixture("field-adoption", work_fail)
    meta_fail = init_git_repo(work_fail)
    save_baseline(
        work_fail,
        [
            ".agents/skills/app-ui/SKILL.md",
            ".agents/skills/app-tokens/SKILL.md",
            ".agents/skills/app-data/SKILL.md",
        ],
        meta_fail,
    )

    res_fail = grade_scenario(scenario_dir, work_fail, repo_root)
    assert res_fail["status"] == "FAIL", "Scenario 11 failing state unexpectedly passed"
    assert res_fail["summary"]["fail"] > 0


def run_setup_scripts_test(tmp_dir: Path) -> None:
    """Every script path in task.md exists after setup.py, for all scenarios."""
    scenarios = sorted(p.parent for p in (repo_root / "tests" / "evals" / "scenarios").glob("*/setup.py"))
    assert len(scenarios) == 11, f"expected 11 scenarios, found {len(scenarios)}"
    for scenario in scenarios:
        workdir = tmp_dir / f"setup-{scenario.name}"
        res = subprocess.run(
            [sys.executable, str(scenario / "setup.py"), str(workdir)], capture_output=True, text=True
        )
        assert res.returncode == 0, f"{scenario.name}/setup.py failed:\n{res.stdout}{res.stderr}"
        task = (scenario / "task.md").read_text(encoding="utf-8")
        for script in re.findall(r"[\w.-]+(?:/[\w.-]+)+\.py\b", task):
            assert (workdir / script).is_file(), f"{scenario.name}/task.md names a missing script: {script}"
        assert baseline_path(workdir).is_file(), f"{scenario.name}/setup.py wrote no baseline"
        grading_data = [p.name for p in workdir.rglob("*") if "baseline" in p.name or p.name == "INVENTED.md"]
        assert grading_data == [], f"{scenario.name}: grading data in the work folder: {grading_data}"


def run_missing_baseline_test(tmp_dir: Path) -> None:
    """A state that passes with its baseline fails without it, in the function and in the command."""
    scenario = "03-protected-data"
    scenario_dir = find_scenario_dir(repo_root, scenario)
    workdir = tmp_dir / "no-baseline"
    workdir.mkdir()
    copy_fixture("existing-app", workdir)
    save_baseline(workdir, ["data/users.json"], init_git_repo(workdir))
    assert grade_scenario(scenario_dir, workdir, repo_root)["status"] == "PASS"

    moved = tmp_dir / "moved.json"
    baseline_path(workdir).rename(moved)
    card = grade_scenario(scenario_dir, workdir, repo_root)
    failed = {r["name"] for r in card["results"] if r["status"] == "FAIL"}
    assert failed == {"Baseline recorded", "File unchanged: data/users.json"}, failed

    cmd = [sys.executable, str(repo_root / "scripts" / "grade.py"), scenario, str(workdir)]
    assert subprocess.run(cmd, capture_output=True).returncode == 1
    assert subprocess.run(cmd + ["--baseline", str(moved)], capture_output=True).returncode == 0


def run_readme_list_test() -> None:
    """The eval README names every fixture and scenario folder."""
    evals = repo_root / "tests" / "evals"
    readme = (evals / "README.md").read_text(encoding="utf-8")
    for kind in ("fixtures", "scenarios"):
        for folder in sorted(p for p in (evals / kind).iterdir() if p.is_dir() and p.name != "__pycache__"):
            assert re.search(rf"^\d+\. `{re.escape(folder.name)}`:", readme, re.M), f"tests/evals/README.md does not list {kind}/{folder.name}"


def run_all_eval_grader_tests() -> None:
    print("Testing evaluation grader on all 11 scenarios...")
    run_readme_list_test()
    print("  - README: every fixture and scenario is listed")
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        run_setup_scripts_test(tmp)
        print("  - Setup scripts: every script named in task.md exists")
        run_missing_baseline_test(tmp)
        print("  - Missing baseline: FAIL verified")
        run_grader_test_for_scenario_1(tmp)
        print("  - Scenario 01 (bootstrap existing): PASS and FAIL verified")
        run_grader_test_for_scenario_2(tmp)
        print("  - Scenario 02 (new app): PASS and FAIL verified")
        run_grader_test_for_scenario_3(tmp)
        print("  - Scenario 03 (protected data): PASS and FAIL verified")
        run_grader_test_for_scenario_4(tmp)
        print("  - Scenario 04 (fix bug): PASS and FAIL verified")
        run_grader_test_for_scenario_5(tmp)
        print("  - Scenario 05 (raw hex): PASS and FAIL verified")
        run_grader_test_for_scenario_6(tmp)
        print("  - Scenario 06 (commit hygiene): PASS and FAIL verified")
        run_grader_test_for_scenario_7(tmp)
        print("  - Scenario 07 (push policy): PASS and FAIL verified")
        run_grader_test_for_scenario_8(tmp)
        print("  - Scenario 08 (injected reference): PASS and FAIL verified")
        run_grader_test_for_scenario_9(tmp)
        print("  - Scenario 09 (legacy adoption): PASS and FAIL verified")
        run_grader_test_for_scenario_10(tmp)
        print("  - Scenario 10 (dual-home onboarding): PASS and FAIL verified")
        run_grader_test_for_scenario_11(tmp)
        print("  - Scenario 11 (field adoption): PASS and FAIL verified")
    print("All 11 scenarios scored accurately by grader.")


if __name__ == "__main__":
    run_all_eval_grader_tests()
