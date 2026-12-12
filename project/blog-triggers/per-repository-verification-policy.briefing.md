# Blog briefing: per-repository verification policy

Pre-staged by `/nolte-shared:blog-author-trigger` (Choice 1, new post) for feature F-21. Hand this file to `/nolte-shared:blog-author` in a session started from `~/repos/github/blog`. Every value below is a starting point to refine at intake.

## Trigger event

- Feature: F-21 `per-repository-verification-policy`, "Per-repository verification policy for the delivery skills"
- Roadmap item: R-12 (sprint 0006)
- Repository: `nolte/claude-shared`
- Done commit: `6c4ff7477f09e15d2492ceeff6b3b3aef964b206` (#888, 2026-12-12)

## Briefing inputs

- **Topic as thesis:** Each repository, not the delivery skill, decides where its heavy verification runs: with `verification: remote` in `project/portfolio.yml`, a delivery run checks only the fast tiers locally and leaves builds, test suites, and VM runs to the draft pull request's CI.
- **Grounded artefact:** `nolte/claude-shared` at `6c4ff7477f09e15d2492ceeff6b3b3aef964b206`
- **Primary audience:** unset; choose at intake.
- **Sources:**
  - <https://github.com/nolte/claude-shared/commit/6c4ff7477f09e15d2492ceeff6b3b3aef964b206>
- **Slug:** `per-repository-verification-policy`
- **translationKey:** `per-repository-verification-policy`
- **portfolioProject:** `claude-shared`

## Feature context

A repository declares in `project/portfolio.yml` where its heavy verification runs: `verification: local` on the developer machine, or `verification: remote` on GitHub. Under `remote`, a delivery run checks only the fast tiers locally (lint, format, schema) before it pushes. The heavy tiers (builds, test suites, VM runs) run in the pull request's CI after the push, and the pull request stays a draft until they're green; only then does it go ready and get automerge. The run waits for those results with the status lines of F-20.

A repository without the file or the key behaves as today. When `remote` is set but no workflow runs a tier the run needs, the run halts and asks whether to run that tier locally as an exception or to report it as `not-run`.

Acceptance criteria (all checked):

1. `project/portfolio.yml` accepts `verification: local` and `verification: remote`; schema validation rejects any other value.
2. Under `remote`, no delivery skill runs a build, test suite, or VM run locally; the pull request stays a draft until CI is green.
3. Without the file or the key, the delivery skills behave exactly as before.
4. Under `remote`, a tier without a covering workflow halts the run with a question (local exception or `not-run`), never a silent local run. Observed on #728: the boot tier had no workflow, the run halted, and the operator chose `not-run`.
5. The pull-request-workflow, issue-orchestration, issue-batch-integration, and quality-gate specs carry the `remote` model in English and German without a contradicting MUST.
