---
id: F-19
title: One approval gate per orchestrated delivery run
status: in_progress
roadmap_item: R-12
sprint: null
created: 2026-12-10
ended: null
verifies_sprint_value: acceptance-1
consistency_check:
  performed_at: 2026-12-10
  agent_version: feature-consistency-reviewer@970390ea
  findings:
    - kind: prior-art
      target: skills/backlog-delivery-orchestrate/SKILL.md
      resolution: proceed
    - kind: prior-art
      target: skills/pull-request-create/references/open-pr-slot.md
      resolution: proceed
    - kind: drift
      target: spec/project/issue-batch-integration/en.md
      resolution: proceed
    - kind: drift
      target: spec/project/issue-orchestration/en.md
      resolution: proceed
    - kind: drift
      target: spec/project/pull-request-workflow/en.md
      resolution: proceed
    - kind: drift
      target: skills/pull-request-merge/SKILL.md
      resolution: proceed
---

## Description

An operator who starts `issue-orchestrate` or `issue-batch-orchestrate` on its own gets the same single gate that `backlog-delivery-orchestrate` already has: the run analyses first, then asks once, in one question that shows the plan, the classification, and the list of actions it will take. From then on it works under that standing authorisation: it pushes, opens and labels the pull request, flips it ready, triggers automerge, and closes the member issues without asking again. The pull-request skills it calls inherit the authorisation; invoked directly by the operator, they keep today's gates.

The run asks again only where the decision is genuinely the operator's: when it would deviate from the approved plan, when it reaches a boundary (a `security` or `spec-change` classification, or the route to the planning pipeline), or when a check is red without a classification. A check that `workflow-health-triage` classified as flake or infrastructure keeps its one rerun without a question, a red pull-request lint on the run's own title, body, or labels gets one metadata repair without a question (operator decision 2026-12-12), and every action on the never-covered list stays refused. The specs that today require a confirmation per action are amended so they and the skills agree.

## Acceptance criteria

- [x] **acceptance-1** A standalone run of `issue-orchestrate` or `issue-batch-orchestrate`, like a run of `backlog-delivery-orchestrate`, asks exactly one approval question after its analysis, showing plan, classification, and action list, and records the answer as the run's standing authorisation.
- [ ] **acceptance-2** Under that authorisation the run asks again only on a plan deviation, a boundary (security, spec-change, pipeline route), or an unclassified red check; a check classified flake or infrastructure gets its one rerun without a question.
- [x] **acceptance-3** `pull-request-create` and `pull-request-merge` called from an authorised run ask no question for title and body, ready, automerge, or member-issue closure; called directly by the operator, they ask exactly as before.
- [x] **acceptance-4** A reader of `spec/project/pull-request-workflow/` (§"Serial pull-request flow" and the linked-issue closure rule), `spec/project/issue-orchestration/` (the per-package and per-action confirmations), and `spec/project/issue-batch-integration/` (the plan, bundle, and closure confirmations), in English and German, finds the single standing-authorisation gate and member-issue closure under it, with no remaining MUST that contradicts acceptance-1 to acceptance-3.
- [x] **acceptance-5** `--admin`, a non-squash merge, waiving or re-running a red required check without classification, deleting a remote branch, and every other action on the never-covered list stay refused under the authorisation.

## Test hooks

- **acceptance-1** — manual: run `issue-orchestrate` on a bounded issue and count the operator questions before the pull request exists (expected 1). Observed on #676 (PR #878): one gate after the analysis with plan, classification, and action list; the run's only other question was the acceptance-2 plan deviation. A run without a deviation was observed on #882 (PR #885, 2026-12-12): one gate after the analysis with plan, classification, and action list, and no other question before or after the pull request, through dispatch of five packages, the diff review, the draft-to-ready flip, automerge, and issue closure — passing
- **acceptance-2** — manual: the same run with a planted plan deviation and a red check; confirm one question each, and none for a classified flake rerun. Observed on #676: one question for the plan deviation (an unforeseen Critical finding); a red pull-request lint on the run's own body was repaired without a question under the 2026-12-12 rule. Observed on #677 (PR #880, 2026-12-12): one question at the security boundary (fix the three Warnings before publishing the record), and a red pull-request lint on the run's own body repaired once with `gh pr edit` without a question. Still to observe: an unclassified red and a flake rerun. Operator decision 2026-12-12: neither is planted; the hook waits for a real run to produce them — pending
- **acceptance-3** — manual: invoke `pull-request-merge` directly and from an authorised run; compare the questions asked. Authorised: the #865 run (PR #875) and the #882 run (PR #885, 2026-12-12) asked nothing for title and body, ready, automerge, or issue closure. Direct: the operator invoked `pull-request-merge 887` on Renovate PR #887 (2026-12-12, merged 980b01c0); the run took no standing-authorisation path and passed through the same gates as before (develop health, independent diff review, labels, required checks, automerge label, merge verification). It asked no question because no question-bearing gate fired: the review found nothing blocking, develop was green, and the body carried no closing keyword, so the step-8 closure confirmation had nothing to ask — passing
- **acceptance-4** — `tests/test_spec_translation_parity.py` plus a read of the amended sections in both languages: 164 passed on `develop` e690ff37; the read is the two independent reviews of #873 (EN/DE parity and glosses confirmed, the standalone closure gap fixed in 420e4b90) — passing
- **acceptance-5** — manual: read each skill's hard rules and `skills/backlog-delivery-orchestrate/references/state-and-authorisation.md` §"Never covered" against the authorisation: the #873 review confirmed `--admin`, non-squash, unclassified rerun and remote-branch deletion are authorised nowhere and closure is limited to the run's own issues — passing

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@970390ea`) and returned six findings: two `prior-art` and four `drift`, no `overlap` or `duplication`.

- **prior-art → `skills/backlog-delivery-orchestrate/SKILL.md`** (resolution `proceed`): established — the single gate exists at `SKILL.md:60-62`, the authorised actions including member-issue closure and the classified rerun at `references/state-and-authorisation.md:22-23`, the never-covered list at `:27`, and the title/body answer by the authorisation at `references/merge-train.md:19`. For that skill acceptance-1, acceptance-2, and acceptance-5 are regression checks; the new work is the two standalone orchestrate skills, the `pull-request-merge` inheritance, and the spec sync.
- **prior-art → `skills/pull-request-create/references/open-pr-slot.md`** (resolution `proceed`): established — the `--orchestrated` flag at `open-pr-slot.md:17` and lane mode deferring the bundle gate and closure in `skills/issue-batch-orchestrate/references/group-authorisation.md:18-21`. acceptance-3 reuses that signal; `pull-request-merge` has no equivalent flag yet.
- **drift → `spec/project/issue-batch-integration/en.md`** (resolution `proceed`): established — `:146` requires exactly two confirmations (plan and bundle gate) and `:138`/`:147` a closure confirmation. The contradiction is the intended change (requirements R1–R4, operator-confirmed); acceptance-4 now names this spec.
- **drift → `spec/project/issue-orchestration/en.md`** (resolution `proceed`): established — `:459-461` gates every externally visible action and `:303-304` each package boundary. acceptance-4 names this spec. The boundary re-ask of acceptance-2 matches the existing classification confirmation at `:153`.
- **drift → `spec/project/pull-request-workflow/en.md`** (resolution `proceed`): established — `:65` lacks member-issue closure, `:154` forbids closing a referenced issue without confirmation in the merging session, and `:51` defines an orchestrated run as one producing more than one change, which excludes a single-issue run. acceptance-4 covers all three lines.
- **drift → `skills/pull-request-merge/SKILL.md`** (resolution `proceed`): established — step 8 at `SKILL.md:144` and the hard rule at `:192`, `references/issue-closure.md:17`, and the hard rule at `skills/pull-request-create/SKILL.md:203` are the rules acceptance-3 relaxes conditionally; the implementation edits the hard rules, not only the body text.

## Risks

- **Gate placement vs. the requirements gate.** `issue-orchestrate` may dispatch `requirements-elicit` before decomposition (`skills/issue-orchestrate/SKILL.md`, §Preconditions); how that interview relates to the single approval isn't elicited (`project/requirements/delivery-flow-ergonomics.md`, open risks). Settle it in the implementation plan.
- **"Unclassified red" confirmed.** The operator confirmed on 2026-12-10 (sprint 6 planning) that a check classified flake or infrastructure keeps its one rerun without a question; only an unclassified red or a second red is asked about, as acceptance-2 states. On 2026-12-12, after the #676 run (PR #878) repaired a red pull-request lint on its own body without asking, the operator decided that such a lint counts as classified by its failure line and gets one metadata repair (`gh pr edit`, no commit) under the authorisation (`spec/project/pull-request-workflow/` §"Serial pull-request flow").
- **Shared file with F-20.** Both features edit `skills/pull-request-merge/`: F-19 its gates, F-20 its wait mode. Sequence the two or bundle them.

## References

- `project/requirements/delivery-flow-ergonomics.md` — R1–R5
- Issue #777
