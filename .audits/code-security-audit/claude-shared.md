---
review-type: code-security-audit
target: .
target-kind: repository
specs-applied:
  - code-security-audit@516c091b766f0df900b88fcd05f207ac36e09ae4
  - review-plan@516c091b766f0df900b88fcd05f207ac36e09ae4
repo-revision: 516c091b766f0df900b88fcd05f207ac36e09ae4
created: 2026-12-12
status: in-progress
---

# Code-Security Audit — claude-shared

## Scope

Whole-repository OWASP audit of `nolte/claude-shared` at `516c091b`, run on 2026-12-12 for the quarterly cadence (reminder issue #677) by `nolte-engineering:code-security-reviewer` (read-only; `Read`, `Grep`, `Glob`) per `spec/project/code-security-audit/`; first recorded run, so this file is the single canonical report a re-run overwrites. Detected stack: Python 3.14 (stdlib, PyYAML, jsonschema), Bash, GitHub Actions (reusable workflows from `nolte/gh-plumbing`, digest-pinned), go-task with a remote include, pre-commit, Claude Code hooks; no web framework, database, or frontend, not multi-tenant (no tenant-isolation matrix applies), no AI/RAG pipeline that takes untrusted input at runtime. No security posture is declared, so the audit assumes OWASP defaults. Scanned: `scripts/**`, `skills/*/scripts/*`, `plugins/*/skills/*/scripts/*`, all eleven workflows under `.github/workflows/`, `.claude/settings.json`, `Taskfile.yml`, `.pre-commit-config.yaml`, the plugin manifests; `evals/` and `skills/**/SKILL.md` by sink grep. Out of scope: `nolte/gh-plumbing` and `nolte/taskfiles` contents, GitHub rulesets and branch protection, the Claude Code harness's own Bash checks; `reach_audit.py`, `boot_verify.py`, `gen_catalog.py`, `check_links.py`, and the validators were read at their sinks only.

| OWASP category | Rating | Findings |
|---|---|---|
| A01 Broken access control | Warning | 1 (SEC-001) |
| A03 Injection | Warning | 2 (SEC-003, SEC-008) |
| A04 Insecure design | Suggestion | 1 (SEC-009) |
| A05 Security misconfiguration | Suggestion | 2 (SEC-004, SEC-005) |
| A08 Software and data integrity | Warning | 3 (SEC-002, SEC-006, SEC-007) |
| A02, A06, A07, A09, A10 | pass | 0 |

## Summary

- Critical: 0
- Warning: 3
- Suggestion: 6
- Info: 8
- Go: no Critical; the three Warnings were fixed before this report was published (#880), on the operator's decision of 2026-12-12, so this public report names their class and file only.

## Findings

### Warning

- [x] [code-security-audit.secret-and-config] SEC-001, A01, confirmed: prefix-form allowlist entries for commands that accept an execution-capable option.
      Where: `.claude/settings.json` `permissions.allow`.
      Fix: exact forms only; `spec/claude/permission-allowlist/` forbids the prefix form for such commands (#880, which also narrowed two further entries its review found).
      Verify: `tests/test_shell_execution_surface_guard.py` predicate 1.
- [x] [code-security-audit.integrity] SEC-002, A08, confirmed: the remote `nolte/taskfiles` include was pinned to a tag no ruleset protects, executed non-interactively in CI.
      Where: `Taskfile.yml` `TASK_COLLECTION_BASE`.
      Fix: pinned to the tag's commit SHA; `spec/project/taskfile/` no longer calls an unprotected tag immutable (#880).
      Verify: `tests/test_shell_execution_surface_guard.py` predicate 2.
- [x] [code-security-audit.injection] SEC-003, A03, confirmed: text-argument quoting in a `gh` template.
      Where: `skills/pull-request-create/SKILL.md` and its examples 01, 02; the same class in `skills/release-notes-curate/`.
      Fix: single-quoted title and a distinct HEREDOC terminator; release notes always passed as a file (#880).
      Verify: `tests/test_shell_execution_surface_guard.py` predicate 3.

### Suggestion

- [x] [code-security-audit.resilience] SEC-004, A05, confirmed: `urlopen(req)` has no timeout, so a hanging endpoint blocks the tool indefinitely.
      Where: `plugins/nolte-media/skills/image-generate/scripts/image_generate.py:324`.
      Fix: pass a timeout to `urlopen` (#883).
      Verify: a test with a stalled server returns within the timeout.
- [x] [code-security-audit.input-validation] SEC-005, A05, confirmed: `CLOUDFLARE_ACCOUNT_ID` enters the URL path unvalidated (host fixed, so no credential leak); `URLError.reason` bypasses `_safe_text`.
      Where: `image_generate.py:504`, `:330`.
      Fix: validate the ID's shape; route the reason through `_safe_text` (#883).
      Verify: a malformed ID is rejected before any request; a test asserts the reason is sanitised.
- [x] [code-security-audit.integrity] SEC-006, A08, confirmed: lock files carry no hashes and installs run without `--require-hashes`.
      Where: `.github/workflows/ci.yml:89,121,144,189`, `.github/workflows/audit-gates.yml:64,85`.
      Fix: generate hashes and install with `--require-hashes`, keeping Renovate's pip-compile manager working (#883).
      Verify: CI installs fail on a tampered hash.
- [x] [code-security-audit.integrity] SEC-007, A08, confirmed: third-party pre-commit hooks pinned by tag, not by commit.
      Where: `.pre-commit-config.yaml:4,18,114`.
      Fix: commit pins, for example `pre-commit autoupdate --freeze` (#883).
      Verify: every `rev:` is a 40-hex SHA.
- [x] [code-security-audit.injection] SEC-008, A03, suspected: the ref goes to `git show` without `--end-of-options` (defence in depth; CI passes event SHAs only).
      Where: `scripts/validate_mission.py:483`.
      Fix: insert `--end-of-options` before the ref (#883).
      Verify: a ref starting with `-` is read as a ref, not an option.
- [x] [code-security-audit.design] SEC-009, A04, confirmed: the probe approval gate is self-declared in the committed probe file and probes inherit the full environment; the trust model isn't stated in the skill.
      Where: `plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py:369-381,584,3241-3250`.
      Fix: state the trust model in the skill, or narrow the probe environment (#883).
      Verify: the skill names the trust model; or a probe sees only an allowlisted environment.

### Info

- [x] [code-security-audit.secret-handling] The redirect credential leak fixed in #658 stays fixed; it is the only HTTP client that sends credentials.
      Where: `image_generate.py:250-312`, `tests/test_image_generate.py`.
      Fix: n/a, observation.
      Verify: n/a, observation.
- [x] [code-security-audit.integrity] Workflows: no `pull_request_target`, no `${{ github.event.* }}` in `run:`, workflow-level `contents: read`, every action and reusable workflow SHA-pinned.
      Where: `.github/workflows/`.
      Fix: n/a, observation.
      Verify: n/a, observation.
- [x] [code-security-audit.injection] Deserialisation uses safe loaders only; no `pickle`, `eval`, `marshal`, or archive extraction; `shell=True` only in a test double.
      Where: `tests/conftest.py:228`.
      Fix: n/a, observation.
      Verify: n/a, observation.
- [x] [code-security-audit.secret-handling] No hard-coded credentials; PEM-header strings appear only in test fixtures.
      Where: `tests/`.
      Fix: n/a, observation.
      Verify: n/a, observation.
- [x] [code-security-audit.injection] Shell scripts quote their variables; `worktree_add.sh` blocks slug traversal; `install_vale.sh` verifies SHA-256 before extracting.
      Where: `scripts/*.sh`.
      Fix: n/a, observation.
      Verify: n/a, observation.
- [x] [code-security-audit.design] Hooks in `.claude/settings.json` use argv lists and are deliberately fail-open policy guards, not security controls.
      Where: `.claude/settings.json` `hooks`.
      Fix: n/a, deliberate design.
      Verify: n/a, deliberate design.
- [x] [code-security-audit.injection] `boot_verify.py` escapes QEMU argv paths.
      Where: `plugins/nolte-linux/skills/image-boot-verify/scripts/boot_verify.py`.
      Fix: n/a, observation.
      Verify: n/a, observation.
- [x] [code-security-audit.ai] The trusted-author injection guard is referenced by ten GitHub-reading skills; the eval harness runs `claude -p` in plan mode with a read-only tool list.
      Where: `spec/claude/trusted-author-injection-guard/`, `evals/`.
      Fix: n/a, observation.
      Verify: n/a, observation.

## Processing log

- 2026-12-12 — report written from the `code-security-reviewer` run; the orchestrating session confirmed the three Warnings before acting on them.
- 2026-12-12 — Warnings fixed in #880 (operator decision: fix before publishing), with the class guard `tests/test_shell_execution_surface_guard.py`.
- 2026-12-12 — six Suggestions deferred to #883; the Info items need no action.
- 2026-12-31 — SEC-004 — closed by #901 — verified: `urlopen` passes `REQUEST_TIMEOUT_SECONDS`; `tests/test_urlopen_timeout_guard.py` passes.
- 2026-12-31 — SEC-005 — closed by #901 — verified: the account ID must be 32 hex characters before any request, and the reason goes through `_safe_text`.
- 2026-12-31 — SEC-006 — closed by #909 and #914 — verified: every install in CI uses `--require-hashes`, and a lock entry with a changed hash is refused by pip while the original installs.
- 2026-12-31 — SEC-007 — closed by #901 — verified: all three `rev:` values are 40-hex SHAs.
- 2026-12-31 — SEC-008 — closed by #901 — verified: `git show --end-of-options` in `scripts/validate_mission.py`.
- 2026-12-31 — SEC-009 — closed by #901 — verified: the skill's Hard rules state what approving a probe means.
