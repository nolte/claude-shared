---
id: F-21
title: Per-repository verification policy for the delivery skills
status: in_progress
roadmap_item: R-12
sprint: 6
created: 2026-12-10
ended: null
verifies_sprint_value: null
consistency_check:
  performed_at: 2026-12-10
  agent_version: feature-consistency-reviewer@970390ea
  findings:
    - kind: drift
      target: spec/portfolio/portfolio-management/en.md
      resolution: proceed
    - kind: prior-art
      target: portfolio/schemas/tech-stack-v1.0.schema.yaml
      resolution: proceed
    - kind: drift
      target: spec/project/pull-request-workflow/en.md
      resolution: proceed
    - kind: prior-art
      target: spec/project/image-boot-verification/en.md
      resolution: proceed
    - kind: prior-art
      target: spec/project/artifact-signing/en.md
      resolution: proceed
---

## Description

A repository declares in `project/portfolio.yml` where its heavy verification runs: `verification: local` on the developer machine, or `verification: remote` on GitHub. Under `remote`, a delivery run checks only the fast tiers locally (lint, format, schema) before it pushes. The heavy tiers (builds, test suites, VM runs) run in the pull request's CI after the push, and the pull request stays a draft until they're green; only then does it go ready and get automerge. The run waits for those results with the status lines of F-20.

A repository without the file or the key behaves as today. When `remote` is set but no workflow runs a tier the run needs, the run halts and asks whether to run that tier locally as an exception or to report it as `not-run`. The key gets its own spec and schema, the way `tech_stack` does, and its documentation says it governs where tests run, not the signature verification of `spec/project/artifact-signing/`.

## Acceptance criteria

- [x] **acceptance-1** `project/portfolio.yml` accepts `verification: local` and `verification: remote`, defined by the key's own spec and referenced from `spec/portfolio/portfolio-management/`, and schema validation rejects any other value.
- [x] **acceptance-2** In a repository with `verification: remote`, a delivery run driven by any of `issue-orchestrate`, `issue-batch-orchestrate`, `backlog-delivery-orchestrate`, `quality-gate`, `pull-request-create`, or `pull-request-merge` executes no build, test suite, or VM run locally; it runs them in the pull request's CI, or through a dispatched workflow for a tier the pull request doesn't trigger, and the pull request stays a draft until they are green.
- [x] **acceptance-3** In a repository without `project/portfolio.yml` or without the key, the delivery skills behave exactly as before the change.
- [x] **acceptance-4** Under `remote`, when no workflow runs a tier the run needs, the run halts with a question offering a local exception or a `not-run` report, and never runs the tier locally on its own.
- [x] **acceptance-5** A reader of `spec/project/pull-request-workflow/` (pre-push verification and the push rule of the serial flow), `spec/project/issue-orchestration/` and `spec/project/issue-batch-integration/` (quality gate before the pull request), and `spec/project/quality-gate/`, in English and German, finds the `remote` model (fast tiers before the push, heavy tiers on the draft pull request) with no remaining MUST that contradicts acceptance-2.

## Test hooks

- **acceptance-1** — `scripts/validate_schemas.py` fixtures for both values and one invalid value: the schema's `examples`, `tests/test_verification_policy.py::test_manifest_schema_accepts_only_local_and_remote`, and a probe of `verification: remotely` in `project/portfolio.yml` rejected by `validate_schemas.py` — passing
- **acceptance-2** — manual: run `issue-orchestrate` in a repository set to `remote`; confirm no local test command in the transcript and the draft state until CI is green: the #865 run (PR #875, 2026-12-11) ran only the commit hooks, markdownlint, `validate_skills.py` and targeted guard tests locally, no full suite, and kept #875 draft until all eight checks were green — passing
- **acceptance-3** — `scripts/validate_schemas.py` on the current `project/portfolio.yml` plus a manual run without the key: `test_mode_defaults_to_local_and_reads_the_key` (no file, no key, empty file → `local`) — passing
- **acceptance-4** — manual: a `remote` repository with a tier that has no workflow; confirm the halt question. Observed on #728 (2026-12-12): the boot tier has no covering workflow (`.github/workflows/` grep for boot/qemu → 0), so the run halted before any local boot and asked for a local exception or a `not-run` report; the operator chose `not-run`, recorded on #728 — passing
- **acceptance-5** — `tests/test_spec_translation_parity.py` plus a read of the amended sections in both languages — passing

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@970390ea`) and returned five findings: two `drift` and three `prior-art`, no `overlap` or `duplication`.

- **drift → `spec/portfolio/portfolio-management/en.md`** (resolution `proceed`): established — the manifest is defined as a capability inventory (`:17`, `:45`) and repository-internal concerns are a non-goal (`:28`), while `:58` shows the sanctioned shape: the `tech_stack` top-level key is defined by its own spec. The operator chose the file (requirements Q6); the key follows the `tech_stack` precedent with its own spec and a one-line reference.
- **prior-art → `portfolio/schemas/tech-stack-v1.0.schema.yaml`** (resolution `proceed`): established — `project/portfolio.yml` has no schema binding today (`.schemas-config.yaml:4-7`; `project/portfolio.yml:2` points at prose). acceptance-1 therefore implies a new schema plus a binding, following the tech-stack schema.
- **drift → `spec/project/pull-request-workflow/en.md`** (resolution `proceed`; the agent proposed `revisit-after operator decision on how remote satisfies the pre-PR and pre-push verification MUSTs`): established — `pull-request-workflow/en.md:53` and `:55`, `issue-orchestration/en.md:328`, `issue-batch-integration/en.md:124`, `quality-gate/en.md:55` and `:58`, and `skills/backlog-delivery-orchestrate/SKILL.md:98` require verification before the push or the pull request, which `remote` can't meet for heavy tiers; `github-actions-best-practices/en.md:141` adds that waiting work stays unpushed, so heavy tiers can't run on a lane before it is the train head. The operator decided the model on 2026-12-10: fast tiers before the push, heavy tiers on the draft pull request, ready only once green (`pull-request-workflow/en.md:168` keeps a pull request draft while checks are pending). acceptance-5 names the specs to amend, so the decision the agent asked for is made and `proceed` replaces its proposal.
- **prior-art → `spec/project/image-boot-verification/en.md`** (resolution `proceed`): established — `:44` and `:89-90` define a `not-run` verdict written with its reason. acceptance-4 reuses that vocabulary instead of inventing a new token.
- **prior-art → `spec/project/artifact-signing/en.md`** (resolution `proceed`): established — `:22` and `:39` use "verification policy" for signature verification. The key's documentation separates the two (§Description); no other `verification:` key exists in `skills/`, `plugins/`, `scripts/`, `schemas/`, or `spec/`.

## Risks

- **Depends on F-20.** The `remote` wait uses F-20's watcher and status lines; F-20 lands first.
- **Draft pull request holds the slot.** Under `remote` the serial train's one open pull request stays a draft while heavy tiers run, so the train waits longer per head; the wait is visible through F-20 but not shorter.

## References

- `project/requirements/delivery-flow-ergonomics.md` — R9–R12
- Issue #777
