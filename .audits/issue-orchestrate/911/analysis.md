# Pre-analysis: #911 — remaining unhashed install paths after #908

- Issue: https://github.com/nolte/claude-shared/issues/911 (author `nolte`, trusted: repository owner)
- Classification: `security` (operator-confirmed 2026-12-15); secondary `infra`
- Rationale: supply-chain integrity — packages fetched without hash verification, one path in a `contents: write` job.
- Worktree: `/home/nolte/repos/.worktrees/claude-shared/911-unhashed-install-paths`, branch `fix/911-unhashed-install-paths` off `origin/develop` `0a8deafe`
- Requirements gate: no artefact under `project/requirements/`; issue carries two testable ACs and three named paths → operator override requested at the single gate.
- Route: implement directly (one outcome, one PR strand, no roadmap item).

## Established facts

| Claim | Evidence |
| --- | --- |
| Docs release job hands `docs/requirements.txt` to the reusable workflow | `.github/workflows/release-cd-deliver-docs.yml:52` |
| The reusable workflow runs plain `pip install -r "$REQUIREMENTS"` | `gh-plumbing@a4655795 .github/workflows/reusable-mkdocs.yaml` step "Install requirements" |
| `docs/requirements.lock.txt` hashes every requirement | 35 requirement lines, 509 `--hash` entries (`grep -c`) |
| The two `language: python` hooks install unpinned `jsonschema>=4.20`, `PyYAML>=6` | `.pre-commit-config.yaml:76,84` |
| Sibling hooks already run `language: system` with `python3` and import `yaml` from the dev venv | `validate-skills`, `validate-mission` entries; `import yaml` in `scripts/validate_skills.py`, `scripts/validate_mission.py` |
| The dev venv (local `task setup`, CI lint job) is built from the hashed lock and contains `jsonschema==4.26.0`, `pyyaml==6.0.5` | `ci.yml` lint job `pip install --require-hashes -r requirements-dev.lock.txt`; `requirements-dev.lock.txt` |
| pip-audit's own install is hashed; only the resolution of the source manifests is unhashed, in a run separate from the lock run | `Taskfile.yml:192-201`, `audit-gates.yml:62-78` |

## Work packages

| ID | Problem | Acceptance criterion | Files | Specialist | Depends |
| --- | --- | --- | --- | --- | --- |
| WP-1 | Docs release installs transitive deps unhashed | `requirements:` names `docs/requirements.lock.txt`; a copy of the lock with one corrupted hash is refused by `pip download --no-deps -r` (implicit hash mode proven); remote: next docs deploy run green | `.github/workflows/release-cd-deliver-docs.yml` | `nolte-engineering:fullstack-developer` | — |
| WP-2 | pre-commit installs unpinned, unhashed hook deps | both hooks `language: system`, `entry: python3 …`, no `additional_dependencies`; `pre-commit run validate-schemas check-spec-inheritance --all-files` green | `.pre-commit-config.yaml` | `nolte-engineering:fullstack-developer` | — |
| WP-3 | pip-audit resolves source manifests unhashed | keep (decision): auditing what the source manifests resolve to today is the tool's purpose; the resolution runs in a throwaway venv in a read-only job and installs nothing the build uses; reason recorded beside the command in `audit-gates.yml` and `Taskfile.yml` | `.github/workflows/audit-gates.yml`, `Taskfile.yml` | `nolte-engineering:fullstack-developer` | — |
| WP-4 | Guard can't see paths 1 and 2 | guard refuses (a) a `uses:` job whose `with: requirements:` names a file with an unhashed requirement line, (b) any `additional_dependencies` in `.pre-commit-config.yaml`; red on the pre-fix files, green after; "Not covered" updated (pip-audit stays there with the WP-3 reason) | `tests/test_hashed_install_guard.py` | `nolte-engineering:fullstack-developer` | WP-1, WP-2 |

## Risks

- WP-1: pip's implicit hash mode demands every transitive dep be hashed; the lock is compiled with hashes, so a gap surfaces as a failed release docs deploy, not a silent unhashed install (fail closed). Release-run proof is remote, after merge (`workflow_dispatch` of the docs deploy).
- WP-2: hooks now need the dev venv's interpreter on PATH — already true for `validate-skills`/`validate-mission`.

## Findings

| Source | Finding | Triage | Head SHA |
| --- | --- | --- | --- |
| review (general-purpose, security brief) | I-1 repo-level requirement-input walk has no positive control (mutation stays green) | fix in this PR | 695b1cda |
| review | I-2 `language: system` resolves `python3` from caller PATH, comment claimed dev venv; hint advises unhashed `pip install` | fix in this PR (comment + hints), CI unaffected | 695b1cda |
| review | M-1 attached short options (`-rx`, `-e.`) not recognised; `-c` missing | fix in this PR | 695b1cda |
| review | M-2 `--hash` prefix check lax (fail-closed at pip) | fix in this PR | 695b1cda |
| review | M-3 case-sensitive `with:` key | accepted: GitHub input names are matched as declared; unverified case-folding → no change | 695b1cda |
| review | M-4 tracked-condition untested | fix in this PR | 695b1cda |
| review | M-5 pip-audit comments omit sdist build code execution | fix in this PR | 695b1cda |
| review | M-6 `git ls-files -z` read as text (#849 class) | fix in this PR | 695b1cda |
