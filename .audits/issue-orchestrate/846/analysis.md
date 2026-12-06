# Pre-analysis: #846

- Issue: https://github.com/nolte/claude-shared/issues/846 (author nolte, trusted; 0 comments)
- Worktree: /home/nolte/repos/.worktrees/claude-shared/846-multi-plugin-statements, branch docs/846-multi-plugin-statements off origin/develop 6a5db1b5 (`task worktree:add`)
- Classification: docs (primary). Rationale: stale factual statements and keyword misuse in spec/docs prose; no code behaviour. Secondary: spec-change (EN canonicals touched).
- Requirements gate: operator override (2026-12-06); the issue is a measured location list.
- Route: implement directly (one outcome, one PR strand, no roadmap item).

## Scope (operator decision 2026-12-06: issue + corpus sweep, fixed-vocabulary guard)

Every issue location re-measured on develop 6a5db1b5 (Python grep, all hit; established). Corpus sweep over `git ls-files spec docs skills agents plugins README.md CLAUDE.md` added: generic `/nolte-shared:<skill>` in docs/{en,de}/ usage, glossary, project-structure, troubleshooting, index; `spec/claude/research-triangulate/{en,de}.md:6,8`; `spec/project/test-tier-contract/{en,de}.md:147` ("single Claude Code plugin").

Out of scope (true statements): specs assigning a named skill to `nolte-shared` (portfolio-audit, portfolio-inflight-triage, blog-author live in root `skills/`, verified with `ls`); plugin-scoping AC:71 (nolte-shared not split by phase); `/nolte-shared:<name>` in docs/{en,de}/project/index.md:15 (names nolte-shared's supporting skills).

## Work packages

| id | problem | files | AC | specialist | deps |
|---|---|---|---|---|---|
| P1 | single-plugin statements in specs | spec/claude/{plugin-scoping,skills-agents-sweep,skill-vs-agent,research-triangulate}/{en,de}.md, spec/project/test-tier-contract/{en,de}.md | statements match six-plugin layout; parity guard green; Vale 3.30 clean | skill: nolte-shared:spec | – |
| P2 | keyword misuse / DE grammar | spec/project/{behavior-driven-development,mission,lektorat,pull-request-workflow}/, spec/claude/{skill-vs-agent,agent-review,skill-review}/ | each EN keyword says what the sentence means; DE grammatical; gloss guard green | skill: nolte-shared:spec | – |
| P3 | single-plugin statements in docs | docs/{en,de}/ installation, architecture, interfaces, usage, glossary, project-structure, troubleshooting, index | generic form `/<plugin>:<skill>`; Vale clean; mkdocs build | no matching specialised agent for a factual correction (audience-doc-author targets audience-tailored drafting) — generalist remediation | – |
| P4 | guard | tests/test_multi_plugin_statements.py | fixed phrases refused in spec/ and docs/; red on 6a5db1b5 (19 hits), green on branch | subagent_type: nolte-engineering:fullstack-developer (draft-and-return) | P1, P3 |

## Findings

| source | head | finding | triage |
|---|---|---|---|
