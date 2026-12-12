---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "882"
classification: bug
secondary-classes: [docs]
route: direct
status: approved
created: 2026-12-12
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #882 — docs: fix the separator in the generated portfolio inventory
- **URL**: <https://github.com/nolte/claude-shared/issues/882>
- **Labels**: none
- **Linked items**: origin `.audits/docs-freshness/2026-Q4.md` S1 (#677, #884); no PR references #882 (`gh pr list --state all --search "882 in:body"` → 0 open with that fix)
- **Prior art checked**: `spec/project/mermaid-diagrams/`, `spec/project/docs-freshness/`, `skills/mermaid-diagrams-apply/`, `agents/mermaid-diagram-reviewer.md`, `agents/docs-freshness-checker.md`, `scripts/docs/gen_portfolio.py`
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/882-diagram-source-separator; created via `task --yes worktree:add` (the #880 SHA pin needed a one-time trust); ignore check: not ignored
- **Observation run**: F-19 acceptance-1 (count operator questions before the PR; expected exactly one)

## Classification

- **Primary class**: bug
- **Secondary class(es)**: docs
- **Rationale**: the docs-freshness checker extracts a derived-diagram source with a separator no producer emits, so its drift check can't read the canonical marker; the S1 finding is that defect's output.
- **Asserted cause verified**: refuted. The issue says the generator writes the wrong form; the canonical spec writes `derived—<path>` with no spaces (`spec/project/mermaid-diagrams/en.md:65`, `spec/project/docs-freshness/en.md:39`, since #45/#112 per `git log -S`), and the generator (`scripts/docs/gen_portfolio.py:302,442`), `skills/mermaid-diagrams-apply/SKILL.md:127,143`, and `agents/mermaid-diagram-reviewer.md:95,96,136,138` follow it. The divergent copies are `agents/docs-freshness-checker.md:65,283,284,288` (parser literal `derived —`, "em-dash plus space"), the DE translations `spec/project/mermaid-diagrams/de.md:64,65` and `spec/project/docs-freshness/de.md:39`, and six hand-written markers in `docs/{en,de}/{index,guides/development-lifecycle,project/index}.md` (measured: `git ls-files '*.md' '*.py' | xargs grep -nE "(derived|user-described) +— *|(derived|user-described)— +"` → 13 hits outside `.audits/`; the first count of 12 at the gate was a miscount, corrected by the guard's positive control).

## Scope

- **In scope**: align every producer, consumer, translation, and marker on the canonical unspaced separator; a guard refusing the spaced form; correct the S1 record.
- **Out of scope**: the generator (already correct); changing the canonical form itself (a spec change with no evidence it's wanted).

## Route

- **Decision**: direct
- **Rationale**: one outcome (one separator everywhere), one PR strand, no roadmap item.

## Work packages

### P1 — docs-freshness-checker parses the canonical marker

- **Problem statement**: the agent documents and parses `derived —`; canonical markers never match, so derived-source drift goes unchecked.
- **Acceptance criteria**: the agent's marker shapes read `user-described—<summary>` / `derived—<path>`; extraction takes everything after the em-dash with surrounding whitespace trimmed, so a legacy spaced marker still parses.
- **Touched files / artifacts**: `agents/docs-freshness-checker.md:65,283,284,288`
- **Specialist**: `nolte-claude-dev:claude-plugin-developer` (agent)
- **Depends on**: none

### P2 — DE translations mirror the canonical token

- **Problem statement**: a machine-read literal was typeset as German prose.
- **Acceptance criteria**: `spec/project/mermaid-diagrams/de.md:64,65` and `spec/project/docs-freshness/de.md:39` carry the canonical token verbatim; parity tests pass.
- **Touched files / artifacts**: those two files
- **Specialist**: `nolte-shared:spec` (skill, update operation)
- **Depends on**: none

### P3 — hand-written markers in the docs

- **Problem statement**: six `user-described —` markers (spaced) don't match the reviewer's declared shape.
- **Acceptance criteria**: all six use `user-described—`; `mkdocs build --strict` unchanged (comments don't render).
- **Touched files / artifacts**: `docs/{en,de}/index.md:23`, `docs/{en,de}/guides/development-lifecycle.md:21`, `docs/{en,de}/project/index.md:21`
- **Specialist**: `nolte-shared:mermaid-diagrams-apply` (skill, `fix-marker`)
- **Depends on**: none

### P4 — class guard

- **Problem statement**: nothing refuses a spaced separator, so the drift recurs (it already did across three artefacts).
- **Acceptance criteria**: a test over tracked `*.md`/`*.py` (excluding `.audits/`) fails on `(derived|user-described)` followed by a spaced em-dash and passes on the canonical form; positive control on the pre-fix tree c3b7a3d5 reproduces the 13 hits.
- **Touched files / artifacts**: `tests/test_diagram_source_marker_guard.py`
- **Specialist**: `nolte-engineering:unit-test-generator`
- **Depends on**: P1–P3

### P5 — correct the S1 record and the issue

- **Problem statement**: S1 named the generator; the measurement refutes it.
- **Acceptance criteria**: `.audits/docs-freshness/2026-Q4.md` S1 carries the correction; #882 gets a comment with the refuted cause.
- **Touched files / artifacts**: `.audits/docs-freshness/2026-Q4.md`
- **Specialist**: no matching specialised agent — generalist remediation (record annotation)
- **Depends on**: P1–P4

## Existing installations / upgrade / rollback

health gate: none (Claude plugin). State surfaces: the agent's marker parsing only; legacy spaced markers in consumer repos still parse (P1 trims whitespace), so no consumer breaks.

## Dependency ordering

P1, P2, P3 independent → P4 → P5.

## Risks

- Consumer repos with spaced markers: still parsed by P1; only this repo's guard refuses them.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| P4 AC still said 12 hits on `origin/develop` | diff review @426c0f34 (Warning) | fixed: 13 on c3b7a3d5 | guard positive control | — |
| Guard anchor misses the `\| derived —` prose form | diff review @426c0f34 (Suggestion) | fixed: anchor accepts `\|`, positive control added | `skills/mermaid-diagrams-apply/SKILL.md:179` shape | — |
| Guard lacks a "Not covered" note | diff review @426c0f34 (Suggestion) | fixed | `tests/test_lock_file_header_guard.py` convention | — |
| S1 record's first sentence still states the refuted form | diff review @426c0f34 (Info) | fixed: struck through | `.audits/docs-freshness/2026-Q4.md:37` | — |

## Dispatch log

| Package | Specialist | Result |
|---|---|---|
| P1 | `nolte-claude-dev:claude-plugin-developer` (draft-and-return) | 4 replacements applied; premise confirmed (no authoritative spaced form); its line-288 wording reworded so it doesn't quote the spaced marker |
| P2 | `nolte-shared:spec` (update) | `mermaid-diagrams/de.md:64,65` (incl. both examples), `docs-freshness/de.md:39`; parity + gloss tests 346 passed |
| P3 | `nolte-shared:mermaid-diagrams-apply` (fix-marker) | six markers, EN and DE symmetric |
| P4 | `nolte-engineering:unit-test-generator` (draft-and-return) | `tests/test_diagram_source_marker_guard.py`: 19 passed; pre-fix tree c3b7a3d5 → 1 failed listing the 13 lines |
| P5 | generalist | S1 record corrected; issue comment at closeout |
