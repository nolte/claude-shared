---
number: 8
status: active
started: 2026-12-30
ended: null
value_statement: "Anyone who uses one of the 12 tranche-B specs as a gate finds, for every obligation it states, a criterion in the same spec that tests it, or the stated reason why none can."
artifact_ref: null
last_commit: 77211232a1c17e3aa4a3db29736014cba7e9e887
roadmap_items: [R-13]
features: [F-24]
---

## Goal

Give readers who treat a spec's acceptance criteria as its gate, such as `spec-drift-audit`, reviewers, and implementers, a complete gate for the first tranche of R-13. Today these 12 specs under `spec/project/` state MUST and SHOULD bullets that no criterion tests, so work can pass every criterion and still miss an obligation (issue #893, `project/requirements/spec-ac-coverage.md`). By sprint close, each such bullet has a testing criterion or a reasoned exception in the F-22 form, in English and German, and `spec/project/spec-readiness/` settles that a criterion in another spec covers nothing (F-24).

The verifying acceptance criterion is `F-24:acceptance-1`: a `spec-readiness-reviewer` run over the 12 specs reports no coverage Warning outside a reasoned exception. That is the value statement, measured by the agent that applies the rule.

The operator chose tranche B first. By a rough count it has the fewest obligation bullets of the four, although tranche C has fewer specs. It shows whether the sweep author and the reviewer read the F-22 rule the same way, and whether one pull request per tranche stays reviewable, before the other tranches start.

## Features

- [F-24](../features/spec-ac-coverage-tranche-b.md) — status: done

## Out of scope

- Tranches A, C, and D of R-13 (F-23, F-25, F-26); they go into later sprints, and #893 stays open for them.
- The carry-over F-19 of R-12 (open: acceptance-2), which waits for a real unclassified red check.
- Stale restatements in tranche-B bullets the sweep doesn't touch, except in `spec/project/spec-readiness/` (F-24 acceptance-7).

## Review notes

_Populated by `sprint-review` at closure._
