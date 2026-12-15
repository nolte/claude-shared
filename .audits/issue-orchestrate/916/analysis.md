---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "916"
classification: bug
route: direct
status: approved
created: 2026-12-15
authorised_by: 2026-12-15-hashed-lock-followups/plan-approval
---

# Issue Orchestration — Pre-analysis #916

- **Issue**: #916 — test: recognise template-expression programs in the hashed-install guard (nolte, trusted; no comments)
- **Working copy**: group worktree, branch fix/2026-12-15-hashed-lock-followups
- **Requirements**: operator override (group plan approval); decision D2
- **Classification**: bug (confirmed by `authorised_by`)
- **Asserted cause**: verified by the partition survey (`findings_in_text` → `[]` for `{{.PYTHON}} -m pip install -r requirements.txt` and `{{.PIP}} install -r requirements.txt`); re-measured below before the change.

## Work package P1 — predicate for expansion-only programs
- **AC**: a program token that is only `{{…}}`, `${…}` or `$NAME` followed by `-m pip <fetch>` or by `install|download|wheel <fetch>` without `--require-hashes` is a finding; the same with `--require-hashes` is not; existing 49 tests stay green; selected files still 0 findings; mutation: removing the new branch turns the new red tests green-failing.
- **Files**: `tests/test_hashed_install_guard.py`
- **Specialist**: `nolte-engineering:fullstack-developer` (draft-and-return)
- **Guard note for #917 (D1)**: add to the docstring's "Not covered" why Markdown stays out.

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
