# Wait mode (pull-request-merge skill)

Reference content for the optional wait-mode behaviour of the
`pull-request-merge` skill. The skill body keeps a one-paragraph
summary plus an explicit load trigger; the full contract (activation
signals, the background watcher, caps, implementation notes, and the
rationale) lives here so the SKILL.md stays under its soft length target.

## Table of contents

- [What wait mode is, and when it applies](#what-wait-mode-is-and-when-it-applies)
- [Activation](#activation)
- [The watcher](#the-watcher)
- [Caps](#caps)
- [Implementation notes](#implementation-notes)
- [Why wait mode runs in the background](#why-wait-mode-runs-in-the-background)

## What wait mode is, and when it applies

Default behavior of `pull-request-merge`: the skill is single-shot. When
step 4 finds pending checks, or step 7a finds the PR still `OPEN`, the
skill reports and stops; the user re-invokes the skill once GitHub is
in the next state.

**Wait mode** is an explicit user opt-in that lets the skill wait for
those state transitions inside one invocation. The waiting is done by
exactly one background watcher per PR; the session itself doesn't poll.

## Activation

Wait mode is activated when the user invokes the skill with one of
these signals:

- A `--wait` argument on the skill invocation (preferred when the
  harness passes args through to the skill).
- An explicit instruction in the prompt that asks the skill to wait
  (for example "warte bis CI grün ist", "wait until checks pass and
  then merge"). When the user's intent is unambiguous, the skill MAY
  enter wait mode without an explicit `--wait` flag.

Without one of those signals, default behavior wins and pending state
stops the run.

## The watcher

`${CLAUDE_PLUGIN_ROOT}/skills/pull-request-merge/scripts/watch.py` is
the single observer of a waiting PR or a dispatched workflow run:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/pull-request-merge/scripts/watch.py" pr <number> --until green   # step 4
python3 "${CLAUDE_PLUGIN_ROOT}/skills/pull-request-merge/scripts/watch.py" pr <number> --until merged  # step 7a
python3 "${CLAUDE_PLUGIN_ROOT}/skills/pull-request-merge/scripts/watch.py" run <run-id> --until completed
```

Start it as a **background** process whose output lines reach the user
as they are printed (in Claude Code: the `Monitor` tool, one event per
line, its timeout at least the watcher's `--max-minutes`), then end the
turn. Its contract:

- **One line per state change, nothing in between.** It polls quietly
  and prints a line only when the watched state changes: a check
  finishes, the merge state moves, the PR merges, the run leaves the
  queue. An unchanged state prints nothing.
- **Each line names the change and the next expected event**, for
  example `#868 5/7 checks green, 2 running (docs, test); next: ci
  finishes, ~6 min` or `#868 merged as 46d3213cc; next: none`.
- **The estimate** is the median duration of the last 10 successful
  runs of the same workflow, measured from queueing to the completion
  of the run's last job (queue wait included), minus the time the
  current run has already taken. For several running checks it is the
  longest of their estimates. A workflow without a successful run in
  its history gets `no estimate available`, never a guess.
- **Exit codes**: `0` the target state was reached (`--until green`:
  checks are registered and none is pending; `--until started`: the run
  left the queue, whatever its conclusion); `1` stopped (a required
  check failed or was cancelled, a merge conflict, the PR closed
  unmerged, the run ended without success, or was superseded in the
  queue); `2` usage error, or three reads in a row failed (`gh`
  unreachable, not authenticated, or run outside a git checkout, where
  `{owner}/{repo}` can't resolve); `3` the cap was reached with the
  target state not reached.
- **A PR without registered checks is waiting, not green.** Right after
  a push, before GitHub registers the new head's checks, the line reads
  `no checks reported yet; next: checks register`.

Act on the exit when the watcher's completion arrives; don't re-check
in the foreground while it runs. A second observer of the same PR (a
foreground loop, another watcher, a `gh pr checks --watch`) is a
contract violation: it duplicates every line and doubles the API reads.

## Caps

- **Interval ≥ 60 s** between the watcher's reads (`--interval`,
  default and floor 60 s; the script refuses less).
- **Wall-clock cap** via `--max-minutes`, default 30 min (it fits a
  30-minute background monitor), at most 120 min; the script refuses a
  value outside that range. A background watcher costs no conversation
  turns while it is silent, so the cap bounds API use and a forgotten
  watcher, not the prompt cache.
- **Failure short-circuits**: a required check that fails ends the
  watcher with exit `1` at once; the skill routes to
  `workflow-health-triage` as documented in step 4 / step 7b of
  SKILL.md.
- **Exit `3`** is reported like the default path: the still-pending
  checks (step 4) or the still-`OPEN` state with the latest
  `gh pr checks` snapshot (step 7a). The user may re-invoke.

## Implementation notes

- **Step 4 (Verify required checks)**: `watch.py pr <number> --until
  green`. Exit `0` means checks are registered and none is pending; re-read
  `gh pr checks <number> --required` once to confirm every required
  check is `SUCCESS` before step 5.
- **Step 7a (Verify the merge landed)**: `watch.py pr <number> --until
  merged`. Exit `0` means `state == MERGED`; confirm the merge commit on
  `origin/develop` as step 7a prescribes.
- **Step 7b precedence**: after the line `next: merge` the watcher stays
  silent until the merge lands. When it ends with exit `3` and the PR is
  still `OPEN` with green required checks, run the `merge_failed` audit
  of step 7b before reporting the pending state.
- **Inside the merge train** (`backlog-delivery-orchestrate`),
  `merge-train.sh` already is the head PR's watcher and prints the same
  lines; the skill runs without wait mode there and starts no watcher of
  its own.

## Why wait mode runs in the background

A single skill invocation that finishes the whole merge, without manual
re-runs, is a real ergonomic win. Waiting in the foreground costs a
conversation turn per re-check and prints a line per round whether
anything changed or not; on a half-hour CI run that is noise the user
learns to ignore. A background watcher that speaks only on a change,
names what comes next, and says how long that usually takes keeps the
user informed at the moments that matter and silent otherwise.
