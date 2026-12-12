# Dependency audit — 2026-Q4

- **Date:** 2026-12-12
- **Trigger:** quarterly full audit (reminder issue #677)
- **Repository:** `nolte/claude-shared` @ `516c091b766f0df900b88fcd05f207ac36e09ae4` (branch `chore/677-audits-2026-q4`, off `origin/develop` @ `3e9db56f`)
- **Governing spec:** `spec/project/dependency-audit/`
- **Tool:** `pip-audit 2.10.1` (PyPI advisory database) via `uvx`, run by the `dependency-audit-scanner` agent
- **Severity floor:** low
- **License audit:** delegated to the full license check of the same run, `.audits/license-check/license-2026-12-12.md`
- **Prior record:** `.audits/dependency-audit/dependencies-2026-Q3.md` (0 findings) and `dependencies-2026-Q3-release-anchored.md`

## Scope

| Manifest | Verdict | Exit | Resolved deps / advisories |
| --- | --- | --- | --- |
| `requirements.txt` | pass | 0 | 0 (empty placeholder) |
| `requirements-dev.txt` | pass | 0 | 19 / 0 |
| `requirements-dev.lock.txt` | pass | 0 | 19 / 0 |
| `docs/requirements.txt` | pass | 0 | 34 / 0 |
| `docs/requirements.lock.txt` | pass | 0 | 34 / 0 |
| `evals/requirements-dev.txt` | pass | 0 | 10 / 0 |
| `evals/requirements-dev.lock.txt` | pass | 0 | 10 / 0 |
| `evals/requirements-eval.txt` | pass | 0 | 0 (empty) |
| `spec/project/e2e-test-automation/templates/requirements.txt` | pass | 0 | 25 / 0 |
| `pyproject.toml` | pass (indirect) | n/a | sole dependency `PyYAML>=6` resolves to `6.0.4` in the dev locks, 0 advisories |

Skipped, with reason:

- `tests/e2e/linux_image_audit/fixture/{yocto-fail,yocto-pass}/repo/requirements-kas.txt`: `blocked` (exit 1, pip hash mismatch on `kas-4.7.tar.gz`). These are test fixtures for `linux-image-audit`, not manifests of this repository's toolchain; the pinned hash is fixture data. Response: accepted as out of the CVE surface; nothing installs them outside the fixture tests.
- No `package.json`, lockfile of another ecosystem, `go.mod`, or `Cargo.toml` exists in the tree. The remaining `*.lock` files (`snapshot.lock`, `flake.lock`) are image-build fixtures, not dependency lockfiles.

Commands:

```text
$ task deps:audit        # uvx pip-audit -r requirements.txt -r requirements-dev.txt -r docs/requirements.txt -r evals/requirements-dev.txt -r evals/requirements-eval.txt
No known vulnerabilities found
$ uvx pip-audit --format=json --progress-spinner=off -r <file>   # once per manifest in the table
```

## Findings (sorted: critical → high → medium → low)

None. Total 0 (critical 0, high 0, medium 0, low 0, unknown 0).

## Health

- Python manifests audited: the ten above; Node, Go, Rust: none present.
- Taskfile target used: `deps:audit`. It covers the five unpinned manifests, not the three lockfiles or the e2e template; the scanner ran those directly. Info only: the lockfiles pin a subset of the same names, and both slices returned 0.
- Active ignore entries: none.

## Responses

No finding needs a response.
