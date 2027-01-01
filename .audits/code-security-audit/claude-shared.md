---
review-type: code-security-audit
target: .
target-kind: repository
specs-applied:
  - spec/claude/review-plan/
  - spec/claude/trusted-author-injection-guard/
  - spec/project/project-structure/
repo-revision: 631121e80a13aa060887060b4b64441aca6b6a43
created: 2027-01-01
status: in-progress
---

# Code Security Audit — claude-shared (2027-Q1)

## Scope

- **Trigger:** quarterly (reminder issue #972); static read of the whole repository by the `code-security-reviewer` agent.
- **Read in full:** all workflows, settings, hooks, `Taskfile.yml`, the shell scripts, and most scripts that reach the network or a shell. **In part:** `check_links.py`, `reach_audit.py`, `boot_verify.py`. Other Python and the skill and agent bodies were searched for dangerous calls only.
- **Not read:** the remote `nolte/taskfiles` include, and whether each skill that reads GitHub text applies the trusted-author rule. Of `nolte/gh-plumbing`, the orchestrating session read only the automerge and docs-deploy workflows.
- **Public report:** an unfixed finding names its class and file only.

| OWASP category | Rating | Findings |
| --- | --- | --- |
| A01 Access control | good after the fix | SEC-005 |
| A02 Cryptography, secrets | good | none |
| A03 Injection | good | SEC-003 |
| A04 Insecure design | good | SEC-007, SEC-010 |
| A05 Misconfiguration | good | none |
| A06 Vulnerable components | see the dependency audit | n/a |
| A07 Authentication | no such surface | n/a |
| A08 Integrity | good | SEC-001, SEC-002, SEC-006, SEC-008, SEC-009, SEC-013 |
| A09 Logging and reporting | good after the fix | SEC-012 |
| A10 SSRF | good, one local tool | SEC-004 |
| LLM | good | SEC-011 |

## Summary

- Critical: 0
- Warning: 1
- Suggestion: 4
- Info: 8
- Go: no Critical; the one Warning is fixed in the same change as this report.

## Findings

### Warning

- [x] [code-security-audit.access-control] SEC-005, A01, confirmed in code, not reproduced end to end: the merge job also handled check suites of fork commits, so a push after the `automerge` label could merge without a new review. Raised from Suggestion after reading the reusable workflow and the merge action
      Where: `.github/workflows/automerge.yaml`.
      Fix: the job skips a check suite that names no branch of this repository (#972).
      Verify: `tests/test_automerge_fork_guard.py`.

### Suggestion

- [x] [code-security-audit.integrity] SEC-001, A08, confirmed: hashed installs allowed source builds, whose build backend carries no hash
      Where: `.github/workflows/audit-gates.yml`, `Taskfile.yml`.
      Fix: `--only-binary :all:` on all four commands (#972); the docs deploy installs through a reusable in another repository and stays with #974.
      Verify: both lock sets install with the option.
- [ ] [code-security-audit.integrity] SEC-002, A08, confirmed: downloaded lint packages are pinned without a digest
      Where: `.vale.ini`.
      Fix: deferred to #974.
      Verify: a changed archive is refused.
- [ ] [code-security-audit.injection] SEC-003, A03, confirmed: the shell-surface guard misses some forms; no current file violates the rule
      Where: `tests/test_shell_execution_surface_guard.py`.
      Fix: deferred to #974.
      Verify: one failing sample per missed form.
- [ ] [code-security-audit.ssrf] SEC-004, A10, confirmed: request targets of a locally run tool are checked incompletely
      Where: `scripts/check_links.py`.
      Fix: deferred to #974.
      Verify: a test with a refused target.

### Info

- [x] [code-security-audit.integrity] SEC-006, A08, confirmed: floating references to the owner's own repository
      Where: `.github/settings.yml`, `renovate.json5`.
      Fix: none here; documented as not pinnable.
      Verify: n/a, accepted observation.
- [x] [code-security-audit.design] SEC-007, A04, confirmed: the primary-checkout guards are workflow guardrails, not security controls
      Where: `scripts/guard_feature_branch_hook.py`, `scripts/guard_primary_checkout.sh`.
      Fix: none, deliberate design.
      Verify: n/a, accepted observation.
- [x] [code-security-audit.integrity] SEC-008, A08, confirmed: hooks and reach probes run code of the repository they run in, as the skill documents
      Where: `.claude/settings.json`, `reach_audit.py`.
      Fix: none, deliberate design.
      Verify: n/a, accepted observation.
- [ ] [code-security-audit.integrity] SEC-009, A08, confirmed: a gate script is taken from the change it judges
      Where: `.github/workflows/audit-gates.yml`.
      Fix: deferred to #974.
      Verify: a change to the script always runs the gate.
- [ ] [code-security-audit.design] SEC-010, A04, confirmed: a merge call doesn't name the checked commit
      Where: `skills/backlog-delivery-orchestrate/scripts/merge-train.sh`.
      Fix: deferred to #974.
      Verify: a moved head is refused.
- [ ] [code-security-audit.ai] SEC-011, LLM, confirmed: eval output is delimited by fixed markers
      Where: `evals/harness/judge.py`.
      Fix: deferred to #974.
      Verify: the delimiter differs per run.
- [x] [code-security-audit.reporting] SEC-012, A09, confirmed: the supported versions were out of date
      Where: `SECURITY.md`.
      Fix: names the latest release and `develop` (#972).
      Verify: read the section.
- [ ] [code-security-audit.integrity] SEC-013, A08, suspected: a template may download a driver without a pinned hash
      Where: `spec/project/e2e-test-automation/templates/conftest.py`.
      Fix: deferred to #974.
      Verify: read `webdriver-manager`'s download code.

## Processing log

- 2027-01-01 — report written from the `code-security-reviewer` run, which returned 0 Warnings and 5 Suggestions
- 2027-01-01 — SEC-005 checked against the pinned reusable and the action's source, raised to Warning, and fixed with a guard (operator decision: in the same pull request)
- 2027-01-01 — SEC-001 and SEC-012 fixed; the open items deferred to #974
