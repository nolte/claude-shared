---
id: F-26
title: Tranche D acceptance-criterion coverage closed
status: done
roadmap_item: R-13
sprint: 9
created: 2026-12-13
ended: 2026-12-30
verifies_sprint_value: acceptance-1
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
  reruns:
    - performed_at: 2026-12-30
      agent_version: feature-consistency-reviewer@2185d850
      trigger: "Scope growth: spec/project/parallel-working-copies/ added (R10), same-spec coverage rule added (R9)."
      findings:
        - kind: drift
          target: project/features/spec-ac-coverage-tranche-d.md
          resolution: proceed
        - kind: drift
          target: spec/project/parallel-working-copies/en.md
          resolution: proceed
        - kind: prior-art
          target: scripts/guard_feature_branch_hook.py
          resolution: proceed
        - kind: drift
          target: spec/project/spec-drift-audit/en.md
          resolution: proceed
        - kind: drift
          target: project/requirements/spec-ac-coverage.md
          resolution: proceed
---

## Description

The 11 specs that the 2026-Q4 spec-readiness audit flags for coverage gaps in tranche D (`.audits/spec-readiness/2026-Q4.md` D-W10, under `spec/project/`), and `spec/project/parallel-working-copies/`, have MUST and SHOULD bullets that no acceptance criterion tests. After this feature, every such bullet in these specs is either tested by an acceptance criterion or carries a reasoned exception in the form F-22 defines. A reader who treats a spec's acceptance criteria as its gate, such as `spec-drift-audit`, then finds a testable outcome for every obligation the spec states.

The sweep applies the rule F-22 records and re-measures each spec's gaps against the current files, treating the audit's line lists as pointers only. Where a bullet can be made testable by sharpening its wording without changing its meaning, the sweep sharpens it. Every acceptance criterion it adds or changes in a spec's `en.md` is mirrored in its `de.md`. Specs in scope:

- `spec/project/project-structure/`
- `spec/project/pull-request-workflow/`
- `spec/project/quality-gate/`
- `spec/project/release-skill-layer/`
- `spec/project/roadmap/`
- `spec/project/spec-drift-audit/`
- `spec/project/spec-driven-development/`
- `spec/project/sprint/`
- `spec/project/test-falsifiability/`
- `spec/project/test-pyramid-foundation/`
- `spec/project/workflow-health/`
- `spec/project/parallel-working-copies/` (added 2026-12-30, requirement R10: its "Notes on coverage" paragraph exempts requirements in prose instead of the F-22 form, and relies on a criterion in another spec, which R9 rules out)

## Acceptance criteria

- [x] **acceptance-1** A `spec-readiness-reviewer` run over the 12 tranche-D specs reports no Requirement-to-acceptance-criterion coverage Warning, except for bullets carrying a reasoned exception in the F-22 form.
- [x] **acceptance-2** The same run reports no stale-restatement Warning on a bullet the sweep added a criterion for or sharpened, so no new or changed criterion states a different rule than its bullet.
- [x] **acceptance-3** Each tranche-D spec keeps the same requirement bullets and acceptance-criterion checkboxes in English and German.
- [x] **acceptance-4** Every reasoned exception left in a tranche-D spec uses the F-22 form and states its reason.

## Test hooks

- **acceptance-1** — manual: dispatch `spec-readiness-reviewer` over the tranche-D spec list; count coverage Warnings outside reasoned exceptions. Run 2026-12-30 through `claude -p --agent`, each spec last measured on its final English text: no coverage Warning in any of the 12 specs, no exceptions — passing
- **acceptance-2** — manual: the same run; count stale-restatement Warnings on bullets the sweep touched. Run 2026-12-30: earlier runs reported some, each was corrected, and the last run on every spec reported none — passing
- **acceptance-3** — `tests/test_spec_translation_parity.py` — passing
- **acceptance-4** — manual: read each exception in the tranche-D specs, and confirm the list posted on #893 matches them. Read on 2026-12-30: no tranche-D spec carries an exception — passing

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@38a68bc8`) on 2026-12-13 over F-22 to F-26 together. It raised no `overlap` or `duplication` finding; no existing feature covers spec-readiness coverage or an acceptance-criterion sweep (F-1 to F-21 checked).

- **drift → `.audits/spec-readiness/2026-Q4.md`, #892 deferral** (`proceed`): established — `:259` defers D-W4 (`:218`) and D-W8 (`:222`) (`project-structure` criteria at `:144`, `:148`, `:162`; `test-pyramid-foundation` criterion at `:158`) to #892. Operator decision 2026-12-13: acceptance-2 is narrowed to bullets the sweep adds a criterion for or sharpens; #892 keeps its items.
- **drift → `spec/project/feature/en.md`, acceptance-4** (`proceed`): established — `:66` requires acceptance criteria to be user-visible, not workflow gates. acceptance-4 first read "listed on issue #893", which is bookkeeping. It now checks the spec itself (every exception uses the F-22 form with a reason), and the #893 list moved to the test hook.

Re-run on 2026-12-30 (`agent_version: feature-consistency-reviewer@2185d850`) after the scope grew by `spec/project/parallel-working-copies/` and requirement R9. No `overlap` or `duplication`, and nothing contradicts R9 or R10. Every finding is `proceed`:

- **drift → this feature**: it was marked started while a risk still asked for this re-run. The re-run is recorded here and the risk removed; the feature went `draft → ready → in_progress` in the change that plans sprint 0009.
- **drift → `spec/project/parallel-working-copies/en.md`**: the header at `:5` relies on the "Notes on coverage" paragraph this sweep replaces, so the sweep updates it too. The criterion at `:134` states as absolute what `:110` states as a SHOULD; the sweep corrects it.
- **prior-art → `scripts/guard_feature_branch_hook.py`**: `:163-175` already blocks switching the primary checkout to a feature branch, so that bullet has an enforceable gate and needs no exception.
- **drift → `spec/project/spec-drift-audit/en.md`**: `:34` asks for a partial audit after a changed acceptance criterion. See Risks.
- **drift → `project/requirements/spec-ac-coverage.md`**: the tranche size range predated R10. Corrected in the same change.

## Risks

- Depends on F-22: the exception form and the MAY exemption have to be in `spec/project/spec-readiness/` before this sweep starts.
- Depends on F-24: the rule that only a criterion in the same spec covers a bullet (requirement R9) has to be there too.
- Sharpening a bullet's wording can change its meaning without anyone noticing. Each sharpening is named in the pull request so a reviewer can check it.
- The measurement also found existing criteria that differ from their requirement. The sweep aligns the criterion with the requirement where that needs no decision, and reports the rest. The rest are open questions for the operator, named in the pull request: requirements that conflict with each other or with a shipped skill, which the sweep leaves as they are, and one criterion. In `spec/project/workflow-health/` the criterion accepted an open issue with a named owner for a failure class with three recurrences, and the requirement doesn't. The sweep removed that route from the criterion. The operator then allowed the deferral on 2026-12-30, with a recorded reason and an open issue that names an owner, so both specs now agree.
- `spec/project/spec-drift-audit/en.md:34` asks for a partial drift audit of a spec whose acceptance criteria change. This sweep doesn't run one, because it only measures specs against themselves; the audit for tranches B and D is still due.
- Size: 12 specs in two languages in one pull request may be hard to review. A measurement on 2026-12-30 (`spec-readiness-reviewer` on `develop` at `2185d850`, partly tested bullets counted as gaps) found 293 of 510 obligation bullets without a criterion that fully tests them, so criteria are grouped where one text can test several bullets.

## References

- `project/requirements/spec-ac-coverage.md` R2–R4, R6–R10
- `.audits/spec-readiness/2026-Q4.md` D-W10
