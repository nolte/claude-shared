---
number: 0007
status: active
started: 2026-12-30
ended: null
value_statement: "Spec authors and the readiness reviewer apply one coverage rule: every MUST and SHOULD bullet needs a criterion that tests it, MAY bullets are exempt, and an untestable bullet carries a reasoned exception the reviewer recognises."
artifact_ref: null
last_commit: 48c2993cff4f71277d13d0a9e9bb6854bf7e1123
roadmap_items: [R-13]
features: [F-22]
---

## Goal

Give spec authors and the `spec-readiness-reviewer` agent the same reading of the requirement-to-acceptance-criterion coverage rule. Today `spec/project/spec-readiness/` asks for at least one testable criterion per Requirement but doesn't say whether a MAY bullet counts, when a rollup reference covers a bullet, or how a requirement that can't be tested is marked, and the reviewer counts MAY bullets (issue #893, `project/requirements/spec-ac-coverage.md`). By sprint close, the spec in English and German states the per-bullet rule, the MAY exemption, the rollup condition, and one reasoned-exception form delimited from the audit-artifact waiver, and the reviewer applies them (F-22).

The verifying acceptance criterion is `F-22:acceptance-3`: a `spec-readiness-reviewer` run over a spec with one uncovered MAY bullet, one reasoned exception, and one uncovered MUST bullet reports exactly one coverage Warning, on the MUST bullet. That shows the written rule and the reviewer agree on all three parts of the value statement, which is what the four tranche sweeps of R-13 (F-23 to F-26) depend on.

## Features

- [F-22](`../features/spec-readiness-coverage-rule.md`) — status: done

## Out of scope

- The tranche sweeps F-23 to F-26 of R-13; they start once F-22 is done and go into a later sprint.
- The stale-restatement Warnings that the 2026-Q4 audit deferred to #892; they were decided there, C-W11 included (#899).

## Review notes

_Populated by `sprint-review` at closure._
