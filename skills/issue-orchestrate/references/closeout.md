# Close-out: artifact removal, the pull request, and the report back

Operation 6 carries the rules and the order. This file carries the reasoning and the
exact contracts, so the body doesn't have to.

## 1. Remove the pre-analysis artifact

With every package implemented, the gate green, and operation 6's diff review recorded
with its head SHA:

```bash
git rm .audits/issue-orchestrate/<n>/analysis.md
```

Commit the removal on the feature branch as a **fix-forward**.

The artifact is run-scoped per `spec/project/issue-orchestration/` §Pre-analysis
artifact lifecycle. The branch's commit trail keeps it readable for the reviewer, the
squashed merge carries none of it onto `develop`, and the durable trail is the pull
request's notes plus the issue comment. **Move any fact worth keeping into those
first** — after the removal commit, the artifact survives only in the branch history.

Two things that look like shortcuts and aren't:

- **Never `.gitignore` the path instead.** That leaves the artifact untracked and
  invisible to the reviewer rather than removed, and the next run's `git status` is
  noisy for reasons nobody remembers.
- **Never remove the requirement artefact** under `project/requirements/`. It's
  durable by design and outlives the run; the spec requires it to still be on the
  default branch after the merge.

The removal commit changes the head after the review. That's expected: it only deletes
the transient artifact, and `pull-request-merge`'s confirmation of the review accepts
commits after the reviewed head that only remove `.audits/` artifacts. Any other commit
after the review (a fix for a finding included) needs the review run again over the new
head before this step.

## 2. Open the pull request, or return `committed-locally` as a lane

**As a lane** — the caller's brief or hand-off payload carries `lane: true`
(`backlog-delivery-orchestrate`, or an `issue-backlog-partition` dispatch) — don't
push and don't open a pull request: per `pull-request-workflow` §"Serial pull-request
flow" the orchestrating run opens it when the branch reaches the head of its merge
train. Commit the verified work (step 1's removal included), skip step 3, and return
the lane payload below. The title and body this section specifies are drafted anyway
and returned, so the promotion opens the pull request without re-deriving them.

**Standalone**, open it via `pull-request-create`, whose precondition checks the slot. A
run that delivers a second pull request falls under `standing-authorisation.md` §"When
the run needs a second pull request" and gets no override. Otherwise, when another pull request against `develop` is open, report which one and wait, or
hand the branch to a running train; open a second one only on the operator's explicit
override.

Via `pull-request-create --authorised <checkpoint>`: the single gate's standing
authorisation answers that skill's title-and-body confirmation (`standing-authorisation.md`).
The pull request must carry:

- **the issue linked** — `Closes #<n>`, or the repository's configured linking
  keyword. (The keyword's autoclose is unreliable; `pull-request-merge` checks the
  issue's state after the merge and closes it when it's still open.)
- **a `Risk / rollout notes` section** per `pull-request-workflow`, carrying three
  things: the issue reference, the issue classification **verbatim**, and — per work
  package — the dispatched specialist as its `subagent_type` literal, or the explicit
  `no matching specialised agent — generalist remediation` note.
- **the triage class of a red run**, in the same section, when the issue comes from a
  failed workflow run or check, whatever the issue's own class is: exactly one of
  `defect`, `flake`, `infra`, `stale pin`, `secret drift`, or `other` with a short note,
  per `spec/project/workflow-health/` §Triage before remediation. Write it as its own
  line, `Triage classification: <class>`; the issue class (`bug`, `security`, …) doesn't
  replace it. When neither the issue nor its comments record one, get it from
  `workflow-health-triage` before the pull request opens.
- **every triaged finding** per `references/finding-triage.md`: a finding fixed
  directly is listed under **Changes** with its reproduction, a filed one is referenced
  in **Risk / rollout notes**.
- **the diff review** in **Risk / rollout notes**: the reviewed head SHA, its
  `--stat` file list, the lanes that ran, and the blocking-finding count. It's the
  record `pull-request-merge` step 2 confirms, and it survives the artifact's removal.

The per-package line is what makes the run auditable after the fact. A reader must be
able to tell which specialist produced which part of the diff without replaying the
transcript.

## 3. Post the summary back to the issue

Under the standing authorisation: the classification, the package count, and the route
taken. This is the half of the durable trail that lives outside the repository, and
it's what a later reader finds first.

## Report-back

**As a lane**, return: status `committed-locally`, branch, worktree, the commit SHA
of the branch tip, this run's id (`.resume/issue-orchestrate/<run-id>.yml`), the
drafted pull-request title and body, the classification, the dispatched specialists,
the diff review (reviewed head SHA, lanes, findings and their outcomes), and anything
blocked. Nothing is pushed.

**Standalone**, the orchestration hands the open, audit-trailed pull request to
`pull-request-merge --authorised <checkpoint>`. **The merge belongs to
`pull-request-merge`**, which re-validates the gate and, under the authorisation, flips
ready, applies `automerge`, and closes the issue after the merge without asking.

Report: the issue number, the classification, the route taken, the dispatched
specialists, the pull request URL, the merge commit, and every question asked after the
single gate with its reason (expected: none).
