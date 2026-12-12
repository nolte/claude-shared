# Verification Policy per Repository

Status: accepted

## Context

The delivery skills (`issue-orchestrate`, `issue-batch-orchestrate`, `backlog-delivery-orchestrate`, `quality-gate`, `pull-request-create`, `pull-request-merge`) verify a change on the developer machine before it's pushed: `spec/project/pull-request-workflow/` §Pre-push verification, `spec/project/issue-orchestration/` §Verification and traceability, and `spec/project/issue-batch-integration/` require the quality gate to pass before the pull request opens. For a repository whose heavy tiers are slow or need hardware the developer machine lacks, that order is wrong: a VM suite of half an hour, or a test suite that takes three times as long locally as on a GitHub runner, holds the run on the developer machine and duplicates the CI run that follows anyway (issue #777, retrospective on `nolte/kamerplanter-appliance`; in this repository the full suite takes about 18 minutes locally and about 6 minutes in CI, measured on 2026-12-10).

Nothing tells the skills today that a repository wants its heavy verification on GitHub. This spec adds one key to the repository's `project/portfolio.yml` that says where the heavy tiers run, and defines how a delivery run behaves under each value.

## Goals

- A repository declares in one place whether its heavy verification runs on the developer machine or in the pull request's CI.
- Under `remote`, a delivery run runs only the fast tiers locally, pushes, and lets CI run the heavy tiers on the draft pull request; the pull request goes ready only once they're green.
- A repository without the key behaves exactly as before.
- A tier that no workflow runs never silently disappears: the run halts and asks.

## Non-Goals

- Signature or provenance verification of release artefacts; that's `spec/project/artifact-signing/`, which uses "verification policy" in that other sense.
- Choosing which tiers a repository has or how CI runs them; `spec/project/quality-gate/` and `spec/project/continuous-integration/` own that.
- A per-tier or per-branch policy. The key is one value per repository.

## Requirements

### Key

- **MUST** declare the policy as the top-level key `verification` in `project/portfolio.yml`, with the value `local` or `remote`; `portfolio/schemas/portfolio-manifest-v1.0.schema.yaml` rejects any other value.
- **MUST** treat a repository without `project/portfolio.yml`, or without the key, as `local`. A delivery skill reading the key **MUST NOT** fail or ask when it's absent.
- **MUST** read the key from the working copy that's being delivered, at the start of the run, and record the value in the run's checkpoint or report.

### Tiers

- **MUST** classify the repository's verification tiers into two groups:
  - **fast tiers**: lint, format, type-check, and schema validation, which is the quality gate's `fast` scope (`spec/project/quality-gate/` §Triggers);
  - **heavy tiers**: builds, every test suite of any tier (`spec/project/test-pyramid-foundation/`), documentation builds, and VM or boot runs (`spec/project/image-boot-verification/`).
- **MUST**, under `local`, keep today's order: every tier runs locally before the push, as the specs listed in §Context require.

### Delivery under `remote`

- **MUST** run the fast tiers locally before the first push, and **MUST NOT** run a heavy tier locally, except as the operator-approved exception of §Uncovered tier.
- **MUST** push the branch and open the pull request as a draft once the fast tiers pass; the heavy tiers run in the pull request's CI on that draft.
- **MUST** keep the pull request a draft until every heavy tier's check on the head commit is green, and only then flip it to ready and trigger automerge (`spec/project/pull-request-workflow/` §Automerge trigger protocol).
- **MUST** wait for those checks through the single background watcher of `pull-request-merge`'s wait mode, which prints one status line per state change (inside `backlog-delivery-orchestrate`'s merge train, the train script is that watcher); a heavy tier that a workflow runs only on dispatch is dispatched and followed by that watcher too.
- **MUST** treat a red heavy tier on the draft like any red required check: classify it with `workflow-health-triage` and fix it forward on the same branch.
- **MUST**, in the serial pull-request flow (`spec/project/pull-request-workflow/` §Serial pull-request flow), record a lane that passed its fast tiers as `committed-locally`; its heavy tiers run once the lane is the head of the train and its pull request is open as a draft.

### Tier coverage

- **MUST** decide, before the first push, whether each heavy tier the change needs runs remotely, by scanning `.github/workflows/`: a tier is covered when a workflow triggered by the pull request, or dispatchable by the run, invokes the tier's command (its `Taskfile.yml` target such as `task test`, or the command the quality gate runs for it).
- **MUST** count a workflow job as covering the tier for the draft only when it runs on a draft pull request: a `pull_request` or `pull_request_target` trigger whose `types` (if narrowed) include `opened` or `synchronize`, and a job whose `if:` doesn't skip drafts; a command that appears only in a shell comment covers nothing. A dispatchable workflow (`workflow_dispatch`) that doesn't cover the tier on the draft, because it has no pull-request trigger, its `types` exclude drafts, or its job skips drafts, covers the tier through a dispatch.

### Uncovered tier

- **MUST**, under `remote`, halt when a heavy tier the change needs has no covering workflow, and ask the operator to choose one of two answers: run the tier locally as a one-time exception, or report it as `not-run` with its reason (the vocabulary of `spec/project/image-boot-verification/`).
- **MUST NOT** run an uncovered tier locally on its own initiative, and **MUST NOT** treat a standing authorisation of the run as that answer.
- **MUST** carry a `not-run` tier into the pull request's Testing section with its reason.

### Relation to other specs

- **MUST** be referenced from `spec/portfolio/portfolio-management/`, which defines the rest of `project/portfolio.yml`; this spec alone defines the `verification` key.
- The pre-push and pre-pull-request verification requirements of `spec/project/pull-request-workflow/`, `spec/project/issue-orchestration/`, `spec/project/issue-batch-integration/`, `spec/project/quality-gate/`, and `spec/project/parallel-working-copies/` apply in full under `local`, and under `remote` in the form that §Delivery under `remote` gives; each of those specs says so where it states the requirement.

## Acceptance Criteria

- [ ] `project/portfolio.yml` accepts `verification: local` and `verification: remote`, and schema validation rejects any other value.
- [ ] A repository without the file or the key is treated as `local`, and its delivery runs behave as before.
- [ ] Under `remote`, a delivery run executes only fast tiers locally, opens the pull request as a draft, and flips it to ready only once every heavy tier's check is green.
- [ ] Under `remote`, a heavy tier without a covering workflow halts the run with a question offering a local exception or a `not-run` report; the run never runs it locally on its own.
- [ ] The pre-push and pre-pull-request verification requirements of the five specs in §Relation to other specs name the `remote` form, in English and German.

## Open Questions

- Should a later version allow a per-tier override (for example `remote` with one tier pinned local)? Out of scope until a repository needs it.
