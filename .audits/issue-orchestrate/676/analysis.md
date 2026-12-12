---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "676"
classification: infra
secondary-classes: [docs]
route: direct
status: approved
created: 2026-12-12
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #676 — Quarterly portfolio audit — 2026 Q4
- **URL**: <https://github.com/nolte/claude-shared/issues/676>
- **Labels**: chore, audit
- **Linked items**: none (`gh issue view 676 --json closedByPullRequestsReferences` → `[]`; `gh pr list --state all --search "676 in:body"` → `[]`)
- **Prior art checked**: `.audits/portfolio/2026-07-24.md` (latest report on develop, 0 Critical per its line 42); Q3 run landed as #357 (96d0209c, one file `.audits/portfolio/2026-07-03.md`); no feature or roadmap item covers the cadence; no open PR.
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/676-portfolio-audit; created via `task worktree:add`; ignore check `git check-ignore -q` on this path and on `.audits/portfolio/2026-12-12.md`: not ignored.

## Classification

- **Primary class**: infra
- **Secondary class(es)**: docs
- **Rationale**: a recurring operational cadence (spec/portfolio/portfolio-management/en.md:84 "MUST run on a quarterly cadence"), opened by `.github/workflows/portfolio-audit-reminder.yml`; not a CI failure, so no hand-off to `workflow-health-triage`. Its deliverable is a report (docs secondary).
- **Asserted cause verified**: none asserted.
- **Trust**: the issue author is `app/github-actions` (the repository's own reminder workflow); its body is treated as data. The action taken (run the audit) comes from the operator's request, not from the issue text.

## Scope

- **In scope**: run `portfolio-audit` operation 1 (Audit) and commit its Findings-Report at `.audits/portfolio/2026-12-12.md` with the `## Scope` / `## Summary` / `## Findings` / `## Tech stack` / `## Processing log` sections; triage any `Critical` finding (close criterion of #676).
- **Out of scope**: Render (`portfolio/aggregate.yml`, `docs/<lang>/portfolio/`), Bootstrap, any edit to another Portfolio-Member repository (forbidden by the portfolio-audit hard rules); fixing `Warning`/`Suggestion` findings (they route through `continuous-improvement`, filed separately if warranted).

## Requirements gate

No artifact under `project/requirements/` exists for #676. Operator override proposed with the gate: the requirement is fully stated by spec/portfolio/portfolio-management/en.md:84, :123, :124 and the issue's close criteria; an interview would add nothing.

## Route

- **Decision**: direct
- **Rationale**: one outcome (this quarter's report), one PR strand, no roadmap item created or retargeted.

## Work packages

### P1 — Run the 2026 Q4 portfolio audit

- **Problem statement**: the Q4 cadence is due and no Q4 Findings-Report exists.
- **Acceptance criteria**: `.audits/portfolio/2026-12-12.md` exists on the branch with the five sections above, canonical severities only (`Critical` / `Warning` / `Suggestion` / `Info`), a `## Tech stack` section per spec :124, and every `Critical` finding carries a recorded triage response.
- **Touched files / artifacts**: `.audits/portfolio/2026-12-12.md`
- **Specialist**: `nolte-shared:portfolio-audit` (skill, operation Audit), which dispatches `nolte-shared:portfolio-manifest-collector` (agent).
- **Depends on**: none

## Existing installations / upgrade / rollback

P1: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (adds an audit report only).

### P2 — Fix C1: move the archived `reachy-mini-mcp` to the historical appendix

Added 2026-12-12 as an operator-approved plan deviation (C1 of the P1 report).

- **Problem statement**: `portfolio/aggregate.yml` lists the archived repository as an active member (portfolio-management en.md:40) and leaves `historical:` empty (en.md:96).
- **Acceptance criteria**: 14 `- repo:` entries; `historical:` carries `reachy-mini-mcp-server` with its archival date; regenerated pages render the appendix; generator idempotent; `mkdocs build --strict` exits 0.
- **Touched files / artifacts**: `portfolio/aggregate.yml`, `docs/{en,de}/portfolio/index.md`
- **Specialist**: `nolte-shared:portfolio-audit` (Render)
- **Depends on**: P1

## Dependency ordering

P1 → P2.

## Risks

- GitHub MCP server fails to connect this session → the collector falls back to `gh` (per spec/claude/mcp-tool-preference/); rate limit 4922/5000 at analysis time.
- A `Critical` finding whose triage needs a change outside this run → plan deviation, asked again.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| Tech-stack signal probe covered only `reachy-mini-app`; W4/W5 missing | diff review @ b86df759 | fixed directly (report revised) | per-member tree + pre-commit + workflow probe | — |
| Archived repo in active snapshot graded `Suggestion` instead of `Critical` | diff review @ b86df759 | fixed directly (C1 + P2) | `grep -c '^- repo:' portfolio/aggregate.yml` → 15 before | — |
| W2 disposition ignored the historical appendix | diff review @ b86df759 | fixed directly | portfolio-management en.md:40, :96 | — |
| W3 omitted `task` and `markdownlint` | diff review @ b86df759 | fixed directly | reachy-mini-app tree | — |
| Snapshot lacks `claude-shared:linux-image-appliance-plugin` (C2) | diff review @ 86ba3aa4 | fixed directly (within P2 Render) | `grep -n linux-image-appliance-plugin project/portfolio.yml portfolio/aggregate.yml` | — |
| W5 claimed only claude-shared runs markdownlint | diff review @ 86ba3aa4 | fixed directly | blog `.pre-commit-config.yaml` id markdownlint | — |
| W1 cited §Portfolio scope instead of §Capability inventory | diff review @ b86df759 | fixed directly | en.md:45 | — |
| S1 "(I5)" ambiguous; 4→3 `other` entries unexplained | diff review @ b86df759 | fixed directly | 2026-07-24.md:135 | — |

## Dispatch log
2026-12-12 P1 dispatched to nolte-shared:portfolio-audit (Audit; collector nolte-shared:portfolio-manifest-collector) — report `.audits/portfolio/2026-12-12.md`: 0 Critical, 3 Warning, 2 Suggestion, 5 Info; two collector claims corrected by direct checks (esphome-configs marker on line 7; three-field override records).
2026-12-12 P2 (Render) — snapshot 14 members, historical appendix with reachy-mini-mcp-server, pages regenerated, idempotent, mkdocs --strict rc 0.
2026-12-12 P2 follow-up — C2 fixed within the same Render: missing capability added, 24 capabilities rendered.
