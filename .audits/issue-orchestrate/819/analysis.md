---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "819"
classification: "bug"
secondary-classes: []
route: "direct"
status: approved
created: "2026-12-06"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #819 — fix(scripts): name the file when the remaining repo scripts read input that isn't UTF-8
- **URL**: <https://github.com/nolte/claude-shared/issues/819>
- **Labels**: bug
- **Linked items**: Refs #814 (fixed by #817 137fa2e3), Refs #816 (fixed by #821 d49dde1b, `covers_issue: false`); follow-up #820 shares `scripts/check_links.py`
- **Prior art checked**: no `project/features/` or roadmap item; no open PR references #819 (`gh pr list` → #824, #826, both unrelated); #817 pattern (`scripts/validate_mission.py` `_unreadable`/`_read_ids`) is the reference shape
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/819-script-decode-guards; created via `task worktree:add -- fix/819-script-decode-guards 819-script-decode-guards` off origin/develop 77a8b883; `git check-ignore -q .audits/issue-orchestrate/819/analysis.md` → exit 1 (not ignored)
- **Hand-off**: lane of `issue-backlog-partition` run 2026-12-06 (`lane: true` → stop at committed-locally). Requirements gate: **operator override** 2026-12-06 ("ok passt") — bounded bug, closed site list, acceptance stated verbatim in the issue.

## Classification

- **Primary class**: bug
- **Secondary class(es)**: none
- **Rationale**: an undecodable input aborts with a traceback (or a message without the path) instead of a finding that names the file through the script's exit code.
- **Asserted cause verified**: confirmed — `git grep -n -E 'read_text\(|text=True' -- 'scripts/*.py' 'scripts/**/*.py'` on 77a8b883 → 31 lines; 13 of them in the 7 named files; `grep -c UnicodeDecodeError` → 0 in all 7. Per site (77a8b883):
  - `check_default_branch_claims.py:150` (settings read), `:205` (per-md read), `:161` (`git ls-files -z` with `text=True`; `:164` catches only `OSError, CalledProcessError`); `main()` `:238` catches only `LookupError` (exit 2)
  - `check_licenses.py:49` (SBOM), `:148` (`_read_baseline_doc`); no `except` in the file
  - `check_links.py:195` (`discover_docs_dir`, `:199` catches only `OSError`; callers `:225`, `:701` outside the `:803` `ValueError` handler)
  - `check_section_refs.py:106` (`markdown_lines`)
  - `docs/gen_portfolio.py:251` (`load_languages`), `:584` (`main`); `:599` catches only `PortfolioError` (exit 1)
  - `readability_lix.py:308` (`:309` catches only `OSError`, exit 1)
  - `validate_features.py:296` (`:297` catches only `OSError` → `feature.unreadable` Critical), `:313` (`_git` `text=True`, `:315` catches only `OSError`)

## Scope

- **In scope**: (1) all 13 sites: report by path through the script's existing exit code / finding channel, never a lossy decode, per file so one bad file doesn't hide others' findings, one red-first test per site; (2) in `check_links.py` only `discover_docs_dir` (~:195); (3) a class guard per `spec/project/defect-class-guards/` that refuses an unguarded `read_text(`/`text=True` under `scripts/`, with an allowlist for the 9 deliberately lenient lines the issue names, each with its reason, and a positive control.
- **Out of scope**: `check_links.py` `load_config` (:171, #820); every site the issue lists as handled or lenient (`validate_schemas.py` ×4, `check_spec_inheritance.py`, `check_links.py` `errors="replace"`, the three session hooks) — allowlisted, not changed; parsed-config shape (#820).

## Route

- **Decision**: direct
- **Rationale**: one outcome (decode errors name the file), one PR strand, closed list of 7 files, no roadmap item.

## Work packages

### P1 — guard the 13 decode sites

- **Problem statement**: each site raises an uncaught `UnicodeDecodeError` (or a pathless message) on non-UTF-8 input.
- **Acceptance criteria**: for each of the 13 sites a test that writes a non-UTF-8 input (or, for the two `git text=True` sites, makes git emit a non-UTF-8 path / stubs the subprocess output as non-decodable bytes) fails on 77a8b883 and passes after the change; the output names the file (or the git command) and the exit code is the script's existing error code (check_default_branch_claims 2 for the settings file, finding/1 for a scanned md; check_licenses SystemExit with path; check_links: docs_dir read → reported, not a traceback; check_section_refs per-file finding; gen_portfolio `PortfolioError` → exit 1; readability_lix exit 1; validate_features `feature.unreadable` Critical / git → `Critical` or exit 2); a second, valid file in the same run still yields its findings where the script scans several files; no `errors="replace"/"ignore"`; `task test` and `python -m pytest tests/` green.
- **Touched files / artifacts**: the 7 scripts; `tests/test_check_default_branch_claims.py`, `tests/test_check_licenses.py`, `tests/test_check_links.py`, `tests/test_check_section_refs.py`, `tests/test_readability_lix.py`, `tests/test_gen_portfolio*.py`, `tests/test_validate_features.py` (new if absent)
- **Specialist**: nolte-engineering:fullstack-developer (runtime Glob: "fix a bug with real code … plus matching tests")
- **Depends on**: none

### P2 — class guard for unguarded decode sites in `scripts/`

- **Problem statement**: the class (#814 → #819) has no guard; a new `read_text(encoding="utf-8")` without a handler passes CI.
- **Acceptance criteria**: `tests/test_decode_site_guard.py` (AST, over `git ls-files 'scripts/*.py' 'scripts/**/*.py'`) fails for any `read_text(`/`open(... "r")`-text/`subprocess.run(..., text=True)` call not enclosed in a `try` whose handlers catch `UnicodeDecodeError`, `ValueError`, or a bare/`Exception`, and not on an allowlist entry (path + enclosing function + reason, exact count); allowlist holds exactly the lenient sites the issue names and fails on a stale entry; positive control: a synthetic unguarded snippet is flagged and a guarded one isn't; mutation check: removing one P1 handler turns the guard red (`PYTHONDONTWRITEBYTECODE=1`); the predicate count before/after is recorded for the PR's `## Class sweep`.
- **Touched files / artifacts**: `tests/test_decode_site_guard.py` (new)
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: P1

## Existing installations / upgrade / rollback

| Package | Upgraded state | Update health gate | What a rollback restores and what it can't | Proving check |
|---|---|---|---|---|
| P1, P2 | not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path | health gate: none (Claude plugin) | repo-internal scripts/tests; a revert restores the traceback behaviour, nothing persisted | `git diff --stat` limited to `scripts/` + `tests/` |

## Dependency ordering

P1 → P2

## Risks

- `UnicodeDecodeError` is a `ValueError` subclass: a widened handler can swallow unrelated `ValueError`s → catch `UnicodeDecodeError` specifically at the read site.
- The `git text=True` sites: non-UTF-8 paths are rare, and a decode with `errors=` is forbidden → decode bytes explicitly and report the command on failure; the test stubs the subprocess output.
- `check_links.py` is also edited by #820 → change confined to `discover_docs_dir`; #820 rebases after this merges.
- No security-sensitive path touched (repo scripts, local input only).

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|

## Dispatch log

- 2026-12-06 P1 dispatched to nolte-engineering:fullstack-developer — 13 sites + readability_lix stdin guarded, 15 red-first tests (15 failed on 77a8b883), full suite 1972 passed / 21 skipped; committed e40a9680. Brief refuted once: check_licenses decode → exit 2 per its docstring (shape errors exit 1, reported).
