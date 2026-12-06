---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "849"
classification: "bug"
secondary-classes: []
route: "direct"
status: approved
created: "2026-12-06"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #849 — fix(scripts): reach_audit file_log returns C-quoted paths for names with a quote, tab or backslash
- **URL**: https://github.com/nolte/claude-shared/issues/849
- **Labels**: bug
- **Linked items**: Refs #828 (closed via PR #848); no open PR references #849 (`gh pr list --search 849 --state all` → only unrelated #129/#64)
- **Prior art checked**: `tests/test_git_path_output_guard.py` (class guard from #848, documents this residue under "Not covered"); no feature/roadmap item
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/reach-audit-file-log-849; created via `task worktree:add` (branch `fix/reach-audit-file-log-nul-849` off origin/develop); ignore check `git check-ignore -q` on this path: not ignored
- **Trust**: issue author `nolte` = repository owner (trusted); no comments.

## Classification

- **Primary class**: bug
- **Secondary class(es)**: none
- **Rationale**: a shipped script returns a wrong value (C-quoted path) for names git can store.
- **Asserted cause verified**: confirmed. `reach_audit.py:741` runs git with `-c core.quotePath=false`; `file_log()` (`reach_audit.py:925-940`) reads `log --name-status` without `-z` and splits on lines/tabs. Own reproduction in scratch repos (rename `p/<name>` → `p/new.yml`, `Git(repo).file_log("p/new.yml")`): `q"x.yml` → `('"p/q\\"x.yml"', 'A', '')`; tab name → `'"p/t\\tx.yml"'`; `plain.yml` → correct. Backslash case not re-run (shell quoting of the repro failed), taken from the issue as unestablished-but-same-mechanism.

## Scope

- **In scope**:
  1. `file_log()` reads `log --name-status -z` with a token parser that consumes paths by count (1, or 2 for R/C), never by inspecting them.
  2. `is_dirty()` `ls-files -t` comparison (`reach_audit.py:829`) reads `-z`.
  3. Class sweep, measured: the class guard run with the `core.quotePath` exemption removed reports exactly 7 sites (command: `QUOTEPATH_OFF=frozenset()` + `find_members(ROOT)`):
     - `reach_audit.py:826` `is_dirty` `--porcelain` (presence only) → add `-z`
     - `reach_audit.py:829` `is_dirty` `ls-files` → `-z` (real defect)
     - `reach_audit.py:927` `file_log` `--name-status` → `-z` (the issue)
     - `reach_audit.py:1095` `merges_changing` `--name-only` (presence only: block counts when it lists any name)
     - `reach_audit.py:1108` `merges_editing` `--name-only` (presence only)
     - `protocol_freshness.py:93` `check` `ls-tree` (name only shown in a message) → `-z`
     - `protocol_freshness.py:110` `check` `--porcelain` (presence only) → `-z`
  4. Class guard: drop the file-wide `core.quotePath` exemption from `tests/test_git_path_output_guard.py`, so only `-z` (or an exact-count ALLOWLIST entry) exempts a site; the two `merges_*` presence-only sites get ALLOWLIST entries with count 1 and reason (their output's names are never read). Self-tests for the exemption are inverted; docstring "Not covered" updated.
- **Out of scope**: newline-in-name inside the presence-only `merges_*` reads (no path read, no wrong value); the rest of the guard's "Not covered" list.

## Route

- **Decision**: direct
- **Rationale**: one outcome (git path output read unquoted), one PR strand, no roadmap item.

## Work packages

### P1 — NUL-separated git path reads + narrowed class guard

- **Problem statement**: `file_log()` and `is_dirty()` return/compare C-quoted paths for names with `"`, tab, `\`, newline; the class guard's file-wide quotePath exemption lets this pass.
- **Acceptance criteria**:
  - `Git(repo).file_log(new)` returns the real old path for renamed probes whose old name holds `"`, tab, `\` and newline (new tests in `tests/test_reach_audit.py`); plain and `ä` cases keep passing.
  - `is_dirty()` recognises a skip-worktree file whose name holds `"` (test).
  - `protocol_freshness.check()` reports a symlink named with a tab by its real name (or existing tests stay green and the `-z` parse is covered).
  - `tests/test_git_path_output_guard.py` without the quotePath exemption is green on the tree with exactly the two `merges_*` ALLOWLIST entries; a self-test proves a file with `core.quotePath=false` but no `-z` is now a member.
  - `task test` and `task lint` green.
- **Touched files / artifacts**: `plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py`, `plugins/nolte-linux/skills/linux-image-audit/scripts/protocol_freshness.py`, `tests/test_reach_audit.py`, tests for protocol_freshness (if present), `tests/test_git_path_output_guard.py`
- **Specialist**: `nolte-engineering:fullstack-developer`
- **Depends on**: none

## Existing installations / upgrade / rollback

health gate: none (Claude plugin). P1: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (git read argv and parser only; return shape of `file_log()` unchanged).

## Dependency ordering

P1 (single package).

## Risks

- Parser change in `file_log()` affects every reach-probe history read → mitigated by the existing `tests/test_reach_audit.py` suite plus new special-name tests.
- Guard narrowing could fail on a site not measured → measured 7 sites above; the guard's exact-count allowlist fails loudly on drift.

## Open questions

- Requirements gate: operator override recorded 2026-12-06 (issue states cause, reproduction and expected behaviour precisely; requirements-elicit skipped).

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|
| `text=True` universal-newline translation turns a `\r` inside a `-z` name into `\n` (file_log names another file; protocol_freshness message) | diff review @ 9d9820b0 | fixed directly: Git.run()/_git() decode bytes, show() keeps the translation | rename `p/q\rx.yml` → file_log source `p/q\nx.yml`; 5 new `\r` tests fail on 9d9820b0 | — |
| entry_at() → None for a name holding `\r`, so is_dirty() reads a loosened probe clean (fail-open, pre-existing) | diff review @ 9d9820b0 | fixed directly (same root cause) | `p/q\rx.yml` min 5→0, is_dirty False; test fails on 9d9820b0 | — |
| Same `text=True` translation in `scripts/validate_features.py` `_git()` (#828's `-z` reader): a renamed post-draft feature `f\ra.md` passes the slug-rename gate (fail-open) | corpus grep after diff review | fixed directly (bytes decoded strictly) | probe: `fa.md` gated, `f\ra.md` → `[]`; new test fails on 9d9820b0 | — |
| CR-only feature content: untranslated `show` read hid `status:` from `_scalar()`, gate passed (fail-open, introduced at b727e31d) | diff review @ b727e31d | fixed directly (normalisation restored, CR-only test param) | review exp.py: CR ready old → gate, new → `[]`; mutation fails `[ready-rules0-\r]` | — |
| Status token carries the leading `\n` only on a commit's first record | specialist result | fixed directly (parser regex `\n?[A-Z][0-9]*`) | test_709_A1 file→directory | — |
| Unused `import sys` in protocol_freshness.py | specialist result (ruff F401) | fixed directly | ruff | — |

## Dispatch log

2026-12-06 P1 dispatched to nolte-engineering:fullstack-developer — -z reads + token parser, guard exemption dropped (2 allowlist entries); 2775 passed
2026-12-06 diff review (general-purpose, read-only) @ 9d9820b0 — 1 minor in class (`\r`), 1 pre-existing same cause; both fixed by the orchestrator as small related findings
2026-12-07 delta review (general-purpose, read-only) @ b727e31d — 1 low (CR-only fail-open in validate_features), fixed
