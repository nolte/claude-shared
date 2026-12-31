# A red check on the head

Read at step 4 when any check on the head commit concluded as failed. Rule owners: `spec/project/pull-request-workflow/` §"Fix-forward on red checks" and §"CI gate into `develop`"; classification belongs to `spec/project/workflow-health/`.

## Required check red

1. **Return the PR to Draft.** When the PR is already ready for review, run `gh pr ready <number> --undo` and verify `isDraft` is `true`. It stays a Draft while a required check is red or a fix is in flight, whoever repairs it. Remove an `automerge` label already on it; step 6 applies it again. The draft state isn't a push, so this applies to a dependency bot's PR too; the bot keeps maintaining its branch. Whenever this skill then stops and hands a PR over, the report names the Draft state and the removed label, and says that re-running `pull-request-merge <number>` once the required checks are green restores both. A merge train doesn't wait for a drafted bot PR: it halts and reports it.
2. **Classify.** Hand the failed check to `workflow-health-triage` for the class only: `defect`, `flake`, `infra`, `stale pin`, `secret drift`, or `other`. The repair stays on this PR.
3. **Act on the class:**

   | Class or cause | Action |
   |---|---|
   | pull-request lint naming only the title, body, or labels | edit that metadata; no commit |
   | `flake` (a suspected one included), or `infra` from an outage | one re-run on the same commit; still red, classify again before anything else |
   | known platform constraint (`infra` too, `workflow-health` §Known platform constraints) | never re-run: no re-run changes it. Stop and hand it to the user |
   | `secret drift`, or a red `develop` | no commit here can fix it: stop and hand it to the user |
   | everything else | a new commit on this branch; never an amend, a force-push, or a separate PR. On a dependency bot's branch, never commit: stop and hand it to the user |

4. **Back to ready** only in step 5, once every required check on the new head is green and the body still satisfies §PR description structure.

Never retry the merge by re-running failed checks blindly; the workflow-health spec calls that drift.

## Non-required check red

Before step 5, classify it via `workflow-health-triage`, or show the same check red on `develop` too, and report the result. "Not required" isn't a classification; a `defect` the PR introduces blocks like a failed required check.
