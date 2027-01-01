---
title: Beitragen
audience: [external-contributor]
content_mode: how-to
track: developer-docs
last_updated: 2026-05-19
---

# Beitragen

**Voraussetzung:** Plugin lokal geladen (siehe [Installation](../getting-started/installation.md)). Erst dann sind `skill-management` und der `spec`-Skill verfügbar.

## Setup und Voraussetzungen

Bevor du die Checks des Repos lokal ausführen kannst, brauchst du diese Tools. Das Repo ist reine Dokumentation und Automatisierung — es gibt keinen App-Build —, daher bleiben die Tools bewusst klein.

| Tool | Version | Wofür |
|------|---------|-------|
| Python | 3.x | Führt die Validierungs- und Katalog-Skripte unter `scripts/` sowie die Testsuite aus |
| Task | aktuell | Task-Runner; jeder Check ist als `task <target>` verfügbar (siehe `Taskfile.yml`) |
| pre-commit | aktuell | Hook-Framework, das Whitespace, YAML, Markdown und Vale absichert |
| Vale | aktuell | Prosa-Linter (zieht beim `vale sync` das gepinnte `nolte/vale-style`-Vokabular) |
| Git | 2.x | Worktree-basierter Workflow gemäß der Parallel-Working-Copies-Konvention |

Außerdem brauchst du ein GitHub-Konto mit Zugriff für Forks und Pull Requests (PRs); weitere externe Konten sind nicht erforderlich.

Erstmalige Bootstrap-Sequenz, einmal nach dem Klonen auszuführen:

```bash
task setup   # legt .venv aus den gehashten Locks an, installiert dann die pre-commit-Hooks
```

`task setup` ruft `task install` auf, das die projektlokale `.venv` mit `--require-hashes` aus den gehashten Locks aufbaut: `requirements-dev.lock.txt` bringt die Test-Suite-Abhängigkeiten (pytest) und den Python-Linter (`ruff`), `docs/requirements.lock.txt` die MkDocs-Toolchain; ein separater `pip install`-Schritt ist nicht nötig.

Die Tasks rufen `python3` und `pre-commit` aus dem `PATH` auf; aktiviere die venv deshalb in jeder neuen Shell, bevor du sie ausführst:

```bash
source .venv/bin/activate
```

Jeder Worktree hat seine eigene `.venv`; aktiviere dort nie die des Hauptordners. `task worktree:add -- <branch> [slug]` baut sie auf, indem es `task install` im neuen Worktree ausführt. Schlägt nur dieser Schritt fehl, bleibt der Worktree nutzbar, und das Kommando gibt aus, wie du ihn wiederholst. In einem Worktree, den du mit einfachem `git worktree add` angelegt hast, führst du `task install` selbst aus.

Den Pre-commit-Hook teilen sich alle Worktrees. Installiere ihn mit `task setup` im Hauptordner; in einem verknüpften Worktree baut `task setup` die `.venv` auf und überspringt den Hook.

Nach dem Bootstrap sind die alltäglichen Checks, ausgeführt in der aktivierten venv:

```bash
task lint     # pre-commit über alle Dateien
task test     # Skill-/Agent-Frontmatter-Validierung + Eval-Harness-Unit-Tests
task check    # das develop-Quality-Gate lokal: lint + test + Offline-Link-Check
task docs     # baut die zweisprachige MkDocs-Site (mkdocs build --strict)
```

Wer `task check` sauber durchläuft, hat ein lauffähiges Repo.

## Workflow

1. **Spec zuerst lesen** — Skill oder Agent folgt immer einer geltenden [Spezifikation](../references/specs/index.md).
2. **Skill/Agent anlegen** — nutze den [Skill-Management](../skills/nolte-claude-dev/skill-management.md)-Skill. Er legt ASCII-Kebab-Case-Ordner an, schreibt valides Frontmatter und verhindert typische Fehler.
3. **Spec anpassen, wenn nötig** — über den [Spec-Skill](../skills/nolte-shared/spec.md). Übersetzungen niemals direkt editieren. Der englische Kanon (die maßgebliche EN-Quelldatei) ist die Wahrheit; alles andere wird aus ihm regeneriert.
4. **Validieren lassen** — `skill-management` im Validierungsmodus prüft mechanische Defekte (Frontmatter-Mismatch, absolute Pfade, fehlende Hard-Rules) und bietet Fixes an.
5. **Index aktualisieren** — nach Änderungen an Specs: `spec/README.md` via Spec-Skill regenerieren.

## Konventionen

- **Namen**: ASCII-Kebab-Case.
- **Beschreibungen**: konkrete User-Trigger ("einsetzen, wenn der Nutzer X sagt"), keine abstrakten Fähigkeiten.
- **Tool-Zugriff bei Agents**: Prinzip der minimalen Rechte. Nur-Lese-Agents erhalten keine Schreib-Tools.
- **Keine absoluten Pfade** in Skill- oder Agent-Inhalten.
- **Inhaltssprache**: Skills und Agents in Englisch, User-Antwort in Nutzersprache.

## Commits

- Kurze, imperative Betreff-Zeilen ("add spec skill template").
- Eine logische Änderung pro Commit. Spec-Änderungen (alle Sprachen + Index-Update) bleiben **zusammen** in einem Commit, damit der englische Kanon nie ohne seine Übersetzungen auf den Branch wandert.

## Pull Requests

- Verlinke die betroffene Spec.
- Beschreibe, welche Skills/Agents neu oder geändert sind.
- Führe aus, was du getestet hast (z. B. "Plugin via `claude --plugin-dir .` geladen, `/nolte-shared:spec` erscheint im `/skills`-Dialog").

## Häufige Fallstricke

- **Übersetzung direkt editiert** → Drift. Immer Kanon ändern und regenerieren.
- **Platzhalter-Subfolder angelegt** → der Skill-Management-Skill verbietet leere Ordner "just in case".
- **`description` zu vage** → Claude kann die Skill/Agent nicht zuverlässig routen. Mindestens drei konkrete Phrasen.
- **`tools` zu großzügig bei Agents** → lesende Agents bekommen keine Schreib-/Ausführungs-Tools, auch nicht "für später".
