---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "892"
classification: spec-change
secondary-classes: [refactor]
route: direct
status: draft
created: 2026-12-13
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #892 — spec-readiness: decide the deferred 2026-Q4 contradiction Warnings
- **URL**: <https://github.com/nolte/claude-shared/issues/892>
- **Labels**: none
- **Linked items**: follow-up of #881 (PR #894, 3cf2eee8); sibling #893 (R-13, F-22..F-26). Addendum comment by `nolte` (owner, trusted): dockerfile-audit-scanner manifest-only exemption.
- **Prior art checked**: `.audits/spec-readiness/2026-Q4.md:84-223,259`; `project/features/spec-ac-coverage-tranche-c.md` (F-25 explicitly excludes `feature/en.md:72`, so C-W11 here does not overlap; removing the clause makes it satisfiable); no open PR references #892 (`gh pr list --search 892`: only #894, #897, both merged).
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/spec-readiness-q4-decisions-892; created via `task worktree:add`; ignore check `git check-ignore -q` on this path: not ignored.

## Classification

- **Primary class**: spec-change (operator-confirmed 2026-12-13)
- **Secondary class(es)**: refactor (skill/agent follow-through for B-W1 addendum, C-W10, C-W11)
- **Rationale**: every item resolves a contradiction inside or between specs; the skill/agent edits follow the corrected rule.
- **Asserted cause verified**: confirmed by read-only re-verification at 29de6712 (all items present except C-W3 partial); spot-checked by the orchestrator: `spec/claude/plugin-scoping/en.md:65,74`, `spec/project/feature/en.md:72`, `plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:123`, `spec/project/mission/en.md:73`. Audit errors refuted: A-W10 line `skill-vs-agent:226` does not exist (orphan ACs are at `:118,:119`); D-W9 covers 15 specs, not 4 (`grep -lE "^- \[ \] EN and DE versions are structurally identical" spec/*/*/en.md | wc -l` → 15, each with a DE counterpart).

## Requirements gate

No requirement artifact under `project/requirements/` for #892. **Operator override (2026-12-13):** the per-item decisions below, taken by the operator in this run's question round, serve as the requirement; no `requirements-elicit` interview. Operator decisions: A-W8 soften AC to no-drop; A-W11 + D-W5 mark `unverified` and accept (precedent C-C6/C-C7 in #881); C-W6 make AC conditional; C-W8 drop the Renovate clause from the AC. All other items follow the recommendation grounded in the corpus (column "Decision").

## Scope

- **In scope**: the 25 deferred items of `.audits/spec-readiness/2026-Q4.md:259` plus the #892 addendum; small related findings in the same files (listed per package as "related").
- **Out of scope**: requirement→AC coverage gaps (#893 / R-13); C-C1–C-C4 (wait on #728); creating `spec_finding.yml` (C-W6 decision); new research passes beyond `unverified` marking.

## Route

- **Decision**: direct
- **Rationale**: one outcome (the deferred list of #892 resolved), decisions taken up front, one PR strand as in the #881 precedent (#894). No roadmap item.

## Decisions per item

| Item | Spec(s) | Decision |
| --- | --- | --- |
| A-W2 | claude/plugin-scoping | AC :74 → "one convention per artifact type" (matches :65 and `skill-agent-naming:47`) |
| A-W6 | portfolio/portfolio-inflight-management | :11,:18,:90 → any marketplace plugin (skill already does it, `portfolio-inflight-triage/SKILL.md:73`) |
| A-W8 | frontend/webview-ui-optimization | AC :323 → field-data p75 per :42; AC :324 → "no grade drop"; drop AC :332 (Non-Goal :34) |
| A-W10 | claude/skill-vs-agent | drop AC :119; cover AC :118 with a MUST in :71-73; related: AC :114 "exactly one nolte-shared artifact" vs :104 |
| A-W11 | design/flux-image-generation, tools/image-generation, gemini-image-generation | mark single-domain claims `unverified` with search effort per research-triangulate |
| B-W1 + addendum | project/dockerfile-best-practices; dockerfile-audit-scanner agent; dockerfile-audit skill | narrow Non-Goal :25 to exclude wiring except label/annotation propagation; restrict index-annotation MUST to pushes that produce an index; scanner checks `provenance`/`sbom`/`platforms`/`load`/`outputs` before `MISSING` |
| B-W4 | project/behavior-driven-development | :47 exempts the Given-When-Then structure vocabulary; :84 "Gherkin step" → "scenario step" |
| B-W5 | project/capability-reach-audit | narrow Non-Goal :38 to code form and tool choice |
| B-W7 | claude/review-plan (+ project/api-error-handling) | add `api-error-handling` to the exception list :71-75; related: `link-validation` same pattern |
| C-W1 | project/mission | :73 → at most one verifier per sprint across MVP items (feature :48/:121, sprint :75) |
| C-W3 | project/issue-batch-integration | :128 add "(as a lane: opened by the orchestrating run, §J)" |
| C-W4 | project/github-issue-templates | :66 add the exception: further questions become optional (per :105, :108) |
| C-W5 | project/github-actions-best-practices | :141 → pointer to pull-request-workflow, no MUST |
| C-W6 | project/github-issue-templates | AC :136 conditional on the :47 SHOULD |
| C-W7 | project/github-issue-templates | AC :134 → config.yml comment block per MUST :80 |
| C-W8 | project/github-actions-best-practices | drop the Renovate clause from AC :147; related: :45 claims branching-model requires a tag (it's SHOULD, `branching-model:70`) |
| C-W10 | project/kpi-definition-process; kpi-derive skill | modern SMART reading: Specific→`definition`, Achievable→`target`, owner its own MUST; AC :104 follows |
| C-W11 | project/feature; feature-decompose skill | remove the manual-fallback clause :72 and the skill fallback (`feature-decompose/SKILL.md:52,215`); related: ghost "workflow-health finding" |
| D-W1 | project/project-structure | :42 → pointer to quality-gate:28 MUST |
| D-W3 | project/pull-request-workflow | §PR lint :121-130 add conditional MUST `Refs spec/` (pinned reusable-pr-lint v2.4.0 input `spec-anchor`); related: Non-Goal :37 stale |
| D-W4 / D-W8 | project/project-structure | :53 + AC :144 aligned to workflow-health:74 (tag or digest + tag comment); ACs :148,:162 conditional on their SHOULDs |
| D-W5 | project/pull-request-workflow | merge-queue claims :72-73 stay, sources marked `unverified` + accepted |
| D-W6 | project/release-skill-layer | add `## Sources` for :81 (`paths:`, reuse R25 of github-actions-best-practices) and :93 (concurrency pending replacement); single-source claims `unverified` |
| D-W8 | project/test-pyramid-foundation | AC :158 conditional on SHOULD :49; variant claims :52-53 marked `unverified` |
| D-W9 | 15 test-family specs | drop the orphan EN/DE-parity AC in en + de (parity enforced by `skills/spec/SKILL.md:107,119` and `tests/test_spec_translation_parity.py`) |

## Work packages

All spec edits keep en (canonical) and de in step per `skills/spec/` (translation parity test).

### P1 — claude/ and portfolio/ specs

- **Problem statement**: A-W2, A-W6, A-W10, B-W7.
- **Acceptance criteria**: each conflicting pair reads consistently; `pytest tests/test_spec_translation_parity.py` green.
- **Touched files**: spec/claude/{plugin-scoping,skill-vs-agent,review-plan}/{en,de}.md, spec/portfolio/portfolio-inflight-management/{en,de}.md
- **Specialist**: nolte-shared:spec (update existing spec; applied in the run's worktree)
- **Depends on**: none

### P2 — frontend/design/tools specs

- **Problem statement**: A-W8, A-W11.
- **Acceptance criteria**: AC :323/:324 test only what §Requirements states, :332 gone; every single-domain claim carries `unverified` with the recorded search effort.
- **Touched files**: spec/frontend/webview-ui-optimization, spec/design/flux-image-generation, spec/tools/image-generation, gemini-image-generation ({en,de}.md)
- **Specialist**: nolte-shared:spec
- **Depends on**: none

### P3 — dockerfile rule + scanner exemption

- **Problem statement**: B-W1 and the #892 addendum.
- **Acceptance criteria**: spec names when a push produces an index; scanner emits no `MISSING` for a manifest-only build (`provenance: false`, `load: true`, `docker` exporter) and still emits it for a default provenance push; skill hard-fail text follows.
- **Touched files**: spec/project/dockerfile-best-practices/{en,de}.md, plugins/nolte-engineering/agents/dockerfile-audit-scanner.md, plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md
- **Specialist**: nolte-shared:spec (spec); nolte-claude-dev:claude-plugin-developer (agent + skill)
- **Depends on**: spec part before agent/skill part

### P4 — project specs B/C

- **Problem statement**: B-W4, B-W5, C-W1, C-W3, C-W4, C-W5, C-W6, C-W7, C-W8.
- **Acceptance criteria**: per decision table; parity test green.
- **Touched files**: spec/project/{behavior-driven-development,capability-reach-audit,mission,issue-batch-integration,github-issue-templates,github-actions-best-practices}/{en,de}.md
- **Specialist**: nolte-shared:spec
- **Depends on**: none

### P5 — SMART mapping + feature fallback removal

- **Problem statement**: C-W10, C-W11.
- **Acceptance criteria**: spec and `kpi-derive` map the same SMART letters; `feature/en.md` and `feature-decompose` carry no manual fallback; `task test` (validate_skills) green.
- **Touched files**: spec/project/{kpi-definition-process,feature}/{en,de}.md, plugins/nolte-engineering/skills/kpi-derive/SKILL.md, plugins/nolte-planning/skills/feature-decompose/SKILL.md (+ references if they repeat the fallback)
- **Specialist**: nolte-shared:spec (spec); nolte-claude-dev:claude-plugin-developer (skills)
- **Depends on**: spec part before skill part

### P6 — project specs D

- **Problem statement**: D-W1, D-W3, D-W4, D-W5, D-W6, D-W8.
- **Acceptance criteria**: per decision table; `release-skill-layer` has a Sources section; parity test green.
- **Touched files**: spec/project/{project-structure,pull-request-workflow,release-skill-layer,test-pyramid-foundation}/{en,de}.md
- **Specialist**: nolte-shared:spec
- **Depends on**: none

### P7 — orphan parity AC

- **Problem statement**: D-W9.
- **Acceptance criteria**: `grep -lE "^- \[ \] EN and DE versions are structurally identical" spec/*/*/en.md` → 0; the 15 DE counterparts removed; AC counts equal per pair.
- **Touched files**: 15 × spec/project/<test-family>/{en,de}.md
- **Specialist**: nolte-shared:spec
- **Depends on**: P2/P6 for test-pyramid-foundation (same file; sequential)

## Verification

- `verification_policy.py mode` → `remote`: local fast scope (`task lint`, `task test`, parity test), heavy tiers on the draft PR.
- Independent read-only diff review before the PR; corpus grep for every changed wording.

## Risks

- Large diff (~45 specs × 2); mitigated by one decision per item recorded here and in the PR body.
- C-W11 removes a fallback in `nolte-planning`: lockstep release makes "runtime predates agent" impossible (both ship in `plugins/nolte-planning/`).

## Open questions

none

## Findings

| Source | Head SHA | Finding | Triage |
| --- | --- | --- | --- |
| spec-readiness-reviewer (diff review) | 15bf6ea7 | W1 scanner/spec: `load: true` beside a registry push wrongly exempted | fixed 2dec6111 (claude-plugin-developer + spec) |
| spec-readiness-reviewer | 15bf6ea7 | W2 templated `platforms` not covered by fail-toward-MISSING; per-step classification undefined | fixed 2dec6111 |
| spec-readiness-reviewer | 15bf6ea7 | W3 `branching-model:70` SHOULD vs new project-structure pin MUST | fixed 2dec6111 (raised to release-pin MUST + AC; github-actions:45 restored to "requires") |
| spec-readiness-reviewer | 15bf6ea7 | W4 `task check` MUST unconditional and without AC | fixed 2dec6111 (scoped as quality-gate scopes it, AC added) |
| spec-readiness-reviewer | 15bf6ea7 | W5 PR-lint anchor MUST ignores `exp/` exemption | fixed 2dec6111 |
| spec-readiness-reviewer | 15bf6ea7 | S6 mission MVP-verifier MUST without AC | fixed 2dec6111 |
| spec-readiness-reviewer | 15bf6ea7 | S7 research notes still say "grade A or better" | accepted: non-normative research notes, bundled byte-equal copy; spec supersedes |
| spec-readiness-reviewer | 15bf6ea7 | Info: `project/features/spec-ac-coverage-tranche-c.md:31,61` mentions the removed `feature/en.md:72` bullet | follow-up after merge (F-25 exclusion now moot) |
| task test | 66d169ed..c8006865 | `test_delegation_targets`: allowlist count for `spec-anchor-lint` 2→1 after SDD Non-Goal edit | fixed 15bf6ea7 |

Plan deviations recorded: B-W7 kept the approved carve-out route (lowercase tokens double as the `api-error-check` severity-floor input); D-W8 test-pyramid AC now states the citation split and marks the two uncited variants unverified instead of making the AC conditional, because the spec itself documents the variants.
