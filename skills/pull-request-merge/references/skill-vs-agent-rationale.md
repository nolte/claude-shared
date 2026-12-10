# Why this is a skill, not an agent

The `skill-vs-agent` design rationale for `pull-request-merge`.

- **Externally-visible mutations gate on user confirmation** — flipping draft → ready, applying the `automerge` label, and (in the fallback path) calling `gh pr merge --squash --auto` all act on a shared GitHub PR; mid-flow user gating is core to the contract (answered by an orchestrator's standing authorisation when one is passed with `--authorised`) and would be lost in an agent's fire-and-forget shape.
- **Orchestrator that chains other skills** — this skill runs the pre-merge review mid-flow (the built-in `code-review` on the PR number plus a read-only review agent over the worktree diff, and conditionally a security-briefed read-only agent), then hands off to `workflow-health-triage` on a failed or red non-required check; the skill-orchestrates pattern (per `skill-vs-agent`) defaults the orchestrator to skill form.
- **Wait mode surfaces status lines to the user** — the background watcher prints a line on every state change of the PR, and those lines have to reach the user's conversation as they arrive, which only works inside a skill that stays in the main conversation.
- Counter-dimension considered: a tool-restricted agent (read + a single `gh` Bash) could perform the verification half (steps 1, 4, 7) cleanly, but the externally-visible-mutation half (steps 5, 6) needs the user in the loop — keeping the whole flow in one skill is simpler than a forced split.
