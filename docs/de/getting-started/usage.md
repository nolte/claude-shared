---
title: Nutzung
audience: [maintainer, external-contributor]
content_mode: how-to
track: developer-docs
last_updated: 2026-05-19
---

# Nutzung

Sobald das Plugin geladen ist, stehen seine Skills als Slash-Commands im Claude-Code-Prompt bereit. Diese Seite zeigt die wichtigsten Aufrufe und den Namespace.

## Skills aufrufen

Skills des Plugins sind per Name aufrufbar — optional mit Plugin-Präfix (z. B. `/nolte-shared:spec` statt nur `/spec`):

```
/nolte-shared:spec
/nolte-claude-dev:skill-management
```

Claude Code zeigt sie außerdem unter `/skills` an. Von dort lassen sie sich mit Tab auswählen.

## Welcher Skill wofür

| Skill | Zweck | Typische Trigger |
|-------|-------|-----------------|
| [`skill-management`](../skills/nolte-claude-dev/skill-management.md) | Neue Skills anlegen, bestehende gegen die Spec validieren | "neuen Skill anlegen", "Skill für X erstellen", "validate this skill" |
| [`spec`](../skills/nolte-shared/spec.md) | Mehrsprachige Spezifikationen schreiben, übersetzen, indizieren, auf Drift prüfen | "schreib eine Spec für X", "ist X schon abgedeckt?", "Index neu bauen" |

## Antwortsprache

Die Skill-Dateien sind konsequent auf Englisch — das senkt Claudes Kosten. Claude erkennt die Sprache deiner Eingabe und antwortet in ihr. Deutsch fragen ergibt Deutsch als Antwort.

## Namespace-Kollisionen

Hat ein Projekt eigene Skills mit gleichem Namen, bleibt die Plugin-Version erreichbar. Ist der Name mehrdeutig, immer die volle Form `/<plugin>:<skill>` nutzen (zum Beispiel `/nolte-shared:spec`).

## Nächste Schritte

- [Skill-Management](../skills/nolte-claude-dev/skill-management.md) im Detail
- [Spec-Skill](../skills/nolte-shared/spec.md) im Detail
- [Spezifikationen](../references/specs/index.md) — verbindliche Autoren-Regeln
