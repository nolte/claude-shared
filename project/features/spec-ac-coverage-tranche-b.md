---
id: F-24
title: Tranche B acceptance-criterion coverage closed
status: done
roadmap_item: R-13
sprint: 8
created: 2026-12-13
ended: 2026-12-30
verifies_sprint_value: acceptance-1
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
  reruns:
    - performed_at: 2026-12-30
      agent_version: feature-consistency-reviewer@ad542bc3
      trigger: "Scope growth: spec/project/spec-readiness/ added (R10), same-spec coverage rule added (R9)."
      findings:
        - kind: drift
          target: skills/spec/templates/spec.template.md
          resolution: proceed
        - kind: drift
          target: project/sprints/0008-tranche-b-criteria-test-every-obligation.md
          resolution: proceed
        - kind: drift
          target: spec/claude/resumable-work/en.md
          resolution: proceed
        - kind: drift
          target: spec/project/feature/en.md
          resolution: proceed
        - kind: drift
          target: spec/project/sprint/en.md
          resolution: proceed
        - kind: drift
          target: F-23
          resolution: proceed
        - kind: drift
          target: F-25
          resolution: proceed
        - kind: drift
          target: F-26
          resolution: proceed
        - kind: drift
          target: project/requirements/spec-ac-coverage.md
          resolution: proceed
        - kind: drift
          target: project/features/spec-ac-coverage-tranche-b.md
          resolution: proceed
        - kind: prior-art
          target: spec/project/portfolio-inherited-spec-layer/en.md
          resolution: proceed
---

## Description

The 11 specs that the 2026-Q4 spec-readiness audit flags for coverage gaps in tranche B (`.audits/spec-readiness/2026-Q4.md` B-W8–W18, under `spec/project/`), and `spec/project/spec-readiness/` itself, have MUST and SHOULD bullets that no acceptance criterion tests. After this feature, every such bullet in these specs is either tested by an acceptance criterion or carries a reasoned exception in the form F-22 defines. A reader who treats a spec's acceptance criteria as its gate, such as `spec-drift-audit`, then finds a testable outcome for every obligation the spec states.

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
- `spec/project/spec-readiness/` (added 2026-12-30, requirement R10: its own run for F-22 found 30 uncovered bullets and two criteria that differ from their requirement)

The feature also settles a question F-22 left open: whether a criterion in another spec can cover a bullet. It can't (requirement R9). `spec/project/spec-readiness/` states this in both languages, the spec template repeats it for authors, and the `spec-readiness-reviewer` agent applies it, so each spec can be judged on its own.

## Acceptance criteria

- [x] **acceptance-1** A `spec-readiness-reviewer` run over the 12 tranche-B specs reports no Requirement-to-acceptance-criterion coverage Warning, except for bullets carrying a reasoned exception in the F-22 form.
- [x] **acceptance-2** The same run reports no stale-restatement Warning on a bullet the sweep added a criterion for or sharpened, so no new or changed criterion states a different rule than its bullet.
- [x] **acceptance-3** Each tranche-B spec keeps the same requirement bullets and acceptance-criterion checkboxes in English and German.
- [x] **acceptance-4** Every reasoned exception left in a tranche-B spec uses the F-22 form and states its reason.
- [x] **acceptance-5** `spec/project/spec-readiness/` in English and German and the comment in `skills/spec/templates/spec.template.md` state that only a criterion in the same spec covers a bullet; the spec also says that for an inherited spec this means the effective spec, overrides included.
- [x] **acceptance-6** A `spec-readiness-reviewer` run over a spec with a MUST bullet and a SHOULD bullet that only a criterion in another spec tests reports a coverage Warning on each.
- [x] **acceptance-7** A `spec-readiness-reviewer` run over `spec/project/spec-readiness/` reports no stale-restatement Warning.

## Test hooks

- **acceptance-1** — manual: dispatch the changed `spec-readiness-reviewer` over the tranche-B spec list; count coverage Warnings outside reasoned exceptions. Run 2026-12-30 with the changed agent through `claude -p --agent`, each spec last measured on its final English text: no coverage Warning in any of the 12 specs, no exceptions — passing
- **acceptance-2** — manual: the same run; count stale-restatement Warnings on bullets the sweep touched. Run 2026-12-30: earlier runs reported some, each was corrected, and the last run on every spec reported none — passing
- **acceptance-3** — `tests/test_spec_translation_parity.py` — passing
- **acceptance-4** — manual: read each exception in the tranche-B specs, and confirm the list posted on #893 matches them. Read on 2026-12-30: no tranche-B spec carries an exception — passing
- **acceptance-5** — manual: read §Dimension 3 in both languages and the template comment. Read on 2026-12-30 by an independent review agent — passing
- **acceptance-6** — manual: dispatch the changed `spec-readiness-reviewer` on a spec whose MUST and SHOULD bullets point at another spec's criterion; confirm both coverage Warnings. Run 2026-12-30 with the changed agent: two coverage Warnings, on the MUST and on the SHOULD bullet — passing
- **acceptance-7** — manual: the acceptance-1 run; count stale-restatement Warnings on `spec/project/spec-readiness/`, where the F-22 run found two (criterion `:108` against `:28`, `:114` against `:97`). Run 2026-12-30: no stale-restatement Warning — passing

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@38a68bc8`) on 2026-12-13 over F-22 to F-26 together. It raised no `overlap` or `duplication` finding; no existing feature covers spec-readiness coverage or an acceptance-criterion sweep (F-1 to F-21 checked).

- **prior-art → `.audits/spec-readiness/2026-Q4.md`** (`proceed`): established — `:134` bundles three items into B-W8–W18 that aren't coverage gaps: the `cookiecutter-template-authoring` criterion at `:96` widening the MAY at `:53`, an uncited line at `:42`, and the `dockerfile-best-practices` open question OQ4 at `:133`. F-22's MAY exemption removes the need for a criterion on the MAY bullet but doesn't fix the widening. With acceptance-2 narrowed to bullets the sweep touches (operator decision 2026-12-13), this feature leaves all three to #892 or the next audit; see Risks.
- **drift → `spec/project/feature/en.md`, acceptance-4** (`proceed`): established — `:66` requires acceptance criteria to be user-visible, not workflow gates. acceptance-4 first read "listed on issue #893", which is bookkeeping. It now checks the spec itself (every exception uses the F-22 form with a reason), and the #893 list moved to the test hook.

Re-run on 2026-12-30 (`agent_version: feature-consistency-reviewer@ad542bc3`) after the scope grew by `spec/project/spec-readiness/` and requirement R9. No `overlap` or `duplication`, and no MUST in the corpus contradicts R9. Every finding is `proceed`:

- **drift → `skills/spec/templates/spec.template.md`**: the comment at `:35` tells authors when a criterion covers a requirement and has to name the same-spec condition. Added to acceptance-5.
- **drift → sprint 0008, F-23, F-25, F-26, and the requirements document**: wording that predated R9 or gave a wrong reason, and missing dependencies. Corrected in the same change.
- **drift → `spec/claude/resumable-work/en.md`**: `:134` exempts requirements in prose, like `spec/project/parallel-working-copies/`, and the spec is in no tranche. Out of scope here; the operator decides whether it joins tranche A, see F-23.
- **drift → `spec/project/feature/en.md`**: the first draft of acceptance-5 held two checks. Split into acceptance-5 and acceptance-6.
- **drift → `spec/project/sprint/en.md`**: the feature lacked its sprint and verifier fields. Set with the sprint assignment.
- **drift → this feature**: the stale-restatement risk contradicted the criterion on `spec/project/spec-readiness/`. The risk now names the exception.
- **prior-art → `spec/project/portfolio-inherited-spec-layer/en.md`**: a consumer can override one section of an inherited spec from a separate file (`:95`, `:110`), so the rule has to say that "same spec" means the effective spec. Added to acceptance-5.

## Risks

- Depends on F-22: the exception form and the MAY exemption have to be in `spec/project/spec-readiness/` before this sweep starts.
- Sharpening a bullet's wording can change its meaning without anyone noticing. Each sharpening is named in the pull request so a reviewer can check it.
- Stale restatements in bullets the sweep doesn't touch stay out of scope, except in `spec/project/spec-readiness/` (acceptance-7). #892 decided the ones the 2026-Q4 audit deferred to it (#899).
- The `cookiecutter-template-authoring` criterion at `:96` widening the MAY at `:53`, the uncited `:42`, and the `dockerfile-best-practices` OQ4 are not coverage gaps; this feature leaves them to the next audit; #892 is closed.
- Some bullets forbid restating a neighbouring spec's rule, for example `docs-multilingual-authoring` `:65` and `:66`. Their new criteria test that the reference exists and holds, and don't copy the rule.
- Size: 12 specs in two languages in one pull request may be hard to review. A measurement on 2026-12-30 (`spec-readiness-reviewer`, partly tested bullets counted as gaps) found 221 of 362 obligation bullets without a criterion that fully tests them, so criteria are grouped where one text can test several bullets.

## References

- `project/requirements/spec-ac-coverage.md` R2–R4, R6–R10
- `.audits/spec-readiness/2026-Q4.md` B-W8–W18
