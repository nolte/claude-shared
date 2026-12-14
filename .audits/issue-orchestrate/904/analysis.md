---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "904"
classification: security
secondary-classes: [infra]
route: direct
status: draft
created: "2026-12-13"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #904 — security: install the audit tools from a hashed lock
- **URL**: <https://github.com/nolte/claude-shared/issues/904>
- **Labels**: none
- **Linked items**: #883/#901 (Ursprung, Review-Suggestion S1); offene Renovate-PRs #903 (`cyclonedx-bom` 7.6.0) und #905 (9.0.2), beide nur `audit-gates.yml`
- **Prior art checked**: keine PR zu #904; Lock-Konvention aus #901 (`uv pip compile … --generate-hashes`, Guard `tests/test_lock_file_header_guard.py`)
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/904-hashed-tools-lock; via `task worktree:add`; ignore check: not ignored
- **Requirements**: Operator-Override 2026-12-13 — die Issue-Checkliste gilt als Anforderung.
- **Trust**: Issue-Autor `nolte` (owner) → trusted.

## Classification

- **Primary class**: security (Operator bestätigt 2026-12-13)
- **Secondary class(es)**: infra
- **Rationale**: Lieferketten-Härtung der CI-Audit-Jobs (ungehashte transitive Abhängigkeiten).
- **Asserted cause verified**: confirmed — `audit-gates.yml:64` `pip install --quiet pip-audit==2.10.1`, `:95` `pip install --quiet cyclonedx-bom==7.3.1`, `Taskfile.yml:190` `uv pip install --python .sbom-venv cyclonedx-bom==7.3.1` (grep auf develop d671a074). Nebenbefund: Renovate bumpt nur die Workflow-Zeile (#903/#905 ändern nur `audit-gates.yml`), der Taskfile-Pin driftet unbemerkt.

## Scope

- **In scope**: gehashte Locks für beide Tools, Installation mit `--require-hashes` in beiden audit-gates-Jobs und `task license:sbom`, Renovate-Pflege der neuen Locks.
- **Out of scope**: Major-Bump `cyclonedx-bom` 9 (#905) — die Locks starten auf den heutigen Versionen (2.10.1 / 7.3.1); Bumps kommen danach über den pip-compile-Manager.

## Design-Entscheidungen (established)

- **Zwei Locks, nicht einer**: ein gemeinsamer Lock würde `pip-audit` samt Abhängigkeiten in die SBOM-venv bringen und die SBOM-Komponentenmenge ändern (`audit-gates.yml:86-96` baut die SBOM aus genau dieser venv).
- **SBOM-Lock mit den Projekt-Locks als Constraints** (`--constraint=…lock.txt` im Header, vom Header-Guard erlaubt, `tests/test_lock_file_header_guard.py:80`): sonst könnte der zweite gehashte Install gemeinsame Pakete auf andere Versionen setzen als die Projekt-Locks.
- **Renovate-Muster**: `renovate.json5:9` matcht nur `requirements(-dev)?.lock.txt`; der Header-Guard verlangt, dass jedes getrackte `*.lock.txt` vom Muster gedeckt ist → Muster erweitern, Quellmanifeste in die `pip_requirements`-Abschaltliste (`renovate.json5:19-24`).

## Route

- **Decision**: direct — ein Ergebnis, ein PR-Strang, kein Roadmap-Item.

## Work packages

### P1 — Tools-Locks und gehashte Installation

- **Problem statement**: die Audit-Tools ziehen ihre transitiven Abhängigkeiten ohne Hash-Prüfung.
- **Acceptance criteria**:
  - `requirements-audit.txt` → `requirements-audit.lock.txt` (`pip-audit`), `requirements-sbom.txt` → `requirements-sbom.lock.txt` (`cyclonedx-bom`, mit den drei Projekt-Locks als `--constraint=`), beide `--generate-hashes`; Top-Level-Pins exakt `pip-audit==2.10.1`, `cyclonedx-bom==7.3.1` im Lock.
  - `audit-gates.yml` cve-scan und license-drift sowie `task license:sbom` installieren die Tools nur noch mit `--require-hashes -r <tools-lock>`; kein `pip install <paket>==<version>` ohne Hash mehr (grep über `.github/`, `Taskfile.yml`).
  - SBOM aus der neuen venv: Komponenten-Namensmenge gleich wie auf develop, `scripts/check_licenses.py` grün.
  - `renovate.json5`: pip-compile-Muster deckt die neuen Locks, Quellmanifeste von `pip_requirements` ausgenommen; `tests/test_lock_file_header_guard.py` grün.
  - Falls die CVE-Scan-Liste in `audit-gates.yml` die neuen Manifeste/Locks einschließen soll: aufnehmen (pip-audit über die eigenen Tool-Abhängigkeiten).
- **Touched files**: `requirements-audit.txt`, `requirements-audit.lock.txt`, `requirements-sbom.txt`, `requirements-sbom.lock.txt`, `.github/workflows/audit-gates.yml`, `Taskfile.yml`, `renovate.json5`
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: none

## Existing installations / upgrade / rollback

not applicable — P1 touches no persisted state, consumer configuration key, invocation name or artifact path (repo-interne CI/Taskfile).

## Dependency ordering

P1.

## Risks

- Constraint-Konflikt: `cyclonedx-bom` 7.3.1 könnte mit den Projekt-Locks unauflösbar sein → dann Konflikt melden, nicht Projekt-Pins ändern (Planabweichung → Frage).
- Offener PR-Slot: #903/#905 belegen ihn und ändern genau die Zeile, die dieser PR entfernt.
- Security-gebriefter Diff-Review vor dem PR (Workflows).

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
| --- | --- | --- | --- | --- |
| R1 important: Renovate recompiles `requirements-sbom.lock.txt` not on a bump of a shared package (constraints only order, `-r` links) → combined hashed install breaks | security-briefed diff review @ d683e248 | fixed: guard `tests/test_lock_constraint_consistency_guard.py` (mutation attrs 26.1.0→26.0.0 reported) | renovate dist `manager/pip-compile/extract.js` (constraintsFiles → depsBetweenFiles only; lockFiles via requirementsFiles); own rebase showed idna 3.21 vs 3.22 | n/a |
| R2 nit: `task deps:audit` runs `uvx pip-audit` unpinned/unhashed | same | fixed: hashed `.audit-venv`, same runs as CI | `Taskfile.yml:176` before | n/a |
| R3 nit: unhashed pip-audit run 1 resolves the tool manifests | same | fixed: removed from run 1 | `audit-gates.yml:73-74` before | n/a |
| R4 info: next cyclonedx-bom bump lifts `chardet<6` → baseline re-check | same | reported to operator | `uv pip compile` re-run → cyclonedx-bom 7.6.0, chardet 7.7.0 | n/a |
| R5 low: constraint lock double pin compared only on its first pin (fail-open) | review of 77f1a5c7 | fixed in 4febfb5a + test; mutation (fix removed) → 1 failed | `parse_lock` on two marker pins → `['foo']` ambiguous dropped | n/a |
| R6 low: `uv venv` without `--python 3.14` (local 3.15) in deps:audit, license:sbom | same | fixed in 4febfb5a | `Taskfile.yml:180,200` before | n/a |
| R7 low: `name @ url` lines and non-sha256 hashes not parsed | same | accepted: no lock carries them (uv emits sha256 only, no URL pins) | reviewer reproduction | n/a |

## Dispatch log

| Package | Specialist | Result | Commit |
| --- | --- | --- | --- |
| P1 | nolte-engineering:fullstack-developer | done; nach Rebase auf f9a4c1db (#906) SBOM-Lock neu kompiliert (idna 3.21→3.22 aus den Constraints) | f4b8280f + amend |

### Verifikation P1 (2026-12-14, uv 0.13.7)

- Install-Zeilen: `grep -nE 'pip install|uv pip install' .github/workflows/*.yml Taskfile.yml` → nur noch `--require-hashes`-Installs der Tools (audit-gates.yml:66, :103; Taskfile.yml:190).
- `pip install --require-hashes -r requirements-audit.lock.txt` → `pip-audit 2.10.1`, rc 0.
- SBOM neu vs. develop-Installweg: 74 Komponenten, Namen und Versionen identisch (`diff` leer).
- `tests/test_lock_file_header_guard.py`: 47 passed.
- `scripts/check_licenses.py`: rot — **vorbestehend**, gleiches Ergebnis mit dem develop-Installweg: `distlib` 0.4.5 (#906, f9a4c1db) deklariert `Python-2.0.1` statt `PSF-2.0`; #906 wurde mit rotem `license-drift` gemergt (`gh pr checks 906`).
