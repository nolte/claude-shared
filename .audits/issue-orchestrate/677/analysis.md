---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "677"
classification: infra
secondary-classes: [docs]
route: direct
status: approved
created: 2026-12-12
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #677 — Quarterly dependency & license audit — 2026 Q4
- **URL**: <https://github.com/nolte/claude-shared/issues/677>
- **Labels**: chore, dependencies, audit
- **Linked items**: none (`gh pr list --state all --search "677 in:body"` → 0)
- **Prior art checked**: the Q3 run landed as #608 (3a27b7fb, four records plus spec fixes); latest records `.audits/dependency-audit/dependencies-2026-Q3.md`, `.audits/license-check/license-2026-09-13.md`, `.audits/docs-freshness/2026-Q3.md`, `.audits/link-validation/2026-Q3.md`, `.audits/spec-readiness/2026-Q3.md` + `2026-Q3-unaudited-specs.md`; no `.audits/code-security-audit/` record has ever existed (`ls` → empty).
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/677-audits-2026-q4; created via `task worktree:add`; `git check-ignore -q` on every record path below: not ignored.

## Classification

- **Primary class**: infra
- **Secondary class(es)**: docs
- **Rationale**: a recurring audit cadence opened by `.github/workflows/audit-cadence-reminder.yml`; not a CI failure. One package is a code-security review, but the issue asks to run and record it, not to fix a vulnerability; a security fix the review demands is a boundary and is asked separately.
- **Asserted cause verified**: none asserted.
- **Trust**: author `app/github-actions` (this repository's reminder workflow); the body is data. The actions come from the operator's request.

## Scope

- **In scope**: the six records of the close criteria, the license baseline refresh in the same change, a recorded response for every non-`allow` / non-clean finding, and one defect found during acquisition (P7).
- **Out of scope**: fixing findings in specs, skills, code, or other repositories in this PR. Their response is `deferred` with a follow-up issue (one per audit at most), or `accepted` with a reason.

## Requirements gate

No artifact under `project/requirements/` exists for #677. Operator override proposed with the gate: the six owning specs and the close criteria fully state the requirement.

## Route

- **Decision**: direct
- **Rationale**: one outcome (this quarter's audit records), one PR strand, no roadmap item.

## Work packages

Specialists resolved against the runtime inventory of this session.

### P1 — Dependency CVE audit

- **Acceptance criteria**: `.audits/dependency-audit/dependencies-2026-Q4.md` per `spec/project/dependency-audit/`, covering `requirements.txt`, `requirements-dev.txt`, `requirements-dev.lock.txt`, `docs/requirements.txt`, `pyproject.toml`; every advisory with a response.
- **Specialist**: `nolte-engineering:dependency-audit` (skill; dispatches `dependency-audit-scanner`)
- **Depends on**: none

### P2 — License check and baseline refresh

- **Acceptance criteria**: `.audits/license-check/license-2026-12-12.md`; `python3 scripts/check_licenses.py --update` refreshes `license-baseline.json` in the same change; every non-`allow` component with a response.
- **Specialist**: `nolte-engineering:license-check` (skill; dispatches `license-check-scanner`)
- **Depends on**: none

### P3 — Docs freshness

- **Acceptance criteria**: `.audits/docs-freshness/2026-Q4.md` per `spec/project/docs-freshness/`.
- **Specialist**: `nolte-shared:docs-freshness-checker` (agent)
- **Depends on**: none

### P4 — External link rot

- **Acceptance criteria**: `.audits/link-validation/2026-Q4.md` from `python3 scripts/check_links.py --external`, triaged.
- **Specialist**: `nolte-shared:link-rot-scanner` (agent)
- **Depends on**: none

### P5 — Spec readiness of the specs changed since 2026-09-13

- **Acceptance criteria**: `.audits/spec-readiness/2026-Q4.md` with per-spec counts for the 57 spec slugs whose `en.md` changed since the Q3 supplement (`git log --since=2026-09-13 -- 'spec/**/en.md'`: 8 claude, 2 design, 3 frontend, 4 portfolio, 39 project, 1 tools; all still on disk).
- **Specialist**: `nolte-shared:spec-readiness-reviewer` (agent), in thematic tranches
- **Depends on**: none

### P6 — Whole-codebase code-security review

- **Acceptance criteria**: `.audits/code-security-audit/claude-shared.md` (the single canonical file per `spec/project/code-security-audit/en.md:35`), persisted from the read-only agent's report; every finding with a response.
- **Specialist**: `nolte-engineering:code-security-reviewer` (agent)
- **Depends on**: none

### P7 — Reminder names a skill that doesn't exist

- **Problem statement**: `.github/workflows/audit-cadence-reminder.yml:110-111` tells the reader to "Run the `code-security-audit` skill"; no such skill exists (`ls skills plugins/*/skills | grep -i secur` → none), and the spec names the `code-security-reviewer` agent (`spec/project/code-security-audit/en.md:9`).
- **Acceptance criteria**: the reminder names the agent and the record path; the workflow still parses (yamllint hook).
- **Specialist**: no matching specialised agent — generalist remediation (one string in a workflow file; security-briefed diff review because the path is a workflow).
- **Depends on**: none

## Existing installations / upgrade / rollback

P1–P7: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (audit records, the license baseline consumed only by this repository's own CI, and the reminder text).

## Dependency ordering

P1 ; P2 ; P3 ; P4 ; P5 ; P6 ; P7 (independent; P1–P6 dispatched in parallel where the tools allow).

## Risks

- P5 and P6 are large (57 specs; the whole repository): several read-only agents, noticeable token cost.
- A Critical finding in P6 that needs a code fix is a `security` boundary → asked separately, never fixed silently.
- Q3 spec readiness found 35 Critical findings; a comparable count here is expected and becomes `deferred` with a follow-up issue, not a PR expansion.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| Code-security record claims fixed before #880 merged | diff review @22b2cee1 (Critical) | ordering: audit PR opens only after #880 (`db7777c6`) | `gh pr view 880` state | #880 |
| License allow count 77 vs 6+70 | diff review @22b2cee1 (Warning) | fixed: 76 | count of listed components | — |
| Code-security record not in review-plan form | diff review @22b2cee1 (Warning) | fixed: frontmatter, Summary go/no-go, checkbox findings, Processing log, OWASP table | `spec/claude/review-plan/en.md` §Plan body structure | — |
| Spec-readiness dispositions contradict for C-C1–C-C4 | diff review @22b2cee1 (Warning) | fixed | `.audits/spec-readiness/2026-Q4.md:43-44` | #881 |
| Link record lacks repo root and mkdocs path; reminder `<repo>` slug | diff review @22b2cee1 (Suggestion) | fixed | `spec/project/link-validation/en.md:127`, `code-security-audit/en.md:35` | — |

## Dispatch log

| Package | Specialist | Result |
|---|---|---|
| P1 | `nolte-engineering:dependency-audit` (skill) → `dependency-audit-scanner` | 0 findings over 10 manifests; record `.audits/dependency-audit/dependencies-2026-Q4.md` |
| P2 | `nolte-engineering:license-check` (skill) → `license-check-scanner` | pass: 76 allow, 5 review with responses, 0 deny; baseline refreshed, gate rc 0 |
| P3 | `nolte-shared:docs-freshness-checker` | 0 Critical, 0 Warning; S1 → #882 |
| P4 | `nolte-shared:link-rot-scanner` | README redirect fixed; 96 catalog `blob/main` 404s accepted until the next release |
| P5 | `nolte-shared:spec-readiness-reviewer` ×4 (tranches A–D) | 57 specs: 19 C, 108 W, 33 S, 78 I; deferred to #881, C-C1–C-C4 wait on #728 |
| P6 | `nolte-engineering:code-security-reviewer` | 0 C, 3 W fixed first via #880 (operator decision), 6 S → #883 |
| P7 | generalist (one-line workflow text; no specialist owns it) | reminder names the `code-security-reviewer` agent and the docs build before the link scan |
