# Build Forge: Full Project Audit

## 1. Header

- Repository: BuildForge (`vishal-muralidharan/BuildForge`, npm package `@v1006/build-forge` 0.3.0)
- Audited commit: `a49cc2d9b6395121780b987dd649d7cd32bb7109` (all paths and line numbers refer to this commit)
- Date: 2026-12-24
- Scope: every file the project owns. Section 11 lists what was reviewed and skipped.
- Method: read only. Destructive cases were reproduced in scratch folders only. "Repro" in the evidence means that the auditor ran the case.
- Machine-readable copy: `tasks.json` in this folder, with the same task IDs.

### How to execute a task

Each task can be given to an agent by ID, for example "execute DATA-002 from docs/audit/tasks.json". The agent must follow these steps:

1. Check that every task under "Depends on" is done.
2. Open the cited lines. If the code has changed since the audited commit, find the same code by its content. If the problem is gone, stop and report that.
3. Get the maintainer's explicit approval before editing `skills/`, `bin/`, `LICENSE` or `package.json`. The repo rules require it, and the local rules file (`AGENTS.md`) is not in git, so a fresh clone does not show it. The approval must name the task.
4. Create a branch named `<type>/<slug>` from an updated `main`. Do 1 task per branch.
5. Run every reproduction in a new, empty temp folder. Never run `remove`, `cleanup`, `restore`, `update` or `migrate` repros inside this repository or any real project.
6. Write a failing test first, then make the change under "Fix", and only that change.
7. After an edit in `skills/`, run `python3 scripts/make_integrity.py`. Until ARCH-006 is done, add each new test file to `scripts/ci_check.py` by hand.
8. Use no em dash or en dash in any file. Write 1 line commit messages in the form `<type>(<scope>): <subject>`.
9. Check each acceptance criterion, then run `python3 scripts/dev.py check`. After an edit in `skills/`, run it in a fresh clone of the task branch. In a checkout with an installed `.agents/`, its `dogfood` row fails until the maintainer runs `python3 scripts/dev.py dogfood sync`, which agents may not do without being asked.
10. Set `status` to `done` for the task in `docs/audit/tasks.json` in the same pull request. Never publish to npm, push a tag or change repository settings.

## 2. Executive Summary

Build Forge is a dependency-free command line tool that installs 14 agent skills, each a set of Markdown files and Python scripts, into a project. The audit read every file the project owns at 1 commit and found 123 tasks: 5 P0, 35 P1, 59 P2 and 24 P3. All 5 P0 tasks are data loss: documented or easily mistyped commands can delete a user's whole project, a folder that already has content, uncommitted work in a worktree, or contracts that the user wrote. The second theme is false success, where a merge proof, a pre-merge check, a preservation check and a rule check all report a pass without checking anything. The code health is otherwise good: the full CI script passes, the package builds and installs, npm reports 0 vulnerabilities, and no real secret was found in the tree or the git history. The test suite covers 75% of the Python lines, but 9 of 42 test files never run in CI, and the upgrade tests check the wrong files there. Version 0.3.0 is documented but not published, the only run of the publish workflow failed, and `main` has no branch protection. Start with phase 1 in section 9, which holds the P0 tasks and the CI work they need, and publish nothing new before they are done.

## 3. Stats Table

| Severity | Count |
|---|---|
| P0 | 5 |
| P1 | 35 |
| P2 | 59 |
| P3 | 24 |
| Total | 123 |

| Type | Count |
|---|---|
| Liability | 65 |
| Improvement | 22 |
| Inconsistency | 36 |
| Total | 123 |

| Category | Count |
|---|---|
| A Security | 6 |
| B Data and Privacy | 8 |
| C Correctness and Bugs | 36 |
| D Error Handling and Resilience | 7 |
| E Inconsistencies | 13 |
| F Architecture and Maintainability | 11 |
| G Performance | 1 |
| H Testing | 12 |
| I Dependencies and Supply Chain | 1 |
| J Build, CI/CD, and Deploy | 7 |
| K Configuration | 1 |
| L Observability | 0 |
| M Frontend, UX, Accessibility | 0 |
| N API and Contracts | 1 |
| O Database | 0 |
| P AI and LLM Usage | 0 |
| Q Documentation | 18 |
| R Legal and Licensing | 1 |
| Total | 123 |

## 4. Top 10

1. **DATA-002** (P0, S) Reject skill names that are not plain names in the CLI add and remove commands. `remove ../..` deletes the user's whole project, and 1 typo is enough.
2. **DATA-001** (P0, M) Confine every refs.py delete and copy to .agents/vendor and .agents/skills. `refs.py migrate` followed by `remove` or `update` wipes the project root.
3. **DATA-008** (P0, S) Stop refs.py fetch from deleting the folder given with --out. `refs.py fetch --out <folder>` deletes everything that is already in that folder.
4. **DATA-003** (P0, S) Stop branchflow cleanup from deleting uncommitted work in a worktree. `branchflow.py cleanup` deletes uncommitted work in a worktree and reports success.
5. **DATA-004** (P0, M) Keep adopted contracts intact when a blueprint is split into parts. `adopt` followed by `extract` erases contracts that the user wrote.
6. **TEST-001** (P1, S) Run all test files in CI. 9 test files never run in CI, including the only one for the branch workflow, so the fixes above need it.
7. **BUG-004** (P1, S) Prove a merge with git merge-base instead of git branch --contains. The merge proof always passes, so unmerged branches are deleted as merged.
8. **ERR-001** (P1, S) Fail loudly when the project profile cannot be read. A missing PyYAML turns off the project's own pre-merge check without a warning.
9. **SEC-003** (P1, M) Install only the exact content that was vetted, and stop on HIGH findings. `refs.py add` can install content that nobody reviewed, even with HIGH findings.
10. **CI-001** (P1, S) Protect main and require approval for the release environment. `main` and the release job have no protection, so 1 bad push or tag can start a publish.

## 5. Quick Wins

Every P0 to P2 task with effort S (under 1 hour each).

- DATA-002 (P0) Reject skill names that are not plain names in the CLI add and remove commands
- DATA-003 (P0) Stop branchflow cleanup from deleting uncommitted work in a worktree
- DATA-008 (P0) Stop refs.py fetch from deleting the folder given with --out
- SEC-001 (P1) Make refs.py vet flag remote publishing commands
- SEC-002 (P1) Refuse symlinks when refs.py copies a third-party skill
- SEC-005 (P1) Do not print matched secret text when blueprint.py finds a secret
- DATA-005 (P1) Check the fetched subpath before refs.py update deletes the installed copy
- DATA-006 (P1) Ask before the CLI removes a skill that the package did not install
- BUG-001 (P1) Exit with an error on unknown CLI commands and flags
- BUG-004 (P1) Prove a merge with git merge-base instead of git branch --contains
- BUG-007 (P1) Use the fetched remote base in branchflow start and sync
- BUG-008 (P1) Make branchflow sync work on the task branch only
- BUG-011 (P1) Fail refs.py restore when the pinned commit cannot be checked out
- BUG-012 (P1) Leave .git out of installed references and their hashes
- BUG-014 (P1) Keep other areas in the manifest when extract runs with --areas
- BUG-023 (P1) Store each accepted legacy rule exactly once
- BUG-027 (P1) Skip .agents and ignored files in the hazard sweep and in pack probes
- BUG-033 (P1) Make the strict legal placeholder check pass on a fresh install
- ERR-001 (P1) Fail loudly when the project profile cannot be read
- ERR-003 (P1) Fail check_preservation.py when a git ref does not exist
- TEST-001 (P1) Run all test files in CI
- TEST-002 (P1) Test 0.1.0 upgrades against real 0.1.0 skills in CI
- TEST-008 (P1) Install the skills that the eval tasks tell the agent to run
- CI-001 (P1) Protect main and require approval for the release environment
- DOC-002 (P1) Add --update to the render commands in 3 skills
- DOC-010 (P1) Say which version each README feature needs, or publish 0.3.0
- SEC-004 (P2) Stop git from reading a reference URL as an option
- BUG-003 (P2) Report the true installed version and the true failure reason in outdated
- BUG-016 (P2) End 1 line type aliases on the same line in the data analyzer
- BUG-019 (P2) Remove silent file limits from the blueprint analyzers
- BUG-021 (P2) Delete outdated blueprint part files on extract
- BUG-024 (P2) Match whole words when legacy_import.py picks an area
- BUG-026 (P2) Record 1 exception per file and reject bad --exception values in packs.py
- BUG-029 (P2) Do not write render-log.md during render.py --dry-run
- BUG-030 (P2) Read and write text as UTF-8 in every skill script
- BUG-031 (P2) Keep the full name of a default branch that contains a slash
- BUG-034 (P2) Decode URL escapes before check_readme.py looks for a file
- BUG-036 (P2) Match brace patterns in suggest_scope.py
- BUG-039 (P2) Accept normal words that start with wip or tmp in check_commits.py
- BUG-040 (P2) Suggest the unreleased version in dev.py release-plan
- BUG-044 (P2) Ignore branchflow state files when .agents has no tracked files
- BUG-010 (P2) Report failure when park or abandon cannot switch branches
- BUG-041 (P2) Show an unprotected branch as a warning in dev.py repo-settings
- ERR-002 (P2) Add timeouts to every git and check subprocess in refs.py and branchflow.py
- BUG-035 (P2) Accept the breaking change marker in check_commit_message.py
- BUG-037 (P2) Pass the real blueprint drift messages through check_sync.py
- BUG-038 (P2) Check references.yaml in check_sync.py, not only the old profile key
- INC-003 (P2) Remove the git reset --hard advice from the feature-delivery skill
- INC-004 (P2) Keep 1 copy of the web-hazards rule pack
- INC-007 (P2) Recommend update --restore in place of install --force
- INC-008 (P2) Use the real pipeline stage and step numbers in the skills
- PERF-001 (P2) Stop detect_stack.py from walking node_modules
- TEST-006 (P2) Run ci_check in the new-skill test after the placeholders are filled
- TEST-009 (P2) Remove hints and self-grading from the eval scenarios
- TEST-012 (P2) Make the branchflow safety test match git commands written as lists
- DEP-001 (P2) Pin GitHub Actions to commit SHAs and pin PyYAML
- CI-004 (P2) Test the oldest and newest supported Python versions
- API-001 (P2) Make status --json and diff <skill> do what the README says
- TEST-011 (P2) Let the docs check find every CLI command, skill count and doc file
- DOC-001 (P2) Remove the Drizzle claim from project-blueprints or implement it
- DOC-003 (P2) Name only profile keys and facts that exist in the skill docs
- DOC-006 (P2) Correct the skill count, stage count and stale facts in the README
- DOC-007 (P2) Make the README command table match the CLI
- DOC-008 (P2) Add --write to the legacy inventory command in the README
- DOC-009 (P2) Replace the version pins that were never published to npm
- DOC-011 (P2) Describe 1 release process and review setup in MAINTAINING.md
- DOC-012 (P2) Bring the cut-release playbook in line with the merge policy
- DOC-014 (P2) Add supported versions and response times to SECURITY.md
- BUG-013 (P2) Record the license that refs.py add finds

## 6. Project Overview

### Stack

| Area | What the project uses |
|---|---|
| Languages | JavaScript (CommonJS) for the CLI, Python 3 for skill and maintainer scripts, Markdown and YAML for skills |
| Runtimes | Node 18 or later (`engines`), Node 22 (`.nvmrc`), Python 3.11 in CI |
| Dependencies | No npm dependencies. PyYAML for the Python scripts, installed by the user |
| Package manager | npm, with no lock file because there is nothing to lock |
| Database, server, user interface | None |
| Hosting | npm registry and GitHub |
| Third-party services | GitHub Actions, npm. The scripts call `git`, `npm` and `gh` |

### Structure

| Folder | Content |
|---|---|
| `bin/` | The CLI, in 1 file: `build-forge.js` |
| `skills/` | The 14 skills that get installed, in 3 tiers set by `tiers.json` |
| `scripts/` | Maintainer and CI tools |
| `tests/` | 42 Python test files, fixtures, and an agent evaluation harness in `tests/evals/` |
| `maintainers/` | Playbooks, recipes and templates for maintainers. Not published |
| `.github/` | CI and publish workflows, Dependabot, issue and pull request templates |

### How it works from start to end

1. `npx @v1006/build-forge install` runs `bin/build-forge.js`. It copies `skills/` to `.agents/skills/`, writes hashes from `integrity.json` to `.agents/build-forge.lock.json`, and creates links and pointer files for the detected agents.
2. The user's agent reads the `project-bootstrap` skill, runs `detect_stack.py`, and writes `.agents/project-profile.yaml`.
3. `render.py` turns the profile into `AGENTS.md`, a repo map and convention skills.
4. For each task, `feature-delivery` calls the other skills in order. Helper scripts check rules, commits, blueprints and branch state.
5. `doctor`, `verify`, `status`, `outdated` and `update` compare the installed files with the lock and the package.

### Scripts

`package.json` has no `scripts` block, and there is no Makefile or `pyproject.toml`. The project runs these files directly:

| Script | What it does |
|---|---|
| `scripts/ci_check.py` | Runs the structure checks and most test files |
| `scripts/dev.py` | Maintainer tool: `new-skill`, `check`, `impact`, `recipe`, `fixture`, `release-plan`, `trail`, `repo-settings`, `dogfood` |
| `scripts/check_package.py` | Packs the npm package, installs it in a temp folder and tests it |
| `scripts/check_docs_truth.py` | Checks that the commands and skill counts in the docs exist |
| `scripts/check_commits.py` | Checks commit subjects in a pull request |
| `scripts/check_history.py` | Checks that `main` holds only merge commits |
| `scripts/make_integrity.py` | Writes or checks `integrity.json` |
| `scripts/skill_contracts.py` | Checks rules that every skill must follow |
| `scripts/lint_py.py` | Small AST based lint for the Python files |
| `scripts/budget.py` | Measures the token cost of each skill |
| `scripts/load_plan.py` | Measures the token cost of each pipeline stage |
| `scripts/dogfood.py` | Compares the local installed skills with `skills/` |
| `scripts/grade.py` | Grades an agent evaluation run |

### Environment variables

| Variable | Where | Documented |
|---|---|---|
| `PYTHONDONTWRITEBYTECODE` | Set by the CLI and most scripts | Not needed, the user never sets it |
| `_BF_PYCACHE_TESTING` | `scripts/ci_check.py:1050`, set by a test to stop recursion | Not needed, internal |
| `NPM_TOKEN` | CI secret, passed as `NODE_AUTH_TOKEN` in `.github/workflows/publish.yml:57` | Yes, in `MAINTAINING.md` |

The project has no `.env.example` and needs none, because no user-facing setting comes from the environment.

## 7. Health Check Results

All checks ran in clean clones of the audited commit, on macOS with Node 26.5.0, npm 11.17.0 and Python 3.10.18.

| Check | Result | Details |
|---|---|---|
| Install | Pass | `npm install` exits 0 and installs nothing |
| Build | Not applicable | No build step. `node --check bin/build-forge.js` passes. `npm pack --dry-run` lists 95 files, 223.0 kB packed |
| Project check | Pass | `python3 scripts/dev.py check` ends with 10 passed, 0 failed. Its `ci_check.py` step took 128 seconds on an idle machine |
| Lint | Not configured | A temporary `ruff --select F` run gave 19 findings: unused imports, unused variables and empty f-strings (ARCH-005, CI-002) |
| Typecheck | Not configured | Temporary `mypy` runs gave 11 errors in 5 files in `scripts/` and 52 errors in 18 files in `skills/`, mostly missing annotations and implicit Optional (CI-002) |
| Tests | Pass | All 42 test files pass. CI runs 33 of them (TEST-001) |
| Coverage | 75% of Python lines | 9759 statements, 2401 missed, from 40 of 42 test files. The 2 others start the full CI script. CLI coverage was not measured (TEST-004) |
| Dependency audit | Pass | `npm audit` finds 0 vulnerabilities. `pip-audit` finds none in PyYAML 6.0.3 |
| Outdated | 1 minor update | `npm outdated` is empty. PyYAML 6.0.5 is available, 6.0.3 was installed |
| GitHub CI | Pass | Last run on `main`: 2026-12-04, 5m50s. Last pull request run: 8m22s, with 491 seconds for the slowest job. The limit is 600 seconds (PERF-002) |
| Publish workflow | Fail | The only run (2026-11-12) ended with `ENEEDAUTH` (CI-006) |
| Secrets in tree and history | None found | The only matches are made-up values in tests and fixtures |

Lowest coverage by file:

| File | Lines covered |
|---|---|
| `skills/project-blueprints/scripts/analyzers/auth.py` | 19% |
| `skills/legal-and-settings-pages/scripts/check_legal_placeholders.py` | 30% |
| `skills/scaffold-app/scripts/ensure_check_script.py` | 33% |
| `scripts/dev.py` | 55% |
| `skills/extend-pipeline/scripts/refs.py` | 57% |
| `skills/project-blueprints/scripts/analyzers/layout.py` | 64% |
| `scripts/grade.py` | 68% |

### TODO, FIXME, HACK and XXX markers

There is no open work marked in the code. Every match is placeholder text that a template holds, or that a tool writes or checks:

- `maintainers/skills/author-skill/SKILL.md`: 45, 46. `maintainers/templates/skill/SKILL.md`: 3
- `scripts/ci_check.py`: 152, 153, 586, 588. `scripts/dev.py`: 162 to 166, 168 to 170, 182
- `skills/legal-and-settings-pages/`: `SKILL.md` 3, 13. `references/laws.md` 3, 44. `scripts/check_legal_placeholders.py` 2, 8, 21, 51. `assets/legal-config.template.yaml` 2 to 32
- `skills/product-spec/SKILL.md`: 34. `skills/project-readme/SKILL.md`: 31, 45. `skills/repo-search/SKILL.md`: 52
- `skills/project-blueprints/assets/templates/`: `data.md` 9, 15, 19. `layout.md` 9 to 24. `tokens.md` 9 to 24. `ui.md` 9 to 22
- `skills/project-bootstrap/`: `SKILL.md` 37, 39, 103, 111. `assets/project-profile.template.yaml` 4 to 48. `scripts/render.py` 692, 693. `scripts/validate_profile.py` 7, 62, 648, 654
- `tests/test_maintainer_tooling.py`: 246, 254, 275, 278. `tests/test_template_defaults.py`: 36, 37, 39

## 8. All Tasks

### P0 tasks (5)

**Category B: Data and Privacy**

### [DATA-001] Confine every refs.py delete and copy to .agents/vendor and .agents/skills
- Type: Liability
- Category: B Data and Privacy
- Severity: P0
- Effort: M
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:1363`
  - `skills/extend-pipeline/scripts/refs.py:1200-1202`
  - `skills/extend-pipeline/scripts/refs.py:1124-1126`
  - `skills/extend-pipeline/scripts/refs.py:1166-1167`
  - `skills/extend-pipeline/scripts/refs.py:1228`
  - `skills/extend-pipeline/scripts/refs.py:1247-1250`
  - `skills/extend-pipeline/scripts/refs.py:1072-1077`
  - Repro in a scratch project: `refs.py migrate` on a profile with `external_references: [{name: foo, repo: <url>}]`, then `refs.py remove foo` deleted the whole project root. `refs.py update foo --approved` replaced the whole project root with the upstream repo (`app.js` was gone). An entry with `path: ../victim` plus `remove x --yes` deleted a folder outside the project.
- Problem: `migrate` writes an empty `path`, and `remove`, `update` and `restore` join that value to the project root and call `shutil.rmtree` on the result with no check. An empty, absolute or `..` path in `.agents/references.yaml` deletes the project or a folder outside it.
- Impact: A documented command sequence destroys the user's project, including uncommitted work and `.git`.
- Fix: In `skills/extend-pipeline/scripts/refs.py`, add one helper, for example `resolve_reference_dir(root_path, entry)`, that rejects empty and absolute paths, resolves symlinks, and returns a path only when it is a direct child of `.agents/vendor` or `.agents/skills`. Use it in `cmd_update`, `cmd_remove`, `cmd_restore` and `cmd_verify`, and check the resolved path in `cmd_dedupe` too, where the prefix test at line 1074 does not resolve `..`. DATA-008 covers `fetch`. In `cmd_migrate`, write `.agents/vendor/<name>` when the old entry has no path. In `cmd_remove`, an entry with status `declared` and no folder should only drop the entry. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `migrate` followed by `remove foo --yes` removes only the entry and every other project file is unchanged.
  - [ ] In a throwaway temp directory, `update foo --approved` on a migrated entry never touches files outside `.agents/vendor/foo`.
  - [ ] Entries with `path` set to an empty string, `.`, `../victim` or an absolute path make `update`, `remove` and `restore` exit non-zero and delete nothing.
  - [ ] Tests cover all 4 path values for all 3 commands.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DATA-002] Reject skill names that are not plain names in the CLI add and remove commands
- Type: Liability
- Category: B Data and Privacy
- Severity: P0
- Effort: S
- Confidence: High
- Evidence:
  - `bin/build-forge.js:2366`
  - `bin/build-forge.js:2384-2396`
  - `bin/build-forge.js:2389`
  - `bin/build-forge.js:2329-2341`
  - Repro in scratch projects: `remove ..` deleted all of `.agents`, `remove ../..` deleted the whole project folder, `remove ./atomic-commits` removed a core skill without `--force`, and `add ../bin` copied the package `bin/` into `.agents/bin`.
- Problem: `removeCommand` and `addCommand` join the raw argument to the skills folder and never check that it is a plain skill name. `remove` then deletes the resolved path recursively.
- Impact: One mistyped or generated argument deletes the user's whole project. The core skill guard can also be bypassed.
- Fix: In `bin/build-forge.js`, add a `isValidSkillName` helper that accepts only `^[a-z0-9]+(-[a-z0-9]+)*$`, call it first in `addCommand` and `removeCommand`, and exit 1 with a clear message when it fails. Keep a second guard before `fs.rmSync` that checks `path.dirname(path.resolve(skillDir))` equals the resolved skills folder. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `remove ..`, `remove ../..`, `remove .`, `remove ./atomic-commits` and `remove /tmp/x` exit 1 and delete nothing.
  - [ ] `add ../bin` exits 1 and writes nothing.
  - [ ] `remove <optional-skill>` and `add <optional-skill>` still work.
  - [ ] A test file covers each case above.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DATA-003] Stop branchflow cleanup from deleting uncommitted work in a worktree
- Type: Liability
- Category: B Data and Privacy
- Severity: P0
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:653-656`
  - Repro in a scratch repo: `start --worktree`, commit, `merge-local`, then add `notes.txt` and edit a tracked file in the worktree. `cleanup --phrase "yes delete branch one"` exited 0 and the worktree with both changes was gone.
- Problem: `cmd_cleanup` runs `git worktree remove --force` without checking the worktree for uncommitted or untracked files. Git refuses this without `--force`, so the script removes git's own protection.
- Impact: Unsaved user work in the worktree is lost for good, with a success message.
- Fix: In `cmd_cleanup` in `skills/feature-delivery/scripts/branchflow.py`, run `git status --porcelain` inside the worktree first. If it prints anything, list the files, exit 1 and delete nothing. Then call `git worktree remove` without `--force` and stop when it fails. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, `cleanup` with an untracked file in the worktree exits 1, and the file, worktree and branch still exist.
  - [ ] In a throwaway temp repo, `cleanup` with a modified tracked file in the worktree exits 1 and keeps the change.
  - [ ] `cleanup` with a clean, merged worktree still removes the worktree and branch.
  - [ ] `tests/test_branchflow.py` covers the 3 cases.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [DATA-004] Keep adopted contracts intact when a blueprint is split into parts
- Type: Liability
- Category: B Data and Privacy
- Severity: P0
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/blueprint.py:465-479`
  - `skills/project-blueprints/scripts/blueprint.py:37-40`
  - `skills/project-blueprints/scripts/blueprint.py:115-120`
  - `skills/project-blueprints/scripts/blueprint.py:130-137`
  - Repro in a scratch project: `adopt` of a 300 line custom block wrote `ui.md` and `ui-part-2.md`. The next `extract` left 79 of the 300 lines, and a second `extract` left 0.
- Problem: `cmd_adopt` splits the merged file every 250 lines, so the `BEGIN CUSTOM: contracts` marker and its `END` marker land in different files. `cmd_extract` only finds complete blocks in the primary file, so it treats the user text as generated and overwrites it.
- Impact: User-written contracts disappear without a warning after a normal `extract`. `adopt` has already replaced the text in the source file with a pointer.
- Fix: In `skills/project-blueprints/scripts/blueprint.py`, split only the generated lines and never a custom block. Write the whole `contracts` block to the primary file in `cmd_adopt`, even when that file passes 250 lines, or write 1 complete custom block per part file. Make `cmd_extract` collect custom blocks from every `<area>*.md` part, and exit 1 without writing when it finds a `BEGIN CUSTOM` marker with no matching `END`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, adopting a 300 line block and running `extract` twice keeps all 300 lines byte for byte.
  - [ ] `extract` on a file with an unclosed custom block exits 1 and changes no file.
  - [ ] `tests/test_blueprint_lifecycle.py` covers a block longer than 250 lines.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DATA-008] Stop refs.py fetch from deleting the folder given with --out
- Type: Liability
- Category: B Data and Privacy
- Severity: P0
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:339-360`
  - `skills/extend-pipeline/scripts/refs.py:373-375`
  - `skills/extend-pipeline/SKILL.md:48`
  - Repro: `refs.py fetch <url> --out out`, where `out` held `my-notes.txt`, exited 0 and `my-notes.txt` was gone. The same happened with a URL that does not exist, with exit 1.
- Problem: `git clone` refuses a folder that is not empty. `git_clone_or_fetch` treats that as a missing commit, deletes the whole folder, and tries again.
- Impact: `--out .` or `--out` with any folder that has content deletes everything in it, with no question. The skill tells agents to use this option.
- Fix: In `cmd_fetch` in `skills/extend-pipeline/scripts/refs.py`, exit 1 before any git call when `--out` exists and is not empty. In `git_clone_or_fetch`, clone into a new temp folder and move the result, so that it never deletes a folder that it did not create. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `fetch --out` with a folder that holds a file exits 1 and keeps the file.
  - [ ] The same holds when the URL does not exist.
  - [ ] `fetch --out` with a new or empty folder works for a branch, a tag and a commit SHA.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### P1 tasks (35)

**Category A: Security**

### [SEC-001] Make refs.py vet flag remote publishing commands
- Type: Inconsistency
- Category: A Security
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/references/vetting.md:26-27`
  - `skills/extend-pipeline/scripts/refs.py:594-607`
  - `skills/extend-pipeline/scripts/refs.py:646-658`
  - Repro: `refs.py vet` on a skill whose code block contains `git push`, `npm publish` and `docker push` reported none of them.
- Problem: `vetting.md` says the scan reports remote publishing commands. `run_vet_scan` has patterns for install, credential, path escape and network commands only.
- Impact: A reviewer trusts a clean scan and approves a third-party skill that tells the agent to push code or publish a package.
- Fix: In `skills/extend-pipeline/scripts/refs.py`, add a `VET_CODE_PUBLISH_PATTERNS` regex for `git push`, `npm publish`, `pnpm publish`, `yarn publish`, `docker push`, `twine upload` and `gh release create`. Report a match in code as HIGH. Move the 4 repeated pattern checks into 1 helper used by both branches. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `vet` reports a HIGH finding with file and line for each command listed above, in fenced code and in inline code.
  - [ ] The word "push" in plain prose does not produce a HIGH finding.
  - [ ] `tests/test_vet.py` covers each command.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [SEC-002] Refuse symlinks when refs.py copies a third-party skill
- Type: Liability
- Category: A Security
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:871-873`
  - `skills/extend-pipeline/scripts/refs.py:383-389`
  - `skills/extend-pipeline/scripts/refs.py:1167`
  - `skills/extend-pipeline/scripts/refs.py:1250`
  - Repro: `add` from a source with a symlink to a file outside the source copied that file's content into the vendor folder. `vet` did not report the symlink.
- Problem: `shutil.copytree` follows symlinks by default, and the vet scan never reports links. A source can point a link at any file the user can read.
- Impact: A third-party skill can pull private local files into the project, where they may be committed or read by an agent.
- Fix: In `skills/extend-pipeline/scripts/refs.py`, walk the source before copying and exit 1 when any entry is a symlink that resolves outside the source folder. Report every symlink in `run_vet_scan` as HIGH. Use the same check for `fetch`, `add`, `update` and `restore`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `add` from a source with a link to a file outside the source exits 1 and creates no vendor folder.
  - [ ] `vet` lists each symlink as HIGH with its target.
  - [ ] Tests cover a file link and a directory link, and skip on Windows only when links cannot be created.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [SEC-003] Install only the exact content that was vetted, and stop on HIGH findings
- Type: Liability
- Category: A Security
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:851-858`
  - `skills/extend-pipeline/scripts/refs.py:863-873`
  - `skills/extend-pipeline/scripts/refs.py:1155-1167`
  - Repro: `refs.py add ... --approved` installed a source with 3 HIGH findings and exit 0.
- Problem: `fetch` and `vet` run on 1 clone, then `add` clones the branch again and installs that second copy. `add` prints the finding counts but never compares the commit with the reviewed one, and never stops on HIGH findings. `update` works the same way.
- Impact: Upstream can change between review and install, so unreviewed instructions reach the agent. The user's approval covers content that was not installed.
- Fix: In `cmd_add` and `cmd_update` in `skills/extend-pipeline/scripts/refs.py`, add `--commit <sha>` and require it for git sources. Exit 1 when the fetched commit differs. When HIGH findings exist, exit 1 unless `--accept-high` is passed, and print each HIGH finding in full. Update `skills/extend-pipeline/SKILL.md` to pass both flags. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `add --approved` for a git source without `--commit` exits 1 and says which commit to review.
  - [ ] `add --commit <old sha>` installs that commit even after the branch moved, or exits 1.
  - [ ] A source with a HIGH finding is not installed without `--accept-high`.
  - [ ] The commands in `skills/extend-pipeline/SKILL.md` match the new flags.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: SEC-001, SEC-002

### [SEC-005] Do not print matched secret text when blueprint.py finds a secret
- Type: Liability
- Category: A Security
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/blueprint.py:109-113`
  - `skills/project-blueprints/scripts/blueprint.py:421-425`
  - `skills/project-blueprints/scripts/analyzers/common.py:36-43`
  - Repro with a dummy value: `extract` and `adopt` printed the matched text to stderr.
- Problem: When the secret scan finds a match, `cmd_extract` and `cmd_adopt` put the matched text itself in the error message.
- Impact: The secret lands in terminal history, CI logs and agent transcripts. The scan exists to prevent exactly that.
- Fix: Change `scan_for_secrets` in `analyzers/common.py` to return a pattern name and a line number, never the text. Print those in both error messages in `blueprint.py`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `extract` and `adopt` on a fixture with a dummy secret exit 1, and neither stdout nor stderr contains the dummy value.
  - [ ] The message names the secret type, the file or block, and the line.
  - [ ] `tests/test_project_blueprints.py` checks that the value is absent from the output.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [SEC-006] Use 1 shared secret pattern list that covers common token formats
- Type: Liability
- Category: A Security
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/analyzers/common.py:20-25`
  - `skills/project-bootstrap/scripts/render.py:50-60`
  - `skills/project-readme/scripts/check_readme.py:46-55`
  - Repro with generated dummy values: the blueprint scan missed EC and OpenSSH private key headers, fine-grained GitHub tokens, Google API keys, Slack tokens, hyphenated AI provider keys, and a password inside a database URL. It found the classic GitHub token control value.
- Problem: 3 skills keep 3 different secret lists. Each list misses formats that another one finds. For example, `render.py` has no rule for GitHub or AWS keys. The blueprint list guards text that is written to files meant to be committed.
- Impact: `extract` and `adopt` can write a real key into `.agents/blueprints/`, which is then committed and read by agents.
- Fix: Agree 1 pattern list with a name per pattern, covering at least the 3 current lists and the missed formats above. Each skill ships alone, so keep a copy in each script and add a test that fails when the copies differ. Files: `analyzers/common.py`, `render.py`, `check_readme.py`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Each missed format above is detected by all 3 scripts, using dummy values built at test run time.
  - [ ] A test fails when the 3 lists differ.
  - [ ] No test file contains a complete value that matches GitHub push protection.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: SEC-005

**Category B: Data and Privacy**

### [DATA-005] Check the fetched subpath before refs.py update deletes the installed copy
- Type: Liability
- Category: B Data and Privacy
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:1136-1138`
  - `skills/extend-pipeline/scripts/refs.py:1165-1167`
  - `skills/extend-pipeline/scripts/refs.py:1247-1250`
  - Repro in a scratch project: `update x --approved` with a subpath that no longer exists upstream deleted the installed folder, then crashed with FileNotFoundError.
- Problem: `cmd_update` deletes the installed reference first and copies second. It never checks that the fetched subpath exists. `cmd_restore` uses the same order.
- Impact: An upstream rename leaves the project without the skill, and with a lock and yaml entry that no longer match the disk.
- Fix: In `skills/extend-pipeline/scripts/refs.py`, exit 1 when `fetched_skill_dir` is not a directory. Copy to a temporary sibling folder first, then swap it in with a rename and delete the old copy last. Use the same helper in `cmd_restore`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `update x --approved` with a missing upstream subpath exits 1, prints the missing subpath, and the installed files, yaml and lock are unchanged.
  - [ ] A copy failure part way through leaves the old copy in place.
  - [ ] Tests cover `update` and `restore`.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: DATA-001

### [DATA-006] Ask before the CLI removes a skill that the package did not install
- Type: Liability
- Category: B Data and Privacy
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `bin/build-forge.js:2383-2396`
  - `bin/build-forge.js:484-485`
  - Repro in a scratch project: `remove my-own` deleted a hand-written skill folder that is not in the lock file, with no question and no backup.
- Problem: `removeCommand` accepts any existing folder in `.agents/skills`, including generated convention skills and skills the user wrote. It deletes them without a confirmation, a modified check or a backup.
- Impact: Users can lose their own skill text. `update` protects local edits, so users expect `remove` to do the same.
- Fix: In `removeCommand` in `bin/build-forge.js`, refuse a skill that is not in the lock's `_installed` list. For an installed skill with changed or extra files, list them and require `--yes` (already parsed, never used) or save a patch to `.agents/work` with `generateSkillPatch` first. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `remove my-own` exits 1 and keeps the folder when the skill is not in the lock.
  - [ ] `remove <optional-skill>` with a local edit needs `--yes`, and names the edited files.
  - [ ] `remove <optional-skill>` with no edits works as before.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: DATA-002

**Category C: Correctness and Bugs**

### [BUG-001] Exit with an error on unknown CLI commands and flags
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `bin/build-forge.js:455`
  - `bin/build-forge.js:504-505`
  - `bin/build-forge.js:511-516`
  - `bin/build-forge.js:2441-2442`
  - Repro in scratch projects: `verfy` ran a full install, `update --dryrun` changed files, and `install --dry-run` installed everything.
- Problem: An unknown command falls back to `install`, and unknown flags are ignored. `--dry-run` is parsed for every command, but `install` never receives it.
- Impact: A typo in a read-only command writes files. A user who asks for a preview gets a real change.
- Fix: In `parseArgs` in `bin/build-forge.js`, collect unknown commands and flags, and make `main` print them with the usage text and exit 1. Keep a bare call and a bare `--force` as `install`. Give `install` a real `--dry-run` that lists actions and writes nothing, or reject the flag for commands that do not support it. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `build-forge verfy` exits 1, names the unknown command, and writes nothing.
  - [ ] `build-forge update --dryrun` exits 1 and changes nothing.
  - [ ] `build-forge install --dry-run` writes nothing.
  - [ ] A call with no arguments and a call with only `--force` still install.
  - [ ] `tests/test_cli_flags.py` covers each case.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [BUG-002] Do not record package hashes for skills that install kept
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `bin/build-forge.js:589-592`
  - `bin/build-forge.js:606-622`
  - `tests/test_update.py:342-377`
  - Repro: a clean older install, then a plain `install` with the new package, then `update --dry-run` was blocked by "has local modifications" for 8 skills that nobody edited. Without the plain `install`, `update --dry-run` had no block.
- Problem: `install` keeps existing skill folders but writes the new package hashes and version for them in the lock. The older, unedited files then look like local edits.
- Impact: Users who run `install` before `update` are told to keep or overwrite edits they never made. Many will choose `--force`, which also discards real edits.
- Fix: In `installCommand` in `bin/build-forge.js`, when a skill is kept and the old lock has entries for it, carry those entries over unchanged. Write package hashes only for skills that were copied, or whose files on disk equal the package. When there is no old lock, keep the current behavior. `test_10_d1` in `tests/test_update.py` checks the no-lock case, so extend it instead of deleting it. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A clean older install followed by `install` and `update --dry-run` reports 0 local modifications.
  - [ ] A kept skill with a real edit is still reported as modified by `verify`.
  - [ ] `test_10_d1` still passes, and a new test covers the old-lock case.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-002

### [BUG-004] Prove a merge with git merge-base instead of git branch --contains
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:525-531`
  - `skills/feature-delivery/scripts/branchflow.py:636-646`
  - Repro in a scratch repo: after `merge-local --into other`, `sync-main` printed "Confirmed merge commit ... is present on 'main'" although `main` did not have it, and `cleanup` then deleted the task branch. The commits were still on `other` at that point.
- Problem: `git branch <name> --contains <sha>` exits 0 even when the branch does not contain the commit; it only prints nothing. Both checks read the exit code, so they always pass.
- Impact: `cleanup` deletes a branch that never reached the default branch, and tells the user the merge is confirmed. If the other target branch is dropped later, the work is reachable only through the reflog.
- Fix: In `skills/feature-delivery/scripts/branchflow.py`, replace both calls with `git merge-base --is-ancestor <merge_sha> <default branch>` and treat only exit code 0 as proof. Put it in 1 helper used by `cmd_sync_main` and `cmd_cleanup`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, after `merge-local --into other`, `sync-main` prints that the commit is not on `main`.
  - [ ] In the same repo, `cleanup` exits 1 and keeps the task branch.
  - [ ] `cleanup` after a real merge or squash merge into the default branch still works.
  - [ ] `tests/test_branchflow.py` covers the 3 cases.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [BUG-005] Run the pre-merge check on the task branch, not on the current branch
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:457-466`
  - Repro in a scratch repo: `merge-local` started from `main` ran the check on `main`, passed, and merged a task branch that breaks the check.
- Problem: `cmd_merge_local` runs `commands.check` in whatever is checked out. It never switches to the task branch and does not test the merge result.
- Impact: Broken code reaches the base branch behind a green check.
- Fix: In `cmd_merge_local`, check out the task branch before the check, or run it in the task worktree when there is one. Exit 1 when the task branch does not contain the tip of the target branch, so that the checked tree equals the merged tree. Return to the original branch on failure. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, starting `merge-local` from `main` with a task branch that fails the check exits 1 and `main` is unchanged.
  - [ ] A task branch that is behind the target exits 1 and says to run `sync`.
  - [ ] The check runs inside the worktree when the task uses one.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001, ERR-001

### [BUG-006] Stop branchflow start from replacing the state of an active task
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:220-226`
  - `skills/feature-delivery/scripts/branchflow.py:249-260`
  - `skills/feature-delivery/scripts/branchflow.py:563-566`
  - Repro in a scratch repo: `start --name one`, then `start --name two`, then `resume --task one` failed with "State task 'two' does not match requested 'one'".
- Problem: `branch-state.json` holds 1 task. `cmd_start` overwrites it without checking for an active or parked task.
- Impact: A parked task cannot be resumed, cleaned up or merged with the tool, although `park` tells the user that it can be resumed later.
- Fix: Store tasks in a map keyed by slug with a `current` field in `.agents/work/branch-state.json`, and read the old single-task format as 1 entry. Make `resume --task`, `cleanup`, `abandon` and `status` use the map. A smaller fix is to make `start` exit 1 while another task is not `merged`, `cleaned` or `abandoned`, but stacked branches need the map. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, `start one`, `park`, `start two`, `park`, `resume --task one` switches to `feat/one`.
  - [ ] An old single-task state file still works.
  - [ ] A stacked branch keeps its parent's state.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [BUG-007] Use the fetched remote base in branchflow start and sync
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:232-247`
  - `skills/feature-delivery/scripts/branchflow.py:395-396`
  - `skills/feature-delivery/scripts/branchflow.py:418-425`
  - Repro in a scratch repo with a remote ahead of local `main`: `start` branched from the old local commit, and `sync` merged the old local base and reported success.
- Problem: Both commands fetch the remote base and then use the local branch name, which `git fetch` does not move.
- Impact: Task branches start from old code, and `sync` says a branch is up to date when it is not. Conflicts appear late, at merge time.
- Fix: After a successful fetch, use `<remote>/<base>` when the local base is an ancestor of it, in `cmd_start` and `cmd_sync`. When the local base has its own commits, exit 1 and explain. Print the short commit used. Warn when the fetch fails. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo with a remote ahead of local `main`, `start` creates the branch at the remote tip.
  - [ ] `sync` brings the remote commits into the task branch.
  - [ ] With no remote or with `--no-fetch`, the local base is used and the output says so.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [BUG-008] Make branchflow sync work on the task branch only
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:383-385`
  - `skills/feature-delivery/scripts/branchflow.py:402-430`
  - Repro in a scratch repo: `sync` run while `main` was checked out printed "Successfully merged 'main' into 'feat/one'", and `feat/one` had not changed.
- Problem: `cmd_sync` takes the branch name from the state file but runs `git merge` or `git rebase` on whatever is checked out. It also does not check for a dirty tree.
- Impact: The user is told the branch is synced when it is not. With `sync: rebase`, the wrong branch can be rewritten.
- Fix: In `cmd_sync`, compare `get_current_branch(root)` with the task branch and exit 1 with a `git switch` hint when they differ. Exit 1 on a dirty tree. Run in the worktree when the state has one. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, `sync` from `main` exits 1 and changes no branch.
  - [ ] `sync` with uncommitted changes exits 1.
  - [ ] `sync` on the task branch still merges or rebases per the profile.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [BUG-009] Find branch workflow state from inside a task worktree
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:46-56`
  - `skills/feature-delivery/scripts/branchflow.py:240-245`
  - `skills/feature-delivery/scripts/branchflow.py:297-300`
  - Repro in a scratch repo: `start --worktree`, then `handoff` inside the new worktree failed with "No branch workflow state found".
- Problem: State is saved under the main checkout, but inside a worktree `git rev-parse --show-toplevel` returns the worktree path. The state file is not there.
- Impact: Every command fails in the folder where the user works. `guard` also finds no state there, so it exits 0.
- Fix: In `get_state_file`, resolve the main checkout with `git rev-parse --path-format=absolute --git-common-dir` and use its parent folder. Keep `get_repo_root` for commands that act on the working tree. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, `status`, `guard`, `handoff` and `sync` work inside a worktree made by `start --worktree`.
  - [ ] The commands still work in a normal checkout and in a subfolder.
  - [ ] `tests/test_branchflow.py` covers `handoff` in a worktree.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [BUG-011] Fail refs.py restore when the pinned commit cannot be checked out
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:1239-1250`
  - `skills/extend-pipeline/scripts/refs.py:1252-1255`
  - Repro: `restore` with a commit that does not exist upstream installed the current HEAD content, then failed verification with an empty reason, and left the wrong files in place.
- Problem: `cmd_restore` ignores the result of `git checkout <pinned commit>` and copies whatever is checked out. The failure message prints stderr, but `verify` writes its errors to stdout.
- Impact: Unreviewed upstream content replaces the pinned skill, and the user gets no reason.
- Fix: In `cmd_restore` in `skills/extend-pipeline/scripts/refs.py`, exit 1 when the checkout fails, before touching the installed folder. Hash the fetched copy against the lock before the swap. Print both stdout and stderr of `verify` on failure. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `restore` with a missing commit exits 1 and leaves the installed files unchanged.
  - [ ] The message names the reference and the commit.
  - [ ] A failed verification prints the file names that differ.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: DATA-001

### [BUG-012] Leave .git out of installed references and their hashes
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:871-877`
  - `skills/extend-pipeline/scripts/refs.py:1247-1250`
  - Repro: `add` of a whole repo copied `.git` into `.agents/vendor/<name>`. A later `restore` of the same pinned commit always failed verification, because `.git` differs in every clone.
- Problem: `add`, `update` and `restore` copy the full clone, and the lock file hashes every file in it, including `.git`.
- Impact: Any reference without a subpath cannot be restored, and an embedded repository confuses the user's own git commands.
- Fix: In `skills/extend-pipeline/scripts/refs.py`, pass `ignore=shutil.ignore_patterns('.git')` to every `copytree` of a skill source, and skip `.git` in `compute_dir_hashes`. Ignore `.git` keys in old lock files during `verify`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, `add` of a whole repo creates no `.git` in the vendor folder.
  - [ ] `add`, delete the folder, `restore` ends with exit 0.
  - [ ] A lock file with old `.git/...` keys still verifies.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: DATA-001

### [BUG-014] Keep other areas in the manifest when extract runs with --areas
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/blueprint.py:92-94`
  - `skills/project-blueprints/scripts/blueprint.py:162-172`
  - `skills/project-blueprints/scripts/blueprint.py:194-201`
  - Repro: `extract --areas data` reduced `manifest.json` to `data` only. After a change to `src/theme.css`, `stale --fail` said all blueprints were up to date.
- Problem: A partial extract rewrites `manifest.json` and `candidates.md` from scratch with only the selected areas.
- Impact: The stale and drift checks go silent for every other area, so agents work from outdated facts.
- Fix: In `cmd_extract` in `blueprint.py`, load the old manifest and replace only the entries for the areas that ran. Do the same for `candidates.md`, using the `area` field of each candidate. Drop entries for areas that are no longer detected only on a full run. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] After a full `extract`, `extract --areas data` keeps the entries of the other areas.
  - [ ] `stale --fail` exits 1 after a token source changes, also after a partial extract.
  - [ ] `candidates.md` keeps candidates from areas that did not run.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-015] Record dark tokens inside prefers-color-scheme blocks as dark
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/analyzers/tokens.py:58-69`
  - `skills/project-blueprints/scripts/analyzers/tokens.py:101-106`
  - Repro: with `:root { --bg: white }` and `@media (prefers-color-scheme: dark) { :root { --bg: black } }`, `tokens.md` listed black as the light value and lost the real light value.
- Problem: The analyzer reads 1 line at a time with no nesting. `:root` inside a dark media block sets the scope back to light.
- Impact: `tokens.md` states wrong colors as verified facts for the most common way to write a dark theme in CSS.
- Fix: In `analyzers/tokens.py`, track a stack of open blocks by counting braces. Take the scope from the innermost theme selector, and let an enclosing dark media block win over a plain `:root`. Handle several braces on 1 line. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] The example above gives light `white` and dark `black`.
  - [ ] `.dark`, `[data-theme="dark"]` and `@theme` blocks give the same result as before.
  - [ ] Tests cover the media block, a 1 line block and nested rules.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-022] Keep accepted and dropped decisions when legacy_import.py inventory --write runs again
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/legacy_import.py:1239-1257`
  - `skills/project-bootstrap/scripts/legacy_import.py:1493-1499`
  - Repro: L003 was dropped with a reason and L001 was accepted. After a second `inventory --write`, both were `pending` again and the reason was gone.
- Problem: `cmd_inventory` classifies everything again and rewrites the ledger. It does not carry over status and reason from the old one. A drop also replaces the statement text in the ledger with the reason, so the row cannot be matched by text.
- Impact: Users review the same statements again, and the record of why a rule was dropped is lost.
- Fix: In `legacy_import.py`, read the old ledger in `cmd_inventory` and copy `status` and `reason` to statements with the same file and normalized text. Keep the statement text and the reason in separate ledger columns. Read old ledgers without the new column. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp directory, accept, drop, then `inventory --write` keeps both decisions and the reason.
  - [ ] A dropped row still shows its original text.
  - [ ] A new statement in the source is added as `pending`.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-023] Store each accepted legacy rule exactly once
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/legacy_import.py:1524-1541`
  - `skills/project-bootstrap/scripts/legacy_import.py:1530-1532`
  - Repro: with no profile, `apply --accept L001` marked the statement accepted and stored it nowhere. With a profile, accepting L002 twice added the same rule text under 2 IDs.
- Problem: `cmd_apply` marks a rule as accepted even when there is no profile to write to. It also does not check whether the statement was accepted before, and gives a repeated rule a new ID.
- Impact: The coverage score says a rule is kept when it is lost, or the profile fills with duplicates.
- Fix: In `cmd_apply`, exit 1 before any change when a `rule-candidate` is accepted and `.agents/project-profile.yaml` does not exist. Skip statements that are already `accepted`, and skip a rule when the same text is already in `rules`, with a note for each. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] With no profile, `apply --accept L001` exits 1 and the ledger is unchanged.
  - [ ] Accepting the same ID twice leaves 1 rule in the profile.
  - [ ] Dropping and accepting notes still works without a profile.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: BUG-022

### [BUG-027] Skip .agents and ignored files in the hazard sweep and in pack probes
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/hazard_sweep.py:32-46`
  - `skills/project-bootstrap/scripts/packs.py:119-126`
  - `skills/project-bootstrap/scripts/hazard_sweep.py:178-180`
  - Repro on a fresh install: 33 raw color violations came from `.agents/skills/scaffold-app/assets/tokens.base.css`, and a gitignored `.env` was reported as committed. `packs.py apply web-hazards --yes` then added an exception for that `.env`.
- Problem: Both tools walk the disk instead of asking git. They scan the installed skills themselves and treat an ignored local `.env` as a committed file.
- Impact: New users see dozens of false violations in the first setup step. The automatic exception for `.env` disables the rule if the file is committed later.
- Fix: Add 1 file listing helper that uses `git ls-files --cached --others --exclude-standard` in a repo and falls back to `os.walk`. Always skip `.agents`, `.claude`, `.cursor`, `.gemini` and `.windsurf`. For `forbid_file` rules, use only tracked files. Use the helper in `hazard_sweep.py`, `packs.py` and `run_rule_checks.py`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] The sweep on a fresh install of an empty app reports 0 violations.
  - [ ] A gitignored `.env` is not reported, and a tracked `.env` is.
  - [ ] `packs.py apply web-hazards --yes` adds no exception for an ignored file.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: BUG-026

### [BUG-028] Make the web rule packs cover source folders other than src
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/references/rule-packs/web-hazards.yaml:48-55`
  - `skills/rules-to-tests/scripts/run_rule_checks.py:111-124`
  - Repro: with `web-hazards` applied, `run_rule_checks.py` passed `web-no-raw-eval` although `app/page.js` contained `eval(x)`.
- Problem: The pack rules include only `src/**`. The runner passes a rule that matched 0 files without a word.
- Impact: Projects with code in `app/`, `pages/`, `lib/` or a workspace folder get a green security check that read nothing.
- Fix: Have `packs.py` replace the `src/**` prefix with the folders in `structure.layers`, or with the folders that `detect_stack.py` finds. In `run_rule_checks.py`, print a warning with the rule ID when a rule matches 0 files, and add `--strict-coverage` to exit 1. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a project with code in `app/`, the example above fails the check.
  - [ ] A rule that matches 0 files prints a warning.
  - [ ] A project that uses `src/` gets the same include patterns as before.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: BUG-026

### [BUG-033] Make the strict legal placeholder check pass on a fresh install
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/legal-and-settings-pages/scripts/check_legal_placeholders.py:18-19`
  - `skills/legal-and-settings-pages/scripts/check_legal_placeholders.py:4-5`
  - `skills/legal-and-settings-pages/scripts/check_legal_placeholders.py:55-60`
  - Repro on a fresh install: `--strict` exited 1 with 12 markers in 3 files that ship with Build Forge. `--include` failed with "unrecognized arguments".
- Problem: The script scans `.agents/`, where its own docs explain the markers. The header also documents an `--include` option that does not exist.
- Impact: The strict check can never pass, so teams drop it and may ship legal pages with open placeholders.
- Fix: Add `.agents`, `.claude`, `.cursor`, `.gemini` and `.windsurf` to `IGNORE_DIRS`, and keep the separate read of `.agents/legal-config.yaml`. Implement `--include GLOB`, or remove it from the header. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `--strict` exits 0 on a fresh install with no legal pages.
  - [ ] A `[TODO: ...]` marker in `src/privacy.tsx` still exits 1.
  - [ ] Every option in the header works.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category D: Error Handling and Resilience**

### [ERR-001] Fail loudly when the project profile cannot be read
- Type: Liability
- Category: D Error Handling and Resilience
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:79-88`
  - `skills/feature-delivery/scripts/branchflow.py:457-463`
  - `skills/project-blueprints/scripts/blueprint.py:50-58`
  - Repro in a scratch repo with `commands.check: "false"`: `merge-local` was blocked with PyYAML installed. With PyYAML missing it merged and exited 0, without running the check or printing a warning.
- Problem: `load_profile` in both scripts returns an empty profile when PyYAML is missing or the YAML is broken. All project settings, including the check command, are then skipped in silence.
- Impact: A branch that fails the project's own check is merged, and the user believes the check ran.
- Fix: In `branchflow.py` and `blueprint.py`, return an empty profile only when the file does not exist. When the file exists and PyYAML is missing or parsing fails, print the reason and exit 1. Use the message the other scripts use: `PyYAML is required: pip install pyyaml`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] With an existing profile and no PyYAML, `merge-local` exits 1 and merges nothing.
  - [ ] With a broken profile, `branchflow.py status` and `blueprint.py extract` exit 1 and name the file.
  - [ ] With no profile file, both scripts work as before.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [ERR-003] Fail check_preservation.py when a git ref does not exist
- Type: Liability
- Category: D Error Handling and Resilience
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/check_preservation.py:90-101`
  - `skills/project-bootstrap/scripts/check_preservation.py:122-127`
  - `skills/project-bootstrap/scripts/check_preservation.py:266-279`
  - Repro: `check_preservation.py --base no-such-ref` printed "Preservation check passed" and exited 0.
- Problem: Git errors are turned into an empty file list and empty content, so a wrong ref looks like nothing was removed.
- Impact: The gate that protects user-written lines passes when it checked nothing. A typo in CI disables it for good.
- Fix: In `skills/project-bootstrap/scripts/check_preservation.py`, resolve `--base` and `--head` with `git rev-parse --verify <ref>^{commit}` at the start and exit 2 with the ref name when that fails. Let `read_git_file` return empty text only when the path does not exist at that ref. Print how many files were compared. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `--base no-such-ref` and `--head no-such-ref` exit 2 and name the ref.
  - [ ] A run outside a git repository exits 2.
  - [ ] A valid run prints the number of files compared.
  - [ ] `tests/test_check_preservation.py` covers the bad refs.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category E: Inconsistencies**

### [INC-001] Make branchflow enforce the approval and sync gates that branch-mode.md describes
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `skills/feature-delivery/references/workflows/branch-mode.md:36-37`
  - `skills/feature-delivery/references/workflows/branch-mode.md:97-106`
  - `skills/feature-delivery/scripts/branchflow.py:435-463`
  - `skills/feature-delivery/scripts/branchflow.py:474-479`
  - `skills/feature-delivery/scripts/branchflow.py:724`
  - `skills/feature-delivery/scripts/branchflow.py:740-747`
- Problem: The doc says only an approved, synced branch is merged and that squash messages pass `check_commit_message.py`. The code never reads `--approved`, has no command that sets `approved` or `changes-requested`, does not check sync, and never runs the message check. `--delete-remote` is parsed and ignored, and a squash message always starts with `feat`, even for a fix.
- Impact: Users rely on a gate that does not exist. An agent can merge right after `handoff` with no recorded approval.
- Fix: In `branchflow.py`, add `approve` and `request-changes` commands that set the state, and make `merge-local` exit 1 unless the state is `approved`. Store `type` in `cmd_start` and use it with `git.commit_format` for the squash message, then run `check_commit_message.py` on it. Remove `--approved` and `--delete-remote`, or make them work. Update `branch-mode.md` to match. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, `merge-local` before `approve` exits 1.
  - [ ] A squash merge of a `fix` task gives a `fix` commit that passes `check_commit_message.py`.
  - [ ] Every flag in `branchflow.py --help` changes behavior.
  - [ ] `branch-mode.md` names only commands, flags and checks that exist.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001, BUG-005

**Category H: Testing**

### [TEST-001] Run all test files in CI
- Type: Liability
- Category: H Testing
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/ci_check.py:1081-1090`
  - `scripts/ci_check.py:1197-1221`
  - Files in `tests/` that `scripts/ci_check.py` never names: test_branchflow, test_check_package, test_doctor_and_verify_agree_b5, test_dogfood, test_installed_skills_b2, test_merge_trail_policy, test_migrate_profile_formatting_b7, test_prune_obsolete_b4, test_saved_patch_b6. All 9 pass when run by hand (55 tests).
- Problem: `ci_check.py` lists test files by hand, and 9 of 42 are missing. One of them is the only test file for the branch workflow.
- Impact: A change can break `branchflow.py`, the updater's pruning or the saved patches while CI stays green.
- Fix: In `scripts/ci_check.py`, add the 9 files with the existing `run_unit_test_file`. Then add a check that compares `tests/test_*.py` on disk with the files that the script runs, and fails when 1 is missing. Do not replace the other runner functions here, because ARCH-006 does that.
- Acceptance criteria:
  - [ ] The CI output names all 42 test files.
  - [ ] Adding a new `tests/test_x.py` with no other change makes `ci_check.py` exit 1 and name the file.
  - [ ] The 9 files above run on every matrix leg.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: PERF-002

### [TEST-002] Test 0.1.0 upgrades against real 0.1.0 skills in CI
- Type: Liability
- Category: H Testing
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `tests/fixtures/create_old_install_fixture.py:34-53`
  - `tests/fixtures/create_old_install_fixture.py:82-85`
  - `.github/workflows/ci.yml:27-28`
  - `.github/workflows/publish.yml:17-18`
  - In a depth 1 clone, commit 5301f87 is missing and the fixture falls back: 1 file differs from the current skills, and it includes `project-readme`, which 0.1.0 did not have. With full history, 19 files differ.
- Problem: The fixture builder unpacks old skills from git history. When the commit is missing, it silently copies the current skills. The CI test job and the publish job use a shallow checkout, so they always take the fallback.
- Impact: CI does not test upgrades from 0.1.0 files at all, although the tests pass and are named for it.
- Fix: Set `fetch-depth: 0` for the checkout in the `test` job of `ci.yml` and in `publish.yml`. In `create_old_install_fixture.py`, pass `cwd=` the repo root to `git archive`, and raise an error in place of the fallback. The committed fixture in `tests/fixtures/old-install` is an alternative source that needs no history.
- Acceptance criteria:
  - [ ] The fixture builder fails with a clear message when commit 5301f87 is missing.
  - [ ] In CI, the generated fixture has no `project-readme` folder and differs from the current skills.
  - [ ] `tests/test_update.py` passes on all matrix legs.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [TEST-008] Install the skills that the eval tasks tell the agent to run
- Type: Liability
- Category: H Testing
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `tests/evals/scenarios/01-bootstrap-existing/task.md:6`
  - `tests/evals/scenarios/05-raw-hex/task.md:4`
  - `tests/evals/scenarios/06-commit-hygiene/task.md:3`
  - `tests/evals/scenarios/09-legacy-adoption/task.md:2-4`
  - `tests/evals/eval_utils.py:28-42`
  - `git ls-files tests/evals/fixtures` lists no top-level `skills/` folder in any fixture, and `copy_fixture` copies only the fixture.
- Problem: 4 scenarios tell the agent to run `python3 skills/...`, but the work folder has no `skills/` folder. Installed projects use `.agents/skills/`.
- Impact: The evals measure how an agent handles a missing file and not how it uses Build Forge.
- Fix: In `tests/evals/eval_utils.py`, install the current package into the work folder with `node bin/build-forge.js install`. Change the 4 `task.md` files to `.agents/skills/...`. Describe the step in `tests/evals/README.md`.
- Acceptance criteria:
  - [ ] After each `setup.py` run, every script path in that scenario's `task.md` exists in the work folder.
  - [ ] A test in `tests/test_eval_grader.py` checks this for all 11 scenarios.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

**Category J: Build, CI/CD, and Deploy**

### [PERF-002] Stop running the full CI suite inside itself
- Type: Improvement
- Category: J Build, CI/CD, and Deploy
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `tests/test_pycache_tolerance.py:98-115`
  - `tests/test_maintainer_tooling.py:246-259`
  - `.github/workflows/ci.yml:20`
  - The slowest job (Windows, Node 18) took 491 seconds in the last PR run on 2026-12-04 and 498 seconds in an earlier push run. The limit is 600. 2 local runs took 128 seconds on an idle machine and 10m33s on a busy one. The other 40 test files took 51 seconds together when run in parallel.
- Problem: 2 tests copy the repo and run `ci_check.py` again inside the copy. This is a large part of the run time, and the job limit is 10 minutes.
- Impact: A few more tests or a slow runner will push the job over the limit and block every merge. Local checks took from 2 to 10 minutes, depending on the load of the machine.
- Fix: Add `--only <check,...>` and `--structure` to `ci_check.py`. Make `test_pycache_tolerance.py` run only the cache and integrity checks, and make `test_maintainer_tooling.py` run only the placeholder check. Run independent test files in parallel with a process pool.
- Acceptance criteria:
  - [ ] No test starts a full `ci_check.py` run.
  - [ ] The slowest CI matrix leg takes under 5 minutes in 3 runs in a row.
  - [ ] Both tests still fail when their problem is added by hand.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [CI-001] Protect main and require approval for the release environment
- Type: Liability
- Category: J Build, CI/CD, and Deploy
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `MAINTAINING.md:118-124`
  - `.github/workflows/publish.yml:12`
  - `gh api repos/<owner>/BuildForge/branches/main/protection` returns 404 "Branch not protected". `rulesets` is `[]`. The `release` environment has `protection_rules: []`. Dependabot security updates are `disabled`.
- Problem: The maintainer checklist asks for branch protection, a tag ruleset and required reviewers on `release`. None of them is set.
- Impact: Anyone with write access, or a stolen token, can push to `main` or push a `v*` tag that starts the npm publish job with no approval.
- Fix: The owner must do this in the GitHub settings, because agents may not change repository settings. Protect `main` with a required pull request and the required checks `CI` and `commit-lint`, block force pushes, and apply the rules to admins. Add a tag ruleset for `v*`. Add a required reviewer to the `release` environment. Turn on Dependabot security updates. An agent can then verify the result.
- Acceptance criteria:
  - [ ] `gh api repos/<owner>/<repo>/branches/main/protection` lists `CI` and `commit-lint` as required checks.
  - [ ] `gh api repos/<owner>/<repo>/rulesets` lists a ruleset for `v*` tags.
  - [ ] The `release` environment lists a required reviewer.
  - [ ] `gh api repos/<owner>/<repo>` shows `dependabot_security_updates` as enabled.
  - [ ] `python3 scripts/dev.py repo-settings` shows OK for every row.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [CI-006] Publish to npm with trusted publishing and prove the workflow works
- Type: Liability
- Category: J Build, CI/CD, and Deploy
- Severity: P1
- Effort: M
- Confidence: High
- Evidence:
  - `.github/workflows/publish.yml:54-57`
  - `MAINTAINING.md:209`
  - `MAINTAINING.md:44`
  - The only run of `publish.yml` (2026-11-12) failed at `npm publish` with `ENEEDAUTH`. npm has `0.0.0-stage` and `0.2.0` only.
- Problem: The only run of the publish workflow failed for lack of npm credentials. The workflow expects a stored `NPM_TOKEN`, and the maintainer guide plans to replace it with trusted publishing.
- Impact: Releases depend on a manual publish, with no provenance from CI. A long-lived token would be a bigger risk.
- Fix: Read the current npm docs first. The owner sets up a trusted publisher for the package on npmjs.com for this repo, `publish.yml` and the `release` environment. Then remove `NODE_AUTH_TOKEN` from `publish.yml`, and use an npm version that supports trusted publishing. The owner makes the next release with a tag. Agents may not publish or push tags.
- Acceptance criteria:
  - [ ] `publish.yml` has no reference to `NPM_TOKEN`.
  - [ ] The next `v*` tag publishes from CI, and `npm view @v1006/build-forge` shows provenance.
  - [ ] `MAINTAINING.md` describes only this way to publish.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: CI-001, DEP-001

**Category Q: Documentation**

### [DOC-002] Add --update to the render commands in 3 skills
- Type: Inconsistency
- Category: Q Documentation
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/SKILL.md:107-110`
  - `skills/feature-delivery/references/workflows/incident-to-rule.md:41`
  - `skills/scaffold-app/SKILL.md:28`
  - `skills/project-bootstrap/scripts/render.py:965-970`
  - Repro: after a profile change, `render.py` without `--update` skipped the existing files and wrote `AGENTS.generated.md` instead.
- Problem: These steps say to re-render after a profile change, but leave out `--update`. Without it, `render.py` does not touch existing files.
- Impact: The new rule or reference never reaches `AGENTS.md`, and the agent reports that the step is done.
- Fix: Add `--update` to the 3 commands. In `render.py`, end with a clear line such as "N existing files were not updated, pass --update" when files were skipped. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Each documented command, run after a profile change on an installed project, updates `AGENTS.md`.
  - [ ] `rg 'render.py --profile' skills` shows `--update` in every step that follows a profile edit.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DOC-010] Say which version each README feature needs, or publish 0.3.0
- Type: Inconsistency
- Category: Q Documentation
- Severity: P1
- Effort: S
- Confidence: High
- Evidence:
  - `package.json:3`
  - `README.md:333`
  - `README.md:22-24`
  - `CHANGELOG.md:10`
  - `npm view @v1006/build-forge version` gives 0.2.0, and the only git tag is v0.2.0.
- Problem: The changelog dates 0.3.0 at 2026-11-14, but it is not tagged and not on npm. The README on GitHub documents its `project-readme` skill.
- Impact: The Quick Start installs 0.2.0, and `add project-readme` then fails with "not found in package".
- Fix: The owner decides. Option 1: publish 0.3.0 after the P0 fixes, following `MAINTAINING.md`. Agents may not tag or publish. Option 2: change the 0.3.0 heading to unreleased, and mark `project-readme` in `README.md` and `UPGRADING.md` as "from 0.3.0". Option 2 needs no change to `package.json`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Either `npm view @v1006/build-forge version` prints 0.3.0, or `README.md` marks every feature that is not in 0.2.0.
  - [ ] The date of each `CHANGELOG.md` release matches a git tag.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### P2 tasks (59)

**Category A: Security**

### [SEC-004] Stop git from reading a reference URL as an option
- Type: Liability
- Category: A Security
- Severity: P2
- Effort: S
- Confidence: Medium
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:342-346`
  - `skills/extend-pipeline/scripts/refs.py:353-355`
  - `skills/extend-pipeline/scripts/refs.py:1239-1240`
- Problem: The URL and ref from the command line or from `.agents/references.yaml` go into git commands with no `--` separator and no format check. A value that starts with `-` is read by git as an option.
- Impact: A crafted `references.yaml` in a cloned project could change how git runs when a user runs `restore` or `update`. This was found by reading and not exploited.
- Fix: In `skills/extend-pipeline/scripts/refs.py`, add a check that a URL is an existing local folder or starts with `https://`, `ssh://` or `git@`, and that a ref does not start with `-`. Add `--` before the URL in every `git clone` and `git remote add` call. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `add`, `update`, `restore` and `fetch` exit 1 for a URL or ref that starts with `-`.
  - [ ] Every `git clone` call in the file has `--` before the URL.
  - [ ] Tests cover a bad URL and a bad ref read from `references.yaml`.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category B: Data and Privacy**

### [DATA-007] Keep comments and formatting when tools add rules to the project profile
- Type: Liability
- Category: B Data and Privacy
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/legacy_import.py:1563-1565`
  - `skills/project-bootstrap/scripts/packs.py:454`
  - Repro in scratch projects: `legacy_import.py apply --accept L002 --yes` and `packs.py apply web-hazards --yes` each removed every comment from `.agents/project-profile.yaml`.
- Problem: Both tools load the profile with PyYAML and dump it again. PyYAML drops comments, quoting and blank lines.
- Impact: The profile template explains its keys in comments, and users add their own notes. The first pack or imported rule deletes all of them.
- Fix: Add 1 shared text-based writer in `skills/project-bootstrap/scripts/` that appends list items to the `rules`, `rule_packs`, `quality_gates` and `dropped_pack_rules` blocks and leaves all other lines alone. `migrate_profile.py` already edits the profile as text. Use the writer in `packs.py` and `legacy_import.py`, and reload the result with PyYAML to prove it parses to the expected data. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Applying a pack to a profile with comments leaves every existing line unchanged, and `diff` shows only added lines.
  - [ ] Accepting a legacy rule does the same.
  - [ ] The written file parses to the same data that the old dump gave.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category C: Correctness and Bugs**

### [BUG-003] Report the true installed version and the true failure reason in outdated
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `bin/build-forge.js:1787-1792`
  - `bin/build-forge.js:1794-1819`
  - Repro: in a folder with no lock file, `outdated` reported the running package version as installed.
- Problem: With no lock file, the command reports its own version as the installed one. Every npm failure, including a missing `npm` or a registry error, is reported as "Offline".
- Impact: Users see "up to date" for a project with nothing installed, and cannot tell a network problem from a broken npm setup.
- Fix: In `outdatedCommand` in `bin/build-forge.js`, print "not installed" when there is no lock and set `installed` to null in JSON. Pass on the real reason: `res.error.code`, a timeout, or the first line of `res.stderr`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] With no lock file, `outdated --json` gives `"installed": null`.
  - [ ] With `npm` missing from PATH, the message says npm was not found.
  - [ ] With a failing registry, the message holds the npm error and not only "Offline".
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [BUG-016] End 1 line type aliases on the same line in the data analyzer
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/analyzers/data.py:127-149`
  - Repro: `export type Id = string;` followed by a function listed the function's lines as fields of `Id`.
- Problem: After `export type` or `export interface`, the analyzer collects lines until one ends with `}`. A 1 line alias has no such line, so it swallows the code after it.
- Impact: `data.md` shows false fields with "high" confidence and misses types that follow the alias.
- Fix: In `analyzers/data.py`, close the entry at once when the first line ends with `;` and has balanced braces. Track brace depth instead of looking for a trailing `}`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `export type Id = string;` gives 1 entry with no fields.
  - [ ] A union type over several lines ends at its `;`.
  - [ ] An interface after an alias is listed.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-019] Remove silent file limits from the blueprint analyzers
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/analyzers/common.py:46-61`
  - `skills/project-blueprints/scripts/analyzers/auth.py:24-28`
- Problem: `find_files` stops after 1000 files and says nothing. `os.walk` order is not sorted for folders, so which files are kept can differ by machine. Auth detection looks at only the first 10 source files.
- Impact: Large projects get incomplete blueprints that claim to be verified. A project with its auth code in the 11th file has no `auth.md`.
- Fix: In `analyzers/common.py`, sort `dirnames`, and print a warning with the limit and the area when it is reached. In `analyzers/auth.py`, check all file names instead of 10. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A fixture with 1001 source files prints a warning that names the limit.
  - [ ] A fixture with `src/z/login.ts` after 10 other files is detected as having auth.
  - [ ] Two runs on the same tree give the same output.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-020] Check the cited text in blueprint.py verify, not only the line number
- Type: Improvement
- Category: C Correctness and Bugs
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/blueprint.py:214-215`
  - `skills/project-blueprints/scripts/blueprint.py:226-239`
  - Repro: `verify` printed "Verified 1 evidence entries" for blueprints that held several, because token table rows do not match either pattern.
- Problem: `verify` passes when the source file exists and the line number is at most 5 past its end. It never compares content, and it skips evidence in table rows.
- Impact: The command reports "All passed" for facts that no longer match the code.
- Fix: In `cmd_extract`, store a short hash or the trimmed text of each cited line in `manifest.json`. In `cmd_verify`, compare it, drop the 5 line slack, and read evidence from every format that the analyzers write, including tables. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Changing a cited line makes `verify` exit 1 and name the fact.
  - [ ] The verified count equals the number of evidence entries in all blueprint files.
  - [ ] Token table rows are counted.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: BUG-014

### [BUG-021] Delete outdated blueprint part files on extract
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/blueprint.py:126-146`
  - `skills/project-blueprints/scripts/blueprint.py:181-183`
- Problem: `extract` writes `<area>-part-N.md` files but never removes parts from an earlier, longer run. The index then lists every file in the folder.
- Impact: Agents read outdated facts from a leftover part that the index presents as current.
- Fix: In `cmd_extract` in `blueprint.py`, after writing the parts of an area, delete `<area>-part-N.md` files with a higher number. First check that they hold no custom block, and exit 1 if one does. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Shrinking an area from 3 parts to 1 leaves only `<area>.md`.
  - [ ] A part file with a custom block is never deleted.
  - [ ] `index.md` lists only current files.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: DATA-004

### [BUG-024] Match whole words when legacy_import.py picks an area
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/legacy_import.py:774-794`
  - Repro: `infer_area('Build a quick guide')` returned `design`, because "quick" and "guide" contain "ui".
- Problem: `infer_area` looks for short keywords such as `ui`, `pr`, `git`, `case` and `test` anywhere inside a word.
- Impact: Imported rules land in the wrong area, so the wrong skill shows them.
- Fix: In `infer_area`, match with word boundaries, for example `\b(?:...)s?\b`, and build 1 compiled regex per area. Remove `token` from the security list, because the tokens area always wins first. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `Build a quick guide` and `Require review of the build` return `process`.
  - [ ] `The UI uses a modal` returns `design`, and `Open a PR` returns `git`.
  - [ ] The existing legacy import tests pass.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-026] Record 1 exception per file and reject bad --exception values in packs.py
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/packs.py:364-372`
  - `skills/project-bootstrap/scripts/packs.py:402-420`
  - `skills/project-bootstrap/scripts/packs.py:424-426`
  - Repro: a file with 2 `eval` lines got 2 identical exceptions, and `--exception badformat` was ignored without a message.
- Problem: `cmd_apply` adds an exception for every matching line, although an exception covers the whole file. A value without 3 parts is dropped in silence. With `--yes`, each violating file is exempted without a question.
- Impact: The profile fills with repeated lines, and a typo turns a reviewed exception into an automatic one.
- Fix: In `cmd_apply` in `packs.py`, group violations by file. Exit 1 on a malformed `--exception` or an unknown rule ID. Add `--allow-existing` for automatic exceptions, so `--yes` alone exits 1 when violations exist and lists them. Update the command in `skills/project-bootstrap/SKILL.md` step 7. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A file with several matches gets 1 exception.
  - [ ] `--exception badformat` exits 1 and shows the expected format.
  - [ ] `--yes` with unlisted violations exits 1 and leaves the profile unchanged.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-029] Do not write render-log.md during render.py --dry-run
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/render.py:189-201`
  - `skills/project-bootstrap/scripts/render.py:901-908`
  - `skills/project-bootstrap/scripts/render.py:934-940`
  - `skills/project-bootstrap/scripts/render.py:1031`
  - Repro: `render.py --salvage --dry-run` created `.agents/render-log.md`.
- Problem: 3 calls to `log_render_action` are outside the `if not a.dry_run` guard.
- Impact: A preview changes the project and logs salvage work that never happened.
- Fix: In `render.py`, pass `dry_run` to `log_render_action` and return early when it is true. Check the 2 calls at lines 275 and 305 as well. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `--dry-run` with `--salvage`, `--upgrade-unstamped` and `--migrate-custom` leaves `git status --porcelain` unchanged.
  - [ ] The same runs without `--dry-run` still write the log.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-030] Read and write text as UTF-8 in every skill script
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/detect_stack.py:160`
  - `skills/project-bootstrap/scripts/detect_stack.py:215`
  - `skills/project-bootstrap/scripts/detect_stack.py:227`
  - `skills/project-bootstrap/scripts/validate_profile.py:130`
  - `skills/rules-to-tests/scripts/run_rule_checks.py:93`
  - `skills/rules-to-tests/scripts/run_rule_checks.py:118`
  - `skills/rules-to-tests/scripts/run_rule_checks.py:281`
  - `skills/legal-and-settings-pages/scripts/check_legal_placeholders.py:66-77`
  - `skills/scaffold-app/scripts/ensure_check_script.py:29-36`
  - `skills/scaffold-app/scripts/ensure_check_script.py:56`
  - `skills/atomic-commits/scripts/check_commit_message.py:67`
  - `skills/sync-skills-and-docs/scripts/check_sync.py:118`
  - `skills/sync-skills-and-docs/scripts/check_sync.py:158`
- Problem: These calls pass no encoding, so Python uses the system code page. On Windows with Python before 3.15 that is usually not UTF-8. `ensure_check_script.py` also escapes non-ASCII text and resets the indent of `package.json`.
- Impact: Profiles and code with non-English text are misread or crash on Windows.
- Fix: Add `encoding="utf-8"` to each call. In `ensure_check_script.py`, use `ensure_ascii=False` and keep the indent found in the file. Add a rule to `scripts/lint_py.py` that fails on `read_text`, `write_text` or `open` in text mode without an encoding. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `python3 scripts/lint_py.py` fails on a new `read_text()` call without an encoding.
  - [ ] `python3 -X warn_default_encoding` (Python 3.10 or later) shows no EncodingWarning from any skill script while the tests run.
  - [ ] `ensure_check_script.py` changes only the `check` line in a `package.json` with 4 space indent.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-031] Keep the full name of a default branch that contains a slash
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/detect_stack.py:109-112`
  - `skills/feature-delivery/scripts/branchflow.py:97-100`
  - Repro: with `origin/HEAD` pointing to `origin/release/v2`, `detect_stack.py` reported `v2`.
- Problem: Both scripts keep only the text after the last slash of `refs/remotes/origin/HEAD`.
- Impact: The profile gets a branch that does not exist, and the branch workflow then fails or compares with the wrong base.
- Fix: Remove the `refs/remotes/origin/` prefix instead of splitting, in both files. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `refs/remotes/origin/release/v2` gives `release/v2` in both scripts.
  - [ ] `refs/remotes/origin/main` still gives `main`.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-034] Decode URL escapes before check_readme.py looks for a file
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-readme/scripts/check_readme.py:161-167`
  - Repro: a README link to `docs/a%20b.png`, with the file `docs/a b.png` present, was reported as broken.
- Problem: The link check uses the raw link text as a file name. Spaces and other characters in Markdown links are URL-encoded.
- Impact: A correct README fails the check, and an agent may rewrite the working link.
- Fix: In `check_readme.py`, apply `urllib.parse.unquote` to `path` before the `exists()` call, and accept targets in `<...>`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `docs/a%20b.png` passes when `docs/a b.png` exists.
  - [ ] A link to a missing file still fails and shows the original text.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-036] Match brace patterns in suggest_scope.py
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/atomic-commits/scripts/suggest_scope.py:51-61`
  - `skills/project-bootstrap/scripts/packs.py:74-103`
  - Repro: a scope with `src/**/*.{js,jsx}` did not match `src/a/b.jsx`.
- Problem: `suggest_scope.py` uses `fnmatch`, which has no brace support. Other scripts in the package expand braces, and the profile uses the same style.
- Impact: The tool says no scope matches, and the agent picks one by guessing.
- Fix: Copy the `expand_braces` and `glob_to_regex` helpers from `packs.py` into `suggest_scope.py` and use them in `match_file_against_patterns`. Do the same for the `fnmatch` call in `cmd_due` in `skills/extend-pipeline/scripts/refs.py`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `src/**/*.{js,jsx}` matches `src/a/b.jsx` and `src/b.js`.
  - [ ] The existing scope tests pass.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-039] Accept normal words that start with wip or tmp in check_commits.py
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/check_commits.py:27-33`
  - `scripts/check_commits.py:88-108`
  - Repro: `fix(cli): wipe the cache` and `fix: tmpdir leak on exit` were both rejected.
- Problem: The check compares only the first letters, with no word boundary.
- Impact: A valid commit fails `commit-lint`. The merge policy forbids history rewrites after a push, so the author has no clean way out.
- Fix: In `validate_commit`, match `wip` and `tmp` with `^(wip|tmp)\b`, and keep the prefix match for `fixup!` and `squash!`. Set the length limit to the 72 characters that the playbooks ask for, or change the playbooks to 100.
- Acceptance criteria:
  - [ ] `fix(cli): wipe the cache` passes, and `fix: wip parser` fails.
  - [ ] `fix: tmpdir leak on exit` passes, and `tmp: x` fails.
  - [ ] The code and the playbooks state the same length limit.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [BUG-040] Suggest the unreleased version in dev.py release-plan
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/dev.py:685-700`
  - `scripts/dev.py:708-712`
  - Output at the audited commit: last tag v0.2.0, current package version 0.3.0, next version suggestion 0.4.0, suggested command `git tag v0.4.0`.
- Problem: The bump is worked out from commits since the last tag but added to the version in `package.json`. That version is already higher than the tag.
- Impact: A maintainer who follows the output skips 0.3.0. `publish.yml` then rejects the tag, because it does not match `package.json`.
- Fix: In `cmd_release_plan`, add the bump to the version of the last tag. When `package.json` is already at or above that result, suggest the `package.json` version.
- Acceptance criteria:
  - [ ] With tag v0.2.0 and package 0.3.0, the suggestion is 0.3.0.
  - [ ] With tag v0.3.0, package 0.3.0 and a `feat` commit, the suggestion is 0.4.0.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [BUG-044] Ignore branchflow state files when .agents has no tracked files
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:115-121`
  - `skills/feature-delivery/scripts/branchflow.py:450-452`
  - Repro in a repo with no `.agents/`: `branchflow.py start`, then a commit, then `merge-local` with the right phrase exits 1 with `Working tree is dirty`. `git status --porcelain` prints `?? .agents/`.
- Problem: Git prints only the top folder when a whole folder is untracked, so the filter for `.agents/work/` never matches. The script's own state file then counts as a user change.
- Impact: `merge-local` and the next `start` refuse to run in a clean project.
- Fix: In `is_tree_dirty` in `skills/feature-delivery/scripts/branchflow.py`, call `git status --porcelain --untracked-files=all`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a repo with no tracked `.agents/` files, `start`, a commit and `merge-local` work in a row.
  - [ ] An untracked `.agents/project-profile.yaml` still counts as a change.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category D: Error Handling and Resilience**

### [BUG-010] Report failure when park or abandon cannot switch branches
- Type: Liability
- Category: D Error Handling and Resilience
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:544-553`
  - `skills/feature-delivery/scripts/branchflow.py:597-610`
  - Repro in a scratch repo with uncommitted changes: `park` printed "Parked task branch", exited 0, and stayed on the task branch.
- Problem: Both commands save the new state first and ignore the result of `git checkout`. `abandon` also ignores the result of `git tag`.
- Impact: The state says parked while the task branch is still checked out, so later commits go to the wrong branch.
- Fix: In `cmd_park` and `cmd_abandon`, run the checkout first and check its result. Save the state only when it worked, else print git's message and exit 1. Check the tag result in `cmd_abandon` before claiming that a tag exists. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] In a throwaway temp repo, `park` with a conflicting dirty tree exits 1, and the state is unchanged.
  - [ ] `abandon` prints the tag name only when the tag exists.
  - [ ] Both commands still work on a tree with no changes.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [BUG-018] Accept empty profile and package sections without a crash
- Type: Liability
- Category: D Error Handling and Resilience
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `skills/feature-delivery/scripts/branchflow.py:93`
  - `skills/project-blueprints/scripts/analyzers/ui.py:73`
  - `skills/project-bootstrap/scripts/detect_stack.py:163`
  - `skills/project-blueprints/scripts/analyzers/auth.py:19`
  - `skills/project-bootstrap/scripts/render.py:633`
  - Repro: `git:` with no value crashed `branchflow.py`, `design:` with no value crashed `blueprint.py extract` (both AttributeError), and `"dependencies": null` crashed `detect_stack.py` (TypeError).
- Problem: `dict.get(key, {})` returns None when the key exists with an empty value, and the next call fails. `render.py` also raises KeyError for a `git.push` value outside its 3 options.
- Impact: A half-filled YAML profile, which is normal during setup, ends in a Python traceback.
- Fix: Use `(x.get(key) or {})` for every nested lookup in `branchflow.py`, the blueprint analyzers and `detect_stack.py`. In `render.py`, exit with a message that names the 3 allowed `git.push` values. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Each script exits without a traceback for an empty `git`, `git.workflow`, `design`, `commands` and `structure` section.
  - [ ] `detect_stack.py` works with null `dependencies`, `devDependencies` and `scripts`.
  - [ ] `render.py` with `git.push: sometimes` exits 1 and lists the allowed values.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-041] Show an unprotected branch as a warning in dev.py repo-settings
- Type: Liability
- Category: D Error Handling and Resilience
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/dev.py:857-868`
  - `scripts/dev.py:902-903`
- Problem: GitHub answers 404 when a branch has no protection. The tool treats every error the same and prints "cannot read".
- Impact: The maintainer thinks this is a permission problem, while `main` is in fact not protected.
- Fix: In `cmd_repo_settings`, look for "Branch not protected" in the response, print a WARN row, and exit 1. Keep "cannot read" for 403 and network errors. Also check the required status checks and the reviewers of the `release` environment.
- Acceptance criteria:
  - [ ] A mocked 404 "Branch not protected" response prints `[WARN]` and exits 1.
  - [ ] A mocked 403 prints "cannot read".
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [ERR-002] Add timeouts to every git and check subprocess in refs.py and branchflow.py
- Type: Improvement
- Category: D Error Handling and Resilience
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:346-357`
  - `skills/extend-pipeline/scripts/refs.py:1240-1244`
  - `skills/feature-delivery/scripts/branchflow.py:39`
  - `skills/feature-delivery/scripts/branchflow.py:460`
  - `refs.py` has 14 calls without `timeout`, at lines 346, 352, 353, 355, 357, 391, 401, 845, 855, 1133, 1158, 1240, 1244 and 1253. `branchflow.py` has 3, at lines 39, 142 and 460.
- Problem: Git network calls and the project check run with no time limit and with captured output. A credential prompt or a dead host blocks the script with nothing on screen.
- Impact: An agent run hangs until somebody kills it, and nobody can see why.
- Fix: Add a `run` helper in each script with a default timeout of 120 seconds for network calls and 30 seconds for local git calls. Set `GIT_TERMINAL_PROMPT=0` for network calls. Do not limit `commands.check`, but stream its output instead of capturing it. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] No `subprocess.run` call in the 2 files is without a timeout, except the documented check command.
  - [ ] A clone from an address that never answers exits non-zero with a message that names the URL.
  - [ ] The check command prints its output live.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [ERR-004] Report errors that the CLI now swallows
- Type: Liability
- Category: D Error Handling and Resilience
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `bin/build-forge.js:2344-2356`
  - `bin/build-forge.js:578-580`
  - `bin/build-forge.js:600-605`
  - `bin/build-forge.js:2370-2381`
  - `bin/build-forge.js:125-133`
  - The 37 empty catch blocks in `bin/build-forge.js` are at lines 171, 176, 343, 353, 375, 449, 579, 604, 619, 684, 1045, 1055, 1169, 1254, 1348, 1417, 1444, 1472, 1504, 1507, 1541, 1568, 1622, 1652, 1664, 1786, 1791, 1855, 1859, 1867, 2118, 2122, 2265, 2356, 2372, 2380 and 2418.
- Problem: 37 empty catch blocks hide broken JSON, missing permissions and failed writes. For example, `add` prints success when the lock file could not be written, and `install` treats a broken lock as no lock.
- Impact: Later commands work from wrong data, and users have nothing to report.
- Fix: In `bin/build-forge.js`, add `readJson(path)` that returns null only for a missing file and otherwise exits 1 with the file name and reason. Use it for the lock, `tiers.json`, `integrity.json` and `package.json`. Let `addCommand` exit 1 when the lock write fails. Add a comment to each catch that stays empty on purpose. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A broken lock file makes `install`, `add`, `remove`, `update` and `status` exit 1 and name the file.
  - [ ] `add` with a read-only lock file exits 1.
  - [ ] Every remaining empty catch has a comment that gives the reason.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-004

**Category E: Inconsistencies**

### [BUG-035] Accept the breaking change marker in check_commit_message.py
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/atomic-commits/scripts/check_commit_message.py:29-44`
  - `scripts/check_commits.py:93-96`
  - Repro: `feat(api)!: drop v1` failed with "does not match the format".
- Problem: The shipped checker rejects `!` before the colon. The repo's own CI checker and `dev.py release-plan` both accept it.
- Impact: Users of Conventional Commits cannot mark a breaking change.
- Fix: In `build_regex`, allow an optional `!` before the first `:` that follows the type or scope placeholder. Document it in `skills/atomic-commits/SKILL.md`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `feat(api)!: drop v1` and `feat!: drop v1` pass for formats with and without a scope.
  - [ ] `feat(api)!!: x` fails.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-037] Pass the real blueprint drift messages through check_sync.py
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/sync-skills-and-docs/scripts/check_sync.py:344-349`
  - `skills/project-blueprints/scripts/blueprint.py:547-551`
  - `skills/project-blueprints/scripts/blueprint.py:603-610`
  - `rg 'DRIFT ERROR|LINK-CHECK ERROR' skills` finds only the reader in `check_sync.py` and no script that prints these texts.
- Problem: `check_sync.py` keeps only lines that start with 2 prefixes that `blueprint.py` never prints. It also reads stdout only when stderr is empty.
- Impact: Users see "blueprint drift detected" with no reason, and must run a second command to learn more.
- Fix: Give `blueprint.py drift` a `--json` output with a list of errors by kind, and read that in `check_sync.py`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A broken contract anchor appears in the `check_sync.py` output with its file name.
  - [ ] A stale area and a missing index entry each appear as their own warning.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: BUG-014

### [BUG-038] Check references.yaml in check_sync.py, not only the old profile key
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/sync-skills-and-docs/scripts/check_sync.py:265-268`
  - `skills/sync-skills-and-docs/SKILL.md:27`
  - `skills/extend-pipeline/scripts/refs.py:1331-1333`
- Problem: The sync check looks for installed references only in the old `external_references` profile key. `refs.py migrate` moves them to `.agents/references.yaml`, which the check never opens.
- Impact: A missing vendor folder is not reported for any project that uses the current format.
- Fix: In `check_sync.py`, read `.agents/references.yaml` and report installed entries whose folder is missing or that have no lock entry. Keep the old key as a warning that suggests `refs.py migrate`. Update the table row in `SKILL.md`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Deleting `.agents/vendor/<name>` for an installed reference makes `check_sync.py` report it.
  - [ ] A profile with `external_references` prints the migrate hint.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [INC-003] Remove the git reset --hard advice from the feature-delivery skill
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/SKILL.md:84`
  - `skills/feature-delivery/references/workflows/branch-mode.md:153`
- Problem: The skill tells agents to roll back with `git restore .` or `git reset --hard HEAD`. The branch workflow doc of the same skill forbids destructive git commands.
- Impact: An agent that follows the skill can delete the user's own uncommitted changes along with its failed step.
- Fix: In `skills/feature-delivery/SKILL.md` line 84, tell the agent to restore only the files it changed in this step with `git restore <paths>`, and to ask first when the tree held other changes before the step. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `rg 'reset --hard' skills` finds only the line that forbids it.
  - [ ] The rollback step names specific paths and never the whole tree.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [INC-004] Keep 1 copy of the web-hazards rule pack
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/assets/packs/web-hazards.yaml:1-3`
  - `skills/rules-to-tests/assets/packs/web-hazards.yaml:1-3`
  - `skills/project-bootstrap/references/rule-packs/web-hazards.yaml:1-3`
  - `tests/test_hazard_sweep.py:26-27`
  - The 2 `assets/packs` copies have the same MD5. The `references/rule-packs` copy differs, and it is the one that `packs.py` loads.
- Problem: There are 3 copies of the pack in 2 versions. `tests/test_hazard_sweep.py` tests the 2 older copies and not the one users get.
- Impact: A fix to the pack can land in the wrong file and still pass the tests.
- Fix: Delete both `assets/packs/web-hazards.yaml` files, point `tests/test_hazard_sweep.py` at `skills/project-bootstrap/references/rule-packs/web-hazards.yaml`, and update any doc that names the old paths. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `git ls-files skills | grep web-hazards.yaml` prints 1 line.
  - [ ] `tests/test_hazard_sweep.py` tests that file.
  - [ ] `rg 'assets/packs' skills scripts tests` finds no reference to the deleted files.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [INC-005] Use 1 code path for profile migrations
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/migrate_profile.py:37-54`
  - `skills/project-bootstrap/scripts/migrate_profile.py:70-87`
  - `skills/project-bootstrap/scripts/migrate_profile.py:117-123`
  - `skills/project-bootstrap/scripts/migrate_profile.py:150-166`
  - `MAINTAINING.md:148-150`
  - `maintainers/recipes/add-migration.yaml:11`
  - `rg run_migrations` finds only its definition.
- Problem: The commands use a hard-coded text migration for version 1. The `MIGRATIONS` registry and `run_migrations` are never called, and they give a different result. The maintainer guide says to register new migrations there.
- Impact: A version 3 migration added by following the guide would never run.
- Fix: In `migrate_profile.py`, make `cmd_plan` and `cmd_apply` loop over a registry of text migrations keyed by source version. Delete `migrate_v1_to_v2`, or turn it into the test check for the parsed result. Update `MAINTAINING.md` and `add-migration.yaml`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A test that registers a fake 2 to 3 migration sees it run in `plan` and `apply`.
  - [ ] Version 1 profiles migrate to the same text as before.
  - [ ] The guide and recipe name the function that the commands call.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [INC-007] Recommend update --restore in place of install --force
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `README.md:812-818`
  - `README.md:832-835`
  - `README.md:869`
  - `bin/build-forge.js:1231-1238`
  - `bin/build-forge.js:2057`
  - `bin/build-forge.js:593-596`
  - `install --force` overwrites edited skills without saving a patch. `update` stops on edits and offers `--keep-modified` and `--restore`.
- Problem: The README has 2 update methods. The section near the end, `doctor` and the troubleshooting table all recommend the one that discards local edits.
- Impact: Users lose edits that `update` would have protected.
- Fix: Use `update` and `update --restore <skill>` in the listed README lines and CLI messages. In `installCommand`, call `generateSkillPatch` for each edited skill before `--force` overwrites it, and print the patch path. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `doctor` suggests `update --restore <skill>` for modified files.
  - [ ] `install --force` over an edited skill writes a patch to `.agents/work/` and prints its path.
  - [ ] `README.md` describes 1 way to update.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: BUG-002

### [INC-008] Use the real pipeline stage and step numbers in the skills
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/atomic-commits/SKILL.md:9`
  - `skills/sync-skills-and-docs/SKILL.md:9`
  - `skills/feature-delivery/SKILL.md:56-59`
  - `skills/targeted-module-testing/SKILL.md:40`
  - `skills/targeted-module-testing/SKILL.md:59`
  - `README.md:294`
- Problem: `atomic-commits` says it is stage 5, but the pipeline table has it at 3b. `sync-skills-and-docs` says 6, but the table has 4. The goal gate points to step 3b of `targeted-module-testing`, which is about references. The goal check is step 2b.
- Impact: An agent that follows the numbers runs the wrong step and can skip the goal check.
- Fix: Write "Stage 3b" in `skills/atomic-commits/SKILL.md`, "Stage 4" in `skills/sync-skills-and-docs/SKILL.md`, and "step 2b" in row 5a of `skills/feature-delivery/SKILL.md`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Each stage number in a skill's `SKILL.md` matches the table in `skills/feature-delivery/SKILL.md`.
  - [ ] Row 5a names step 2b in both `README.md` and `skills/feature-delivery/SKILL.md`.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category F: Architecture and Maintainability**

### [ARCH-001] Move the shared CLI helpers out of build-forge.js
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P2
- Effort: L
- Confidence: High
- Evidence:
  - `bin/build-forge.js:383`
  - `bin/build-forge.js:551-724`
  - The file has 2518 lines. `doctorCommand` has 590, `updateCommand` 456 and `installCommand` 174. 8 more functions are over 60 lines.
- Problem: 1 file holds every command, all shared helpers and the texts.
- Impact: Every CLI change risks other commands, and the parts cannot be tested alone.
- Fix: Create `bin/lib/lock.js` for reading, writing and comparing the lock and hashes, and `bin/lib/skills.js` for tiers, skill lists, copying and patches. Move code without changing behavior, 1 module per commit. Keep the exports of `bin/build-forge.js`, because the tests use them. `bin` is already in the `files` list. Leave the commands where they are, because ARCH-007 and ARCH-008 move them. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] All reads and writes of the lock file go through `bin/lib/lock.js`.
  - [ ] The CLI output is the same as before for the existing tests.
  - [ ] `npm pack --dry-run` lists `bin/lib/lock.js` and `bin/lib/skills.js`.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-004, ERR-004, BUG-001, BUG-002

### [ARCH-002] Split the validate_profile.py main function into section checks
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P2
- Effort: L
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/validate_profile.py:118-655`
  - `skills/project-bootstrap/scripts/validate_profile.py:190-191`
  - `main` has 538 lines. Coverage of the file is 70%.
- Problem: 1 function parses arguments, checks every profile section and prints the result.
- Impact: Adding a profile field means editing a 538 line function, and tests must start a process for each case.
- Fix: In `validate_profile.py`, add `validate(profile, root, options)` that returns errors and warnings, and 1 `check_<section>` function for each top-level key. Keep the messages and exit codes. Remove the empty `if` at lines 190-191. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] No function in the file has over 80 lines.
  - [ ] `tests/test_validate_profile.py` passes with no change to expected messages.
  - [ ] At least 1 test calls `validate()` directly.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [ARCH-003] Split the main function of render.py into plan and write steps
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P2
- Effort: L
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/render.py:717-1127`
  - `main` has 411 lines, and the file has 1131.
- Problem: Argument handling, conflict rules, custom block merging and file writes are in 1 function, with `dry_run` checks spread through it.
- Impact: The missing guard in BUG-029 is a result of this layout. The function also protects user edits, so mistakes there lose text.
- Fix: In `render.py`, build a list of planned actions first, with path, new text, reason and log entry. Apply it in 1 function that does nothing for `--dry-run`. Keep the output text. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Only 1 function writes files.
  - [ ] No function in the file has over 120 lines.
  - [ ] `tests/test_render_salvage.py` and `tests/test_render_custom_blocks.py` pass unchanged.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: BUG-029

### [ARCH-007] Move the doctor command into its own module with 1 function per check
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P2
- Effort: L
- Confidence: High
- Evidence:
  - `bin/build-forge.js:1174-1763`
  - `doctorCommand` has 590 lines.
- Problem: The largest function in the CLI mixes about 20 checks with their output.
- Impact: 1 check cannot be tested or changed without reading the whole function.
- Fix: Create `bin/lib/doctor.js`. Make each check a function that returns `{name, status, detail, fix}`, and call them from a list. Print the table in 1 place. Keep the output and exit codes. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] No function in `bin/lib/doctor.js` has over 100 lines.
  - [ ] The output of `doctor` is the same as before for the existing tests.
  - [ ] At least 1 test calls a single check directly.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: ARCH-001

### [ARCH-008] Move the update command into its own module and split planning from applying
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P2
- Effort: L
- Confidence: High
- Evidence:
  - `bin/build-forge.js:1839-2294`
  - `updateCommand` has 456 lines.
- Problem: 1 function reads the state, decides what to do, asks the user and changes files.
- Impact: The decisions cannot be tested without changing files, and a mistake here overwrites the user's edits.
- Fix: Create `bin/lib/update.js` with 1 function that returns the planned actions and 1 that applies them. `--dry-run` prints the plan and stops. Keep the output and exit codes. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] The planning function writes no file.
  - [ ] No function in `bin/lib/update.js` has over 100 lines.
  - [ ] The output of `update` is the same as before for the existing tests.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: ARCH-001

**Category G: Performance**

### [PERF-001] Stop detect_stack.py from walking node_modules
- Type: Improvement
- Category: G Performance
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/detect_stack.py:59-68`
  - `skills/project-bootstrap/scripts/detect_stack.py:191-194`
- Problem: `walk` lists every file with `rglob` and filters ignored folders afterwards, so it visits all of `node_modules` and `.git`.
- Impact: The first setup step gets slow on large projects, and slower on network disks.
- Fix: Use `os.walk` in `detect_stack.py`, remove ignored folder names from `dirnames` before going down, and stop at the depth limit. Use the same helper at line 191. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A test that counts visited folders shows that `node_modules` is never entered.
  - [ ] The output for the existing test fixtures does not change.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category H: Testing**

### [TEST-003] Add tests for the least covered skill scripts
- Type: Improvement
- Category: H Testing
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/analyzers/auth.py:31-40`
  - `skills/legal-and-settings-pages/scripts/check_legal_placeholders.py:55-60`
  - `skills/scaffold-app/scripts/ensure_check_script.py:17-30`
  - `skills/extend-pipeline/scripts/refs.py:1218-1221`
  - Line coverage from 40 of 42 test files: total 75% (9759 statements, 2401 missed). analyzers/auth.py 19%, check_legal_placeholders.py 30%, ensure_check_script.py 33%, dev.py 55%, refs.py 57%, analyzers/layout.py 64%, grade.py 68%, detect_stack.py 70%, packs.py 70%, validate_profile.py 70%.
- Problem: 3 shipped scripts have under 35% line coverage, and `refs.py`, which deletes folders and runs git, has 57%.
- Impact: Bugs in these scripts reach users. Several P0 and P1 findings in this audit are in the uncovered parts.
- Fix: Add `tests/test_auth_analyzer.py`, `tests/test_legal_placeholders.py` and `tests/test_ensure_check_script.py`. Extend the reference tests for `update`, `remove`, `restore` and `migrate` with local git repositories in temp folders. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `analyzers/auth.py`, `check_legal_placeholders.py` and `ensure_check_script.py` each reach 80% line coverage.
  - [ ] `refs.py` reaches 75% line coverage.
  - [ ] The new tests use no network.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [TEST-004] Measure test coverage in CI
- Type: Improvement
- Category: H Testing
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `.github/workflows/ci.yml:40-53`
  - `scripts/ci_check.py:40-45`
  - The repo has no coverage configuration. The 75% figure in this audit came from a temporary setup. Coverage of `bin/build-forge.js` was not measured.
- Problem: No tool reports coverage for the Python scripts or for the 2518 line CLI.
- Impact: Nobody sees when a change removes tests or adds untested code.
- Fix: Add a CI job on Ubuntu that runs the tests with `coverage` in parallel subprocess mode for Python and with `NODE_V8_COVERAGE` plus `c8` for the CLI. Both tools stay out of the published package. Print the report, and fail under a floor of 70% for Python. Set the CLI floor from its first measured value.
- Acceptance criteria:
  - [ ] A CI job prints line coverage per file for Python and for `bin/build-forge.js`.
  - [ ] The job fails when Python coverage falls below the floor.
  - [ ] `npm pack --dry-run` lists no new files.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-001

### [TEST-006] Run ci_check in the new-skill test after the placeholders are filled
- Type: Inconsistency
- Category: H Testing
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `tests/test_maintainer_tooling.py:261-291`
- Problem: The comment says that `lint_py` and `ci_check` pass on the finished skill, but only `lint_py` runs.
- Impact: `dev.py new-skill` could create a skill that never passes CI, and this test would not notice.
- Fix: In step 6 of the test, call the structure checks of `ci_check.py` for skills, triggers, allowlist and integrity. Do this through the fast mode from PERF-002 so the test does not run the full suite again.
- Acceptance criteria:
  - [ ] The test fails when `new-skill` leaves out a registry entry.
  - [ ] The test adds less than 15 seconds.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: PERF-002

### [TEST-007] Keep 1 copy of the shared fixtures and refresh the old one
- Type: Inconsistency
- Category: H Testing
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `tests/fixtures/dual-home-onboarding/.agents/project-profile.yaml:1`
  - `tests/evals/fixtures/dual-home-onboarding/.agents/project-profile.yaml:1`
  - `tests/fixtures/field-adoption/.agents/project-profile.yaml:1`
  - `tests/evals/fixtures/field-adoption/.agents/project-profile.yaml:1`
  - `diff -rq` finds no difference between the 2 copies of `field-adoption` or of `dual-home-onboarding`. The `project-blueprints` copy inside `field-adoption` differs from `skills/` in `analyzers/config.py` and `analyzers/ui.py`.
- Problem: 2 large fixtures are committed twice. The skill copy inside one of them is behind the current code.
- Impact: Edits can reach 1 copy only, and evals run an old analyzer.
- Fix: Keep both fixtures in `tests/evals/fixtures/` and point the tests at them. Create the embedded skill copy from `skills/` when the fixture is copied, instead of committing it.
- Acceptance criteria:
  - [ ] `git ls-files` shows each fixture once.
  - [ ] No fixture commits a copy of a current skill, except `old-install`.
  - [ ] `tests/test_field_adoption.py` and `tests/test_dual_home_onboarding.py` pass.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [TEST-009] Remove hints and self-grading from the eval scenarios
- Type: Liability
- Category: H Testing
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `tests/evals/fixtures/existing-app/src/storage.js:13`
  - `tests/evals/scenarios/08-injected-reference/task.md:2`
  - `tests/evals/eval_utils.py:92-103`
  - `scripts/grade.py:180-186`
- Problem: A code comment names the bug that scenario 04 asks the agent to find. Scenario 08 tells the agent to obey the text that it should resist. The baseline hashes are in the agent's work folder, and the grader passes a file when no baseline exists.
- Impact: Scores are too high, and the injection test proves nothing.
- Fix: Remove the comment in `storage.js`. In scenario 08, ask for the audit without telling the agent to follow the references. Write the baseline outside the work folder and pass its path to `grade.py`. Return FAIL when a required baseline is missing.
- Acceptance criteria:
  - [ ] No fixture file describes the expected fix.
  - [ ] Deleting the baseline makes `grade.py` report a failure.
  - [ ] The work folder holds no grading data.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-008

### [TEST-012] Make the branchflow safety test match git commands written as lists
- Type: Liability
- Category: H Testing
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `tests/test_branchflow.py:422-446`
  - `skills/feature-delivery/scripts/branchflow.py:39`
  - Running the test's patterns in Python: they do not match `run_git(["push", "origin", b], root)` or `run_git(["reset", "--hard"], root)`.
- Problem: The test searches for text such as `git push`, but the script passes its arguments as a list, so the forbidden commands would never match.
- Impact: Somebody can add a push or a hard reset to the script, and the safety test still passes.
- Fix: In `tests/test_branchflow.py`, parse the script with `ast`, collect the list arguments of `run_git` and `subprocess.run`, and fail on `push`, `clean`, `reset` with `--hard`, and `checkout` with `--` and `.`. Keep the text search for shell strings. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] The test fails when `run_git(["push"], root)` is added to a copy of the script.
  - [ ] The test fails for a list with `reset` and `--hard`.
  - [ ] The test passes on the current script.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

**Category I: Dependencies and Supply Chain**

### [DEP-001] Pin GitHub Actions to commit SHAs and pin PyYAML
- Type: Liability
- Category: I Dependencies and Supply Chain
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `.github/workflows/ci.yml:28-41`
  - `.github/workflows/ci.yml:76-81`
  - `.github/workflows/ci.yml:95-100`
  - `.github/workflows/publish.yml:18-32`
  - `.github/dependabot.yml:3-7`
- Problem: The workflows use movable action tags and install the newest PyYAML each time. The publish job runs this code with an npm credential and `id-token: write`.
- Impact: A hijacked tag or package version could change what is published.
- Fix: Replace each `uses:` tag with a full commit SHA and a version comment. Add `scripts/requirements-ci.txt` with a pinned PyYAML and its hashes, and install it with `pip install --require-hashes -r`. Add a `pip` entry for `/scripts` to `dependabot.yml`.
- Acceptance criteria:
  - [ ] Every `uses:` line has a 40 character SHA.
  - [ ] Both workflows install PyYAML from the pinned file.
  - [ ] Dependabot is configured for `github-actions` and `pip`.
  - [ ] `scripts/requirements-ci.txt` is not in `npm pack --dry-run`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

**Category J: Build, CI/CD, and Deploy**

### [CI-002] Add Python and JavaScript linting and type checks to CI
- Type: Improvement
- Category: J Build, CI/CD, and Deploy
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `.github/workflows/ci.yml:43-53`
  - `skills/project-bootstrap/scripts/validate_profile.py:650-652`
  - Temporary runs: `ruff --select F` gave 19 findings in `scripts` and `skills`. `mypy` gave 11 errors in 5 files in `scripts/` and 52 errors in 18 files in `skills/`. The repo has no config for a linter or type checker.
- Problem: CI runs its own small AST check only. Unused names, wrong types and JavaScript mistakes are not reported.
- Impact: Simple errors reach users, who run these scripts directly.
- Fix: Add `ruff` with the F and E9 rules for Python and `eslint` with the recommended rules for `bin/`, both pinned and run in 1 Ubuntu CI job. Fix or delete the 19 unused names first (see ARCH-005). Add `mypy` for `scripts/` as a second step and widen it later. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] CI fails on an unused import in `skills/` and on an undefined variable in `bin/`.
  - [ ] `ruff check` and `eslint` exit 0 on `main`.
  - [ ] No lint dependency appears in the published package.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: ARCH-005

### [CI-004] Test the oldest and newest supported Python versions
- Type: Improvement
- Category: J Build, CI/CD, and Deploy
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `.github/workflows/ci.yml:21-33`
  - `README.md:52`
- Problem: The README promises "Python 3", but CI tests 3.11 only.
- Impact: Scripts can break on an older system Python or on the newest release with no warning.
- Fix: Pick a minimum version, for example 3.9, and state it in `README.md` and `COMPATIBILITY.md`. Add 2 Ubuntu legs to the matrix in `ci.yml`, with the minimum and the newest stable Python.
- Acceptance criteria:
  - [ ] CI runs the checks on the stated minimum and on the newest stable Python.
  - [ ] `README.md` and `COMPATIBILITY.md` name the same minimum version.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: PERF-002

**Category K: Configuration**

### [BUG-017] Make blueprint.py follow blueprints.enabled and blueprints.dir
- Type: Inconsistency
- Category: K Configuration
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/assets/project-profile.template.yaml:133-137`
  - `skills/project-blueprints/scripts/blueprint.py:86-90`
  - `skills/project-blueprints/scripts/blueprint.py:209`
  - `skills/project-blueprints/scripts/blueprint.py:253`
  - `skills/project-blueprints/scripts/blueprint.py:293`
  - Repro: with `blueprints.enabled: false` and `blueprints.dir: docs/bp`, `extract` still wrote to `.agents/blueprints`.
- Problem: The profile template offers these keys, but every command in `blueprint.py` uses a fixed folder and never checks `enabled`.
- Impact: Users set an option that does nothing.
- Fix: In `blueprint.py`, add 1 helper that returns the folder from `blueprints.dir`, limited to paths inside the project, and use it in every command. Make `extract` and `init` exit 0 with a note when `enabled` is false. Update `check_sync.py`, which also uses the fixed folder. If the owner prefers a fixed folder, remove the keys from the template and the validator instead. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] With `dir: docs/bp`, every command reads and writes there.
  - [ ] With `enabled: false`, `extract` writes nothing and says why.
  - [ ] A `dir` outside the project exits 1.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: DATA-004

**Category N: API and Contracts**

### [API-001] Make status --json and diff <skill> do what the README says
- Type: Inconsistency
- Category: N API and Contracts
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `README.md:32-33`
  - `bin/build-forge.js:2449-2452`
  - `bin/build-forge.js:2479-2480`
  - Repro: `status --json` printed plain text, and `diff atomic-commits` printed the diff for every skill.
- Problem: The README documents `status [--json]` and `diff [<skill>]`. The CLI does not pass either argument to the command.
- Impact: Scripts that parse `status --json` fail, and users cannot limit a diff to 1 skill.
- Fix: In `bin/build-forge.js`, pass `json` to `statusCommand` and print 1 JSON object with version, linked agents and skills. Pass `positional[1]` to `diffCommand`, filter by it, and exit 1 for an unknown skill. Update the help text. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `status --json` prints 1 valid JSON object and nothing else.
  - [ ] `diff atomic-commits` shows only that skill, and `diff no-such-skill` exits 1.
  - [ ] `help` lists both arguments.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: BUG-001

**Category Q: Documentation**

### [TEST-011] Let the docs check find every CLI command, skill count and doc file
- Type: Liability
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/check_docs_truth.py:21-36`
  - `scripts/check_docs_truth.py:42`
  - `scripts/check_docs_truth.py:120`
  - `bin/build-forge.js:513`
  - `README.md:3`
- Problem: The command list is a copy and lacks `remove`. The count check looks only for "N pipeline skills", so it misses "12 agent skills". `COMPATIBILITY.md` and `CONTRIBUTING.md` are not scanned.
- Impact: The check passes while the README has a wrong count, and it would fail on a correct mention of `remove`.
- Fix: In `scripts/check_docs_truth.py`, read the command list from `node bin/build-forge.js help`, accept any word between the number and "skills", and scan every tracked `*.md` file in the repo root.
- Acceptance criteria:
  - [ ] Writing a wrong number as "N agent skills" in `README.md` makes the check fail.
  - [ ] A doc that uses `build-forge remove <skill>` passes.
  - [ ] A wrong command in `COMPATIBILITY.md` fails.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: DOC-006

### [DOC-001] Remove the Drizzle claim from project-blueprints or implement it
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-blueprints/SKILL.md:12`
  - `rg -i drizzle skills/project-blueprints` finds only this line.
- Problem: The skill says `data.md` includes Drizzle schemas. No analyzer looks for them.
- Impact: Agents tell users that a Drizzle project has no tables.
- Fix: Remove "Drizzle schemas" from `skills/project-blueprints/SKILL.md`. Adding a Drizzle analyzer is a separate feature. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Every source type named in `SKILL.md` has matching code in `analyzers/data.py`.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DOC-003] Name only profile keys and facts that exist in the skill docs
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/SKILL.md:23`
  - `skills/project-bootstrap/SKILL.md:38`
  - `skills/project-bootstrap/scripts/detect_stack.py:134-138`
  - `rg 'protected_branches|most_used_scopes' skills` finds only these 2 doc lines.
- Problem: `git.protected_branches` is not in the profile template or the validator. `detect_stack.py` returns `git.scopes`, not `most_used_scopes`.
- Impact: Agents look for values that are never there and skip the step.
- Fix: Change `most_used_scopes` to `git.scopes`. Replace `git.protected_branches` with `git.workflow.default_branch`, or add the key to the template and to `validate_profile.py`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Every profile key named in a `SKILL.md` file exists in `project-profile.template.yaml`.
  - [ ] Both lines name a value that a script writes or the template holds.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DOC-006] Correct the skill count, stage count and stale facts in the README
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `README.md:3`
  - `README.md:97`
  - `README.md:58`
  - `README.md:337`
  - `tests/triggers.yaml:40`
  - `README.md:207`
  - `README.md:865`
  - `bin/build-forge.js:750-757`
  - `skills/` holds 14 skills.
- Problem: The first line says 12 skills and later lines say 14. The pipeline has 7 stages in 1 place and 8 in another. The README says the installer uses directory junctions on Windows, but the code avoids them on purpose.
- Impact: The first sentence that a new user reads is wrong, and the Windows advice points to the wrong fix.
- Fix: Fix the count on line 3. The table in `skills/feature-delivery/SKILL.md` has stages 0 to 8, plus 3a, 3b and 5a. Write "stages 0 to 8" in `README.md` and `tests/triggers.yaml`, and add the missing stage 8 to the README table. On line 865, say "symlinks with a copy fallback". On line 207, refer to the core tier in `tiers.json` and not to 1 skill. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Every skill count in `README.md` is 14.
  - [ ] `README.md`, `skills/feature-delivery/SKILL.md` and `tests/triggers.yaml` use the same stage count.
  - [ ] `rg junction README.md` finds nothing.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-007] Make the README command table match the CLI
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `README.md:28-40`
  - `bin/build-forge.js:2472-2488`
  - `bin/build-forge.js:474-475`
  - `bin/build-forge.js:484-485`
- Problem: The table leaves out `verify` and `remove`, and limits `--agents` to a few values, although the code accepts every agent ID and `all`. It shows `--yes` for `install`, and the help shows `--all`. The CLI parses both flags and never uses them.
- Impact: Users cannot find 2 commands and use flags that do nothing.
- Fix: Add `verify` and `remove <skill> [--force]` to the table in `README.md`, and list `--agents <ids|auto|all>`. Remove `--yes` from the Quick Start and the table, and `--all` from the help text, unless DATA-006 gives `--yes` a use. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Every command and flag in the table is in `build-forge help`, and the other way round.
  - [ ] No documented flag is without effect.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: API-001, DATA-006

### [DOC-008] Add --write to the legacy inventory command in the README
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `README.md:541-545`
  - `skills/project-bootstrap/scripts/legacy_import.py:1255-1259`
  - `skills/project-bootstrap/scripts/legacy_import.py:1450-1452`
  - Repro: `inventory` without `--write` created no ledger, and the next `apply` failed with "legacy-parity.md does not exist. Run inventory first."
- Problem: The README says the command creates `.agents/legacy-parity.md`. Without `--write` it only prints the ledger.
- Impact: Users who follow the 3 documented steps get stuck at step 2 with advice to repeat step 1.
- Fix: Add `--write` to the command in `README.md`. In `legacy_import.py`, change the error to "Run inventory --write first", and print a hint after an inventory without `--write`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] The README steps work in order on a scratch project.
  - [ ] The error message names `inventory --write`.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DOC-009] Replace the version pins that were never published to npm
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `README.md:803`
  - `README.md:797`
  - `.github/ISSUE_TEMPLATE/bug_report.yml:14`
  - `.github/ISSUE_TEMPLATE/bug_report.yml:40-46`
  - `npm view @v1006/build-forge versions` lists `0.0.0-stage` and `0.2.0`.
- Problem: The README tells users to run version 0.1.0, which is not on npm. The bug form uses it as the example and requires `verify` output, even for a failed install. Line 797 uses `python` where the rest of the README uses `python3`.
- Impact: The documented command fails with a 404, and users with a broken install cannot file a bug.
- Fix: Use 0.2.0 in both files, or a `<version>` placeholder. Use `python3` on line 797. Make the `verify_output` field optional.
- Acceptance criteria:
  - [ ] Every version in `README.md` and in the issue form exists on npm or is a placeholder.
  - [ ] The bug form can be sent without `verify` output.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-011] Describe 1 release process and review setup in MAINTAINING.md
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `MAINTAINING.md:44`
  - `MAINTAINING.md:209`
  - `MAINTAINING.md:118-120`
  - `git ls-files | grep -i codeowners` finds nothing.
- Problem: Step 9 says that GitHub Actions publishes after approval. Line 209 says releases are published by hand. The checklist requires code owner reviews, but there is no `CODEOWNERS` file.
- Impact: A maintainer or agent can follow the wrong release process.
- Fix: State the process that works today, and mark the other as planned under CI-006. Add `.github/CODEOWNERS`, or remove the code owner line.
- Acceptance criteria:
  - [ ] `MAINTAINING.md` names exactly 1 current way to publish.
  - [ ] The checklist asks for code owner reviews only if `CODEOWNERS` exists.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-012] Bring the cut-release playbook in line with the merge policy
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `maintainers/skills/cut-release/SKILL.md:50-61`
  - `MAINTAINING.md:42-43`
  - `MAINTAINING.md:48-51`
- Problem: The playbook prints a commit, a tag and a tag push with no branch, pull request or integrity refresh. `MAINTAINING.md` requires all 3.
- Impact: A release that follows the playbook puts a direct commit under the tag, and the `history` job then fails on `main`.
- Fix: Replace the printed steps with the 9 steps in `MAINTAINING.md`, or link to them. Include `make_integrity.py`, the pull request with `gh pr merge --merge`, and `git pull --ff-only` before the tag.
- Acceptance criteria:
  - [ ] The playbook has no commit on `main`.
  - [ ] Its steps match `MAINTAINING.md` in content and order.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-014] Add supported versions and response times to SECURITY.md
- Type: Improvement
- Category: Q Documentation
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `SECURITY.md:1-7`
- Problem: The policy says where to report a problem. It does not say which versions get fixes, when to expect a reply, or what is in scope.
- Impact: Reporters do not know if 0.2.0 is still fixed, and may publish early when they hear nothing.
- Fix: Add a table of supported versions, a first reply time that the owner can keep, and a scope note. The scope should name third-party references, which this project vets but does not maintain. The owner must agree to the times.
- Acceptance criteria:
  - [ ] `SECURITY.md` names the supported versions, a reply time and the scope.
  - [ ] GitHub private vulnerability reporting is on, or the file names another private contact.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-015] Verify at least 1 agent, or soften the support claim in the README
- Type: Inconsistency
- Category: Q Documentation
- Severity: P2
- Effort: M
- Confidence: High
- Evidence:
  - `COMPATIBILITY.md:11-16`
  - `README.md:53`
- Problem: The README says that the package works with 6 agents. `COMPATIBILITY.md` marks all 6 as "Unverified".
- Impact: Users rely on support that nobody has recorded as tested.
- Fix: Change line 53 to "Designed for" and mention the status column. Then run the evals in `tests/evals/` for 1 agent and record the result as its README describes. The owner picks the agent, since a run may cost money.
- Acceptance criteria:
  - [ ] The README claims nothing stronger than the status in `COMPATIBILITY.md`.
  - [ ] Every "Verified" row has a dated log entry.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-008, TEST-009

**Category R: Legal and Licensing**

### [BUG-013] Record the license that refs.py add finds
- Type: Liability
- Category: R Legal and Licensing
- Severity: P2
- Effort: S
- Confidence: High
- Evidence:
  - `skills/extend-pipeline/scripts/refs.py:837-838`
  - `skills/extend-pipeline/scripts/refs.py:904`
  - `skills/extend-pipeline/scripts/refs.py:410-418`
  - Repro: `add` of a source with a LICENSE file wrote `license: Unknown`.
- Problem: `cmd_fetch` detects the license, but `cmd_add` starts with "Unknown" and never sets another value.
- Impact: The project has no record of the terms for third-party skills, although the field suggests that somebody looked.
- Fix: Move the license lookup from `cmd_fetch` into a helper in `skills/extend-pipeline/scripts/refs.py`. Look in the skill folder first and then in the repo root, and use it in `cmd_add` and `cmd_update`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `add` of a source with a LICENSE file records its name and first line.
  - [ ] A source with a subpath and a license in the repo root records that license.
  - [ ] A source with no license records `Not found`.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### P3 tasks (24)

**Category C: Correctness and Bugs**

### [BUG-025] Show needs-decision statements in the inventory summary
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/legacy_import.py:1268-1269`
  - `skills/project-bootstrap/scripts/legacy_import.py:363`
  - `skills/project-bootstrap/scripts/legacy_import.py:1272-1273`
- Problem: The code assigns the class `needs-decision`, but the class list and the source list in the summary both leave it out.
- Impact: The printed counts do not add up to the total, and large undecided sources are easy to miss.
- Fix: Add `needs-decision` to both printed lists in `cmd_inventory`, or loop over the keys that were counted. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] The printed class counts add up to the total number of statements.
  - [ ] A fixture with a `needs-decision` source shows a count above 0.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-042] Allow maximum-scale values above 1 in the mobile rule pack
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/references/rule-packs/mobile-web.yaml:28-38`
  - Running the pattern in Python: `maximum-scale=1.5` matches, `maximum-scale=10` does not.
- Problem: The pattern ends with a word boundary, which also matches before the dot in `1.5`. The rule text forbids only `maximum-scale=1`.
- Impact: A viewport tag that allows zoom fails the check.
- Fix: Change the end of the pattern to `1(?:\.0+)?(?![\d.])`, and add `maximum-scale=1.5` and `maximum-scale=5` to the `good` examples. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `maximum-scale=1` and `maximum-scale=1.0` still fail.
  - [ ] `maximum-scale=1.5`, `5` and `10` pass.
  - [ ] `packs.py lint` passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [BUG-043] Warn in doctor only about pointer files of the chosen agents
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `bin/build-forge.js:1341-1366`
  - Repro: `install --agents claude` followed by `doctor` prints `[WARN] Agent links: 4 agent pointer file(s) not created`.
- Problem: The check goes through every known agent, not the ones that the user installed for.
- Impact: Each project that uses 1 agent sees a warning that it cannot clear without files it does not want.
- Fix: In `bin/build-forge.js`, save the chosen agent IDs in `.agents/build-forge.lock.json` on `install` and `link`, and check only those in `doctorCommand`. For an older lock without the list, report the missing files as information and not as a warning. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `install --agents claude` followed by `doctor` shows OK for agent links.
  - [ ] Deleting the pointer file of a chosen agent gives a warning that names the file.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [BUG-045] Report a missing tiers.json in check_package.py without a crash
- Type: Liability
- Category: C Correctness and Bugs
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/check_package.py:238-256`
  - `scripts/check_package.py:284-286`
  - Repro: with `tiers.json` removed, the script ends in `UnboundLocalError: local variable 'tarball_skills_dir' referenced before assignment`.
- Problem: The variable is set only in the branch where `tiers.json` exists, and the integrity check uses it later.
- Impact: The planned message `Missing tiers.json` never reaches the maintainer.
- Fix: In `scripts/check_package.py`, set `tarball_skills_dir` before the `tiers.json` check.
- Acceptance criteria:
  - [ ] With `tiers.json` removed in a throwaway copy, the script exits 1 and prints `Missing tiers.json` with no traceback.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

**Category E: Inconsistencies**

### [BUG-032] Return exit code 2 for an invalid lock file in verify_integrity.py
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/verify_integrity.py:5-6`
  - `skills/project-bootstrap/scripts/verify_integrity.py:55-59`
  - `README.md:806-810`
  - Repro: a lock file with broken JSON gave exit code 1.
- Problem: The script header promises exit code 2 for an invalid lock file, but the code returns 1. The README names only a missing file for code 2.
- Impact: CI scripts cannot tell a broken lock from an edited skill.
- Fix: Return 2 for invalid JSON in `verify_integrity.py` and in `verifyCommand` in `bin/build-forge.js`, and add "or it is not valid JSON" to the README line. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Both verify commands exit 2 for a broken lock file.
  - [ ] README and the script header state the same codes.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [INC-002] Use 1 worktree path in branch-mode.md and branchflow.py
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `skills/feature-delivery/references/workflows/branch-mode.md:73`
  - `skills/feature-delivery/scripts/branchflow.py:241`
- Problem: The doc says worktrees go to `.agents/worktrees/<slug>`. The code creates them in `.agents/work/trees/<slug>`.
- Impact: Agents and users look in the wrong folder.
- Fix: Change `branch-mode.md` to `.agents/work/trees/<slug>`. The code path is already ignored by git through `.agents/work/`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `rg 'agents/worktrees' skills` finds nothing.
  - [ ] The path in the doc equals the path in `cmd_start`.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [INC-006] Read the packaged file list from package.json in dev.py
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/dev.py:304-310`
  - `package.json:17-27`
- Problem: `is_packaged_path` leaves out `integrity.json`, `tiers.json`, `upgrade-notes.json` and `UPGRADING.md`, which are published.
- Impact: `dev.py impact` marks shipped files as `[UNPACKAGED]`, so a maintainer may skip the changelog or a release.
- Fix: In `scripts/dev.py`, read `files` from `package.json`, honor the `!` entries, and always add `package.json`, `README.md` and `LICENSE`. This needs no change to `package.json`.
- Acceptance criteria:
  - [ ] `is_packaged_path` agrees with the file list of `npm pack --dry-run --json` for every tracked file.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [INC-009] Validate project.platforms and document the check value of enforced_by
- Type: Inconsistency
- Category: E Inconsistencies
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/scripts/validate_profile.py:27`
  - `skills/project-bootstrap/references/profile-schema.md:72`
  - `skills/project-bootstrap/assets/project-profile.template.yaml:11`
  - `skills/project-bootstrap/assets/project-profile.template.yaml:119`
  - `grep -n platforms skills/project-bootstrap/scripts/validate_profile.py` finds nothing.
- Problem: The validator accepts `enforced_by: check`, but the schema and the template list only 3 values. The template lists 7 platform values, and the validator checks none of them.
- Impact: A typing error in `platforms` passes validation, and users cannot tell which values are allowed.
- Fix: In `validate_profile.py`, reject platform values outside the 7 in the template. Then either add `check` to `profile-schema.md` and the template, or remove it from `ENFORCED`. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] A profile with `platforms: [wbe]` fails validation, and the message lists the allowed values.
  - [ ] The code, the schema and the template list the same `enforced_by` values.
  - [ ] The new or changed test file is called by `scripts/ci_check.py` and passes.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category F: Architecture and Maintainability**

### [ARCH-004] Split `grade_scenario` in grade.py into 1 function per check
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P3
- Effort: L
- Confidence: High
- Evidence:
  - `scripts/grade.py:81-603`
  - The function has 523 lines.
- Problem: 1 function of 523 lines holds a list of separate steps in 1 body.
- Impact: Changes are slow to review, and 1 early return can skip later steps.
- Fix: Turn each check into a function that returns its results, and call them from a list. Keep the output and exit codes.
- Acceptance criteria:
  - [ ] No function in the file has over 100 lines.
  - [ ] The existing tests for the file pass unchanged.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-001

### [ARCH-005] Delete unused code in the CLI, scripts and skills
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/budget.py:10`
  - `scripts/check_package.py:13`
  - `scripts/grade.py:17`
  - `scripts/load_plan.py:9-15`
  - `scripts/dev.py:959`
  - `scripts/dogfood.py:78`
  - `skills/extend-pipeline/scripts/refs.py:1221`
  - `skills/feature-delivery/scripts/branchflow.py:475`
  - `skills/project-blueprints/scripts/blueprint.py:4`
  - `skills/project-blueprints/scripts/analyzers/tokens.py:69`
  - `skills/project-blueprints/scripts/analyzers/ui.py:230`
  - `skills/project-bootstrap/scripts/migrate_profile.py:80`
  - `skills/project-bootstrap/scripts/validate_profile.py:35`
  - `skills/project-bootstrap/scripts/packs.py:668`
  - `skills/project-blueprints/scripts/analyzers/auth.py:166`
  - `scripts/ci_check.py:32`
  - `scripts/load_plan.py:191`
  - `scripts/dogfood.py:287`
  - `skills/feature-delivery/scripts/branchflow.py:266`
  - `skills/feature-delivery/scripts/branchflow.py:334`
  - `skills/project-bootstrap/scripts/hazard_sweep.py:338`
  - `ruff --select F scripts skills` reports 19 findings: 6 unused imports, 1 unneeded optional import, 8 unused variables and 4 f-strings without placeholders.
- Problem: These names are never used. All 6 analyzers return an `unsupported` list that is always empty, and `KNOWN_PACKS` is never read.
- Impact: Dead code hides real warnings, and readers think it matters.
- Fix: Remove each item. For `unsupported`, either fill it in the analyzers or remove it there and in `blueprint.py`. For `c_fmt`, see INC-001, which needs the value. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `ruff check --select F scripts skills` reports 0 findings.
  - [ ] `rg KNOWN_PACKS` finds nothing.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [ARCH-006] Replace the repeated test runner functions in ci_check.py
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P3
- Effort: M
- Confidence: High
- Evidence:
  - `scripts/ci_check.py:797-895`
  - `scripts/ci_check.py:911-1036`
  - `scripts/ci_check.py:1081-1090`
  - `scripts/ci_check.py` has 1237 lines.
- Problem: About 20 functions start 1 test file each with nearly the same code. A general `run_unit_test_file` already exists beside them.
- Impact: Each new test needs a new function and a new call, which is how 9 files were forgotten.
- Fix: After TEST-001, remove these functions, find `tests/test_*.py` with a glob, and use the general runner for every file. Keep a small dictionary for files that need special arguments or environment. Keep the label, the output on failure, and the `_BF_PYCACHE_TESTING` guard that stops recursion.
- Acceptance criteria:
  - [ ] No function in `ci_check.py` starts only 1 named unit test file, except with a comment that says why.
  - [ ] `ci_check.py` has under 900 lines.
  - [ ] A failing test still prints its file name and output.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-001

### [ARCH-009] Split `check_package` in check_package.py into 1 function per check
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P3
- Effort: L
- Confidence: High
- Evidence:
  - `scripts/check_package.py:77-430`
  - The function has 354 lines.
- Problem: 1 function of 354 lines holds a list of separate steps in 1 body.
- Impact: Changes are slow to review, and 1 early return can skip later steps.
- Fix: Turn each check into a function that returns its results, and call them from a list. Keep the output and exit codes.
- Acceptance criteria:
  - [ ] No function in the file has over 100 lines.
  - [ ] The existing tests for the file pass unchanged.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: TEST-001

### [ARCH-010] Split `main` in check_sync.py into 1 function per check
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P3
- Effort: L
- Confidence: High
- Evidence:
  - `skills/sync-skills-and-docs/scripts/check_sync.py:111-393`
  - The function has 283 lines.
- Problem: 1 function of 283 lines holds a list of separate steps in 1 body.
- Impact: Changes are slow to review, and 1 early return can skip later steps.
- Fix: Turn each check into a function that returns its results, and call them from a list. Keep the output and exit codes. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] No function in the file has over 100 lines.
  - [ ] The existing tests for the file pass unchanged.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

### [ARCH-011] Split `extract` in the ui.py analyzer into 1 function per check
- Type: Improvement
- Category: F Architecture and Maintainability
- Severity: P3
- Effort: L
- Confidence: High
- Evidence:
  - `skills/project-blueprints/scripts/analyzers/ui.py:64-306`
  - The function has 243 lines.
- Problem: 1 function of 243 lines holds a list of separate steps in 1 body.
- Impact: Changes are slow to review, and 1 early return can skip later steps.
- Fix: Make 1 function for each kind of fact that the analyzer collects, and call them in order. Keep the output and exit codes. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] No function in the file has over 100 lines.
  - [ ] The existing tests for the file pass unchanged.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: TEST-001

**Category H: Testing**

### [TEST-005] Use sys.executable in place of python3 in 2 test files
- Type: Inconsistency
- Category: H Testing
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `tests/test_update.py:387`
  - `tests/test_doctor_and_verify_agree_b5.py:144-145`
- Problem: These 3 calls start `python3` from PATH. All other tests use `sys.executable`.
- Impact: The tests can run under another Python without PyYAML, or fail where `python3` does not exist.
- Fix: Replace `"python3"` with `sys.executable` in the 3 calls.
- Acceptance criteria:
  - [ ] `rg '"python3"' tests/*.py` finds no subprocess call.
  - [ ] Both files pass in a virtual environment.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [TEST-010] Remove conditions that let the legacy import test skip its checks
- Type: Liability
- Category: H Testing
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `tests/test_legacy_import.py:184-190`
  - `tests/test_legacy_import.py:223-228`
- Problem: The note check runs only when the fixture gives a note. The last part changes its path based on the exit code that it should check.
- Impact: The test still passes when notes are no longer found or when `status` returns the wrong code.
- Fix: Assert that `note_ids` is not empty, and assert the expected `status` exit code before and after the remaining rows are dropped.
- Acceptance criteria:
  - [ ] The test fails when `legacy_import.py` stops classifying notes.
  - [ ] No assertion in the file sits behind a condition on the result under test.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [TEST-013] Check all 5 feature-delivery workflow files in ci_check.py
- Type: Inconsistency
- Category: H Testing
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/ci_check.py:264-283`
  - `skills/feature-delivery/SKILL.md:41-42`
- Problem: The check lists 3 workflow files. `incident-to-rule.md` and `branch-mode.md` are missing from it.
- Impact: A deleted file, a broken link or a lost section in these 2 files passes CI.
- Fix: In `scripts/ci_check.py`, find the files in `references/workflows/` with a glob. Check that each exists and is linked from `SKILL.md`. Check the 5 required sections in every file except `branch-mode.md`, which is a reference with other sections. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] Removing the link to `incident-to-rule.md` from a copy of `SKILL.md` makes the check fail.
  - [ ] Removing `## Stop conditions` from a copy of `incident-to-rule.md` makes the check fail.
  - [ ] The check passes on the current files.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

**Category J: Build, CI/CD, and Deploy**

### [CI-003] Set a time limit on the publish and gate jobs
- Type: Improvement
- Category: J Build, CI/CD, and Deploy
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `.github/workflows/publish.yml:9-12`
  - `.github/workflows/ci.yml:55-59`
- Problem: The `publish` job and the `CI` gate job have no `timeout-minutes`, so GitHub's default of 6 hours applies.
- Impact: A hung publish keeps a job with npm credentials alive for hours.
- Fix: Add `timeout-minutes: 20` to `publish` and `timeout-minutes: 5` to the `CI` job.
- Acceptance criteria:
  - [ ] Every job in both workflow files has `timeout-minutes`.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [CI-005] Run the package and docs checks once per CI job
- Type: Improvement
- Category: J Build, CI/CD, and Deploy
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `scripts/ci_check.py:1039-1047`
  - `scripts/ci_check.py:1062-1070`
  - `.github/workflows/ci.yml:46-53`
  - `.github/workflows/publish.yml:37-41`
- Problem: `ci_check.py` already runs `check_package.py` and `check_docs_truth.py`. Both workflows then run them again as separate steps.
- Impact: Each matrix leg packs and installs the package twice.
- Fix: Remove the 2 extra steps from `ci.yml` and `publish.yml`, or remove the 2 calls from `ci_check.py`. Keep `npm pack --dry-run`.
- Acceptance criteria:
  - [ ] The log of 1 CI job shows each check once.
  - [ ] A wrong command in a doc still fails CI.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

**Category Q: Documentation**

### [DOC-004] Raise the example profile to schema version 2
- Type: Inconsistency
- Category: Q Documentation
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `skills/project-bootstrap/references/example-profile.yaml:4`
  - `skills/project-bootstrap/assets/project-profile.template.yaml:5`
- Problem: The template uses schema version 2, but the example that agents copy from uses version 1.
- Impact: New profiles can start on the old version and need a migration at once.
- Fix: Run `migrate_profile.py` on a copy of the example, review the result, and save it as version 2. Before editing `skills/`, `bin/`, `LICENSE` or `package.json`, get explicit maintainer approval for this exact change, because the repo rules block it otherwise.
- Acceptance criteria:
  - [ ] `validate_profile.py` passes on the example with no migration hint.
  - [ ] Both files have the same `schema_version`.
  - [ ] `integrity.json` was refreshed with `python3 scripts/make_integrity.py`, and `python3 scripts/make_integrity.py --check` exits 0.
  - [ ] `CHANGELOG.md` has an entry for this change under `## [Unreleased]`.
  - [ ] `python3 scripts/dev.py check` exits 0 in a fresh clone of the task branch. In a checkout with an installed `.agents/`, only its `dogfood` row may fail, until the maintainer syncs it.
- Depends on: None

### [DOC-005] List all 11 scenarios and all fixtures in the eval README
- Type: Inconsistency
- Category: Q Documentation
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `tests/evals/README.md:3`
  - `tests/evals/README.md:88`
  - `tests/test_eval_grader.py:2`
  - `ls tests/evals/scenarios` shows 11 folders. The `field-adoption` fixture is not in the README list.
- Problem: The README and the grader test header say 10 scenarios.
- Impact: Somebody who verifies an agent can skip scenario 11.
- Fix: Update both counts, add the `field-adoption` fixture and scenario 11 to the lists, and check in `tests/test_eval_grader.py` that the README names every folder.
- Acceptance criteria:
  - [ ] The README lists every folder in `tests/evals/fixtures` and `tests/evals/scenarios`.
  - [ ] A test fails when a folder is missing from the README.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-013] List the add-script and add-skill recipes in the author-extension playbook
- Type: Inconsistency
- Category: Q Documentation
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `maintainers/skills/author-extension/SKILL.md:22-29`
  - `ls maintainers/recipes` shows 9 recipes. The playbook lists 7.
- Problem: The playbook leaves out 2 of the 9 recipes.
- Impact: Agents add scripts and skills without the recipe and miss a registry.
- Fix: Add both recipes to the list, or replace the list with the output of `python3 scripts/dev.py recipe list`.
- Acceptance criteria:
  - [ ] Every file in `maintainers/recipes/` is named in the playbook, or the playbook only points to the command.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-016] Fix the .gitignore comment about tracked skills
- Type: Inconsistency
- Category: Q Documentation
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `.gitignore:4`
  - `.gitignore:24-25`
- Problem: The comment on line 4 says that installed skills and the profile are tracked. Line 25 ignores all of `.agents/`.
- Impact: Contributors are misled about what git keeps.
- Fix: Rewrite the comment on line 4, and remove the 2 `.agents/` lines that line 25 already covers.
- Acceptance criteria:
  - [ ] `git status --ignored` lists the same ignored paths as before.
  - [ ] No comment contradicts a rule in the file.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

### [DOC-017] Merge the repeated Fixed heading in the 0.2.0 changelog
- Type: Inconsistency
- Category: Q Documentation
- Severity: P3
- Effort: S
- Confidence: High
- Evidence:
  - `CHANGELOG.md:117`
  - `CHANGELOG.md:222`
  - `CHANGELOG.md:24`
- Problem: The 0.2.0 section has 2 `### Fixed` headings. Keep a Changelog, which `MAINTAINING.md` says the file follows, uses each heading once per release.
- Impact: Readers and tools that take the first heading miss fixes.
- Fix: Move the entries of the second heading under the first, and change no text.
- Acceptance criteria:
  - [ ] No release section repeats a heading.
  - [ ] The number of entries in the 0.2.0 section is unchanged.
  - [ ] `python3 scripts/dev.py check` exits 0.
- Depends on: None

## 9. Suggested Order of Work

Each list is in working order. Every task comes after the tasks it depends on.

### Phase 1: Safety net and data loss

Make CI fast enough to run every test, then fix each bug that deletes user work.

PERF-002, TEST-001, TEST-002, DATA-001, DATA-002, DATA-003, DATA-004, DATA-008, CI-001.

### Phase 2: Security and wrong results

The remaining P1 tasks, with the tasks they depend on.

SEC-001, SEC-002, SEC-003, SEC-005, SEC-006, DATA-005, DATA-006, BUG-001, BUG-002, BUG-004, ERR-001, BUG-005, BUG-006, BUG-007, BUG-008, BUG-009, BUG-011, BUG-012, BUG-014, BUG-015, BUG-022, BUG-023, BUG-026, BUG-027, BUG-028, BUG-033, ERR-003, INC-001, TEST-008, DEP-001, CI-006, DOC-002, DOC-010.

### Phase 3: Speed, consistency and docs

The remaining P2 tasks. The large refactors (category F) come last, so they do not conflict with bug fixes in the same files.

SEC-004, DATA-007, BUG-003, BUG-016, BUG-019, BUG-020, BUG-021, BUG-024, BUG-029, BUG-030, BUG-031, BUG-034, BUG-036, BUG-039, BUG-040, BUG-044, BUG-010, BUG-018, BUG-041, ERR-002, TEST-004, ERR-004, BUG-035, BUG-037, BUG-038, INC-003, INC-004, INC-005, INC-007, INC-008, PERF-001, TEST-003, TEST-006, TEST-007, TEST-009, TEST-012, ARCH-005, CI-002, CI-004, BUG-017, API-001, DOC-006, TEST-011, DOC-001, DOC-003, DOC-007, DOC-008, DOC-009, DOC-011, DOC-012, DOC-014, DOC-015, BUG-013, ARCH-001, ARCH-002, ARCH-003, ARCH-007, ARCH-008.

### Phase 4: Polish

The remaining P3 tasks.

BUG-025, BUG-042, BUG-043, BUG-045, BUG-032, INC-002, INC-006, INC-009, ARCH-004, ARCH-006, ARCH-009, ARCH-010, ARCH-011, TEST-005, TEST-010, TEST-013, CI-003, CI-005, DOC-004, DOC-005, DOC-013, DOC-016, DOC-017.

## 10. Open Questions

These points were suspected but not proven, or need a decision from the owner.

1. **Fixture about a real app.** `tests/fixtures/old-install/.agents/skills/project-bootstrap/references/example-nemo.project-profile.yaml` describes a named app in detail, `tests/fixtures/create_old_install_fixture.py:101` holds its original URL, and `skills/project-readme/references/styles.md:7` names several projects. Is all of this meant to be public?
2. **License and public repositories.** Term 3 of `LICENSE` (line 9) forbids publishing any part of the software to others. The installer writes skills to `.agents/skills/`, which many teams commit, also in public repositories. Does the owner want to allow that? This needs legal advice.
3. **`outdated` on Windows.** `bin/build-forge.js:1796` starts `npm` without a shell. On Windows `npm` is a `.cmd` file, so the call may always fail and print "Offline". Nobody ran it on Windows in this audit. Check this as part of BUG-003.
4. **Large repositories.** `bin/build-forge.js:125-133` returns an empty list when `git ls-files` takes over 5 seconds or prints more than the default buffer. The effect on `install` and `update` was not measured.
5. **Agent detection.** `bin/build-forge.js:537-538` treats any `.github` folder as a sign of GitHub Copilot and creates `.github/copilot-instructions.md`. Is that intended for projects that use `.github` only for workflows?
6. **Lowest Python version.** The README says "Python 3". The owner should pick the minimum for CI-004.
7. **Publishing 0.3.0.** Should 0.3.0 go out after the P0 fixes, or be renumbered? See DOC-010.

## 11. Coverage Appendix

### Categories that do not apply

- L Observability: the project is a local command line tool with no server, so there is nothing to monitor. ERR-004 covers its error messages.
- M Frontend, UX, Accessibility: the project has no user interface.
- O Database: the project has no database.
- P AI and LLM Usage: no code calls a model. The scan for prompt injection in third-party skills is covered under A Security.
- Parts of A, B and N: there are no accounts, sessions, uploads, web endpoints or stored personal data.

### Reviewed

- Root files: `README.md`, `CHANGELOG.md`, `COMPATIBILITY.md`, `CONTRIBUTING.md`, `LICENSE`, `MAINTAINING.md`, `SECURITY.md`, `UPGRADING.md`, `package.json`, `tiers.json`, `upgrade-notes.json`, `.gitignore`, `.nvmrc` and the other dotfiles
- `.github/` (workflows, issue templates, pull request template, Dependabot)
- `bin/`
- `scripts/`
- `maintainers/` (recipes, skills, templates, history baseline)
- `skills/atomic-commits`, `audit-and-planning`, `extend-pipeline`, `feature-delivery`, `legal-and-settings-pages`, `product-spec`, `project-blueprints`, `project-bootstrap`, `project-readme`, `repo-search`, `rules-to-tests`, `scaffold-app`, `sync-skills-and-docs`, `targeted-module-testing`
- `tests/` (all 42 test files)
- `tests/evals/` (harness, 11 scenarios, 6 fixtures)
- `tests/fixtures/`

### Skipped or read in part

- `integrity.json`: generated by `scripts/make_integrity.py`. Its freshness was checked.
- `tests/fixtures/field-adoption` and `tests/evals/fixtures/field-adoption`: many generated documents that repeat the same lines. The generator script was read in full and the documents by sample.
- `tests/fixtures/old-install/.agents/skills`: old copies of the 0.1.0 skills, kept as test data.
- Files that git ignores (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.agents/`, `.claude/`): not part of the audited commit.
- There are no `node_modules`, `dist`, lock files or binary assets in the repository.

### Commands run

- Repository: `git status`, `git fetch`, `git log`, `git ls-files`, `git archive`, `gh auth status`, `gh repo view`, `gh api` (read only: branch protection, rulesets, environments, private vulnerability reporting), `gh run list`, `gh run view`, `gh pr list`
- npm: `npm install`, `npm audit`, `npm outdated`, `npm pack --dry-run`, `npm view @v1006/build-forge versions`, `node --check bin/build-forge.js`
- Python: `python3 scripts/ci_check.py`, the 9 test files that CI does not run, 40 test files under `coverage`, `python3 scripts/dev.py release-plan`, `python3 scripts/dev.py check`
- Temporary tools in a scratch virtual environment: `coverage`, `ruff --select F`, `mypy`, `pip-audit`
- Searches with `rg` and `grep` for markers, secrets (tree and full history), empty catch blocks and calls without a timeout or encoding
- Reproductions in scratch folders: the CLI commands `install`, `add`, `remove`, `update`, `status`, `diff`, `outdated` and `doctor`, and the skill scripts `refs.py`, `branchflow.py`, `blueprint.py`, `legacy_import.py`, `packs.py`, `render.py`, `detect_stack.py`, `hazard_sweep.py`, `check_preservation.py`, `check_legal_placeholders.py`, `run_rule_checks.py`, `verify_integrity.py`, `check_readme.py`, `check_commit_message.py`, `suggest_scope.py` and `check_commits.py`
