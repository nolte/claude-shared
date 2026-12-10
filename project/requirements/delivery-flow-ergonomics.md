# Requirements — Delivery-flow ergonomics: standing authorisation, visible waiting, per-repository verification policy

<!--
Produced via the `requirements-elicit` skill, following
spec/project/requirements-elicitation/.
`c_d` is an uncertainty proxy (self-consistency-derived), not a calibrated
probability. A requirement is `confirmed` only after an explicit teach-back.
-->

## Bounded context

- **What is being built:** changes to the delivery skills (`backlog-delivery-orchestrate`,
  `issue-orchestrate`, `issue-batch-orchestrate`, `pull-request-create`, `pull-request-merge`,
  `quality-gate`) and the specs that govern them, in three parts: (A) a standing authorisation that covers
  the routine gates of an orchestrated run, including member-issue closure; (B) a visible pattern for
  waiting on long checks and merges; (C) a per-repository verification policy (local or remote).
- **For whom:** the operator who runs the delivery skills in a portfolio repository, and Claude as the
  executing agent. The trigger was nolte/kamerplanter-appliance; the target is every consumer repository.
- **Trigger:** nolte/claude-shared#777 (retrospective over three sessions, 2026-11-12…17), queued as
  roadmap item R-12 (`project/roadmap.md`, #786).
- **Out of scope:** changes to the GitHub platform, branch protection, or the required-check set;
  `--admin` or loosening any existing hard rule; adding CI workflows to consumer repositories.
- **State at elicitation (measured 2026-12-10):** `skills/backlog-delivery-orchestrate/references/state-and-authorisation.md:23`
  already authorises closing a merged PR's member issues, while the authorised-action list in
  `spec/project/pull-request-workflow/en.md:65` does not name it. No verification-policy key exists in
  `skills/`, `plugins/`, or `project/portfolio.yml` (grep for `verification: remote`, `verification_policy`,
  `verification policy`; the only hit, `spec/project/artifact-signing/en.md:22` and `:39`, means signature
  verification of release artifacts, a different concept).

## Understanding KPI

- Thresholds: `τ_low = 0.4`, `τ_high = 0.8`, self-consistency `k = 2`, question budget = 15 (spec defaults;
  budget chosen for three sub-topics)
- `U_gate = min_d c_d` over required dimensions = **0.8**
- Termination: `saturation` (8 questions used; teach-back of the full set confirmed on 2026-12-10, together
  with the three assumptions A5, B3, C5; the labels A1–A5, B1–B3, C1–C5 name the teach-back items, which
  map onto R1–R12 in order)

### Gap matrix

| Dimension | Applicable | `c_d` | Uncertainty source | Evidence event |
| --- | --- | --- | --- | --- |
| `functional` | yes | 0.9 | specification | Q2 scope of the authorisation; Q3 gate placement; Q4 waiting pattern; Q5 meaning of `remote`; teach-back confirmed |
| `non_functional` | yes | 0.8 | interpretation | Q4 "silent between changes, never without an announced next event"; B3 estimate source confirmed as assumption in teach-back |
| `constraints` | yes | 0.85 | specification | Q1 out-of-scope list confirmed; A5 never-covered actions confirmed in teach-back |
| `domain_objects` | yes | 0.85 | specification | authorisation record, status line, `verification` key (Q6); teach-back |
| `actors` | yes | 0.9 | — | Q1 (operator, executing agent); C5 reading skills confirmed in teach-back |
| `acceptance_criteria` | yes | 0.8 | specification | derived from R1–R12 and confirmed with the teach-back; k=2 sketches agreed on observable checks (gate count, status-line triggers, schema validation) |
| `edge_cases` | yes | 0.85 | specification | Q3 deviation/boundary/red-check escalation; Q7 missing key and missing workflow |
| `scope_boundaries` | yes | 0.9 | specification | Q1 bounded context; Q2 standalone PR-skill gates stay unchanged |

## Requirements

### A. Standing authorisation

- **R1** — WHEN `issue-orchestrate`, `issue-batch-orchestrate`, or `backlog-delivery-orchestrate` runs,
  the skill SHALL ask the operator exactly once for approval, after its analysis, in one question that
  shows the plan, the classification, and the list of actions the run will take; the approval SHALL be
  recorded as the run's standing authorisation.
  - _dimension_: `functional` · _status_: `confirmed` · _source_: Q2 "Jeder orchestrierte Lauf"; Q3 "Ein Gate nach Analyse"
- **R2** — WHILE an orchestrated run acts under its standing authorisation, the skill SHALL ask the
  operator again only WHEN it would deviate from the approved plan, WHEN it reaches a boundary (a
  `security` or `spec-change` classification, or the route to the planning pipeline), or WHEN a check is
  red.
  - _dimension_: `edge_cases` · _status_: `confirmed` · _source_: Q3 "Ein Gate nach Analyse"
- **R3** — WHEN `pull-request-create` or `pull-request-merge` is invoked from an orchestrated run that
  holds a standing authorisation, the skill SHALL NOT ask again for title and body, ready, automerge, or
  member-issue closure; WHEN either is invoked directly by the operator, its gates SHALL stay as today.
  - _dimension_: `scope_boundaries` · _status_: `confirmed` · _source_: Q2 option text "PR-Skills erben sie, wenn sie aus so einem Lauf aufgerufen werden"; teach-back A3
- **R4** — The authorised-action list in `spec/project/pull-request-workflow/` §"Serial pull-request flow"
  SHALL name closing the member issues of a merged pull request, so the spec and
  `backlog-delivery-orchestrate` agree.
  - _dimension_: `functional` · _status_: `confirmed` · _source_: issue #777; teach-back A4
- **R5** — The standing authorisation SHALL NOT cover `--admin`, a merge strategy other than squash,
  waiving or re-running a red required check without classification, or deleting a remote branch.
  - _dimension_: `constraints` · _status_: `confirmed` · _source_: assumption A5, confirmed in teach-back

### B. Visible waiting

- **R6** — WHILE an orchestrated run waits on a pull request, exactly one background watcher per pull
  request SHALL observe it, and the run SHALL NOT poll its checks in the foreground.
  - _dimension_: `functional` · _status_: `confirmed` · _source_: Q4 "Statuszeile je Wechsel"
- **R7** — WHEN the watched state changes (a check turns green or red, the merge lands, the run halts),
  the run SHALL emit one status line that names the change and the next expected event with an estimated
  remaining time; between changes it SHALL stay silent.
  - _dimension_: `non_functional` · _status_: `confirmed` · _source_: Q4 "Statuszeile je Wechsel"
- **R8** — The remaining-time estimate SHALL be the median duration of the last successful runs of the
  same workflow; WHEN no such run exists, the status line SHALL say that no estimate is available.
  - _dimension_: `non_functional` · _status_: `confirmed` · _source_: assumption B3, confirmed in teach-back

### C. Per-repository verification policy

- **R9** — `project/portfolio.yml` SHALL accept a schema-validated key `verification` with the values
  `local` and `remote`.
  - _dimension_: `domain_objects` · _status_: `confirmed` · _source_: Q6 "project/portfolio.yml"
- **R10** — WHEN `verification` is `remote`, the delivery skills SHALL run only fast checks locally (lint,
  format, schema) and SHALL run builds, test suites, and VM runs by pushing or dispatching the workflow,
  then wait for its result per R6–R8.
  - _dimension_: `functional` · _status_: `confirmed` · _source_: Q5 "Nichts Schweres lokal"
- **R11** — WHEN `project/portfolio.yml` or its `verification` key is absent, the delivery skills SHALL
  behave as `local`, which is today's behaviour; WHEN `verification` is `remote` and no workflow runs a
  required tier, the run SHALL halt and ask whether to run that tier locally as an exception or to report
  it as not verified.
  - _dimension_: `edge_cases` · _status_: `confirmed` · _source_: Q7 "local / Stopp+Frage"
- **R12** — `issue-orchestrate`, `issue-batch-orchestrate`, `backlog-delivery-orchestrate`,
  `quality-gate`, `pull-request-create`, and `pull-request-merge` SHALL read the `verification` key.
  - _dimension_: `actors` · _status_: `confirmed` · _source_: assumption C5, confirmed in teach-back

## Surviving assumptions / open risks

- **Placement of the key.** `project/portfolio.yml` is today a capability inventory validated against
  `spec/portfolio/portfolio-management/`; adding a delivery setting changes its schema and its spec. Not
  every repository has the file, which R11 covers by the `local` default.
- **Gate placement vs. the requirements gate.** `issue-orchestrate` dispatches `requirements-elicit` before
  decomposition when no artefact meets `τ_high`; how that interview relates to the single gate of R1 is not
  elicited. Unestablished: settle it in the feature for part A.
- **Estimate quality (R8).** The median of past runs is unmeasured as a predictor for VM suites whose
  duration varies; the risk is a misleading estimate, not a wrong verdict.
- **Name collision.** "verification policy" already appears in `spec/project/artifact-signing/en.md:22`
  and `:39` for signature verification; the key's documentation should say which verification it means.
- **R2 vs. the classified rerun.** R2 escalates on a red check, while
  `skills/backlog-delivery-orchestrate/references/state-and-authorisation.md:22` already authorises one
  `gh run rerun --failed` of a check `workflow-health-triage` classified as flake or infrastructure, and
  `spec/project/pull-request-workflow/en.md:65` excludes only a rerun _without_ classification. Not
  elicited whether R2 withdraws that rerun; the feature for part A settles it with the operator, reading
  R2 as "unclassified red" unless decided otherwise.
- **R10 vs. pre-push verification and the serial flow.** `spec/project/pull-request-workflow/en.md:55`
  requires the lane's verification in the worktree before its first push, and only the train head is
  pushed. Under `remote`, a lane's heavy tiers can only run once it is the head (or through a dispatched
  workflow on an unpushed ref, which GitHub can't run). The feature for part C resolves how `remote`
  fits the serial pull-request flow.
- **Watcher scope (R6 vs. R10).** R6 names one watcher per pull request; R10 also waits on a dispatched
  workflow run that has no pull request. The feature for part B extends the watcher to such runs.
- **Estimate window (R8).** The number of past runs whose median forms the estimate isn't elicited.
- **Never-covered catalogue (R5).** R5 restates the spec's list; the longer "never covered" list in
  `skills/backlog-delivery-orchestrate/references/state-and-authorisation.md` (`:27`: red `develop`, foreign
  pull requests, issues outside the approved partition, pushes to `develop`) stays in force and the features keep it.
