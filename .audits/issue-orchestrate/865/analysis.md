---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "865"
classification: spec-change
secondary-classes: []
route: direct
status: approved
created: 2026-12-11
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #865 — Sprint spec: define how a sprint starts whose only feature is a carried-over in_progress feature
- **URL**: https://github.com/nolte/claude-shared/issues/865
- **Labels**: spec
- **Linked items**: none (no PR references #865: `gh pr list --state all --search "865 in:body"` empty)
- **Prior art checked**: `spec/project/sprint/en.md` §Lifecycle (:63-69), §"Roadmap and feature linkage" (:98); `spec/project/feature/en.md` §"Lifecycle and gates" (:87-90); `sprint-readiness-reviewer` status rule (:143); no feature/roadmap item covers it.
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/865-sprint-carry-over; created via `task worktree:add` off origin/develop e66a7530; ignore check: not ignored.
- **Author trust**: nolte (repository owner) — trusted.

## Classification

- **Primary class**: spec-change
- **Rationale**: the sprint and feature specs leave the carry-over path undefined; the planning skills follow the spec decision.
- **Operator classification confirmation**: 2026-12-11, own question before the single gate: spec-change.
- **Asserted cause verified**: confirmed. sprint/en.md:66 names only the `ready → in_progress` trigger; :67 the lowest-number rule; feature/en.md:87 has no path back to `ready`; :90 requires sprint `active`/`review` for `done`. No rule mentions an `in_progress` feature in a `planned` sprint (grep `in_progress` in sprint/en.md: only :66 trigger).

## Requirements gate

No artifact under `project/requirements/` for #865. The issue states problem and acceptance criteria; its four open decisions were answered by the operator on 2026-12-11:

1. Mechanism: **carry-over start** — explicit `sprint-execute` start of the lowest-numbered `planned` sprint that lists a carried-over `in_progress` feature; the feature lifecycle stays one-way.
2. Order: **unchanged** — the next sprint remains the lowest-numbered `planned` sprint; no out-of-order start.
3. A `planned` sprint **may** list an `in_progress` feature only as a carry-over (named as carried over in its earlier sprint's `## Review notes`); `sprint-readiness-reviewer` reports a carry-over as Info, any other `in_progress` feature in a `planned` sprint as Warning.
4. Class: spec-change.

`requirements-elicit` is skipped on this basis (override recorded at the single gate).

## Scope

- **In scope**: sprint + feature specs (en/de) for the carry-over path; `sprint-execute` (explicit carry-over start, removal records carry-over), `sprint-plan` (accepts an `in_progress` carry-over), `sprint-review` (records carried-over features at closure), `sprint-readiness-reviewer` (Info/Warning rule).
- **Out of scope**: an `in_progress → ready` path; out-of-order starts; repairing the consuming project's hand-activated sprint.

## Route

- **Decision**: direct
- **Rationale**: one outcome (carry-over defined), one PR strand, no roadmap item.

## Work packages

### P1 — Spec: carry-over path (sprint + feature, en/de)

- **Problem statement**: define carry-over, the explicit start trigger, the allowed `planned`-with-`in_progress` state, and the closure record.
- **Acceptance criteria**: sprint §Lifecycle names the explicit start of a `planned` sprint listing a carried-over `in_progress` feature, keeping the lowest-number and at-most-one-active rules; §"Roadmap and feature linkage" allows a carry-over in a `planned` sprint and requires the removing sprint's `## Review notes` to name it; feature §Lifecycle states that a carry-over keeps `in_progress`, re-points `sprint`, and reaches `done` once the new sprint is `active`; ACs updated; en/de parity test and section refs pass.
- **Touched files**: spec/project/sprint/{en,de}.md, spec/project/feature/{en,de}.md
- **Specialist**: nolte-shared:spec (skill)
- **Depends on**: none

### P2 — Planning skills and reviewer follow the spec

- **Problem statement**: the four planning artifacts implement P1.
- **Acceptance criteria**: `sprint-execute` op 1 starts a `planned` sprint listing a carry-over on explicit request (no deviation note needed) and op 4 records a removed `in_progress` feature as carry-over; `sprint-plan` pulls in an `in_progress` carry-over without flipping it; `sprint-review` names carried-over features in `## Review notes`; `sprint-readiness-reviewer` reports carry-over Info and other `in_progress` Warning; `validate_skills.py` rc=0.
- **Touched files**: plugins/nolte-planning/skills/{sprint-execute,sprint-plan,sprint-review}/SKILL.md, plugins/nolte-planning/agents/sprint-readiness-reviewer.md
- **Specialist**: nolte-claude-dev:claude-plugin-developer (agent)
- **Depends on**: P1

## Risks

- Body token caps of the touched SKILL.md files; mitigated by validate_skills.py.
- A carry-over could be abused to bypass the `ready` gate: bounded by requiring the earlier sprint's `## Review notes` to name it.

## Findings

| Source | Head SHA | Finding | Outcome |
| --- | --- | --- | --- |
