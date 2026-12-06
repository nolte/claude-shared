---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "829"
classification: docs
secondary-classes: []
route: direct
status: approved
created: 2026-12-06
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #829 — docs(spec): the German skill-management spec misses two canonical sections
- **URL**: <https://github.com/nolte/claude-shared/issues/829>
- **Labels**: documentation
- **Linked items**: none (filed during #799 → PR #837)
- **Prior art checked**: no open PR references #829 (`gh pr list --search 829`); no feature/roadmap item
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/829-skill-management-de-sync; detect=0; created via `task worktree:add`; ignore check: ignored=1 (not ignored)

## Classification

- **Primary class**: docs
- **Rationale**: Translation drift of a spec file; the canonical EN text stays unchanged.
- **Asserted cause verified**: confirmed with adjusted numbers — on origin/develop 533ff29c EN has 22 headings / 84 `- **` bullets, DE 20 / 81 (issue measured 21/81 vs 19/78 on 77a8b883). Missing in DE: `### Tag vocabulary` (en.md:56–83, 2 bullets + starter list), heading `### Source location` (its 2 bullets sit under Frontmatter in de.md:54–55), vague-names bullet (en.md:54), and „(`>`)“ in §Naming a skill in prose (en.md:152 vs de.md:120). AC count equal (30/30).

## Requirements gate

Operator override 2026-12-06: no requirements-elicit run; the target state „de.md mirrors en.md“ is measurable (heading/bullet/AC counts, backtick-identifier set).

## Scope

- **In scope**: points 1–4 above in `spec/claude/skill-management/de.md`.
- **Out of scope**: EN §Source location is stale since the six-plugin split (skills also live under `plugins/*/skills/`); spec-change, separate issue.

## Route

- **Decision**: direct — one file, one PR strand, no roadmap item.

## Work packages

### P1 — DE translation sync

- **Problem statement**: de.md lacks three canonical requirements and one heading.
- **Acceptance criteria**: headings 22 = 22 in the same order; `- **` bullets 84 = 84 with equal per-section counts; `- [ ]` 30 = 30; backtick-identifier diff EN↔DE only shows intentionally translated patterns; `task lint` green.
- **Touched files / artifacts**: spec/claude/skill-management/de.md
- **Specialist**: nolte-shared:spec (translate/update)
- **Depends on**: none

## Existing installations / upgrade / rollback

health gate: none (Claude plugin); no state surface touched — spec prose only.

## Findings

| Source | Head SHA | Finding | Triage |
|---|---|---|---|
