---
id: F-22
title: Spec-readiness coverage rule names the bullet reading, the MAY exemption, and reasoned exceptions
status: done
roadmap_item: R-13
sprint: 7
created: 2026-12-13
ended: 2026-12-30
verifies_sprint_value: acceptance-3
consistency_check:
  performed_at: 2026-12-13
  agent_version: feature-consistency-reviewer@38a68bc8
  findings:
    - kind: drift
      target: spec/project/spec-readiness/en.md
      resolution: proceed
    - kind: prior-art
      target: spec/project/spec-readiness/en.md
      resolution: proceed
    - kind: drift
      target: spec/project/spec-readiness/en.md
      resolution: proceed
    - kind: prior-art
      target: skills/spec/templates/spec.template.md
      resolution: proceed
    - kind: prior-art
      target: agents/spec-readiness-reviewer.md
      resolution: proceed
---

## Description

A spec author and the `spec-readiness-reviewer` agent read the same coverage rule. Today `spec/project/spec-readiness/` §Dimension 3 asks for at least one testable acceptance criterion per Requirement. It doesn't say whether a Requirement is a bullet or a lettered section, whether a MAY bullet needs a criterion, or how a requirement that can't be tested is marked. After this feature, the spec in English and German states the rule this way: each MUST, MUST NOT, SHOULD, and SHOULD NOT bullet needs at least one acceptance criterion whose text makes the bullet's behaviour testable. A rollup reference such as `(rolls up §C)` counts only when the criterion's text tests the bullet. MAY bullets are exempt. A bullet that can't be made testable without changing its meaning carries a reasoned exception in a fixed form, which the reviewer recognises. The rollup comment in `skills/spec/templates/spec.template.md` states the same condition, so authors meet the rule where they write a spec.

`agents/spec-readiness-reviewer.md` applies the same rule, so a readiness run reports a coverage Warning only for an untested obligation and never for a MAY bullet or a reasoned exception. The four tranche features F-23 to F-26 depend on this one, because the exception form has to exist before a sweep can use it.

## Acceptance criteria

- [x] **acceptance-1** `spec/project/spec-readiness/en.md` and `de.md` §Dimension 3 state that the coverage unit is each MUST, MUST NOT, SHOULD, and SHOULD NOT requirement bullet, that MAY bullets are exempt, and that a rollup reference covers a bullet only when the criterion's text tests it; the section no longer contradicts this with a per-Requirement-not-per-MUST bar, and states that one criterion may cover several bullets when its text tests each.
- [x] **acceptance-2** The same section defines one reasoned-exception form for a bullet that can't be made testable, including the stated reason, adds the severity the reviewer reports for it to §Severity scale, and says how it differs from a waiver recorded in the audit artifact.
- [x] **acceptance-3** A `spec-readiness-reviewer` run over a spec with one uncovered MAY bullet, one bullet carrying the reasoned-exception form, and one uncovered MUST bullet reports exactly one Requirement-to-acceptance-criterion coverage Warning, and it names the MUST bullet.
- [x] **acceptance-4** A `spec-readiness-reviewer` run over a spec with an uncovered MUST or SHOULD bullet that carries no exception still reports it as a coverage Warning.
- [x] **acceptance-5** The English and German files keep the same requirement bullets and acceptance-criterion checkboxes.
- [x] **acceptance-6** `spec/project/spec-readiness/` carries acceptance criteria that test the MAY exemption, the reasoned-exception form, and the rollup condition, so a readiness run over `spec/project/spec-readiness/` itself reports no coverage Warning for them.
- [x] **acceptance-7** The rollup comment in `skills/spec/templates/spec.template.md` states that a criterion covers a rolled-up requirement only when its text tests it.

## Test hooks

- **acceptance-1** — manual: read §Dimension 3 in `spec/project/spec-readiness/en.md` and `de.md`. Read on 2026-12-30 by an independent review agent, both languages — passing
- **acceptance-2** — manual: read the exception form and its severity in both languages. Read on 2026-12-30 by an independent review agent, both languages — passing
- **acceptance-3** — manual: dispatch `spec-readiness-reviewer` on a spec with one uncovered MAY bullet, one reasoned exception, and one uncovered MUST bullet; confirm exactly one coverage Warning, on the MUST bullet. Run 2026-12-30 with the changed agent through `claude -p --agent`: one coverage Warning, on the MUST bullet; the exception reported as Info, no coverage finding on the MAY bullet — passing
- **acceptance-4** — manual: dispatch `spec-readiness-reviewer` on a spec with one uncovered MUST bullet and one uncovered SHOULD bullet; confirm a coverage Warning on each. Run 2026-12-30: a Warning on the MUST bullet, on the SHOULD bullet, and on a SHOULD bullet whose exception only postpones the criterion — passing
- **acceptance-5** — `tests/test_spec_translation_parity.py` — passing
- **acceptance-6** — manual: dispatch `spec-readiness-reviewer` over `spec/project/spec-readiness/`; confirm no coverage Warning for the new bullets. Run 2026-12-30: no coverage Warning on the new bullets; the run also found 30 older coverage gaps and 2 stale restatements in the same spec, reported on #893 — passing
- **acceptance-7** — manual: read the rollup comment in `skills/spec/templates/spec.template.md`. Read on 2026-12-30 by an independent review agent — passing

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@38a68bc8`) on 2026-12-13 over F-22 to F-26 together. It raised no `overlap` or `duplication` finding; no existing feature covers spec-readiness coverage or an acceptance-criterion sweep (F-1 to F-21 checked).

- **drift → `spec/project/spec-readiness/en.md`, per-MUST sentences** (`proceed`): established — `:55` calls a per-MUST quota out of scope and `:57` sets the bar "per Requirement rather than per MUST". Adding a per-bullet rule without rewording them would make the spec contradict itself. acceptance-1 now requires the rewording: one criterion may cover several bullets when its text tests each.
- **prior-art → `spec/project/spec-readiness/en.md`, waiver and severity scale** (`proceed`): established — `:75` already lets an audit record a documented waiver, and the severity mapping sits in §Severity scale. The in-spec exception is durable while the waiver is per audit; acceptance-2 now requires the spec to name both, delimit them, and add the exception's severity to the scale.
- **drift → `spec/project/spec-readiness/en.md`, own coverage** (`proceed`): established — the Acceptance Criteria at `:102-112` test none of the rules this feature adds, and spec-readiness is in no tranche. acceptance-6 closes that gap so F-22 doesn't ship the gap it defines.
- **prior-art → `skills/spec/templates/spec.template.md`** (`proceed`): established — `:34` lets a criterion roll several requirements together if it says so, and `skills/spec/SKILL.md:121` names criteria that roll a requirement up as targets of the restatement walk. The description now names the template as a restatement to walk in the same pass, and acceptance-7 checks it.
- **prior-art → `agents/spec-readiness-reviewer.md`** (`proceed`): established — `:266` counts "a MUST/SHOULD/MAY bullet" as a Requirement, and the output block at `:137-141` has no line for an exception. Both are edit points of this feature.

## Risks

- The exception form could turn into a way around the coverage rule. The form requires a stated reason, and every exception the sweeps add is listed on #893 for review.
- The reviewer's judgement of "the criterion's text tests the bullet" isn't mechanical. acceptance-3 and acceptance-4 check the two edges, not every case in between.

## References

- `project/requirements/spec-ac-coverage.md` R1–R5
- `spec/project/spec-readiness/en.md:55-57`
