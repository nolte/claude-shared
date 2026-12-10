# Verification policy: where heavy tiers run

Operational digest of `spec/portfolio/verification-policy/` for every delivery skill (`issue-orchestrate`, `issue-batch-orchestrate`, `backlog-delivery-orchestrate`, `quality-gate`, `pull-request-create`, `pull-request-merge`). The spec wins where this page and it disagree.

## Read the mode once, at the start of the run

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/pull-request-create/scripts/verification_policy.py" mode
```

It prints `local` or `remote` from `project/portfolio.yml`'s `verification` key. A repository without the file or the key prints `local`, and then nothing on this page applies: every tier runs locally before the push, exactly as before. Exit 2 means the manifest can't be read or carries another value; stop and report it, don't guess a mode. Record the mode in the run's checkpoint or report.

## Under `remote`

| Tier | Where it runs |
| --- | --- |
| fast: lint, format, type-check, schema validation (`quality-gate` `fast` scope, `task lint`) | locally, before every push |
| heavy: builds, test suites of any tier, docs builds, VM or boot runs | in the pull request's CI, never locally |

1. Run the fast tiers locally. Don't start a heavy tier locally, not even "to be sure".
2. Before the first push, check that CI covers each heavy tier the change needs:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/pull-request-create/scripts/verification_policy.py" coverage "task test" "task docs"
   ```

   One line per command: `pull-request` (a workflow on the pull request runs it), `dispatch` (only a `workflow_dispatch` workflow runs it: dispatch it after the push and follow the run with the watcher), or `uncovered`. Exit 3 means at least one is uncovered. The scan reads each workflow's own `run:` steps; a tier run only inside a reusable workflow (`uses:`) reads as `uncovered`, and the operator's answer below settles it.
3. **Uncovered tier: halt and ask.** Offer exactly two answers: run that tier locally once as an exception, or report it as `not-run` with its reason in the pull request's Testing section. A standing authorisation of the run (for example `backlog-delivery-orchestrate`'s) is not that answer; never pick one yourself.
4. Push, and open the pull request as a **draft** (`pull-request-create`). In the serial flow, a lane that passed its fast tiers returns `committed-locally`; its heavy tiers run once it is the train head and its draft is open.
5. Wait for the heavy tiers with the one background watcher (`pull-request-merge` `references/wait-mode.md`): `watch.py pr <n> --until green`. Inside `backlog-delivery-orchestrate`'s merge train, `merge-train.sh` is the head's only watcher; start no second one. A red heavy tier goes to `workflow-health-triage` and is fixed forward on the same branch, like any red required check.
6. Only when every heavy tier's check on the head commit is green: flip to ready and apply `automerge` (`pull-request-merge` steps 5 and 6).

The pre-PR review of the diff (`issue-orchestrate`, `pull-request-merge` step 2) is unchanged: it reads the diff, it doesn't run tiers.
