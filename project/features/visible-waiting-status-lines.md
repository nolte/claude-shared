---
id: F-20
title: Status lines instead of silent waits during long checks and merges
status: done
roadmap_item: R-12
sprint: 6
created: 2026-12-10
ended: 2026-12-10
verifies_sprint_value: null
consistency_check:
  performed_at: 2026-12-10
  agent_version: feature-consistency-reviewer@970390ea
  findings:
    - kind: prior-art
      target: skills/backlog-delivery-orchestrate/scripts/merge-train.sh
      resolution: proceed
    - kind: drift
      target: skills/pull-request-merge/references/wait-mode.md
      resolution: proceed
    - kind: drift
      target: skills/backlog-delivery-orchestrate/references/merge-train.md
      resolution: proceed
    - kind: drift
      target: spec/project/release-skill-layer/en.md
      resolution: proceed
    - kind: prior-art
      target: skills/cicd-pipeline-design/references/slot-capacity-measurement.md
      resolution: proceed
    - kind: overlap
      target: F-15 (project/features/mcp-tier2-adoption.md)
      resolution: proceed
---

## Description

While a delivery run waits for checks, a merge, or a dispatched workflow run, the operator sees what is happening without having to ask. Exactly one background watcher observes each pull request or dispatched workflow run, and the run doesn't poll in the foreground. Each time the watched state changes (a check turns green or red, the merge lands, the run halts), one status line names the change, the next expected event, and an estimated remaining time. Between changes nothing is printed.

The watcher grows out of the existing `merge-train.sh`, which already prints only on a state change, and replaces the line-per-round contract of `pull-request-merge`'s wait mode. The estimate is the median wall-clock duration, queue wait included, of the last successful runs of the same workflow; without such runs, the line says that no estimate is available. Release dispatches waited on by `release-publish-trigger` follow the same pattern.

## Acceptance criteria

- [x] **acceptance-1** While a run waits on a pull request or a dispatched workflow run, exactly one background watcher observes it, and the run makes no foreground polling calls for its checks.
- [x] **acceptance-2** Each state change of the watched object produces exactly one status line that names the change and the next expected event.
- [x] **acceptance-3** The status line carries a remaining-time estimate equal to the median duration from queueing to completion of the last N successful runs of the same workflow, with N stated in the pattern's documentation; without such runs it states that no estimate is available.
- [x] **acceptance-4** No status line is printed while the watched state doesn't change.

## Test hooks

- **acceptance-1** — manual: land a pull request through `backlog-delivery-orchestrate` and count foreground `gh pr checks` calls during the wait (expected 0). Run 2026-12-10 on #869 through `pull-request-merge` wait mode instead: four watcher runs (`watch.py pr 869`), zero foreground `gh pr checks` calls during any wait, one `--required` confirmation after each exit as wait mode prescribes; the train path is covered by `tests/test_watch.py::test_merge_train_prints_one_progress_line_per_state_change` (fake `gh`) — passing
- **acceptance-2** — manual: observe one pending → green → merged sequence; one line per change. Observed on #869 (head b1670f3a): `4/8 checks green, 4 running … ~8 min` → `7/8 … 1 running (test) … ~6 min` → `8/8 checks green; next: merge` → `merged as e869472fe; next: none` — passing
- **acceptance-3** — unit test for the estimate helper against a recorded run list, plus the empty-history case (`tests/test_watch.py`) — passing
- **acceptance-4** — manual: a wait of several minutes without a state change produces no output. Observed on #869: no line during the `test` job's run of several minutes between `7/8` and `8/8` (60 s reads); unit test `test_unchanged_state_prints_nothing_and_each_change_one_line` — passing

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@970390ea`) and returned six findings: two `prior-art`, three `drift`, and one `overlap`.

- **prior-art → `skills/backlog-delivery-orchestrate/scripts/merge-train.sh`** (resolution `proceed`): established — the script emits one line per event (`merge-train.sh:11`), prints only when `mergeStateStatus` changes (`:87`), and runs in the background (`references/merge-train.md:20`). F-20 extends it (next-event naming, estimate, dispatched runs) instead of writing a second watcher.
- **drift → `skills/pull-request-merge/references/wait-mode.md`** (resolution `proceed`): established — `wait-mode.md:56-58` and `skills/pull-request-merge/SKILL.md:189` require a visible line per polling round and forbid silent background polling. acceptance-1 and acceptance-4 invert that contract by operator decision (requirements R6–R7); the implementation rewrites wait mode rather than adding a parallel pattern.
- **drift → `skills/backlog-delivery-orchestrate/references/merge-train.md`** (resolution `proceed`): established — `merge-train.md:20` runs the background script and `pull-request-merge` in wait mode in the foreground, two observers on one pull request. acceptance-1 requires changing that composition.
- **drift → `spec/project/release-skill-layer/en.md`** (resolution `proceed`): established — `:94-95` and `:121` borrow the wait-mode contract for dispatched release runs. Included in scope (see §Description) rather than carved out.
- **prior-art → `skills/cicd-pipeline-design/references/slot-capacity-measurement.md`** (resolution `proceed`): established — `:35-41` derive median wait and work from run and job timestamps; `spec/project/github-actions-best-practices/en.md:134` and `:137` record runner-slot waits of 10–24 minutes. acceptance-3 reuses the method and includes queue wait, since a runtime-only median underestimates while a job is still queued.
- **overlap → F-15** (`project/features/mcp-tier2-adoption.md`; resolution `proceed`): established — F-15 moves `pull-request-merge`'s status reads to MCP tools with a `gh` fallback (`mcp-tier2-adoption.md:21`, `:27`), while F-20 moves the same waits into a background shell watcher, which can only use `gh`. Neither feature contains the other: F-15 covers six further artefacts, and F-20's watcher, estimate, and dispatched-run scope have no counterpart in F-15. `merge-into` would bind two unrelated deliveries, and `supersede` would drop F-15's other artefacts. The overlap is limited to `pull-request-merge`'s wait-time reads; after F-20 lands, those reads leave the foreground and F-15's item for `pull-request-merge` shrinks to its one-shot reads. F-15 is `draft`, so no re-run is mandatory yet; once F-15 is `ready` or `in_progress`, F-20's presence in the corpus triggers its re-run per `spec/project/feature/` §Consistency check.

Implementation note (2026-12-10, F-20 delivery, not a scope change): the line shows the *remaining* time, the median of the last N = 10 successful runs (queueing to the completion of the run's last job) minus the time the watched run has already taken, floored at zero. A run's `updated_at` was rejected as the end point because it moves on later edits of the run (established: workflow `portfolio-audit-reminder` run 28508055580 has `created_at` 2026-07-01, `updated_at` 2026-12-07, jobs completed within seconds), which put its median at 114,524 min. N is documented in `skills/pull-request-merge/references/wait-mode.md` §The watcher.

## Risks

- **Estimate quality.** The median is unmeasured as a predictor for VM suites whose duration varies; the failure is a misleading estimate, not a wrong verdict.
- **Estimate window.** N isn't elicited (`project/requirements/delivery-flow-ergonomics.md`, open risks); the implementation fixes and documents it.
- **Shared file with F-19.** Both features edit `skills/pull-request-merge/`; sequence or bundle them.

## References

- `project/requirements/delivery-flow-ergonomics.md` — R6–R8
- Issue #777
