#!/usr/bin/env python3
"""Documentation truth verification check for Build Forge.

Extracts:
1. Every build-forge command referenced in documentation and skill definitions.
2. Every python3 .agents/skills/... script execution command.

Asserts:
- Every build-forge command maps to a recognized CLI command or flag.
- Every python script referenced exists in the skills/ package distribution.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

# "14 agent skills", "14 pipeline skills" or "14 skills". "1 skill" is about a single skill and not a total.
SKILL_COUNT = re.compile(r"\b(?!1 )(\d+)( (?:[\w-]+ )?skills?\b)")


def cli_commands(repo_root: Path) -> set:
    """Return the commands that the CLI help lists."""
    cli = repo_root / "bin" / "build-forge.js"
    res = subprocess.run(["node", str(cli), "help"], capture_output=True, text=True, encoding="utf-8")
    commands = set(re.findall(r"^  ([a-z][a-z-]*)", res.stdout, re.M))
    if res.returncode != 0 or not commands:
        sys.exit(f"Cannot read the command list from {cli}:\n{res.stdout}{res.stderr}")
    return commands | {"--force"}  # shorthand for install --force in README.md


def root_docs(repo_root: Path) -> list:
    """Return every tracked Markdown file in the repo root. A copy without git gives every Markdown file."""
    res = subprocess.run(["git", "ls-files", "*.md"], cwd=str(repo_root), capture_output=True, text=True)
    names = [n for n in res.stdout.splitlines() if "/" not in n] or [p.name for p in repo_root.glob("*.md")]
    return [repo_root / n for n in sorted(names) if (repo_root / n).is_file()]


def count_docs(repo_root: Path) -> list:
    """Return the docs that state the current skill count. CHANGELOG.md keeps the counts of old releases."""
    docs = [p for p in root_docs(repo_root) if p.name != "CHANGELOG.md"]
    return docs + [p for p in [repo_root / "maintainers" / "README.md"] if p.is_file()]


def find_doc_files(repo_root: Path) -> list:
    """Collect all markdown documentation and skill files in the repository."""
    doc_files = root_docs(repo_root)
    maintainers_readme = repo_root / "maintainers" / "README.md"
    if maintainers_readme.is_file():
        doc_files.append(maintainers_readme)

    skills_dir = repo_root / "skills"
    if skills_dir.is_dir():
        for p in sorted(skills_dir.rglob("*.md")):
            doc_files.append(p)

    return doc_files


def check_docs_truth(repo_root: Path) -> tuple:
    """Extract commands from documentation and verify each exists.

    Returns (bf_results, py_results, missing_count).
    """
    doc_files = find_doc_files(repo_root)
    known_commands = cli_commands(repo_root)

    bf_pattern = re.compile(
        r"(?:npx\s+(?:@v1006/)?build-forge|build-forge)\s+([a-z0-9-]+)", re.IGNORECASE
    )
    py_pattern = re.compile(
        r"python3?\s+\.?/?\.agents/skills/([a-z0-9_-]+/(?:scripts/|references/)?[a-z0-9_-]+\.py)",
        re.IGNORECASE,
    )

    bf_cmd_locations = {}
    py_script_locations = {}

    for df in doc_files:
        rel_path = df.relative_to(repo_root).as_posix()
        try:
            content = df.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        for m in bf_pattern.finditer(content):
            cmd_token = m.group(1).lower()
            bf_cmd_locations.setdefault(cmd_token, []).append(rel_path)

        for m in py_pattern.finditer(content):
            script_path = m.group(1)
            py_script_locations.setdefault(script_path, []).append(rel_path)

    bf_results = []
    missing_count = 0

    for cmd in sorted(bf_cmd_locations.keys()):
        locs = sorted(set(bf_cmd_locations[cmd]))
        if cmd in known_commands:
            bf_results.append((cmd, "PASS", locs))
        else:
            bf_results.append((cmd, "FAIL", locs))
            missing_count += 1

    py_results = []
    for script_rel in sorted(py_script_locations.keys()):
        locs = sorted(set(py_script_locations[script_rel]))
        target_file = repo_root / "skills" / script_rel
        if target_file.is_file():
            py_results.append((script_rel, "PASS", locs))
        else:
            py_results.append((script_rel, "FAIL", locs))
            missing_count += 1

    return bf_results, py_results, missing_count


def check_skill_counts(repo_root: Path) -> list:
    """Return error strings for docs that state a skill count different from skills/."""
    skills_dir = repo_root / "skills"
    if not skills_dir.is_dir():
        return []
    actual = sum(1 for e in skills_dir.iterdir() if e.is_dir() and (e / "SKILL.md").is_file())
    errors = []
    for df in count_docs(repo_root):
        try:
            content = df.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for n, line in enumerate(content.splitlines(), 1):
            for m in SKILL_COUNT.finditer(line):
                if int(m.group(1)) != actual:
                    errors.append(f"{df.relative_to(repo_root).as_posix()}:{n}: says \"{m.group(0)}\", skills/ has {actual}")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Verify documentation truth for Build Forge commands.")
    parser.add_argument("--root", default=None, help="Repository root path")
    args = parser.parse_args()

    repo_root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent

    print(f"Checking documentation truth on {repo_root}...\n")
    bf_results, py_results, missing_count = check_docs_truth(repo_root)

    print(f"{'Build Forge CLI Command':<28} {'Status':<10} {'Referenced In'}")
    print("-" * 80)
    for cmd, status, locs in bf_results:
        loc_str = locs[0] if len(locs) == 1 else f"{locs[0]} (+{len(locs) - 1} more)"
        print(f"{cmd:<28} [{status:<4}]     {loc_str}")

    print("\n" + f"{'Python Script Execution':<55} {'Status':<10} {'Referenced In'}")
    print("-" * 90)
    for script, status, locs in py_results:
        loc_str = locs[0] if len(locs) == 1 else f"{locs[0]} (+{len(locs) - 1} more)"
        print(f"{script:<55} [{status:<4}]     {loc_str}")

    print("-" * 90)
    count_errors = check_skill_counts(repo_root)
    for err in count_errors:
        print(f"SKILL COUNT: {err}")
    missing_count += len(count_errors)
    if missing_count > 0:
        print(f"\nDocumentation truth check: FAILED ({missing_count} missing item(s)).")
        sys.exit(1)
    else:
        print("\nDocumentation truth check: PASSED (all documented commands exist).")
        sys.exit(0)


if __name__ == "__main__":
    main()

