---
number: 0007
status: closed
started: 2026-12-30
ended: 2026-12-30
value_statement: "Spec authors and the readiness reviewer apply one coverage rule: every MUST and SHOULD bullet needs a criterion that tests it, MAY bullets are exempt, and an untestable bullet carries a reasoned exception the reviewer recognises."
artifact_ref: "nolte-shared@1.0.1"
last_commit: f978d21271a4bd2602638fa82eadcccef8e2a658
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

Closed 2026-12-30 by `sprint-review`, through `active → review → closed`. The sprint's only feature, F-22, is `done` (#941, `eec7f88e`) and shipped in release **v1.0.1**.

**Value verification.** Verifier: `features/spec-readiness-coverage-rule.md` (F-22), `verifies_sprint_value: acceptance-3`, checked. A `spec-readiness-reviewer` run with the changed agent reported exactly one coverage Warning, on the MUST bullet; it reported the exception as Info and no coverage finding on the MAY bullet. The agent and `spec/project/spec-readiness/` at `v1.0.1` are identical to the versions merged with F-22 (`git diff --quiet eec7f88e v1.0.1 -- agents/spec-readiness-reviewer.md spec/project/spec-readiness`, exit 0).

**Artefact validation (Claude plugin).**

- `git rev-parse 'v1.0.1^{commit}'` → `f978d21271a4bd2602638fa82eadcccef8e2a658`, exit 0 (equals `last_commit`).
- `gh release view v1.0.1 --json isDraft,publishedAt` → `{"isDraft":false,"publishedAt":"2026-12-30T10:55:31Z"}`, exit 0.
- Marketplace resolution: `.claude-plugin/marketplace.json` `metadata.version` = 1.0.1, and all six `plugin.json` files read 1.0.1 at the tag.
- `git merge-base --is-ancestor eec7f88e v1.0.1` → exit 0: the release contains F-22.

`last_commit` names the release commit `chore(release): v1.0.1` (#942). `spec/project/release-artifact/` §Validation at sprint closure requires the artefact's commit to equal `last_commit` or be reachable from it, which `eec7f88e`, the sprint's last content change, would fail. Sprint 0005 was closed the same way.

**Release-skill-layer chain.** Chained, with operator approval at each step. Both ran while the sprint was still `active`, before the artefact validation, because the artefact didn't exist until the publish: `release-notes-curate` (project-context block in the v1.0.1 notes) and `release-publish-trigger`. The first dispatch (run 52733580420) failed on two Vale errors in the curated notes and published nothing; after the text was corrected, run 52734918223 succeeded and published <https://github.com/nolte/claude-shared/releases/tag/v1.0.1>. `main` was refreshed to the tag by run 52735261029.

**Carry-overs.** None.

**Roadmap.** R-13 stays `active`: F-23 to F-26 are open and go into a later sprint.

**Blog-trigger deferrals.** Unconsumed: `spec-readiness-coverage-rule` (F-22, deferred 2026-12-30 until the tranche sweeps give figures on the effect) and `visible-waiting-status-lines` (F-20, deferred 2026-12-10). The F-20 reason refers to sprint 0006, which was cancelled on 2026-12-30.
