# Dispatch matching: resolving a specialist for a work package

Operation 5 carries the rules. This file carries the trap that makes step 1 fail
silently, and the worked anchors for step 2 that must never become a lookup table.

## The glob trap (step 1)

A bare `skills/*/SKILL.md` glob that omits `${CLAUDE_PLUGIN_ROOT}` **silently misses
every plugin-distributed specialist** when this skill runs inside a consumer
repository. The candidate set then looks small and plausible, and the run falls
through to the generalist for packages a shipped specialist would have handled.

Glob all four roots, every run:

- `${CLAUDE_PLUGIN_ROOT}/skills/*/SKILL.md` and `${CLAUDE_PLUGIN_ROOT}/agents/*.md` —
  where the `nolte-shared` specialists live in a consumer repo
- the consumer project's own `skills/*/SKILL.md` and `agents/*.md`
- `~/.claude/agents/*.md` for the project-distributed half

This is the same `${CLAUDE_PLUGIN_ROOT}` rule the portfolio applies to bundled
scripts.

## Worked anchors for matching (step 2)

**Read these as examples of the reasoning, never as a table to look up.** Matching is
by the package's stated responsibility against a candidate's `description:` line,
re-resolved from the runtime inventory each run. A specialist added since this file
was written must be reachable, and a specialist named here that no longer exists must
not be dispatched.

| Package shape | Reasoning that finds the specialist |
|---|---|
| `spec-change` | whichever skill's description names spec authoring (today: the `spec` skill) |
| documentation | whichever agent names an audience-targeted documentation responsibility |
| feature-shaped | whichever skill names roadmap-item decomposition (today: `feature-decompose`) |
| `security` | **not a single dispatch** — follows the audit → fix → verify chain in operation 6 |

If you find yourself matching on a specialist's *name* rather than on what its
description says it does, the match is wrong even when the name looks right.

## When nothing matches

That's a portfolio gap, not a reason to improvise. Operation 5 step 3 carries the
rule (`continuous-improvement` §Portfolio gap closure, the three-recurrence
threshold, and the explicit "no matching specialised agent — generalist remediation"
note the pull request must record).

## Gap closure and the dispatch brief (steps 3 and 4)

**No match is a portfolio gap.** When no candidate matches, apply
`continuous-improvement` §Portfolio gap closure: record the no-match, count
generalist-handled recurrences of the class, and at three or more (or with a recorded
high-impact justification) offer to dispatch
`Agent(subagent_type="nolte-claude-dev:claude-plugin-developer")` (if nolte-claude-dev is
installed; else record the gap for the operator) to author a new specialist. At three or more, not
authoring one now is a deferral: record the reason and an open Issue that names an
owner, labelled `audit` when the repository declares that label (never create it). Until the gap closes, the generalist may handle the package and the PR records the explicit
"no matching specialised agent — generalist remediation" note.

**Dispatch in dependency order.** Walk the packages in their DAG ordering. For each,
dispatch under the single gate's standing authorisation (ask only when the package
deviates from the approved plan) via `Agent(subagent_type="<plugin>:<agent>")`
or the matching skill invocation, passing the package's problem statement, acceptance
criteria, touched files, and the issue reference. A package's problem statement is a
hypothesis, so its dispatch brief **MUST** authorise refutation per
`spec/claude/dispatch-brief/`: state the hypothesis, tell the specialist it may refute
it, and treat a returned refutation (contradicting evidence plus what it did instead) as
a first-class result recorded in the artifact, not a failed dispatch. Collect and record
each specialist's result in the artifact before dispatching a dependent package.

**Authorise the finding triage in the same brief.** Beside the refutation clause, every
brief authorises the specialist to fix small related findings that meet conditions (a)
to (c) of `spec/project/issue-orchestration/` §"Verification and traceability" directly,
and to list each with its reproduction, rather than to list them unfixed; anything else
comes back listed unfixed with why. The clause wording and the conditions are in
`references/finding-triage.md`.
