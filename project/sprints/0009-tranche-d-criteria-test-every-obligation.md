---
number: 9
status: active
started: 2026-12-30
ended: null
value_statement: "Anyone who uses one of the 12 tranche-D specs as a gate finds, for every obligation it states, a criterion in the same spec that tests it, or the stated reason why none can."
artifact_ref: null
last_commit: ff4e215a8d1708f32df0d82e15bf0590b5f0b611
roadmap_items: [R-13]
features: [F-26]
---

## Goal

Give readers who treat a spec's acceptance criteria as its gate, such as `spec-drift-audit`, reviewers, and implementers, a complete gate for the second tranche of R-13. The 12 specs under `spec/project/` cover how work is delivered here: planning, pull requests, working copies, quality gates, workflow health, and releases. Today 293 of their 510 MUST and SHOULD bullets have no criterion that fully tests them, so work can pass every criterion and still miss an obligation (issue #893, `project/requirements/spec-ac-coverage.md`). By sprint close, each such bullet has a testing criterion or a reasoned exception in the F-22 form, in English and German (F-26).

The verifying acceptance criterion is `F-26:acceptance-1`: a `spec-readiness-reviewer` run over the 12 specs reports no coverage Warning outside a reasoned exception. That is the value statement, measured by the agent that applies the rule.

The operator chose tranche D second. Its specs govern the delivery steps that every other tranche goes through.

## Features

- [F-26](../features/spec-ac-coverage-tranche-d.md) — status: done

## Out of scope

- Tranches A and C of R-13 (F-23, F-25); they go into later sprints, and #893 stays open for them.
- The carry-over F-19 of R-12 (open: acceptance-2), which waits for a real unclassified red check.
- Changes to what a tranche-D requirement demands. The sweep aligns a criterion that differs from its requirement with the requirement, not the other way round.

## Review notes

_Populated by `sprint-review` at closure._

F-26 is done; the sprint stays `active` until a release carries it.
