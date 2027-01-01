---
id: F-23
title: Tranche A acceptance-criterion coverage closed
status: draft
roadmap_item: R-13
sprint: null
created: 2026-12-13
ended: null
verifies_sprint_value: null
consistency_check:
  performed_at: 2026-12-13
  agent_version: feature-consistency-reviewer@38a68bc8
  findings:
    - kind: drift
      target: .audits/spec-readiness/2026-Q4.md
      resolution: proceed
    - kind: drift
      target: spec/project/feature/en.md
      resolution: proceed
---

## Description

The 17 specs that the 2026-Q4 spec-readiness audit flags for coverage gaps in tranche A (`.audits/spec-readiness/2026-Q4.md` A-W12, under `spec/claude/`, `spec/design/`, `spec/frontend/`, `spec/portfolio/`, and `spec/tools/`), and `spec/claude/resumable-work/`, have MUST and SHOULD bullets that no acceptance criterion tests. After this feature, every such bullet in these specs is either tested by an acceptance criterion or carries a reasoned exception in the form F-22 defines. A reader who treats a spec's acceptance criteria as its gate, such as `spec-drift-audit`, then finds a testable outcome for every obligation the spec states.

The sweep applies the rule F-22 records and re-measures each spec's gaps against the current files, treating the audit's line lists as pointers only. Where a bullet can be made testable by sharpening its wording without changing its meaning, the sweep sharpens it. Every acceptance criterion it adds or changes in a spec's `en.md` is mirrored in its `de.md`. Specs in scope:

- `spec/claude/agent-management/`
- `spec/claude/agent-review/`
- `spec/claude/skill-management/`
- `spec/claude/skill-review/`
- `spec/claude/research-triangulate/`
- `spec/claude/skills-agents-sweep/`
- `spec/claude/skill-vs-agent/`
- `spec/design/flux-image-generation/`
- `spec/design/gemini-image-generation/`
- `spec/tools/image-generation/`
- `spec/frontend/source-code-review/`
- `spec/frontend/third-party-audit-skills/`
- `spec/frontend/webview-ui-optimization/`
- `spec/portfolio/portfolio-inflight-management/`
- `spec/portfolio/portfolio-management/`
- `spec/portfolio/tech-stack/`
- `spec/portfolio/verification-policy/`
- `spec/claude/resumable-work/` (added 2026-12-30, requirement R10: its "Notes on coverage" paragraph exempts requirements in prose instead of the F-22 form)

## Acceptance criteria

- [ ] **acceptance-1** A `spec-readiness-reviewer` run over the 18 tranche-A specs reports no Requirement-to-acceptance-criterion coverage Warning, except for bullets carrying a reasoned exception in the F-22 form.
- [ ] **acceptance-2** The same run reports no stale-restatement Warning on a bullet the sweep added a criterion for or sharpened, so no new or changed criterion states a different rule than its bullet.
- [ ] **acceptance-3** Each tranche-A spec keeps the same requirement bullets and acceptance-criterion checkboxes in English and German.
- [ ] **acceptance-4** Every reasoned exception left in a tranche-A spec uses the F-22 form and states its reason.

## Test hooks

- **acceptance-1** — manual: dispatch `spec-readiness-reviewer` over the tranche-A spec list; count coverage Warnings outside reasoned exceptions — pending
- **acceptance-2** — manual: the same run; count stale-restatement Warnings on bullets the sweep touched — pending
- **acceptance-3** — `tests/test_spec_translation_parity.py` — pending
- **acceptance-4** — manual: read each exception in the tranche-A specs, and confirm the list posted on #893 matches them — pending

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@38a68bc8`) on 2026-12-13 over F-22 to F-26 together. It raised no `overlap` or `duplication` finding; no existing feature covers spec-readiness coverage or an acceptance-criterion sweep (F-1 to F-21 checked).

- **drift → `.audits/spec-readiness/2026-Q4.md`, #892 deferral** (`proceed`): established — `:259` defers A-W8 (`spec/frontend/webview-ui-optimization/`) to #892. acceptance-2 originally asked for no stale-restatement Warning in the whole tranche, which would have pulled that decision into this sweep. Operator decision 2026-12-13: acceptance-2 is narrowed to bullets the sweep adds a criterion for or sharpens; #892 keeps its items.
- **drift → `spec/project/feature/en.md`, acceptance-4** (`proceed`): established — `:66` requires acceptance criteria to be user-visible, not workflow gates. acceptance-4 first read "listed on issue #893", which is bookkeeping. It now checks the spec itself (every exception uses the F-22 form with a reason), and the #893 list moved to the test hook.

## Risks

- Depends on F-22: the exception form and the MAY exemption have to be in `spec/project/spec-readiness/` before this sweep starts.
- Depends on F-24: the rule that only a criterion in the same spec covers a bullet (requirement R9) has to be there too.
- Sharpening a bullet's wording can change its meaning without anyone noticing. Each sharpening is named in the pull request so a reviewer can check it.
- Stale restatements in bullets the sweep doesn't touch stay out of scope. #892 decided the ones the 2026-Q4 audit deferred to it (#899).
- The consistency check of 2026-12-13 predates the addition of `spec/claude/resumable-work/`; it has to be re-run before this feature leaves `draft`.
- The reasons in the "Notes on coverage" paragraph of `spec/claude/resumable-work/` can't be turned into exceptions as they stand: other criteria of that spec already test runtime behaviour through an interrupted run.
- Size: 18 specs in two languages in one pull request may be hard to review.

## References

- `project/requirements/spec-ac-coverage.md` R2–R4, R6–R10
- `.audits/spec-readiness/2026-Q4.md` A-W12
