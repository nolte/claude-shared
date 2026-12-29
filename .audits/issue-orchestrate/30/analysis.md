---
artifact-type: issue-orchestration-analysis
repo: "nolte/vale-style"
issue: "30"
classification: "docs"
secondary-classes: []
route: "direct"
status: approved
created: "2026-12-29"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/vale-style (issue), nolte/claude-shared (change)
- **Issue**: #30 — Vocabulary: accept common author/company names cited in claude-shared spec Sources sections
- **URL**: <https://github.com/nolte/vale-style/issues/30>
- **Labels**: none
- **Linked items**: nolte/vale-style#34, #35, #41 (merged); nolte/claude-shared#469, #483, #751, #930 (merged)
- **Prior art checked**: checkbox 1 shipped in v0.2.0 (#35). No open or merged claude-shared PR unwraps the spans (`gh pr list -R nolte/claude-shared --search`, 2026-12-29).
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/unwrap-source-names; detect=0; created via `task worktree:add`; ignore check `git check-ignore -q` on this path: ignored=1 (not ignored)

## Classification

- **Primary class**: docs
- **Secondary class(es)**: none
- **Rationale**: the remaining work only changes inline markup of proper nouns in spec prose.
- **Asserted cause verified**: confirmed. `.vale.ini:7` on `origin/develop` pins `nolte-styles.zip` v0.2.2; a scratch `vale sync` of that config linted the 16 names as plain prose with 0 errors. The primary checkout's synced styles are stale (376-line `technical/accept.txt` without the names) and flag all 16, so a local run needs `vale sync` first.
- **Requirements gate**: operator override at the single gate (2026-12-29); the issue states the outcome as a checkbox and the span list below is measured.

## Scope

- **In scope**: remove the backticks around the 19 author/company-name code spans in 10 EN specs (list below).
- **Out of scope**: `Rego`, `Makefile`, `microsoft/TypeScript`, `docker/metadata-action` and every URL code span stay code. No DE file carries such a span (grep, 2026-12-29). No vale-style change.

Spans (`grep -rnoE` in the worktree at 5db54c8c):

| File | Spans |
|---|---|
| spec/design/corporate-design-colors/en.md | Midlibrary |
| spec/project/capability-maturity-assessment/en.md | Laura Inozemtseva |
| spec/project/dockerfile-best-practices/en.md | Anchore, Snyk ×2 |
| spec/project/e2e-failure-diagnosis/en.md | Denzin, Semgrep ×2 |
| spec/project/kubernetes-deployment-best-practices/en.md | Fairwinds |
| spec/project/portfolio-inherited-spec-layer/en.md | Echobind, Hidekazu Konishi, Snyk ×2, Sonrai Security |
| spec/project/pull-request-workflow/en.md | Mergify, Tenki |
| spec/project/quality-gate/en.md | Simon Mikulcik |
| spec/project/taskfile/en.md | Marmelab |
| spec/project/test-falsifiability/en.md | Datadog |

## Route

- **Decision**: direct
- **Rationale**: one coherent outcome, one PR strand, no roadmap item.

## Work packages

### P1 — Unwrap the source-name code spans

- **Problem statement**: 19 proper nouns read like code because Vale.Spelling once rejected them.
- **Acceptance criteria**: the span grep above returns nothing; `vale` on the 10 files after `vale sync` reports 0 errors; `git diff` touches only backticks around those names.
- **Touched files / artifacts**: the 10 files above.
- **Specialist**: nolte-shared:prose-vale-curator
- **Depends on**: none

## Existing installations / upgrade / rollback

P1: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path.

## Dependency ordering

P1 (single package).

## Risks

- A spec content hash or translation-sync check may key on the EN text: `task check` runs before the PR.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|

## Dispatch log
