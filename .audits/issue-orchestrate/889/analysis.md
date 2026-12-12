---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "889"
classification: "feature-request"
secondary-classes: []
route: "direct"
status: approved
created: "2026-12-12"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #889 — pull-request-merge refuses dependency-bot pull requests at the draft precondition
- **URL**: <https://github.com/nolte/claude-shared/issues/889>
- **Labels**: chore
- **Linked items**: observation run on Renovate PR #887 (merged 980b01c0)
- **Prior art checked**: `gh pr list --search 889 --state all` → none; no `project/requirements/` artifact
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/pr-merge-dependency-bot; created via `task worktree:add`; `git check-ignore -q` → not ignored
- **Author trust**: issue author `nolte` (owner) → trusted

## Classification

- **Primary class**: feature-request (operator-confirmed)
- **Secondary class(es)**: none
- **Rationale**: the dependency-bot case was never described in `pull-request-merge`; skill and spec don't contradict each other, the case is missing.
- **Asserted cause verified**: confirmed — `skills/pull-request-merge/SKILL.md:41-45` require a current branch other than develop, an associated open **draft** PR, a clean tree, and `origin/develop` in `HEAD`; a Renovate PR addressed by number from the primary checkout fails at :41 and :43. Partly refuted: "backlog-delivery-orchestrate drains them through it" — `skills/backlog-delivery-orchestrate/scripts/merge-train.sh:112` squash-merges bot PRs itself; the operator-direct invocation is the only path through this skill.

## Requirements gate

Operator override (2026-12-12): the issue's three acceptance criteria serve as the requirement; no `requirements-elicit` interview.

## Scope

- **In scope**: admit a non-draft dependency-bot PR addressed by number (author login on the allowlist `scripts/check_prose.py:49` / merge-train defaults, AND `isCrossRepository == false`); name its review source (fetched PR head + range); mark step 5 a no-op and step 9's local cleanup inapplicable; keep the draft requirement for own branches.
- **Out of scope**: spec change (spec/project/pull-request-workflow/ doesn't define this skill's preconditions); merge-train behaviour; description-field rewrite (budget).

## Route

- **Decision**: direct — one outcome, one PR strand, no roadmap item.

## Work packages

### P1 — Dependency-bot case in pull-request-merge

- **Problem statement**: the preconditions refuse every bot PR; steps 2/5/9 assume a local branch.
- **Acceptance criteria**: AC-1 a non-draft Renovate PR addressed by number passes the preconditions and runs steps 1–9, skipping only the draft flip; AC-2 the review source for a PR without a local branch is named (`git fetch origin pull/<n>/head`, range `origin/develop...<head-sha>`, sha checked against `headRefOid`); AC-3 a non-draft PR on the operator's own branch is still refused.
- **Touched files**: `skills/pull-request-merge/SKILL.md` (SKILL body ~4671/5000 tokens → compact pointer only), new `skills/pull-request-merge/references/dependency-bot-pr.md`, `skills/pull-request-merge/references/pre-merge-review.md`.
- **Specialist**: nolte-claude-dev:claude-plugin-developer (draft-and-return; background subagents can't write the worktree)
- **Depends on**: none

## Existing installations / upgrade / rollback

health gate: none (Claude plugin). State surfaces: none changed (no checkpoint schema, skill name, or flag change).

## Findings

| Source | Head SHA | Finding | Triage |
|---|---|---|---|
