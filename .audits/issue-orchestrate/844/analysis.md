---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "844"
classification: docs
secondary-classes: [spec-change]
route: direct
status: approved
created: 2026-12-07
---

# Issue Orchestration — Pre-analysis #844

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #844 — docs(spec): gloss the bold German RFC 2119 keywords that carry no English keyword
- **URL**: <https://github.com/nolte/claude-shared/issues/844>
- **Labels**: documentation
- **Linked items**: follow-up of #841 (merged via #845, 6a5db1b5); two owner comments widen the scope
- **Prior art checked**: `tests/test_spec_gloss_pairs.py` on develop 58bcb77b (docstring "Not covered, tracked in #844"); no open PR references #844
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/844-gloss-keywords; created via `task worktree:add`; ignore check `git check-ignore -q` on this path: ignored=1 (not ignored)
- **Trust**: issue and comments authored by `nolte` (owner) → trusted

## Classification

- **Primary class**: docs
- **Secondary class(es)**: spec-change (one canonical: `spec/project/docs-audience-tracks/en.md:74` uses the non-RFC 2119 keyword `MAY NOT`; and the convention bullet `spec/project/docs-multilingual-authoring/{en,de}.md:54` gains the wider guard statement)
- **Rationale**: the defect is translation form (German spec files), no normative content changes except the `MAY NOT` wording.
- **Asserted cause verified**: issue counts re-measured on develop 58bcb77b (measure.py, code spans + fences excluded via the guard's own helpers): 1,796 unglossed bold German keywords in 53 files (issue: 1,798/54 on the #841 branch — 2 `**DARF**` fewer, fixed by #845); 189 English-bold `**EN** [X]` forms in 4 files (issue comments: 53 + 158; the 4 `**MUST [MUSS]**`-inside-bold occurrences in elicitation-implementation-separation are a fifth shape, 23 brackets); 1× `[MAY NOT]`.

## Scope

- **In scope** — every bold RFC 2119 keyword in `spec/**/de.md` outside code ends up as an allowed pair `**DE [EN]**`:
  1. unglossed bold German modal `**MUSS**` (1,796; established)
  2. English keyword bold, glossed by itself `**MUST** [MUST]` (53) or inverted `**MUST** [MUSS]` / `**MUST [MUSS]**` (136 + 23)
  3. **newly found**: bare English bold keyword without any German modal, `**MUST** das Interview …` — 136 in 9 files (portfolio-inflight-management 64, requirements-elicitation 42, …; bare.py) — same class, not in the issue text
  4. `DARF NICHT [MAY NOT]` + canonical `MAY NOT` → `MUST NOT` in docs-audience-tracks en.md:74 (prohibition by context: "a single page MAY NOT declare both tracks")
  5. guard extension in `tests/test_spec_gloss_pairs.py` refusing shapes 1–4, with synthetic forbidden cases and positive controls; docstring "Not covered" updated; convention bullet en/de:54 names the wider guard
- **Out of scope**: glosses split across a line break, lowercase modals and lowercase `**nicht**` (already listed as not covered; unchanged)

## Route

- **Decision**: direct
- **Rationale**: one outcome (German glosses conform), one PR strand, no roadmap item. Large in count but mechanical for most lines.

## Work packages

### P1 — Guard extension (red first)

- **Problem statement**: the guard sees only `DE [EN]` pairs; shapes 1–4 pass silently.
- **Acceptance criterion**: new predicates refuse `**MUSS**`, `**DARF NICHT**`, `**MUST** [MUST]`, `**MUST** [MUSS]`, `**MUST [MUSS]**`, bare `**MUST** text`, `[MAY NOT]`; each with a synthetic test; code spans/fences stay exempt (positive control); run against develop reports the measured counts (≈2,150) red.
- **Files**: tests/test_spec_gloss_pairs.py
- **Specialist**: none matches a repo-internal guard test (unit-test-generator targets product modules) → **no matching specialised agent — generalist remediation**
- **Depends on**: —

### P2 — Mechanical gloss of en-aligned lines

- **Problem statement**: 1,349 de lines with unglossed keywords line up 1:1 with their en line, and the keyword sequence matches position for position (align.py).
- **Acceptance criterion**: script inserts `[EN]` from the aligned en keyword only where the German modal is an allowed form of it; `**DARF**`/`**DÜRFEN**` never auto-glossed; diff touches only keyword tokens (`git diff --word-diff` shows nothing else).
- **Files**: ~50 `spec/**/de.md`
- **Specialist**: `spec` skill (translation sync) — applied as a deterministic script in this session, since the edit is token-level
- **Depends on**: P1

### P3 — Read-and-rewrite residual

- **Problem statement**: what P2 can't decide: 111 `**DARF**`/`**DÜRFEN**` (≈65 split negations → `**DARF NICHT [MUST NOT]**` rephrased, ≈46 permissions → `**KANN [MAY]**`), 15 mismatched lines, 76 in 14 non-parity files, shapes 2–3 (~350, each read against en), `MAY NOT`.
- **Acceptance criterion**: each rewrite matches the en keyword at that place; guard P1 green on all de.md.
- **Files**: residual de.md + docs-audience-tracks en.md
- **Specialist**: `spec` skill
- **Depends on**: P2

### P4 — Verify

- `task test`, pytest guard, `task lint` (markdownlint), Vale on the touched en.md with CI pin; independent diff review before PR.

## Risks

- Mechanical gloss copying a mistranslated German modal: mitigated, P2 only glosses where the German form is an allowed form of the aligned en keyword; any disagreement drops to P3.
- Token swap inverting a split prohibition (lesson of #845): `DARF` never auto-handled; split-negation guard stays.
- Diff size (~2,150 tokens in ~57 files): review via word-diff + guard, not line reading.

## Operator gates

- 2026-12-07: operator approved scope (incl. the 136 bare English keywords), classification docs/spec-change, decomposition P1–P4, route direct, and the `requirements-elicit` override (issue states a measurable outcome and guard AC).

## Findings

| source | finding | triage | head SHA |
|---|---|---|---|
| diff review (general-purpose, read-only) | F1 `**DARF KEIN(E)**` unglossed, guard blind (4 lines) | fixed: corpus + guard bold-run check | 9d9f280b |
| diff review | F2 modal inside a longer bold run unglossed (9 lines) | fixed: keyword split into own bold pair; guard scans every bold run | 9d9f280b |
| diff review | F3 bullet/docstring overclaim | fixed: corpus now matches; docstring lists hyphen compounds, `__MUSS__`, `KANN [MAY] keine` as not covered | 9d9f280b |
| diff review | F4 `MUST NEVER` / `**DARF NIEMALS**` (2) | fixed: en `MUST NOT … ever`, de `DARF NICHT [MUST NOT] … jemals` | 9d9f280b |
| diff review | F5 word order after merge (5 lines) | fixed: subject moved before the keyword ("gilt: Der Selektor …") | 9d9f280b |
| diff review | F6 stale "DARF-Erweitern-Regel"/"beratende DARF" refs | fixed: KANN | 9d9f280b |
| diff review | F7 causal "also" lost (e2e-test-stability:91) | fixed: "daher gilt: Sie …" | 9d9f280b |
| diff review | F8 double negation / `KANN keine` / compounds / link FP | double negation guarded; rest documented as not covered | 9d9f280b |
| diff review | F9 e2e-test-stability:60 de MUSS vs en imperative (pre-existing) | out of scope → follow-up issue | 9d9f280b |
| diff review | F10 artifact on branch | closeout `git rm` | 9d9f280b |
| re-review | R1 linux:106 subject after NICHT; R2 same order in skill-agent-catalog:119, blog-author:55 (pre-existing); R3 any bracket exempted a bold run | fixed | 5d0d5bd5 |
