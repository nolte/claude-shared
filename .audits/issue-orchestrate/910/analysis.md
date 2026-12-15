---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "910"
classification: spec-change
secondary-classes: [security]
route: direct
status: approved
created: 2026-12-15
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #910 — spec: install the consumer Taskfile template's venv from a hashed lock
- **URL**: https://github.com/nolte/claude-shared/issues/910
- **Labels**: none
- **Linked items**: follow-up of #908 (closed by #912, 42a7cfe5); sibling #911 (closed by #914, 72ff2f49); no open PR references #910
- **Prior art checked**: `project/requirements/` (no artefact), open PRs (none), `tests/test_hashed_install_guard.py` on origin/develop 72ff2f49
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/910-hashed-template-venv; created via `task worktree:add` (branch `docs/910-hashed-template-venv`); ignore check on this path: not ignored
- **Trust**: issue author `nolte` (repository owner), no comments
- **Requirements gate**: operator override (2026-12-15): the issue checklist plus the gate decisions below are the requirement

## Classification

- **Primary class**: spec-change (confirmed by operator 2026-12-15)
- **Secondary class(es)**: security
- **Rationale**: consumers adapt `spec/project/taskfile/templates/` and the `project-structure` rule, so the unhashed bootstrap ships through the spec corpus
- **Asserted cause verified**: confirmed. The guard's own predicate (`findings_in_text` from origin/develop `tests/test_hashed_install_guard.py`) over the 2 tracked `spec/**/templates/*.yml` files reports exactly 4 hits, `spec/project/taskfile/templates/Taskfile.yml:116`–`119`; `templates/ci.yml`: 0 hits (it runs `task --yes install`, ci.yml:113). `spec/project/project-structure/en.md:112` / `de.md:112` name `pip install -r requirements.txt`. `git grep require-hashes -- spec` returns nothing.
- **Existing rule it conflicts with**: `spec/project/continuous-integration/en.md:69` MUST resolve dependencies from a committed lock file; the template's CI resolves through `task install` from unlocked `requirements*.txt`.

## Scope

- **In scope**: wording in `project-structure` §Python development and §Requirements file format (en + de), alignment of `taskfile/templates/Taskfile.yml` (ci.yml has 0 hits, stays), the template end-to-end re-run and its record in `spec/project/taskfile/` (en + de), guard selector extension to tracked `spec/**/templates/*.{yml,yaml}`.
- **Out of scope**: `spec/project/e2e-test-automation/templates/README.md:43` (`pip install -r tests/e2e/requirements.txt`, Markdown, a separate test-suite install path, no lock shipped for it); recorded as sweep remainder in the PR.

## Route

- **Decision**: direct
- **Rationale**: one outcome (consumer bootstrap verified by hash), one PR strand, no roadmap item

## Work packages

### P1 — Spec wording (project-structure, taskfile)

- **Problem statement**: the specs name the unhashed install form; no rule requires a hashed lock for the venv bootstrap.
- **Acceptance criteria**: `project-structure` §Python development states (D1) that the install target installs each set from a committed hashed lock with `--require-hashes`, without an unhashed pip self-upgrade, with a matching AC; §Requirements file format covers the lock (generated from the `.txt` input with `--generate-hashes`, committed, header carrying `--output-file=` so Renovate can refresh it); `taskfile` AC/template list and the end-to-end observation record match; en and de in sync (de keyword glosses per corpus convention); `task lint` clean incl. Vale 3.30 on the touched files.
- **Touched files**: `spec/project/project-structure/{en,de}.md`, `spec/project/taskfile/{en,de}.md`
- **Specialist**: `nolte-shared:spec` (skill)
- **Depends on**: none

### P2 — Template alignment and end-to-end re-run

- **Problem statement**: `templates/Taskfile.yml` `install` runs 4 unhashed pip commands.
- **Acceptance criteria**: guard predicate over the template returns 0; `install` reads `requirements.lock.txt`, `requirements-dev.lock.txt`, `docs/requirements.lock.txt` with `--require-hashes --only-binary :all:`, no pip upgrade; the template is run end to end in a scratch project (setup, lint, test, docs, check) with Task 3.52.0 and the observation recorded in `spec/project/taskfile/`.
- **Touched files**: `spec/project/taskfile/templates/Taskfile.yml`
- **Specialist**: `nolte-shared:spec` (template ships inside the spec folder); e2e run by the orchestrator (measurement, no edit)
- **Depends on**: P1 (D1 wording)

### P3 — Class guard selector

- **Problem statement**: `tests/test_hashed_install_guard.py` selects only `Taskfile.yml` and `.github/`, so the template class is unguarded.
- **Acceptance criteria**: selector adds tracked `spec/**/templates/*.{yml,yaml}` via `git ls-files`; selector test asserts the template is reached; mutation: restoring one pre-change template line turns the test red; full `pytest tests` green.
- **Touched files**: `tests/test_hashed_install_guard.py`
- **Specialist**: `nolte-engineering:fullstack-developer` (agent; draft-and-return, background agents can't write the worktree) — orchestrator applies and verifies
- **Depends on**: P2 (guard would be red before)

## Existing installations / upgrade / rollback

- health gate: none (Claude plugin / spec corpus). State surfaces: none read at runtime; consumers re-adapt the template on their next scaffold. Rollback = revert the squash commit.

## Risks

- Consumers adapting the template need lock files the template can't ship; the desc must name the generation command.
- `--only-binary :all:` fails for a dependency without wheels; stated as SHOULD with reason, template uses it.

## Open questions

- none beyond the gate decisions D1–D3

## Findings

| # | Source | Severity | Finding | Disposition | Reviewed head |
| --- | --- | --- | --- | --- | --- |
| W1 | review agent | Warning | Renovate header rationale depends on an enabled pip-compile manager | fixed 6db3f723 (rationale + SHOULD) | f586ce81 |
| W2 | review agent | Warning | guard misses a template-expression program (`{{.PYTHON}} -m pip`, `{{.PIP}} install`) | deferred: class-sweep remainder, follow-up | f586ce81 |
| W3 | review agent | Warning | e2e-test-automation/templates/README.md:43 and project-structure-apply `requirements: docs/requirements.txt` still instruct unhashed installs | deferred: class-sweep remainder, follow-up | f586ce81 |
| S1–S3, S5, S6 | review agent | Suggestion | pip-compile form, platform pinning, uv equivalence, scope, punctuation | fixed 6db3f723 | f586ce81 |
| S4 | review agent | Suggestion | project-structure-reviewer doesn't check the two new ACs | deferred: follow-up | f586ce81 |
| S-a..S-c | review agent (delta) | Suggestion | scope sentence, pip-compile has no --python-version, uv venv sentence | fixed ced8cdc5 | 6db3f723 |
