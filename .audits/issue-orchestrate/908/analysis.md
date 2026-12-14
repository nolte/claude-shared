---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "908"
classification: security
secondary-classes: [infra]
route: direct
status: approved
created: 2026-12-14
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #908 — security: install the local development venv from the hashed lock
- **URL**: <https://github.com/nolte/claude-shared/issues/908>
- **Labels**: none
- **Linked items**: #904 (closed, class-sweep origin), PR #909 (merged `ad2f4e12`)
- **Prior art checked**: open PRs against `develop`: only #905 (Renovate cyclonedx-bom), unrelated. No PR references #908 except #909 (`Refs`).
- **Working copy**: `/home/nolte/repos/.worktrees/claude-shared/908-hashed-dev-venv`; detect=0; created via `task worktree:add -- fix/908-hashed-dev-venv 908-hashed-dev-venv` off `origin/develop` @ `ad2f4e12`; ignore check `git check-ignore -q`: not ignored (exit 1).

## Classification

- **Primary class**: security
- **Secondary class(es)**: infra
- **Rationale**: the local bootstrap installs unverified packages (no hash check) from unpinned manifests — supply-chain integrity, the same class #904 closed for CI.
- **Asserted cause verified**: confirmed.
  - `Taskfile.yml:56-58` (`task install`) runs `pip install --upgrade pip`, `pip install -r requirements.txt`, `pip install -r requirements-dev.txt` without `--require-hashes` (`git show origin/develop:Taskfile.yml`).
  - CI installs `requirements-dev.lock.txt` with `--require-hashes` (`.github/workflows/ci.yml:89`).
  - Corpus grep (`git grep -nE '(pip install|uv pip install|uvx )' origin/develop -- . ':!*.lock.txt' | grep -v -- --require-hashes`) finds the same class also at `Taskfile.yml:116` (desc of `test`: `pip install -r evals/requirements-dev.txt`) and `docs/{en,de}/guides/contributing.md:31` (bootstrap: `pip install -r evals/requirements-dev.txt`). Other hits are `.audits/` history or plugin-shipped install hints for consumers (out of scope).

## Measurements (scratch venv, Python 3.14.6, pip 26.1.2 bundled by `python3 -m venv`)

- `pip install --require-hashes -r requirements.txt` (comment-only placeholder): exit 0, nothing installed.
- `pip install --require-hashes -r requirements-dev.lock.txt`: exit 0; installs jsonschema 4.26.0, pre_commit 4.7.0, pytest 9.2.0, PyYAML 6.0.4.
- `pip install --require-hashes -r` a file with one unhashed pin (`requests==2.32.3`): exit 1, "Hashes are required in --require-hashes mode".
- `evals/requirements-dev.lock.txt` is a strict subset of `requirements-dev.lock.txt` with identical pins (diff of the `name==version` lines: only additions on the dev side).

## Decisions proposed for the issue's open checkboxes

1. **Dev venv from the lock:** `.venv/bin/python -m pip install --require-hashes -r requirements-dev.lock.txt`, as CI does.
2. **`requirements.txt`:** keep its own install, now `--require-hashes -r requirements.txt` (spec `project-structure` §Python development line 112 SHOULD installs it independently). Today a no-op (exit 0); the day a runtime pin lands without a hashed lock the install fails closed (exit 1) instead of pulling it unverified.
3. **`pip install --upgrade pip`:** drop it. The venv's bundled pip (26.1.2) supports `--require-hashes`; an unhashed self-upgrade is exactly the class. No switch to `uv venv` (would add a hard uv dependency to onboarding for no gain).
4. **Docs bootstrap:** drop the separate `pip install -r evals/requirements-dev.txt` line from `contributing.md` (en/de) — `task setup` → `task install` already installs the evals set through the dev lock (measured subset); say so in the text. Same for the `test` desc at `Taskfile.yml:116`.

## Scope

- **In scope**: `Taskfile.yml` (`install` cmds + desc, `test` desc), `docs/en/guides/contributing.md`, `docs/de/guides/contributing.md`, a class guard test under `tests/`.
- **Out of scope**: install hints shipped inside plugin skills/agents (`pip install jsonschema pyyaml` etc.) — they address consumers' environments, not this repo's bootstrap; `.audits/` history; `design/brand/vectorize.py` docstring (one-off script, not bootstrap). Mentioned in the PR as the sweep remainder, no issue unless the operator wants one.

## Route

- **Decision**: direct
- **Rationale**: one outcome, one PR strand, no roadmap item.

## Work packages

### P1 — Hashed local bootstrap

- **Problem statement**: `task install` and the documented bootstrap install unverified packages.
- **Acceptance criteria**: `task install` in a fresh clone creates `.venv` and installs only via `--require-hashes` (from `requirements.txt` and `requirements-dev.lock.txt`), no pip self-upgrade; `task setup` then `task test` succeed in that venv; `contributing.md` en/de and the `test` desc no longer instruct an unhashed install; Vale/markdown lint green.
- **Touched files / artifacts**: `Taskfile.yml`, `docs/en/guides/contributing.md`, `docs/de/guides/contributing.md`
- **Specialist**: resolved at dispatch by runtime Glob (expected: `nolte-engineering:fullstack-developer`)
- **Depends on**: none

### P2 — Class guard: no unhashed install in the bootstrap and CI

- **Problem statement**: #904 closed the class by a sweep; nothing refuses a new unhashed `pip install` / `uv pip install` in `Taskfile.yml` or `.github/`.
- **Acceptance criteria**: a test under `tests/` (G-format docstring per `spec/project/defect-class-guards/`, origin #904/#908) fails for any `pip install` / `uv pip install` command in `Taskfile.yml` or `.github/**/*.y*ml` that installs from `-r`/package args without `--require-hashes`, and for `uvx`; red on `develop` @ `ad2f4e12` (3 Taskfile hits), green after P1; runs in the required `test` check.
- **Touched files / artifacts**: `tests/test_hashed_install_guard.py` (new)
- **Specialist**: resolved at dispatch by runtime Glob (expected: `nolte-engineering:fullstack-developer`)
- **Depends on**: P1 (green only after P1)

## Existing installations / upgrade / rollback

- P1: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (`Taskfile.yml` and `docs/` are repository tooling; the plugin's skills/agents are unchanged).
- P2: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (test only).

## Dependency ordering

P1 → P2

## Risks

- A developer on a Python other than 3.14 gets a lock resolved for 3.14; mitigated: the lock carries hashes for all wheels/sdists (`uv pip compile --generate-hashes`), measured install on 3.14.6 only — unestablished for other versions (would need a run on e.g. 3.12; CI pins 3.14 too).
- Guard false positives (e.g. `pip install` in a comment or a heredoc in a workflow); mitigated by matching command lines only and pinning the selector in the docstring.
- Security-sensitive path (Taskfile install, `.github/`): security-briefed read-only diff review before the PR.

## Open questions

none — decisions above are part of the gate.

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|

## Dispatch log

- 2026-12-14 P1 dispatched to nolte-engineering:fullstack-developer — committed 428ce260; `task install` exit 0 from the hashed lock (pre-commit 4.7.0, pytest 9.2.0, jsonschema 4.26.0, PyYAML 6.0.4); `pytest tests -q`: 3077 passed, 21 skipped; `task test` (STRICT_SKIPS=1) exit 0; pre-commit on the 3 files: all Passed; vale contributing.md (local 3.15.2, pin 3.31.0): 0 alerts.
- 2026-12-14 P2 dispatched to nolte-engineering:fullstack-developer — committed a1a4bb8d; guard red on ad2f4e12 (Taskfile.yml:56,57,58), green on HEAD; 11 passed; full suite STRICT_SKIPS=1: 3088 passed, 21 skipped; mutation probe flags all 10 recognised sites.
