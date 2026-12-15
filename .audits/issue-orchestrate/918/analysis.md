---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "918"
classification: refactor
route: direct
status: approved
created: 2026-12-15
authorised_by: 2026-12-15-hashed-lock-followups/plan-approval
---

# Issue Orchestration — Pre-analysis #918

- **Issue**: #918 — agents: check the hashed-lock acceptance criteria in project-structure-reviewer (nolte, trusted; no comments)
- **Working copy**: group worktree, branch fix/2026-12-15-hashed-lock-followups
- **Requirements**: operator override (group plan approval); decision D3
- **Classification**: refactor (confirmed by `authorised_by`)
- **Asserted cause verified**: `grep -n 'require-hashes\|lock.txt' agents/project-structure-reviewer.md skills/project-structure-apply/references/operations.md` → 0 hits before the change (partition survey); ACs at `spec/project/project-structure/en.md:166-167`.

## Work package P1 — reviewer checks + scaffold mirror
- **AC**: `agents/project-structure-reviewer.md` Python checks name both ACs (severity Warning); `operations.md` §Python development (line 109) and §Requirements file format (line 110) scaffold/audit the lock pairing and the `--require-hashes` install; agent `description:` unchanged; `python3 scripts/validate_skills.py` green.
- **Files**: `agents/project-structure-reviewer.md`, `skills/project-structure-apply/references/operations.md`
- **Specialist**: `nolte-claude-dev:claude-plugin-developer` (draft-and-return)

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
