---
name: cut-release
description: "Guidance for verifying release readiness, planning version bump, and printing maintainer release commands."
---

# Cut Release Playbook

Use this playbook to prepare a new package release of Build Forge.

## Strict Rules
- Never create git tags automatically.
- Never run git push automatically.
- Never publish to npm automatically.
- Always output manual commands for human execution.

## Steps

These are the 9 release steps of [MAINTAINING.md](../../../MAINTAINING.md), in the same order. If the two differ, `MAINTAINING.md` is right.

1. **Check release readiness**
   ```bash
   python3 scripts/dev.py release-plan
   ```
   Check the commit types since the last tag, the recommended bump, the entries under `## [Unreleased]` in `CHANGELOG.md`, and that the working tree is clean.

2. **Update the version**
   Work on a task branch such as `chore/release-<version>`. Ask the maintainer to approve the new version in `package.json`. Move the Unreleased entries in `CHANGELOG.md` under a heading for the release.

3. **Refresh the integrity manifest**
   ```bash
   python3 scripts/make_integrity.py
   ```

4. **Run all checks**
   ```bash
   python3 scripts/dev.py check
   python3 scripts/dev.py dogfood check
   ```

5. **Check the package and a clean install**
   ```bash
   python3 scripts/check_package.py
   ```

6. **Inspect the packaged files**
   ```bash
   npm pack --dry-run
   ```
   `maintainers/` and `scripts/` must not be in the list.

7. **Print the pull request commands for the maintainer**
   ```bash
   git add -A
   git commit -m "chore(release): prepare v<version>"
   git push -u origin chore/release-<version>
   gh pr create
   gh pr merge <number> --merge
   ```

8. **Print the tag commands for the maintainer**
   The tag must point at the merge commit on `main`.
   ```bash
   git switch main
   git pull --ff-only
   git tag v<version>
   git push origin v<version>
   ```

9. **Print the publish step for the maintainer**
   The maintainer publishes by hand, as step 9 in `MAINTAINING.md` describes.
