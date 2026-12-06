---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "801"
classification: "infra"
secondary-classes: []
route: "direct"
status: approved
created: "2026-12-06"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- Issue: <https://github.com/nolte/claude-shared/issues/801>, author `nolte` (trusted), 0 comments, no linked PR.
- Lane from `issue-backlog-partition` 2026-12-06; predecessor Renovate #826 merged (1bb30bd0, `.vale-version` 3.30.0).
- Worktree `/home/nolte/repos/.worktrees/claude-shared/801-setup-vale-action`, branch `chore/801-setup-vale-action`, off `origin/develop` 9dc2e498.
- Requirements gate: operator override 2026-12-06 ("ok"); scope fixed by the issue and the operator decision of 2026-11-24 (part 2 in scope).

## Classification

`infra`: CI install mechanism and Renovate configuration, no defect. Operator confirmed 2026-12-06.

## Scope

In: drop the local `.vale-version` regex manager (`renovate.json5:63-79`) and the local `vale-cli/vale` no-automerge rule (`:41-46`), both carried by the preset `github>nolte/gh-plumbing//renovate-configs/common#v2.4.0` (`common.json` packageRule "Keep a Vale binary bump off automerge", customManager "Bump the Vale binary pinned in .vale-version"; read at tag v2.4.0); switch the three `Install Vale` steps (`ci.yml:98-101`, `:133-136`; `pr-lint.yml:42-45`) to `nolte/gh-plumbing/actions/setup-vale@a4655795b1c9927947db97467d30d9e7c5868384 # v2.4.0`; reword the `.vale-version` header, the `Taskfile.yml:64` comment, and the remaining `renovate.json5` comment; adapt the guard `tests/test_vale_version.py:52-60`.

Out: `scripts/install_vale.sh` stays (local `task install:vale`, `Taskfile.yml:69`) with its tests.

## Work packages

### P1 — Renovate

Remove the local manager and rule; keep the Microsoft/RedHat manager; reword the comment that explains why the managers exist. Acceptance: `renovate-config-validator` (or the repo's JSON5 parse) passes; `vale-cli/vale` is extracted by the preset only. Specialist: resolved at dispatch.

### P2 — CI install via the action, guard

Replace the three steps (the action puts Vale on PATH itself); reword headers; guard: every workflow that installs Vale does so through `nolte/gh-plumbing/actions/setup-vale@<40-hex>`, never inline (`releases/download/.*vale_`) and never restating `VALE_VERSION`; count of installs stays 3. Red first: the adapted guard fails on develop's workflows. Specialist: resolved at dispatch.

## Dependency ordering

P1 and P2 touch disjoint files; independent.

## Risks

- Security-sensitive paths (`.github/workflows/`): third-party-ish composite action from the same owner, digest-pinned; security-briefed review required.
- The action reads `.vale-version` with the header comment lines: `setup-vale.sh` states it follows `install_vale.sh`'s format ("one `.vale-version` works with both"); confirmed by the first CI run on the PR.

## Findings

| # | Finding | Severity | Triage | Reviewed SHA |
|---|---|---|---|---|

## Dispatch log

| Package | Specialist | Result |
|---|---|---|
