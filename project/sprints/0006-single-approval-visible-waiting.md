---
number: 0006
status: active
started: 2026-12-10
ended: null
value_statement: "Operators approve a delivery run once, see what it is waiting for as it waits, and each repository decides whether its heavy tests run on GitHub or locally."
artifact_ref: null
last_commit: e869472fe6409a457a0aa32a0225ded46ae87ffa
roadmap_items: [R-12]
features: [F-19, F-20, F-21]
---

## Goal

Give the operator who runs the delivery skills a run that needs one approval and never leaves them guessing. Today a single `issue-orchestrate` run asks at five gates and the pull-request skills add their own, a long VM suite runs in silence or under a status line per polling round, and nothing tells the skills that a repository wants its tests on GitHub instead of the developer machine (issue #777, retrospective on nolte/kamerplanter-appliance). By sprint close, every orchestrated run asks once after its analysis and only again for a plan deviation, a boundary, or an unclassified red check (F-19); one background watcher reports each state change with the next expected event and an estimate (F-20); and `verification: local | remote` in `project/portfolio.yml` decides where heavy tests run, with heavy tiers on the draft pull request under `remote` (F-21).

The verifying acceptance criterion is `F-19:acceptance-1`: a standalone `issue-orchestrate` or `issue-batch-orchestrate` run asks exactly one approval question after its analysis. That is the operator's main pain named in the requirements interview, and the first clause of the value statement.

Order inside the sprint: F-20 before F-21, which waits on remote results through F-20's watcher; F-19 and F-20 both edit `skills/pull-request-merge/` and are sequenced or bundled. Requirements: `project/requirements/delivery-flow-ergonomics.md` (R1–R12).

## Features

- [F-19](`../features/standing-authorisation-orchestrated-runs.md`) — status: in_progress
- [F-20](`../features/visible-waiting-status-lines.md`) — status: done
- [F-21](`../features/per-repository-verification-policy.md`) — status: in_progress

## Out of scope

- Changes to the GitHub platform, branch protection, or the required-check set; `--admin` or loosening any existing hard rule; adding CI workflows to consumer repositories (requirements, bounded context).
- The quarterly audits #676 and #677 and the boot-verification run #728.

## Review notes

_Populated by `sprint-review` at closure._
