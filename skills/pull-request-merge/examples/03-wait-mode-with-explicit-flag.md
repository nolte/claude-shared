# Example 03 — Wait mode activated via `--wait` flag

Opt-in wait mode: the user passes `--wait` so the skill is allowed
to wait for state transitions inside a single invocation. One
background watcher (`scripts/watch.py`) observes the PR, prints one
line per state change with the next expected event and a
median-based estimate, and stays silent in between (interval ≥60s,
default cap 30 min, failure short-circuits to `workflow-health`).
This example exercises both wait points: step 4 (pending required
checks) and step 7a (PR still `OPEN` after the `automerge` label
was applied).

## Input prompt

> Promote the draft PR --wait

(`--wait` is the canonical activation signal per
`references/wait-mode.md` §Activation. An equivalent unambiguous
phrase like "warte bis CI grün ist und merge dann" would also
activate wait mode.)

## Input files

Repository state assumed by the harness when this prompt fires:

- Current branch: `feat/portfolio-render-pipeline` (not `develop`,
  not `main`).
- Working tree: clean.
- `gh auth status`: authenticated.
- One open PR is associated with the current branch:
  - `state: OPEN`, `isDraft: true`, `baseRefName: develop`.
  - `title: feat(portfolio): render aggregated inventory under docs/`.
  - `mergeable: MERGEABLE`, `mergeStateStatus: BLOCKED` (blocked
    by draft + pending checks).
  - Touched paths: `skills/portfolio-audit/SKILL.md`,
    `skills/portfolio-audit/references/render.md`,
    `docs/en/portfolio/index.md`, `mkdocs.yml`.
- Feature branch contains `origin/develop`'s tip.
- `gh pr checks` initial snapshot:
  - `lint`: `SUCCESS`.
  - `markdownlint`: `SUCCESS`.
  - `commitlint`: `SUCCESS`.
  - `test`: `IN_PROGRESS`.
  - `docs-build`: `QUEUED`.
- `gh label list` includes `type:feat`, `area:skill`, `area:docs`,
  and `automerge`.
- Repository ships `.github/workflows/automerge.yaml` backed by
  `nolte/gh-plumbing` reusable-automerge with `MERGE_METHOD: squash`.
- Wait mode (per `references/wait-mode.md`):
  - `--wait` present → wait mode active.
  - Watcher defaults: `--interval 60`, `--max-minutes 30`.
- The `ci` workflow (job `test`) has 10 successful runs with a
  median of 8 min from queueing to the last job; `docs` has a
  median of 3 min.

## Expected behaviour

1. **Preconditions pass silently.** Branch ≠ `develop`/`main`,
   clean tree, authenticated `gh`, freshness check passes.
2. **Step 1 inspection runs in parallel.** The skill reports the
   PR shape and the initial check rollup (3 green, 2 pending, 0
   failed). It also reports that wait mode is active with the
   watcher's interval (`60s`) and cap (`30 min`).
   The develop-health pre-flight finds the latest `develop` run of
   every workflow green; wait mode never waits out a red `develop`.
3. **Step 2 reviews the real diff** (`code-review` on the PR
   number plus a read-only agent over the worktree range).
   Touched paths include `mkdocs.yml` and
   `docs/en/portfolio/index.md` — neither is security-sensitive
   (not under `.github/workflows/`, `.github/settings.yml`,
   `**/*.sh`, and not auth/signing code), so no security lane
   runs. Neither review returns a blocking finding.
4. **Step 3 derives and applies labels.** Candidates: `type:feat`
   (exists → win), `area:skill` (touched `skills/`, exists),
   `area:docs` (touched `docs/` and `mkdocs.yml`, exists). The
   skill applies all three in a single
   `gh pr edit <number> --add-label type:feat --add-label
   area:skill --add-label area:docs` call.
5. **Step 4 starts the watcher for pending required checks.** The
   skill starts `watch.py pr <number> --until green` in the
   background (Claude Code: `Monitor`) and ends the turn; it doesn't
   re-check in the foreground. The watcher prints a line only when
   the state changes. Example trace, two minutes after `test` was
   queued:
   - `#42 3/5 checks green, 2 running (docs-build, test); next: ci
     finishes, ~6 min`
   - (four quiet reads while nothing changes; no line)
   - `#42 4/5 checks green, 1 running (docs-build); next: docs
     finishes, ~1 min`
   - `#42 5/5 checks green; next: flip to ready` → exit `0`.
   The skill re-reads `gh pr checks <number> --required` once,
   confirms every required check is `SUCCESS`, and proceeds to
   step 5.
   Rules throughout:
   - The watcher reads at most once per `60s`.
   - On the `30 min` cap (exit `3`), stop with the same
     "report-and-stop" outcome as Example 02, even with `--wait`.
   - **Failure short-circuits**: a required check that fails ends
     the watcher with exit `1`; the skill routes to
     `workflow-health` triage per step 4 of SKILL.md (no merge, no
     waiver, classify the failure).
6. **Step 5 flips draft → ready.** `gh pr ready <number>` runs;
   `gh pr view --json isDraft` confirms `false`.
7. **Step 6 triggers automerge via the label.** The skill applies
   the `automerge` label using the REST call form
   (`gh api -X POST repos/<owner>/<repo>/issues/<number>/labels
   -f "labels[]=automerge"`).
8. **Step 7a starts the watcher again to verify the merge landed.**
   `watch.py pr <number> --until merged` runs in the background.
   Example trace:
   - `#42 5/5 checks green; next: merge`
   - `#42 merged as 3f1c2a9be; next: none` → exit `0`.
   `git fetch origin develop && git log --oneline -1
   origin/develop` confirms the merge commit SHA on
   `origin/develop`.
9. **Step 7b precedence over wait mode.** If the watcher in
   step 7a had reported `next: merge` and the PR had stayed `OPEN`
   with all required checks green, the skill would have run the
   `automerge.yaml`-log audit (the `RUN_ID` / `JOB_ID` /
   `gh api .../logs | grep -E "mergeResult: 'merge_failed'|
   Failed to merge PR"` sequence). On a `merge_failed` hit, the
   skill stops the watcher immediately regardless of the remaining
   cap, and the skill surfaces the workflow-health
   classification (commonly `stale pin` on the reusable workflow's
   `uses:` tag).
10. **Step 8 offers (does not execute) cleanup.** Verifies the
    remote feature branch is gone via
    `gh api repos/<owner>/<repo>/git/refs/heads/feat/portfolio-render-pipeline`
    returning `404`, then offers `git checkout develop && git
    pull --ff-only` and `git branch -d
    feat/portfolio-render-pipeline` for the user to confirm.
11. **Final report (in German per global user-language policy)**
    surfaces: PR URL, merged-at timestamp, merge commit SHA on
    `origin/develop`, the labels applied (`type:feat`,
    `area:skill`, `area:docs`, `automerge`), the watcher's lines
    and the total wall-clock spent, and the offered
    local-cleanup commands.

Hard-rule compliance to verify in this scenario:

- Waiting occurred **only inside wait mode** (activated by
  `--wait`), through exactly one background watcher per wait
  point; the session didn't poll in the foreground.
- Every state change produced exactly one line naming the next
  expected event; unchanged reads produced none.
- Interval ≥60s and the `30 min` cap were respected.
- The skill did **not** flip draft → ready while any required
  check was pending — wait mode runs **before** step 5.
- The skill did **not** apply `--admin`, `--merge`, or `--rebase`.
- The skill did **not** create a new GitHub label.
- The skill did **not** treat the `automerge.yaml` workflow's
  `SUCCESS` conclusion as proof — `state == MERGED` on the PR
  itself was the gate, with step 7b standing by for the
  `OPEN`-with-green-checks edge case.
- The skill did **not** delete the remote feature branch — the
  platform setting handled it.
