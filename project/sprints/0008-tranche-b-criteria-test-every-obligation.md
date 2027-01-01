---
number: 8
status: closed
started: 2026-12-30
ended: 2026-12-30
value_statement: "Anyone who uses one of the 12 tranche-B specs as a gate finds, for every obligation it states, a criterion in the same spec that tests it, or the stated reason why none can."
artifact_ref: "nolte-shared@1.0.2"
last_commit: 2185d850b460f7df1877ae1ae4c66c652890959b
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

Closed 2026-12-30 by `sprint-review`, through `active → review → closed`. The sprint's only feature, F-24, is `done` (#945, `7b42bbcf`) and shipped in release **v1.0.2**, together with a small follow-up for findings the sweep left open (#947, `a8a7b310`).

**Value verification.** Verifier: `features/spec-ac-coverage-tranche-b.md` (F-24), `verifies_sprint_value: acceptance-1`, checked. In the last `spec-readiness-reviewer` run on each of the 12 specs before #945, no obligation bullet lacked a testing criterion, and no spec needed a coverage exception. #947 changed five of these specs after that run. They were measured again: one new gap in `e2e-test-automation` was closed in the same pull request, and the re-run reported no gap.

**Artefact validation (Claude plugin).**

- `git rev-parse 'v1.0.2^{commit}'` → `2185d850b460f7df1877ae1ae4c66c652890959b`, exit 0 (equals `last_commit`).
- `gh release view v1.0.2 --json isDraft,publishedAt` → `{"isDraft":false,"publishedAt":"2026-12-30T13:48:16Z"}`, exit 0.
- Marketplace resolution: `.claude-plugin/marketplace.json` `metadata.version` = 1.0.2, and all six `plugin.json` files read 1.0.2 at the tag.
- `git merge-base --is-ancestor 7b42bbcf v1.0.2` → exit 0: the release contains F-24.

`last_commit` names the release commit `chore(release): v1.0.2` (#948), for the reason recorded in sprint 0007.

**Release-skill-layer chain.** Chained. The operator approved the whole chain in one decision on 2026-12-30: `release-notes-curate` (project-context block in the v1.0.2 notes) and `release-publish-trigger`. Both ran while the sprint was still `active`, because the artefact didn't exist until the publish. Run 52762889408 published <https://github.com/nolte/claude-shared/releases/tag/v1.0.2>, and `main` was refreshed to the tag.

**Carry-overs.** None.

**Roadmap.** R-13 stays `active`: F-23, F-25, and F-26 are open. The operator chose tranche D (F-26) next.

**What the next sweeps can use.** One pull request for 12 specs stayed reviewable, but needed several review rounds. The reviewer isn't deterministic: repeated runs on the same text flagged different borderline criteria. A new criterion most often went wrong by dropping a condition its requirement states.

**Blog-trigger deferrals.** Unconsumed: `spec-ac-coverage-tranche-b` (F-24) and `spec-readiness-coverage-rule` (F-22), both deferred on 2026-12-30 until all four tranches are done, and `visible-waiting-status-lines` (F-20, deferred 2026-12-10).
