---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "972"
classification: "infra"
secondary-classes: ["docs"]
route: "direct"
status: approved
created: "2027-01-01"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #972 — Quarterly dependency & license audit — 2027 Q1
- **URL**: <https://github.com/nolte/claude-shared/issues/972>
- **Labels**: audit
- **Linked items**: none
- **Prior art checked**: #677 / PR #884 (the 2026-Q4 run); `.audits/` records of 2026-Q3 and Q4; open PR #970 (new specs, unrelated to the audits)
- **Author trust**: opened by `github-actions`; the body equals the text in `.github/workflows/audit-cadence-reminder.yml` on `develop`, and the operator invoked this run on it
- **Working copy**: `/home/nolte/repos/.worktrees/claude-shared/972-audits-2027-q1`; detect=0; created via `task worktree:add`; ignore check: ignored=1

## Classification

- **Primary class**: infra
- **Secondary class(es)**: docs
- **Rationale**: a recurring audit duty that produces records, not a CI failure and no spec change
- **Asserted cause verified**: none asserted

## Scope

- **In scope**: the six 2027-Q1 records, the license baseline refresh, a recorded response per finding, small direct fixes that meet the finding-triage conditions
- **Out of scope**: the portfolio audit (#971); the full spec-drift audit due in Q1 (not named in this issue); AC-coverage gaps tracked in #893; version bumps owned by Renovate

## Route

- **Decision**: direct
- **Rationale**: one outcome, one PR strand, no roadmap item
- **Requirements gate**: no artifact under `project/requirements/`; operator override given at the single gate on 2027-01-01 (the issue names each action and its close criteria)

## Work packages

### P1 — Dependency audit

- **Problem statement**: no CVE record exists for 2027-Q1
- **Acceptance criteria**: `.audits/dependency-audit/dependencies-2027-Q1.md` names tool versions, scope, revision, and a severity and response per finding
- **Touched files / artifacts**: that record
- **Specialist**: nolte-engineering:dependency-audit-scanner
- **Depends on**: none

### P2 — License check

- **Problem statement**: no full license check exists for 2027-Q1
- **Acceptance criteria**: a full record with an overall verdict under `.audits/license-check/`; baseline refreshed; `check_licenses.py` passes
- **Touched files / artifacts**: the record, `.audits/license-check/license-baseline.json`
- **Specialist**: nolte-engineering:license-check-scanner
- **Depends on**: none

### P3 — Docs freshness

- **Problem statement**: no full docs-freshness audit exists for 2027-Q1
- **Acceptance criteria**: `.audits/docs-freshness/2027-Q1.md` with per-category counts and the full finding list
- **Touched files / artifacts**: that record
- **Specialist**: nolte-shared:docs-freshness-checker
- **Depends on**: none

### P4 — External link validation

- **Problem statement**: no external link run exists for 2027-Q1
- **Acceptance criteria**: `.audits/link-validation/2027-Q1.md` from a run on the built docs tree, with the ignore list applied
- **Touched files / artifacts**: that record
- **Specialist**: nolte-shared:link-rot-scanner
- **Depends on**: none (docs build first)

### P5 — Spec readiness

- **Problem statement**: 115 specs are `Status: draft` at `ff6e9ed0` (`grep -lx 'Status: draft'` over `spec/**/en.md`); each needs a run in this quarter
- **Acceptance criteria**: `.audits/spec-readiness/2027-Q1.md` lists all 115 with per-spec counts, names the 9 non-draft specs narrowed out, and carries the full finding list
- **Touched files / artifacts**: that record
- **Specialist**: nolte-shared:spec-readiness-reviewer, eight parallel runs over disjoint groups
- **Depends on**: none

### P6 — Code-security audit

- **Problem statement**: no whole-codebase security report exists; the 2026-Q4 file was removed in #967
- **Acceptance criteria**: `.audits/code-security-audit/claude-shared.md` in review-plan form, naming class and file only for anything unfixed
- **Touched files / artifacts**: that record
- **Specialist**: nolte-engineering:code-security-reviewer
- **Depends on**: none

### P7 — Triage and records

- **Problem statement**: scanner output needs checking, responses, and persistence
- **Acceptance criteria**: every non-clean finding has a recorded response; Critical findings are re-checked against the files
- **Touched files / artifacts**: the six records, plus files of small direct fixes
- **Specialist**: no matching specialised agent — generalist remediation (the scanners are read-only)
- **Depends on**: P1, P2, P3, P4, P5, P6

## Existing installations / upgrade / rollback

P1–P7: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path.

## Dependency ordering

P1, P2, P3, P4, P5, P6 (parallel) → P7

## Risks

- Public repository: an exploitable finding is fixed in its own earlier PR, and the record then carries no exploit details. That second PR is a plan deviation and is asked.
- Reviewer output is not evidence: Critical findings are re-checked before they are recorded.
- PR #970 occupies the open-PR slot.

## Open questions

- none; slot override for #970 given at the gate on 2027-01-01

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| 19 section references without a target heading | spec-readiness-reviewer (8 runs) | fixed | read against the target headings | n/a |
| 2 advisories in the kas fixtures | dependency-audit-scanner | fixed | pip-audit before and after | n/a |
| fork check suites reach the merge job | code-security-reviewer | fixed with a guard (operator decision) | read in the action's source, not run end to end | n/a |
| source builds allowed, supported versions outdated | code-security-reviewer | fixed | both lock sets installed wheel-only | n/a |
| 8 contradictions, 6 external statements, similarity step | spec-readiness-reviewer, license-check-scanner | deferred | rules read in place, `gh` field run | #973 |
| other security items | code-security-reviewer | deferred | n/a | #974 |
| no license file in gh-plumbing | license-check-scanner | deferred (operator decision: MIT) | license API and tree at the pin | nolte/gh-plumbing#690 |
| diff review at `3f1535d5` (general + security): 0 Critical, 4 Warning, 12 Suggestion, 4 Info | Explore (2 runs) | fixed, except `MERGE_FORKS` upstream (asked) and `lektorat/de.md:206` (out of scope) | per finding in the follow-up commit | n/a |

## Dispatch log

- P1 dependency-audit-scanner, P2 license-check-scanner, P3 docs-freshness-checker, P4 link-rot-scanner, P5 spec-readiness-reviewer (8 groups), P6 code-security-reviewer: done at `631121e8`
- P7 records and small fixes: no matching specialised agent — generalist remediation
