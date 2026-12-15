---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "917"
classification: docs
secondary-classes: [security]
route: direct
status: approved
created: 2026-12-15
authorised_by: 2026-12-15-hashed-lock-followups/plan-approval
---

# Issue Orchestration — Pre-analysis #917

- **Issue**: #917 — docs: remove the unhashed install instructions left in spec templates and skill references (author nolte, trusted; no comments)
- **Working copy**: group worktree /home/nolte/repos/.worktrees/claude-shared/hashed-lock-followups (fix/2026-12-15-hashed-lock-followups)
- **Requirements**: operator override (group plan approval 2026-12-15)
- **Classification**: docs (confirmed by `authorised_by`)
- **Asserted cause verified**: confirmed. `grep -rn -E "requirements: docs/requirements\.txt|pip install -r tests/e2e" skills plugins agents spec docs project` → exactly 3 hits: `skills/project-structure-apply/references/operations.md:93`, `skills/project-structure-apply/examples/02-claude-plugin-github-config.md:52`, `spec/project/e2e-test-automation/templates/README.md:43`.
- **Route**: direct; decision D1 of the group artifact.

## Work packages

### P1 — e2e template README
- **AC**: README `## Run` tells the consumer to generate `tests/e2e/requirements.lock.txt` with hashes and install it with `--require-hashes`; no lock shipped; markdownlint + Vale clean.
- **Files**: `spec/project/e2e-test-automation/templates/README.md`
- **Specialist**: `nolte-shared:spec` (skill; template under the spec folder)

### P2 — project-structure-apply references
- **AC**: both lines name `requirements: docs/requirements.lock.txt` and that the lock is generated with hashes from `docs/requirements.txt`; the 3-hit grep returns 0.
- **Files**: `skills/project-structure-apply/references/operations.md`, `skills/project-structure-apply/examples/02-claude-plugin-github-config.md`
- **Specialist**: `nolte-claude-dev:claude-plugin-developer` (agent, draft-and-return)

## Class guard decision (D1)
Markdown stays outside `tests/test_hashed_install_guard.py`; reason recorded in the guard's "Not covered" list by #916's package: code blocks in prose need a second parser, 1 occurrence today, and #918's reviewer check audits consumer repositories.

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
