---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "881"
classification: spec-change
secondary-classes: [docs]
route: direct
status: draft
created: 2026-12-12
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #881 — spec-readiness: resolve the 2026-Q4 audit findings
- **URL**: <https://github.com/nolte/claude-shared/issues/881>
- **Labels**: none
- **Linked items**: #677 (quarterly reminder, closed), PR #884 (record `.audits/spec-readiness/2026-Q4.md`, merged f4681e4c), precedent #469 → PR #483 (Q3 triangulation pass), #728 (blocks C-C1–C-C4)
- **Prior art checked**: `gh pr list --search 881 --state all` → only #884 (the record), no open PR; no feature or roadmap item addresses the findings.
- **Working copy**: `/home/nolte/repos/.worktrees/claude-shared/881-spec-readiness` (branch `docs/881-spec-readiness-2026-q4` off origin/develop 7b22772f); detect=0; created via `task worktree:add`; `git check-ignore -q .audits/issue-orchestrate/881/analysis.md` → ignored=1
- **Requirements gate**: no artifact under `project/requirements/`; **operator override** recorded 2026-12-12 (the issue and the audit record name every finding with file:line and the acceptance criteria).
- **Trust**: issue author `nolte` = repository owner → trusted.

## Classification

- **Primary class**: spec-change (operator-confirmed 2026-12-12, boundary question)
- **Secondary class(es)**: docs
- **Rationale**: every change is a normative edit under `spec/` (EN canonical + DE translation) plus the audit record's status.
- **Asserted cause verified**: confirmed on develop 7b22772f —
  - A-C1: `grep -rn "spec/project/test-pyramid/" spec` → only `spec/portfolio/verification-policy/{en,de}.md:36`.
  - A-C2: `spec/portfolio/tech-stack/en.md:113` (inherit only `active`/`experimental`) vs `:127` (a `deprecated` entry stays inherited).
  - D-C3: `spec/project/spec-driven-development/en.md:41` routes to a "workflow-health finding"; `:46` routes the same class to `spec-drift-audit`.
  - D-C4: `spec/project/project-structure/en.md:73` cites "§language parity"; heading is `### i18n and parity` (`spec/project/mkdocs-structure/en.md:143`).
  - C-C5: `spec/project/github-actions-best-practices/en.md:87` (MUST: branch/PR identity) vs AC `:157` (allows a resource-named group) vs OQ `:196`.
  - Triangulation Criticals and Warnings: **unestablished** individually; the record's reviewer citations are input, re-checked per package before each edit.

## Scope

- **In scope**:
  - Every Critical of the record except C-C1–C-C4: resolved, or recorded as accepted with a reason.
  - Every Warning ID (A-W1–W12, B-W1–W18, C-W1–W23, D-W1–W10): fixed, or deferred with a reason in the record.
  - Record `status` and a `## Resolution` section in `.audits/spec-readiness/2026-Q4.md`.
- **Out of scope**: C-C1–C-C4 (wait on #728, accepted open in the record); Suggestions and Info (record: "addressed at the next edit of each spec"); any skill/agent change.

## Route

- **Decision**: direct
- **Rationale**: one outcome (the Q4 record's findings resolved), one PR strand (spec text + record), no roadmap item; the Q3 equivalent (#469) landed as one PR (#483).

## Work packages

### P1 — Mechanical and contradiction Criticals

- **Problem statement**: A-C1, A-C2, D-C3, D-C4 (ghost references, self-contradiction) and C-C5 (MUST vs AC vs OQ on concurrency groups).
- **Fix direction**: A-C1 → `spec/project/test-pyramid-foundation/`; A-C2 → make `:113` cover `deprecated` until override (aligning with `:127`/`:154`); D-C3 → route the unanchored change to `spec-drift-audit` as `:44/:46` do; D-C4 → `§i18n and parity`; C-C5 → amend §F's MUST to allow a group naming the contended resource where that resource is repository-global, and close the OQ (the AC already states this).
- **Acceptance criteria**: each line re-read shows no ghost and no contradicting MUST; DE mirrors EN; `pytest tests/test_spec_translation_parity.py` green.
- **Touched files**: `spec/portfolio/{verification-policy,tech-stack}/`, `spec/project/{spec-driven-development,project-structure,github-actions-best-practices}/` (en+de)
- **Specialist**: `nolte-shared:spec` (skill, in-session: EN-canonical edit + DE sync)
- **Depends on**: none

### P2 — Triangulation Criticals (research pass)

- **Problem statement**: A-C3, B-C1, B-C2, B-C3, C-C6, C-C7, C-C8, C-C9, D-C1, D-C2 rest on fewer than three independent sources per `spec/claude/research-triangulate/`.
- **Fix direction**: per Q3 precedent #483 — triangulate each assertion to ≥3 independent sources (retrieval date 2026-12-12), add/extend the spec's Sources/References section, correct any assertion the sources refute; where no third source exists, record an explicit accepted-with-reason line in the record (or downgrade the MUST). C-C9 (sister-repo paths in `nolte/blog`) is verified against the sister repo via `gh api`, not web sources.
- **Acceptance criteria**: every listed assertion carries ≥3 independent sources in the spec, or is corrected, or is accepted with a reason in the record; DE mirrors EN.
- **Touched files**: `spec/frontend/webview-ui-optimization/`, `spec/project/{dockerfile-best-practices,github-actions-best-practices,github-issue-templates,error-tracking,post-writing-style,workflow-health,pull-request-workflow}/` (en+de)
- **Specialist**: no matching specialised agent — generalist remediation (`general-purpose` agents with web search draft the source lists, read-only; edits applied via `nolte-shared:spec`). Portfolio gap: no research-triangulation specialist exists although `spec/claude/research-triangulate/` defines the method.
- **Depends on**: none (independent of P1; P1 and P2 both touch `github-actions-best-practices` → applied sequentially)

### P3 — Warnings: fix the single-sentence ones

- **Problem statement**: Warnings resolvable by aligning text to the spec's own binding rule, without a new design decision.
- **Candidates** (re-checked before edit; any that turns out to need a decision moves to P4): A-W1, A-W3, A-W4, A-W5, A-W7, A-W9, A-W10, B-W2, B-W3, B-W6, C-W2, C-W9, C-W11, C-W22, C-W23, D-W2, D-W3, D-W4, D-W7, D-W8, D-W9.
- **Acceptance criteria**: each fixed Warning's line re-read shows the contradiction gone; DE mirrors EN.
- **Specialist**: `nolte-shared:spec`
- **Depends on**: P1 (shared files)

### P4 — Warnings: defer with a reason

- **Problem statement**: Warnings that need a design decision or a per-spec rewrite.
- **Candidates**: decision-bearing A-W2, A-W6, A-W8, A-W11, B-W1, B-W4, B-W5, B-W7 (#470 class), C-W1, C-W3, C-W4, C-W5, C-W6/W7, C-W8, C-W10, D-W1, D-W5, D-W6; requirement→AC coverage gaps A-W12, B-W8–W18, C-W12–W21, D-W10 (recurring since Q3, one per spec).
- **Fix direction**: one deferral reason per Warning in the record; the coverage-gap class and the decision-bearing set get one follow-up issue each so the deferral isn't silent.
- **Acceptance criteria**: every Warning ID appears in the record's Resolution table as fixed (with commit) or deferred (with reason and follow-up issue).
- **Specialist**: no matching specialised agent — generalist remediation (record edit)
- **Depends on**: P2, P3

### P5 — Record status

- **Problem statement**: `.audits/spec-readiness/2026-Q4.md` `status: open`.
- **Acceptance criteria**: frontmatter `status: resolved` (C-C1–C-C4 accepted open per #728) plus a `## Resolution` section listing each Critical's outcome.
- **Specialist**: generalist (record edit)
- **Depends on**: P1–P4

## Existing installations / upgrade / rollback

not applicable — the change touches only specification text and an audit record; no skill, agent, schema, checkpoint, or invocation name changes (Claude plugin; spec corpus ships inside the payload as reference text only).

## Dependency ordering

P1 → P3 → P4 → P5; P2 in parallel with P1/P3 (research drafts), applied after P1 for the shared `github-actions-best-practices` file.

## Risks

- **Research correcting an assertion that skills rely on** (e.g. Sentry `dataCollection`, GITHUB_TOKEN cascade): a corrected spec MUST could contradict a shipped skill → corpus-grep each corrected claim across `skills/`, `agents/`, `plugins/`; a contradiction found becomes a plan deviation (asked), not a silent edit.
- **Vale on DE/EN prose** (CI vale 3.30 ≠ local 3.15.2): run vale 3.30 locally on changed files before push.
- **Large diff**: ~25 specs × 2 languages; commits per package keep the review tractable.
- No security-sensitive path touched.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|

## Dispatch log
| W: manifest-only index sentence contradicts dockerfile-audit-scanner hard fail | diff review @ 28a402d3 | fixed directly (sentence removed); scanner exemption for manifest-only GHCR builds filed as comment on #892 | spec dockerfile-best-practices :41 vs scanner :123 | #892 |
| W: portfolio-audit operations.md misses A-W9 Warnings | diff review @ 28a402d3 | fixed directly | operations.md:29 | — |
| W: blog-author annex still "future-self" | diff review @ 28a402d3 | fixed directly | blog-author en:230/de:226 | — |
| W: release-automation sources diverged from workflow-health | diff review @ 28a402d3 | fixed directly (same three-origin set, date 2026-12-12) | release-automation :178-180 | — |
| S: GHA exceptions sentence said "two or more" | diff review @ 28a402d3 | fixed directly | GHA :169 | — |
| S: spec-drift-audit AC lost documented-exception escape | diff review @ 28a402d3 | fixed directly (restored) | spec-drift-audit :62 | — |
| Corrected claims restated in shipped artefacts (GHCR, tech-stack inheritance) | verification pass | fixed directly (dockerfile-audit SKILL.md, gen_portfolio.py, tech-stack-capture, tech-stack-drift-reviewer) | corpus grep | — |
