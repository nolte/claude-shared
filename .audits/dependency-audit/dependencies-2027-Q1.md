# Dependency audit — 2027-Q1

- **Date:** 2027-01-01
- **Trigger:** quarterly full audit (reminder issue #972)
- **Repository:** `nolte/claude-shared` @ `631121e80a13aa060887060b4b64441aca6b6a43` (branch `chore/972-audits-2027-q1`, off `origin/develop` @ `ff6e9ed0`)
- **Governing spec:** `spec/project/dependency-audit/`
- **Tool:** `pip-audit 2.10.1` (PyPI advisory database), installed from `requirements-audit.lock.txt`, run by the `dependency-audit-scanner` agent
- **Severity floor:** low
- **License audit:** delegated to the full license check of the same run, `.audits/license-check/license-2027-01-01.md`
- **Prior record:** `.audits/dependency-audit/dependencies-2026-Q4.md` (0 findings, two fixtures recorded as `blocked`)

## Scope

| Manifest | Verdict | Exit | Resolved deps / advisories |
| --- | --- | --- | --- |
| `requirements.txt` | pass | 0 | 1 / 0 |
| `requirements.lock.txt` | pass | 0 | 1 / 0 |
| `requirements-dev.txt` | pass | 0 | 20 / 0 |
| `requirements-dev.lock.txt` | pass | 0 | 21 / 0 |
| `requirements-audit.txt` | pass | 0 | 26 / 0 |
| `requirements-audit.lock.txt` | pass | 0 | 28 / 0 |
| `requirements-sbom.txt` | pass | 0 | 31 / 0 |
| `requirements-sbom.lock.txt` | pass | 0 | 32 / 0 |
| `docs/requirements.txt` | pass | 0 | 34 / 0 |
| `docs/requirements.lock.txt` | pass | 0 | 35 / 0 |
| `evals/requirements-dev.txt` | pass | 0 | 10 / 0 |
| `evals/requirements-dev.lock.txt` | pass | 0 | 11 / 0 |
| `evals/requirements-eval.txt` | pass | 0 | 0 (empty) |
| `spec/project/e2e-test-automation/templates/requirements.txt` | pass | 0 | 25 / 0 |
| `pyproject.toml` | pass | 0 | 1 / 0 |
| `tests/e2e/linux_image_audit/fixture/yocto-fail/repo/requirements-kas.txt` | fail at the audited revision, pass after the fix | 1, then 0 | 1 / 2, then 1 / 0 |
| `tests/e2e/linux_image_audit/fixture/yocto-pass/repo/requirements-kas.txt` | fail at the audited revision, pass after the fix | 1, then 0 | 1 / 2, then 1 / 0 |

The lock files were run with `--disable-pip --require-hashes`, which checks every pin. A plain `pip-audit -r` run, as in `task deps:audit` and CI, leaves `packaging` and `pip` out of its result; both are clean.

Limits:

- The two kas fixtures were checked with `--no-deps --disable-pip`, so kas's own dependencies aren't covered.
- `snapshot.lock` and `flake.lock` under `tests/e2e/linux_image_audit/fixture/` are image-build fixtures pip-audit can't read.
- No Node, Go, or Rust manifest is tracked.

## Findings (sorted: critical → high → medium → low)

pip-audit reports no severity, and the spec treats `unknown` as `high`. The GitHub advisories behind both entries rate them low. The difference has no effect here, because both are fixed.

| ID | Package | Severity | Aliases | Fixed in | Response | Summary |
| --- | --- | --- | --- | --- | --- | --- |
| `PYSEC-2026-3855` | `kas 4.7` (direct) | unknown → high (GHSA: low) | CVE-2026-54548, GHSA-mv8m-v9v6-5f94 | 5.4 | upgrade | kas can write `StrictHostKeyChecking no` into `~/.ssh/config` |
| `PYSEC-2026-2544` | `kas 4.7` (direct) | unknown → high (GHSA: low) | CVE-2026-47191, GHSA-qjwp-hrq6-r26r | 5.3 | upgrade | a checkout qualified only by commit ID can be fooled by a branch of the same name |

## Responses

- **Both: upgrade.** `kas` is pinned to `5.5` in both fixtures, with the two hashes PyPI publishes. Re-run of `pip-audit --no-deps --disable-pip` on the new pin: no known vulnerabilities. The old hash matched no published file, so the fixtures' `build.sh` couldn't have installed it.
- The 2026-Q4 record accepted these files as outside the CVE surface. This record replaces that response: the spec's scope is every tracked manifest.

## Health

- Taskfile target: `deps:audit`, exit 0. It doesn't read the e2e template or the two fixtures; the scanner ran those directly.
- Active ignore entries: none.
