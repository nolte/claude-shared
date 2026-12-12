# The single gate and the standing authorisation

Shared by `issue-orchestrate`, `issue-batch-orchestrate`, `pull-request-create`, and `pull-request-merge`. Rule owner: `spec/project/pull-request-workflow/` §"Serial pull-request flow"; `spec/project/issue-orchestration/` §"Resumption and operator gating" and `spec/project/issue-batch-integration/` §I bind it to the two orchestrators. `backlog-delivery-orchestrate` runs the same model with its own train actions (`skills/backlog-delivery-orchestrate/references/state-and-authorisation.md`).

## Where the gate sits

After the analysis, before anything is dispatched or written to the issue or the remote:

- `issue-orchestrate`: after acquire, classify, decompose, and route are drafted (operations 1–4).
- `issue-batch-orchestrate`: the plan gate (operation 3), after the structural analysis and the group artifact.

A requirements interview (`requirements-elicit`) that runs because no artifact meets `τ_high` is input gathering, not an approval, and comes before the gate.

## The one question

One `AskUserQuestion` that shows, in its own text:

1. the issue (or members) and the resolved scope
2. the classification with its one-line rationale
3. the plan: the work-package table or the group artifact's members, mode, and order, with the artifact path
4. the route (direct)
5. the verification mode (`verification_policy.py mode`, see `skills/pull-request-create/references/verification-policy.md`)
6. the action list below, by name

The answer "approve" records the standing authorisation; any other answer is handled as a plan revision and the gate is asked again on the revised plan.

## Covered by the authorisation

`state.authorisation` in the run's checkpoint lists these keys; each is an action the run then takes without asking:

| Key | Action |
| --- | --- |
| `commit-artifact` | commit the pre-analysis or group artifact (written locally before the gate so it can be shown) and its fix-forward removal |
| `dispatch` | dispatch every work package (or member) of the approved plan, in order |
| `commit-push` | commit in the run's worktree and push the run's branch |
| `open-pr` | open the pull request via `pull-request-create` with the drafted title and body, and repair them once when the pull-request lint fails naming the run's own title, body, or labels (`gh pr edit`, no commit) |
| `label-ready-automerge` | apply derived labels, flip draft to ready once required checks are green, apply `automerge` |
| `rerun-classified` | one `gh run rerun --failed` of a red check `workflow-health-triage` classified as flake or infrastructure |
| `issue-comment` | post the artifact summary to the issue (`issue-orchestrate`) |
| `close-issues` | close the run's own issue or member issues, listed in `state.issues`, after the merge, with the cross-reference comment |
| `remove-worktree` | remove the run's worktree and local branch once merged and clean |

## Asked again, and only then

- **Plan deviation**: a package outside the approved table, a member leaving its matrix row, a structural regression, or a blocking review finding the plan didn't foresee.
- **Boundary**: for a single issue, a `security` or `spec-change` classification (asked in its own question before the gate, per `issue-orchestration` §Classification); for a group, a `security` member's classification (per `issue-batch-integration` §F); and the route to the planning pipeline (asked instead of the gate; the run stops after the hand-off).
- **Unclassified red check**: a red check `workflow-health-triage` hasn't classified, or classified as anything but flake or infrastructure. A pull-request lint whose failure line names the run's own title, body, or labels is classified by that line and repaired once under `open-pr`; a second red of it asks.
- An uncovered heavy tier under `verification: remote` (the verification-policy question).

## Never covered

The list in `skills/backlog-delivery-orchestrate/references/state-and-authorisation.md` §"Never covered" applies unchanged: `--admin`, a merge strategy other than squash, continuing past a red `develop` run, waiving or blindly re-running a red required check, deleting a remote branch, touching an issue or PR outside the run, pushing to `develop`, force-pushing outside the platform's rebase update.

## Inheritance by the pull-request skills

The orchestrator passes `--authorised <checkpoint>` to `pull-request-create` and `pull-request-merge`, where `<checkpoint>` is the absolute path of its own `.resume/<skill>/<run-id>.yml`. The callee:

1. reads that file and accepts it only when it parses, its `skill` is one of the orchestrators, `status` is `in_progress`, and `state.authorisation` carries the key for the action at hand (a `backlog-delivery-orchestrate` checkpoint names the PR keys `open-head-pr` and `label-ready-automerge`, and lists the lane issues as `state.lanes[].members`);
2. then skips exactly that confirmation and records `authorised_by: <checkpoint>` in its own checkpoint.

A reference that doesn't resolve, or lacks the key, is no authorisation: the callee asks as it would without one. Invoked directly by the operator, without the flag, both skills keep every confirmation they had.
