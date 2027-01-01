# Merge train

Read at operation 4. Rule owner: `spec/project/pull-request-workflow/` §"Serial pull-request flow". Exactly one PR against `develop` is open at a time; the lanes' work waits as local, unpushed branches until it is the head.

## Each turn

1. **Read the slot live**: `gh pr list --base develop --state open --json number,headRefName,author,isCrossRepository,isDraft,createdAt --limit 200`. Sort each open PR into exactly one class:
   - **own**: a PR recorded in this run's lanes
   - **bot**: author login on the dependency-bot allowlist (Renovate) and `isCrossRepository == false`
   - **foreign**: everything else, including another session's PR and any fork PR
2. **Check `develop`** → run the develop-health pre-flight (`${CLAUDE_PLUGIN_ROOT}/skills/pull-request-merge/references/develop-health.md`) after the slot read and before steps 5 and 6. A red verdict run of any workflow, required or not, halts the train: set `phase: awaiting-develop`, hand the run to `workflow-health-triage`, report it, and checkpoint. Only an operator override recorded in `decisions:` (run id, reason) continues; `--resume` re-reads `develop`. `scripts/merge-train.sh` doesn't check `develop` itself, so the train runs it with one PR per invocation and repeats this step before each.
3. **Foreign PR open** → don't promote. Set `phase: awaiting-slot`, report the PR and what it needs, checkpoint, and halt the train; never touch it. Lane rounds may continue locally. `--resume` re-reads the slot.
4. **Own PR open** (after a crash or restart) → land it (step 7) before anything else.
5. **Bot PRs open, nothing else** → drain them one at a time, oldest first: run the script with that one bot PR, act on its exit (below), and return to step 2 before the next. The script ticks a `BEHIND` bot PR's rebase checkbox and squash-merges it on `CLEAN`. A bot PR that is a Draft (`pull-request-merge` returns a red one to Draft) never goes to the script, which would wait for it until the cap: set `phase: awaiting-slot`, checkpoint, halt, and report that `pull-request-merge <n>`, run by the operator once its required checks are green, restores the ready state and the `automerge` label.
6. **Slot free** → promote the next `committed-locally` lane, in dependency order, then partition order:
   1. Check `git -C <worktree> rev-parse HEAD` equals the lane's `commit` and the tree is clean; otherwise set the lane aside and report it.
   2. `git -C <worktree> fetch origin develop` then `git -C <worktree> rebase origin/develop`. A conflict: `git -C <worktree> rebase --abort`, mark the lane `blocked`, set aside its dependents too, and promote the next independent lane.
   3. Run the repository's lint target in the worktree (§Pre-push verification). Don't re-run the full suite: the lane verified it once, and after the rebase CI is the verification.
   4. Run `pull-request-create --orchestrated --authorised <checkpoint>` (the run's own `.resume/backlog-delivery-orchestrate/<run_id>.yml`) from the worktree with the lane's drafted title and body; its slot check refuses if the slot filled meanwhile, and the turn starts over at step 1; it pushes and opens the PR as Draft. Its title/body confirmation is answered by the standing authorisation; the body goes into the run report. Record `pr` and set the lane `merge-train`.
7. **Land the head.** Start the script in the background with the head PR, `${CLAUDE_PLUGIN_ROOT}/skills/backlog-delivery-orchestrate/scripts/merge-train.sh <pr>`, from the primary checkout. The script is the head's **only** watcher: it keeps the runners for the head and prints one line per state change of the head (checks green and running, the next expected event, a median-based estimate) and nothing while the state holds. Run `pull-request-merge --authorised <checkpoint>` **without** wait mode from the lane worktree, so its ready flip, `automerge`, and member closure need no question: its step 2 reviews the real worktree diff, confirming the lane's recorded review (head SHA, `--stat` list) while the head still descends from it and running the lanes again after a rebase moved it, and a blocking finding stops this PR and is shown verbatim. If the script reported `branch rebased onto develop`, first bring the worktree to the remote head: `git -C <worktree> fetch origin <branch>` and `git -C <worktree> reset --keep origin/<branch>` (the tree is clean, so nothing is lost). When `pull-request-merge` stops at pending checks, end the turn and re-invoke it when the script prints `next: flip to ready` or `next: merge`; never poll the head in the foreground beside the script, which keeps running until its own cap.
8. **After the merge**: verify `state == MERGED` and the merge commit on `origin/develop`, verify that `pull-request-merge` closed the lane's member issues under the authorisation (close any it left open with the same cross-reference comment), and remove the lane worktree only if it is clean (`git worktree remove` without `--force`). The remote branch is the platform's job (`delete_branch_on_merge`): confirm a `404` on the ref, never delete it.
9. Checkpoint, then the refresh check (operation 5), then the next turn.

## Acting on the script's exit

| Exit | Last line | Action |
|---|---|---|
| 0 | `train done` | every queued PR merged; continue with step 8 for own PRs, then the next turn |
| 1 | `#N FAIL <checks>` | for an own PR that is already ready, first return it to Draft (`gh pr ready <n> --undo`) and take off an applied `automerge` label; `pull-request-merge` flips it back once every required check on the new head is green. Then classify once with `workflow-health-triage`. A real defect: fix it with a follow-up commit on the same branch in the lane worktree (no amend, no force-push), lint, push, restart the script. Flake or infrastructure: one `gh run rerun --failed`, then restart the script; a known platform constraint is never re-run, so it stops this PR. A pull-request lint naming the title, body, or labels of the run's own PR: one `gh pr edit` repair, no commit. A second red stops this PR. For a **bot PR** only the classification and the one re-run apply: the run doesn't commit to it or change its draft state or labels; any other class, or a second red, sets `phase: awaiting-slot`, halts the train, and reports the PR |
| 1 | `#N DIRTY …` | stop the train, set the lane `blocked`, report the conflict; the slot stays occupied until the operator resolves it |
| 1 | `#N CLOSED …` | record it; a closed own PR sets its lane `blocked` |
| 2 | usage or environment error | fix the invocation (a cross-repository PR in the queue is refused by design); never work around the refusal |
| 3 | `#N PENDING …` | set `phase: awaiting-ci`, checkpoint, halt; never promote the next branch onto a `develop` tip the pending head is about to move. `--resume` restarts the script |
| 4 | `#N UNSTABLE non-required red: <checks> …` | a bot head whose required checks are green while a non-required check is red: the script merges bot PRs on `CLEAN` only, so it stops instead of waiting out the cap. Report the red checks and halt in `awaiting-slot`; the operator either fixes the cause on `develop` (the bot PR then rebases and goes `CLEAN`) or merges the bot PR by hand. For an own head the same line is only reported, once per head commit, and the train keeps waiting |

A cancelled run is not a failure and never reaches this table: the script ignores it.

## When the script is not running

After a crash or a restart, runs of other branches may have been queued meanwhile. Restarting the script for the head cleans them up on its first poll. Without a head (all lanes still local), there is nothing to cancel. `pull-request-runner-sweep` in its non-interactive mode is the manual equivalent when the operator wants a one-off cleanup under the recorded authorisation.

## Stop conditions (this lane is set aside; the train continues with independent lanes once the slot is free)

- a required check is red again after one classification and one repair
- a blocking review or security finding
- a rebase conflict at promotion
- the merge skill refuses (unresolved authorship, missing `automerge` label, `merge_failed` in the automerge run)

A set-aside lane whose PR is still open keeps the slot: close nothing on the operator's behalf, report it, and halt the train until it lands or is closed. A lane that depends on a set-aside lane is set aside with it. Report both at close.
