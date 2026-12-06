# Issue Orchestration — Pre-analysis

## Issue metadata

- Issue: #828 — fix(scripts): the feature slug-rename gate passes silently on non-ASCII paths
- Author: nolte (repository owner, trusted)
- Labels: bug
- Worktree: /home/nolte/repos/.worktrees/claude-shared/828-slug-rename-gate-non-ascii, branch fix/828-slug-rename-gate-non-ascii off origin/develop df7feb11 (`task worktree:add`)
- Requirements gate: operator override (2026-12-06) — bounded, reproduced bug with cause, reproduction and expected behaviour stated in the issue.

## Classification

- Primary: bug — a validation gate silently passes a case it must refuse.
- Secondary: none.

## Scope

- In: `scripts/validate_features.py` `check_slug_rename_gate()` reads the staged rename list NUL-separated (`git diff -z --cached --name-status -M`), so a non-ASCII old path resolves; red-first regression test with a non-ASCII feature path; class guard over tracked scripts.
- Out: other validators (sweep found no further instance, below).

Established:
- Cause: `scripts/validate_features.py:350` runs `git diff --cached --name-status -M` without `-z` or `core.quotePath=false`; line 361 passes the C-quoted path to `git show`. Reproduced with `validate_features.REPO` pointed at scratch repos: `feature.md` → `['feature.slug-rename-gate']`; `fäature.md` → `[]`, name-status line `R100\t"project/features/f\303\244ature.md"\tproject/features/renamed.md`.
- Class sweep (predicate: a tracked non-test script parses paths out of a path-emitting git subcommand — `--name-status`, `--name-only`, `--porcelain`, `ls-files`, `ls-tree`, `diff-tree`, `--raw`, `--numstat`, `diff-index` — without `-z` and without `core.quotePath` off in the call or its helper): 1 hit (`scripts/validate_features.py:350`). Not hits: `scripts/check_default_branch_claims.py:166` (`-z`), `plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py:741` (helper `-c core.quotePath=false`), `plugins/nolte-linux/skills/linux-image-audit/scripts/protocol_freshness.py:58` (helper `-c core.quotepath=off`).

## Route

Implement directly: one outcome, one PR strand, no roadmap item.

## Work packages

### P1 — NUL-separated rename list + red-first test

- Problem: quoted non-ASCII old path → gate silent.
- Acceptance: new test in `tests/test_validate_features.py` with a committed `status: ready` feature named non-ASCII, renamed via `git mv`, yields exactly one `feature.slug-rename-gate` Critical; red on develop, green after; existing tests (incl. the non-UTF-8 `feature.unreadable` case at tests/test_validate_features.py:89) stay green.
- Files: scripts/validate_features.py, tests/test_validate_features.py
- Specialist: nolte-engineering:fullstack-developer (subagent_type, draft-and-return)
- Depends on: —

### P2 — class guard

- Problem: the next script parsing git paths line-wise reintroduces the class.
- Acceptance: `tests/test_git_path_output_guard.py` red on develop (1 hit, validate_features.py:350), green after P1; fixed vocabulary, selector via `git ls-files`, positive controls, no skip.
- Files: tests/test_git_path_output_guard.py
- Specialist: nolte-engineering:fullstack-developer (subagent_type, draft-and-return)
- Depends on: P1 (green state)

## Risks

- `-z` changes record framing (status, old, new as separate NUL fields); the parser must consume three fields for R/C and two otherwise.

## Findings

| Source | Head SHA | Finding | Triage |
|---|---|---|---|
