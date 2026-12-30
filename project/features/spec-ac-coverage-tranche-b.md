---
id: F-24
title: Tranche B acceptance-criterion coverage closed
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
    - kind: prior-art
      target: .audits/spec-readiness/2026-Q4.md
      resolution: proceed
    - kind: drift
      target: spec/project/feature/en.md
      resolution: proceed
---

## Description

The 11 tranche-B specs that the 2026-Q4 spec-readiness audit flags for coverage gaps (`.audits/spec-readiness/2026-Q4.md` B-W8–W18, under `spec/project/`) have MUST and SHOULD bullets that no acceptance criterion tests. After this feature, every such bullet in these specs is either tested by an acceptance criterion or carries a reasoned exception in the form F-22 defines. A reader who treats a spec's acceptance criteria as its gate, such as `spec-drift-audit`, then finds a testable outcome for every obligation the spec states.

The sweep applies the rule F-22 records and re-measures each spec's gaps against the current files, treating the audit's line lists as pointers only. Where a bullet can be made testable by sharpening its wording without changing its meaning, the sweep sharpens it. Every acceptance criterion it adds or changes in a spec's `en.md` is mirrored in its `de.md`. Specs in scope:

- `spec/project/api-error-handling/`
- `spec/project/behavior-driven-development/`
- `spec/project/capability-reach-audit/`
- `spec/project/continuous-improvement/`
- `spec/project/cookiecutter-template-authoring/`
- `spec/project/defect-class-guards/`
- `spec/project/dockerfile-best-practices/`
- `spec/project/docs-multilingual-authoring/`
- `spec/project/e2e-test-automation/`
- `spec/project/e2e-test-stability/`
- `spec/project/elicitation-implementation-separation/`

## Acceptance criteria

- [ ] **acceptance-1** A `spec-readiness-reviewer` run over the 11 tranche-B specs reports no Requirement-to-acceptance-criterion coverage Warning, except for bullets carrying a reasoned exception in the F-22 form.
- [ ] **acceptance-2** The same run reports no stale-restatement Warning on a bullet the sweep added a criterion for or sharpened, so no new or changed criterion states a different rule than its bullet.
- [ ] **acceptance-3** Each tranche-B spec keeps the same requirement bullets and acceptance-criterion checkboxes in English and German.
- [ ] **acceptance-4** Every reasoned exception left in a tranche-B spec uses the F-22 form and states its reason.

## Test hooks

- **acceptance-1** — manual: dispatch `spec-readiness-reviewer` over the tranche-B spec list; count coverage Warnings outside reasoned exceptions — pending
- **acceptance-2** — manual: the same run; count stale-restatement Warnings on bullets the sweep touched — pending
- **acceptance-3** — `tests/test_spec_translation_parity.py` — pending
- **acceptance-4** — manual: read each exception in the tranche-B specs, and confirm the list posted on #893 matches them — pending

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@38a68bc8`) on 2026-12-13 over F-22 to F-26 together. It raised no `overlap` or `duplication` finding; no existing feature covers spec-readiness coverage or an acceptance-criterion sweep (F-1 to F-21 checked).

- **prior-art → `.audits/spec-readiness/2026-Q4.md`** (`proceed`): established — `:134` bundles three items into B-W8–W18 that aren't coverage gaps: the `cookiecutter-template-authoring` criterion at `:96` widening the MAY at `:53`, an uncited line at `:42`, and the `dockerfile-best-practices` open question OQ4 at `:133`. F-22's MAY exemption removes the need for a criterion on the MAY bullet but doesn't fix the widening. With acceptance-2 narrowed to bullets the sweep touches (operator decision 2026-12-13), this feature leaves all three to #892 or the next audit; see Risks.
- **drift → `spec/project/feature/en.md`, acceptance-4** (`proceed`): established — `:66` requires acceptance criteria to be user-visible, not workflow gates. acceptance-4 first read "listed on issue #893", which is bookkeeping. It now checks the spec itself (every exception uses the F-22 form with a reason), and the #893 list moved to the test hook.

## Risks

- Depends on F-22: the exception form and the MAY exemption have to be in `spec/project/spec-readiness/` before this sweep starts.
- Sharpening a bullet's wording can change its meaning without anyone noticing. Each sharpening is named in the pull request so a reviewer can check it.
- Stale restatements in bullets the sweep doesn't touch stay out of scope. #892 decided the ones the 2026-Q4 audit deferred to it (#899).
- The `cookiecutter-template-authoring` criterion at `:96` widening the MAY at `:53`, the uncited `:42`, and the `dockerfile-best-practices` OQ4 are not coverage gaps; this feature leaves them to the next audit; #892 is closed.
- Size: 11 specs in two languages in one pull request may be hard to review.

## References

- `project/requirements/spec-ac-coverage.md` R2–R4, R6–R8
- `.audits/spec-readiness/2026-Q4.md` B-W8–W18
