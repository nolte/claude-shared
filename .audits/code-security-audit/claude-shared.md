---
audit-type: code-security-audit
repo-revision: 516c091b766f0df900b88fcd05f207ac36e09ae4
created: 2026-12-12
scope: whole repository
status: open
---

# Code-Security Audit — claude-shared (2026-Q4)

## Scope

- Date: 2026-12-12; trigger: quarterly cadence (reminder issue #677); first recorded run
- Git revision: `516c091b766f0df900b88fcd05f207ac36e09ae4`
- Auditor: `nolte-engineering:code-security-reviewer` (read-only; `Read`, `Grep`, `Glob`), per `spec/project/code-security-audit/`
- Detected stack: Python 3.14 (stdlib, PyYAML, jsonschema), Bash, GitHub Actions (reusable workflows from `nolte/gh-plumbing`, digest-pinned), go-task with a remote include, pre-commit, Claude Code hooks; no web framework, database, or frontend, not multi-tenant
- Surfaces read: `scripts/**`, `skills/*/scripts/*`, `plugins/*/skills/*/scripts/*`, all ten `.github/workflows/*.yml`, `.claude/settings.json`, `Taskfile.yml`, `.pre-commit-config.yaml`, the plugin manifests; `evals/` and `skills/**/SKILL.md` by sink grep
- Not covered: repositories outside this one (`nolte/gh-plumbing` reusable workflows, `nolte/taskfiles` content), GitHub rulesets and branch protection, the Claude Code harness's own Bash checks; several large scripts were read at their sinks only (`reach_audit.py`, `boot_verify.py`, `gen_catalog.py`, `check_links.py`, and the validators)

## Summary

| Severity | Count | Status |
|---|---|---|
| Critical | 0 | — |
| Warning | 3 | fixed before this record was published |
| Suggestion | 6 | deferred to the follow-up issue |
| Info | 8 | recorded |

## Findings

### Warning — fixed

Each was confirmed by the orchestrating session before the fix; per the operator's decision of 2026-12-12 they were fixed in their own pull request first (#880), and this record names the class and file only. The security-briefed review of that fix found the same classes in two more places, fixed in the same pull request.

- **SEC-001** — `.claude/settings.json`: prefix-form allowlist entries for commands that accept an execution-capable option (A01/A03). Fixed: exact forms only, also for two further wildcard entries the review found; `spec/claude/permission-allowlist/` now forbids the prefix form for such commands.
- **SEC-002** — `Taskfile.yml`: the remote `nolte/taskfiles` include was pinned to a tag no ruleset protects, executed non-interactively in CI (A08). Fixed: pinned to the tag's commit SHA; `spec/project/taskfile/` no longer calls an unprotected tag immutable.
- **SEC-003** — `skills/pull-request-create/SKILL.md` and two examples: PR-title quoting in the `gh pr create` template (A03). Fixed: single-quoted title, distinct HEREDOC terminator; `skills/release-notes-curate/` had the same class in its `--notes` template and now always passes a file.

All three classes are held by `tests/test_shell_execution_surface_guard.py`.

### Suggestion — deferred

- **SEC-004** — `plugins/nolte-media/skills/image-generate/scripts/image_generate.py:324`: `urlopen(req)` has no timeout; a hanging endpoint blocks the tool indefinitely.
- **SEC-005** — `image_generate.py:504`, `:330`: `CLOUDFLARE_ACCOUNT_ID` enters the URL path unvalidated (host fixed, so no credential leak); `URLError.reason` bypasses `_safe_text`.
- **SEC-006** — `ci.yml:89,121,144,189`, `audit-gates.yml:64,85`: lock files carry no hashes, installs run without `--require-hashes`.
- **SEC-007** — `.pre-commit-config.yaml:4,18,114`: third-party hooks pinned by tag, not by commit.
- **SEC-008** — `scripts/validate_mission.py:483`: the ref goes to `git show` without `--end-of-options` (defence in depth; CI passes event SHAs only).
- **SEC-009** — `plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py:369-381,584,3241-3250`: the approval gate is self-declared in the committed probe file and probes inherit the full environment; the trust model isn't stated in the skill.

### Info

- The redirect credential leak fixed in #658 stays fixed (`image_generate.py:250-312`, regression tests in `tests/test_image_generate.py`); it is the only HTTP client that sends credentials.
- Workflows: no `pull_request_target`, no `${{ github.event.* }}` in `run:`, workflow-level `contents: read`, all actions and reusable workflows SHA-pinned.
- Deserialisation: safe loaders only; no `pickle`, `eval`, `marshal`, or archive extraction; `shell=True` only in the test double `tests/conftest.py:228`.
- No hard-coded credentials; PEM-header strings appear only in test fixtures.
- Shell scripts quote their variables; `worktree_add.sh` blocks slug traversal; `install_vale.sh` verifies SHA-256 before extracting.
- Hooks in `.claude/settings.json` use argv lists and are deliberately fail-open policy guards, not security controls.
- `boot_verify.py` escapes QEMU argv paths.
- The trusted-author injection guard is referenced by ten GitHub-reading skills; the eval harness runs `claude -p` in plan mode with a read-only tool list.
