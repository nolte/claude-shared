---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "840, 841, 842"
classification: docs
secondary-classes: [spec-change]
route: direct
status: approved
created: 2026-12-06
---

# Issue Orchestration — Pre-analysis (bundle)

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issues**: #840 bullet-count drift, #841 German RFC 2119 gloss, #842 source location for six plugins (all authored by the operator, trusted)
- **Linked items**: follow-ups of #829 / PR #843 (26c51c1d)
- **Prior art checked**: no open PR (`gh pr list --state open` empty); no requirement artifact
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/840-841-842-spec-translation; detect=0; `task worktree:add`; ignore check ignored=1
- **Bundle admission**: thematic coupling (translation consistency of the spec corpus) and shared touch surface (`spec/claude/{skill,agent}-management/de.md`); operator asked for one PR

## Classification

- **Primary class**: docs; secondary spec-change (#842 rewrites a canonical rule).
- **Asserted causes verified** (origin/develop 26c51c1d):
  - #840: of 19 pairs, 18 have equal top-level and nested list-item counts per section; only bold formatting differs in Goals/Non-Goals. One real gap: `spec/claude/agent-management/de.md` §Struktur lacks the reserved-words bullet (`en.md:31`).
  - #841: glossed pairs in `spec/**/de.md`: `DARF [MAY]` 107, `DÜRFEN [MAY]` 11, and semantically wrong pairs `MUSS NICHT [MUST NOT]` 115 (16 files), `DARF [MUST]` 1, `DARF [MUST NOT]` 3, `DÜRFEN [MUST NOT]` 2, `NICHT [MUST NOT]` 8 (grep -rhoE over de.md). About 1,400 unglossed bold keywords exist (`**MUSS**` 1,037); out of scope by operator decision → new issue.
  - #842: `skill-management/en.md` lines 6, 10, 86–87, 90, 93–94, 97, AC 187–189 assume the single `nolte-shared` plugin; `agent-management/en.md` 143, 173 the same for agents. Measured: 38 skills / 47 agents under `plugins/*/`.

## Requirements gate

Operator override 2026-12-06: no requirements-elicit run; scope decided at the acquire gate (#841 MAY + wrong pairs + guard; #842 both specs; #840 gap + guard on all list items).

## Scope

- **In scope**: P1–P4 below.
- **Out of scope**: glossing the ~1,400 unglossed bold keywords (new issue).

## Route

- **Decision**: direct — one PR strand, no roadmap item.

## Work packages

### P1 — #840 agent-management gap
- **Acceptance criteria**: every section of every en/de pair has equal top-level and nested list-item counts.
- **Files**: spec/claude/agent-management/de.md
- **Specialist**: nolte-shared:spec
- **Depends on**: none

### P2 — #841 gloss consistency
- **Acceptance criteria**: no `DARF/DÜRFEN [MAY]`; no glossed pair whose German modal contradicts the English keyword; convention for allowed pairs stated in spec/project/docs-multilingual-authoring/ (EN+DE).
- **Files**: spec/**/de.md, spec/project/docs-multilingual-authoring/{en,de}.md
- **Specialist**: nolte-shared:spec
- **Depends on**: P1

### P3 — #842 source location per owning plugin
- **Acceptance criteria**: skill-management and agent-management (EN+DE) name the owning plugin's path (`skills/`/`agents/` for nolte-shared, `plugins/<plugin>/…` otherwise) in every restatement incl. AC; parity guard green.
- **Files**: spec/claude/{skill,agent}-management/{en,de}.md
- **Specialist**: nolte-shared:spec
- **Depends on**: P2

### P4 — guards
- **Acceptance criteria**: parity guard also compares top-level and nested list-item counts per section; new gloss guard allows only matching German-modal/English-keyword pairs; both red on 26c51c1d, green on the branch.
- **Files**: tests/test_spec_translation_parity.py, tests/test_spec_gloss_pairs.py
- **Specialist**: nolte-engineering:fullstack-developer (draft-and-return)
- **Depends on**: P1–P3

## Existing installations / upgrade / rollback

health gate: none (Claude plugin); spec prose and tests only.

## Findings

| Source | Head SHA | Finding | Triage |
|---|---|---|---|
