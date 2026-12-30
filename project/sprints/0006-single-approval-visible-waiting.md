---
number: 0006
status: cancelled
started: 2026-12-10
ended: 2026-12-30
value_statement: "Operators approve a delivery run once, see what it is waiting for as it waits, and each repository decides whether its heavy tests run on GitHub or locally."
artifact_ref: null
last_commit: 980b01c09bcbc4406623ef2701bc6c377005b94d
roadmap_items: [R-12]
features: [F-20, F-21]
cancelled_reason: paused-indefinitely
---

## Goal

Give the operator who runs the delivery skills a run that needs one approval and never leaves them guessing. Today a single `issue-orchestrate` run asks at five gates and the pull-request skills add their own, a long VM suite runs in silence or under a status line per polling round, and nothing tells the skills that a repository wants its tests on GitHub instead of the developer machine (issue #777, retrospective on nolte/kamerplanter-appliance). By sprint close, every orchestrated run asks once after its analysis and only again for a plan deviation, a boundary, or an unclassified red check (F-19); one background watcher reports each state change with the next expected event and an estimate (F-20); and `verification: local | remote` in `project/portfolio.yml` decides where heavy tests run, with heavy tiers on the draft pull request under `remote` (F-21).

The verifying acceptance criterion is `F-19:acceptance-1`: a standalone `issue-orchestrate` or `issue-batch-orchestrate` run asks exactly one approval question after its analysis. That is the operator's main pain named in the requirements interview, and the first clause of the value statement.

Order inside the sprint: F-20 before F-21, which waits on remote results through F-20's watcher; F-19 and F-20 both edit `skills/pull-request-merge/` and are sequenced or bundled. Requirements: `project/requirements/delivery-flow-ergonomics.md` (R1–R12).

## Features

- [F-20](`../features/visible-waiting-status-lines.md`) — status: done
- [F-21](`../features/per-repository-verification-policy.md`) — status: done

## Out of scope

- Changes to the GitHub platform, branch protection, or the required-check set; `--admin` or loosening any existing hard rule; adding CI workflows to consumer repositories (requirements, bounded context).
- The quarterly audits #676 and #677 and the boot-verification run #728.

## Review notes

Cancelled from `active` on 2026-12-30 by operator decision. Everything the sprint planned is implemented, and v1.0.0 (2026-12-29) ships it, but one criterion couldn't be observed: `F-19:acceptance-2` needs an unclassified red check and a classified flake rerun in a real run. On 2026-12-12 the operator decided to wait for both to occur naturally instead of planting them, and no run since then is recorded as having produced either. Recovery wasn't feasible at this time because nobody can schedule that evidence, and an open sprint 0006 kept sprint 0007 from starting (issue #893). Closing instead of cancelling was ruled out: F-19 carries the sprint's verifying criterion and isn't `done`, and removing it as a carry-over leaves no feature in the sprint that declares `verifies_sprint_value`.

F-20 and F-21 are `done` and stay so. R-12 stays `active` until a later sprint adopts F-19 and reaches `closed`.

- Carry-over: F-19 — open: acceptance-2
