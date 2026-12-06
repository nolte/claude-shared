---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "799"
classification: spec-change
secondary-classes: [refactor]
route: direct
status: draft
created: "2026-12-06"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #799 — guard: widen the delegation-target check beyond the three literal forms
- **URL**: <https://github.com/nolte/claude-shared/issues/799>
- **Labels**: enhancement, skills
- **Linked items**: #782 / PR #800 (merged predecessor that introduced the guard); no open PR references #799 (`gh pr list --state all --search "799 in:body"`)
- **Prior art checked**: `tests/test_delegation_targets.py`, `tests/data/harness-builtin-skills.txt`; no spec names the guard (`grep -rln "test_delegation_targets\|harness-builtin" spec skills agents plugins docs` → 0 files); no `project/requirements/` artefact for the topic
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/799-delegation-guard-forms; detect=0; created via `task worktree:add -- chore/799-delegation-guard-forms 799-delegation-guard-forms` off origin/develop 77a8b883; ignore check `git check-ignore -q .audits/issue-orchestrate/799/analysis.md`: ignored=1 (not ignored)
- **Lane**: handed on by `issue-backlog-partition` run 2026-12-06 (`lane: true`, stop at `committed-locally`); develop-health pre-flight green @77a8b883

## Classification

- **Primary class**: spec-change
- **Secondary class(es)**: refactor (guard widening)
- **Rationale**: AC1 needs a new authoring convention in canonical spec text (EN) plus its translation; the guard and corpus fixes follow from it. Operator-confirmed 2026-12-06 ("ok").
- **Asserted cause verified**: confirmed on origin/develop 77a8b883 — `tests/test_delegation_targets.py:15` `NAME` captures the name only (plugin prefix in a non-capturing group, so `nolte-shared:quality-gate` resolves as `quality-gate`); `:20-24` exactly three `FORMS`; `:34` scans `text.splitlines()` per line, so a reference wrapped across a line break never matches.
- **Requirements gate**: operator override recorded 2026-12-06 ("ok" to the proposal) — the issue's five acceptance criteria plus the operator decision of 2026-11-24 (draft the convention, stop for the spec decision, then guard + corpus in the same PR) stand in for a `requirements-elicit` artefact.

### Re-measurement on 77a8b883 (`/tmp/claude-1000/s/708000683995/scratchpad/m799.py`, lines joined across breaks)

| Form | References | Unresolved |
|---|---|---|
| "`<name>` skill" after any word | 326 | 11 |
| "Skill `<name>`" | 35 | 9 |
| `Skill("<name>")` | 0 | 0 |

The 20 unresolved sites, by kind (all established by reading the line):

| Kind | Sites |
|---|---|
| planned (future) | `sast-runner` (spec/project/code-security-audit/en.md:27, de.md:27); `spec-anchor-lint` (spec/project/spec-driven-development/en.md:37, de.md:37); `gdpr-audit` (plugins/nolte-engineering/agents/gdpr-data-protection-reviewer.md:36) |
| deliberately absent / removed | `spec-anchor-lint` (spec/project/spec-driven-development/en.md:66, de.md:66: "not a standalone … skill"); `tech-stack-audit` (spec/portfolio/tech-stack/en.md:150, de.md:150; skills/portfolio-audit/references/operations.md:27); `review` (skills/pull-request-merge/references/pre-merge-review.md:14) |
| third-party | `frontend-design` (en.md:7 "Anthropic's `frontend-design` skill"), `frontend-design` / `frontend-design:frontend-design` (de.md:71 "Skill `…`") in spec/frontend/third-party-audit-skills/ and its bundled copy plugins/nolte-engineering/skills/frontend-audit/references/spec/third-party-audit-skills{,.de}.md |
| plugin name in skill form | `nolte-engineering` (spec/project/capability-maturity-assessment/en.md:16, spec/project/kpi-definition-process/en.md:14) |
| wrong artefact kind (defect) | `lektorat-scanner` is an agent, named "die Skill `lektorat-scanner`" (spec/project/lektorat/de.md:317) |

Builtins: 3 of the 18 names in `tests/data/harness-builtin-skills.txt` are referenced in a widened form; `` `code-review` `` appears 19× backticked, none in a checked form (unchanged by this issue; noted, not an AC).

## Scope

- **In scope**: AC1–AC5 of #799 — the convention (EN canonical + DE), the widened guard (forms, wrapped references, plugin-prefix resolution, the convention's allowlist with staleness), the 20 corpus sites in canonical and translated files, the replay count against `247ae8de^`.
- **Out of scope**: widening the guard's selector beyond `skills/`, `agents/`, `spec/`, `plugins/*/{skills,agents}` (e.g. `docs/`), and making the builtin names reachable in more forms — neither is an AC; filed only if the review shows a reproduced gap.

## Route

- **Decision**: direct
- **Rationale**: one outcome (the guard covers the class and authors have a stated way out), one PR strand, no roadmap item; bounded per operator decision 2026-11-24.

## Work packages

### P1 — Convention for naming a non-shipped skill (spec text, EN + DE) — STOP after draft

- **Problem statement**: there is no stated way to mention a planned, deliberately absent, or third-party skill, so the guard can't tell such a mention from a dead delegation without parsing negation or tense.
- **Proposed convention** (to draft; the variant is the operator's spec decision):
  1. **Third-party skill**: written fully qualified as `<plugin>:<name>` when it comes from a plugin; the guard resolves a prefix that names one of this repository's six plugins against that plugin's `skills/` and accepts any other prefix as third-party. A third-party skill without a plugin (installed via the `skills` CLI) goes into the allowlist below with kind `third-party`.
  2. **Planned or deliberately absent skill**: may be named in the skill form only with an entry in a guard-owned allowlist (`tests/data/unshipped-skill-references.txt`), keyed by (file, name) with an exact count, a kind from the fixed vocabulary `planned | absent | third-party`, and a reason. A `planned` entry whose skill now ships fails (stale), and an entry that matches nothing fails (stale) — spec/project/defect-class-guards/ G4.
  3. **Plugin name**: never written in the skill form ("a `nolte-engineering` skill" → "a skill in `nolte-engineering`").
  4. An agent is never named in the skill form.
  - Rejected alternative: a free-text marker such as "(planned)" next to the name — it is a negation/tense pattern in prose, which AC1 rules out.
- **Acceptance criteria**: `spec/claude/skill-management/en.md` gains a requirement subsection next to the MCP `ServerName:tool_name` rule (en.md:119) with MUST wording and an acceptance criterion; `de.md` carries the translation in sync; `task lint` (Vale, markdownlint, spec sync) is green on both files. **The lane stops here for the operator's spec decision.**
- **Touched files**: spec/claude/skill-management/en.md, spec/claude/skill-management/de.md
- **Specialist**: `nolte-shared:spec` (skill; authors and translates specs)
- **Depends on**: none

### P2 — Widen the guard

- **Problem statement**: the guard matches three literal forms per line and resolves the name without its plugin.
- **Acceptance criteria**:
  - matches "`<name>` skill" after any word, "Skill `<name>`", `Skill("<name>")` and `Skill(skill="<name>")`, each also when wrapped across a line break, reporting the line the reference starts on (AC2);
  - a `<plugin>:<name>` reference whose plugin is one of this repository's plugins (read from each `.claude-plugin/plugin.json` `name`) fails when that plugin doesn't ship the skill (AC3);
  - reads the P1 allowlist; a stale entry, a `planned` entry that now ships, and an unknown kind each fail;
  - plural/compound/genitive exclusions of the current guard keep their tests; each new form, the wrap, the prefix check and each staleness rule have a red-first detector test;
  - the docstring states the predicate and carries #799 next to #782 (G3, G5).
- **Touched files**: tests/test_delegation_targets.py, tests/data/unshipped-skill-references.txt (new)
- **Specialist**: `nolte-engineering:fullstack-developer` (agent; implements code plus tests)
- **Depends on**: P1 decision

### P3 — Bring the corpus under the convention

- **Problem statement**: 20 sites are unresolved under the widened forms.
- **Acceptance criteria**: the full test `test_every_delegation_reference_names_an_existing_skill` is green; planned/absent sites carry allowlist entries with reasons, third-party sites are qualified or listed, the two plugin-name sites are reworded, `spec/project/lektorat/de.md:317` names `lektorat-scanner` as an agent; every changed spec has its EN/DE pair in sync (AC4).
- **Touched files**: the files listed in the site table above
- **Specialist**: spec files → `nolte-shared:spec`; skill/agent reference files (plugins/nolte-engineering/agents/gdpr-data-protection-reviewer.md, skills/portfolio-audit/references/operations.md, skills/pull-request-merge/references/pre-merge-review.md, plugins/nolte-engineering/skills/frontend-audit/references/spec/*) → `nolte-claude-dev:claude-plugin-developer`
- **Depends on**: P1 decision, P2

### P4 — Replay against `247ae8de^`

- **Problem statement**: AC5 asks for proof that the widened guard sees every site that named `review` as a skill.
- **Acceptance criteria**: the widened detector run over the scanned roots of `git archive 247ae8de^` reports every line that names `review` in a checked form; the count (and the old guard's 5 lines in 3 files) is recorded in the PR's Testing section with the command.
- **Touched files**: none (measurement)
- **Specialist**: no matching specialised agent — generalist remediation (a measurement, run by the orchestrator)
- **Depends on**: P2

## Existing installations / upgrade / rollback

| Package | Upgraded state | Update health gate | What a rollback restores and what it can't | Proving check |
|---|---|---|---|---|
| P1 | spec text gains a rule | health gate: none (Claude plugin); state surfaces read: none — spec prose | restores prior text | — |
| P2–P4 | — | — | — | P2: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (repo-internal test); P3: not applicable — same (prose rewording, no skill/agent `name:` changes); P4: not applicable — measurement |

## Dependency ordering

P1 → **operator spec decision** → P2 → P3 → P4

## Risks

- The (file, name) allowlist could become an escape hatch for a real dead delegation. Mitigation: fixed kind vocabulary, reason per entry, exact counts, staleness fails, `planned`-now-ships fails.
- Joining wrapped lines could create false matches across paragraph or table boundaries. Mitigation: join only single line breaks inside a paragraph (not blank lines, not fence boundaries); detector test for a paragraph break.
- Third-party prefix acceptance lets a typo in a third-party plugin name pass. Accepted: the repository can't know foreign plugins; recorded in the convention.
- No security-sensitive path is touched.

## Open questions

- Q1 (at the P1 stop): accept the convention variant above (qualified third-party + guard-owned allowlist for planned/absent), or name planned/absent skills outside the skill form only (no allowlist)?

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| `spec/claude/skill-management/de.md` lacks the EN sections `### Tag vocabulary` and `### Source location (\`claude-shared\` repository)` (pre-existing translation drift; EN 21 headings / 81 requirement bullets vs DE 19 / 78 on origin/develop) | P1 specialist (spec drift check) | open — operator decision: fix in lane or file | `git show origin/develop:spec/claude/skill-management/{en,de}.md`, heading diff | — |

## Dispatch log

2026-12-06 P1 dispatched to nolte-shared:spec (skill) — new subsection `### Naming a skill in prose` / `### Einen Skill im Fließtext nennen` + one acceptance criterion each, EN+DE (+9 lines each, uncommitted); Vale 0/0/0 on en.md, markdownlint and pre-commit hooks green, guard 4 passed. STOP for the operator's spec decision.
