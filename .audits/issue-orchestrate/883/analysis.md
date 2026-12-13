---
artifact-type: issue-orchestration-analysis
repo: nolte/claude-shared
issue: "883"
classification: security
secondary-classes: [infra]
route: direct
status: draft
created: "2026-12-13"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #883 — security: address the deferred 2026-Q4 code-security suggestions
- **URL**: https://github.com/nolte/claude-shared/issues/883
- **Labels**: none
- **Linked items**: #677 (Quartals-Audit), #880 (Fix der drei Warnings), #884 (Audit-Records); keine offenen PRs zu #883
- **Prior art checked**: `gh pr list --search 883` → nur #884 (merged, Records); kein Feature/Roadmap-Item
- **Working copy**: /home/nolte/repos/.worktrees/claude-shared/883-security-suggestions; created via `task worktree:add`; ignore check: not ignored
- **Requirements**: kein Artefakt unter `project/requirements/`; **Operator-Override 2026-12-13** — die Issue-Checkliste des Owners (Datei:Zeile) gilt als Anforderung.
- **Trust**: Issue-Autor `nolte` (owner) → trusted.

## Classification

- **Primary class**: security (Operator bestätigt 2026-12-13)
- **Secondary class(es)**: infra (Lock-Hashes, pre-commit-Pins)
- **Rationale**: Defence-in-depth-Härtung aus dem Q4-Code-Security-Audit; laut Audit nichts davon ausnutzbar.
- **Asserted cause verified** (je Punkt gegen `origin/develop` 57df2dd5):
  - SEC-004 confirmed: `image_generate.py:324` `urllib.request.urlopen(req)` ohne `timeout`; einziger Produktionsaufruf ohne Timeout (`grep -rn 'urlopen(' --include=*.py`, Treffer sonst nur in tests/).
  - SEC-005 confirmed: `image_generate.py:496,504` Account-ID ungeprüft in die URL; `:330` `exc.reason` roh in die Meldung.
  - SEC-006 confirmed: `requirements-dev.lock.txt`, `docs/requirements.lock.txt`, `evals/requirements-dev.lock.txt` ohne `--hash` (`grep -c hash=` → 0); `ci.yml:89,121,144,189` und `audit-gates.yml:85` installieren ohne `--require-hashes`. Renovate-Fähigkeit established: `renovatebot/renovate` `lib/modules/manager/pip-compile/common.ts:123-143` erlaubt `--generate-hashes` auch für uv; lokaler Guard `tests/test_lock_file_header_guard.py:141-143` führt es ebenfalls als erlaubt.
  - SEC-007 confirmed: `.pre-commit-config.yaml:4,18,114` per Tag gepinnt. Renovate-Fähigkeit established: `lib/modules/manager/pre-commit/extract.ts:107-138` erkennt `rev: <sha40>  # frozen: <tag>` und ersetzt beides.
  - SEC-008 confirmed: `scripts/validate_mission.py:483` `["git", "show", f"{ref}:{rel}"]` ohne `--end-of-options` (git 2.53 lokal, Option ab 2.24).
  - SEC-009 **refuted/self-resolved**: `plugins/nolte-engineering/skills/capability-reach-audit/SKILL.md:142` nennt das Vertrauensmodell bereits (selbst erklärte Approval, Probes erben Umgebung/PATH/Tokens) — seit #706 (6a529fb5, 2026-11-10), also vor dem Audit. Kein Paket; Hinweis im Issue-Kommentar.
  - N2 confirmed: `tests/test_shell_execution_surface_guard.py:121` liest nur `permissions.allow`; `defaultMode`/`additionalDirectories` ungeprüft. `.claude/settings.json` hat heute nur `permissions.allow`.

## Scope

- **In scope**: SEC-004, SEC-005, SEC-006, SEC-007, SEC-008, N2; SEC-009 als bereits erledigt dokumentiert.
- **Out of scope**: neue Lock-Dateien für die unge-lockten Ein-Paket-Installs (`pip-audit==2.10.1`, `cyclonedx-bom==7.3.1`) — sie werden nur so getrennt, dass der Hash-Modus der Locks nicht bricht; Spec-Änderungen an `spec/claude/permission-allowlist/` (N2 bleibt ein Test-Guard).

## Route

- **Decision**: direct
- **Rationale**: ein Ergebnis (Audit-Suggestions schließen), ein PR-Strang, kein Roadmap-Item.

## Work packages

### P1 — image_generate: Timeout, Account-ID-Form, bereinigter URLError-Grund (SEC-004, SEC-005)

- **Problem statement**: `_request` kann unbegrenzt hängen; eine manipulierte `CLOUDFLARE_ACCOUNT_ID` verändert den URL-Pfad; `URLError.reason` erreicht stderr ungefiltert.
- **Acceptance criteria**: `urlopen` mit benanntem Timeout-Konstantenwert; Account-ID ≠ `^[0-9a-f]{32}$` → `GenerationError` vor jedem Request (Meldung zeigt den Wert nur via `_safe_text`); `exc.reason` via `_safe_text`; Tests für alle drei inkl. Timeout→`GenerationError`; Klassen-Guard: Test, der jeden `urlopen(`-Aufruf unter `plugins/`, `skills/`, `scripts/` ohne `timeout=` ablehnt (AST).
- **Touched files**: `plugins/nolte-media/skills/image-generate/scripts/image_generate.py`, zugehörige Tests unter `tests/`.
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: none

### P2 — validate_mission: `--end-of-options` (SEC-008)

- **Problem statement**: ein mit `-` beginnender Ref würde als Option von `git show` gelesen.
- **Acceptance criteria**: Argv `["git", "show", "--end-of-options", f"{ref}:{rel}"]`; Test mit Ref `--output=/tmp/x` beweist, dass keine Datei entsteht und `None` zurückkommt; Klassen-Sweep über alle `subprocess`-git-Aufrufe in `scripts/`, `skills/`, `plugins/` mit variablem Ref/Pfad-Argument, Treffer gezählt und repariert oder begründet.
- **Touched files**: `scripts/validate_mission.py`, `tests/test_validate_mission*.py`, ggf. weitere Sweep-Treffer.
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: none

### P3 — Lock-Hashes + `--require-hashes` (SEC-006)

- **Problem statement**: CI installiert Locks ohne Hash-Prüfung.
- **Acceptance criteria**: die drei Locks mit `uv pip compile … --generate-hashes` neu erzeugt, **ohne Versionsänderung** (Diff der `==`-Zeilen leer); Header bleibt Renovate-parsebar (`test_lock_file_header_guard.py` grün); `ci.yml` installiert mit `--require-hashes`; `audit-gates.yml` license-drift installiert `cyclonedx-bom` in einem getrennten `pip install` (gemischte Installation würde im Hash-Modus scheitern); pip-audit über gehashte Locks läuft; Taskfile-Ziele, die Locks installieren, gleichgezogen.
- **Touched files**: `requirements-dev.lock.txt`, `docs/requirements.lock.txt`, `evals/requirements-dev.lock.txt`, `.github/workflows/ci.yml`, `.github/workflows/audit-gates.yml`, ggf. `Taskfile.yml`.
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: none

### P4 — pre-commit-Hooks auf Commit-SHAs (SEC-007)

- **Problem statement**: Tag-Pins sind verschiebbar.
- **Acceptance criteria**: die drei Fremd-Hooks auf den SHA **der aktuell gepinnten Tags** (per `git ls-remote`, dereferenziert `^{}`), Form `rev: <sha40>  # frozen: <tag>` (Renovate-Regex `extract.ts:109`); keine Versionsänderung; `pre-commit run --all-files` lädt die Hooks.
- **Touched files**: `.pre-commit-config.yaml`
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: none

### P5 — Allowlist-Guard deckt die übrigen Permission-Schlüssel ab (N2)

- **Problem statement**: ein committetes `defaultMode` oder `additionalDirectories` würde die Prompt-Grenze still erweitern.
- **Acceptance criteria**: Test in `tests/test_shell_execution_surface_guard.py`, der für die getrackte `.claude/settings.json` nur die Schlüssel `allow`/`ask`/`deny` unter `permissions` zulässt (fail-closed auf jeden anderen) und gegen eine gepflanzte Kopie mit `defaultMode` rot wird.
- **Touched files**: `tests/test_shell_execution_surface_guard.py`
- **Specialist**: nolte-engineering:fullstack-developer
- **Depends on**: none

## Existing installations / upgrade / rollback

health gate: none (Claude-Plugin, per Version konsumiert). P1 ändert das Verhalten bei ungültiger `CLOUDFLARE_ACCOUNT_ID` (vorher HTTP-Fehler vom Provider, jetzt frühe `GenerationError`) — gültige 32-hex-IDs unverändert; Beweis: bestehende image_generate-Tests + neuer Formtest. P2–P5: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path (Repo-interne Skripte, CI, Tests).

## Dependency ordering

P1 ; P2 ; P3 ; P4 ; P5 (unabhängig).

## Risks

- P3: Hash-Modus bricht jede Installation, die Locks mit ungehashten Paketen mischt → license-drift trennen; CI auf dem Draft-PR (verification: remote) beweist es.
- P3: Renovate-Neuerzeugung mit Hashes nur am Code belegt, nicht an einem echten Bump → nach dem nächsten Renovate-Lock-PR prüfen.
- P1/P2 berühren sicherheitsrelevante Pfade → security-gebriefter, read-only Diff-Review vor dem PR.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|

## Dispatch log
