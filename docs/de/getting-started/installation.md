---
title: Installation
audience: [maintainer, external-contributor]
content_mode: how-to
track: developer-docs
last_updated: 2026-05-19
---

# Installation

`claude-shared` liefert sechs Claude-Code-Plugins aus einem Marketplace aus: `nolte-shared`, `nolte-engineering`, `nolte-planning`, `nolte-claude-dev`, `nolte-media`, `nolte-linux`. Jedes adoptierende Repository installiert **`nolte-shared`**; die anderen werden bei Bedarf zusätzlich installiert. Layout:

- Plugin-Manifeste: `.claude-plugin/plugin.json` (`nolte-shared`) und `plugins/<plugin>/.claude-plugin/plugin.json`
- Marketplace-Beschreibung: `.claude-plugin/marketplace.json`
- Skills: `skills/<name>/` (`nolte-shared`) oder `plugins/<plugin>/skills/<name>/`
- Agents: `agents/<name>.md` (`nolte-shared`) oder `plugins/<plugin>/agents/<name>.md`

## Voraussetzungen

- [Claude Code](https://docs.claude.com/en/docs/claude-code) installiert
- Lokale Kopie (Klon) dieses Repositorys (oder ein Ort, auf den Claude Code Zugriff hat)

## In einem nachgelagerten Projekt laden

Repository als Marketplace hinzufügen und die benötigten Plugins installieren:

```bash
/plugin marketplace add nolte/claude-shared
/plugin install nolte-shared@nolte-shared
/plugin install nolte-engineering@nolte-shared   # code repos: implementation + test + code audits
/plugin install nolte-media@nolte-shared         # optional; needs image-generation credentials/binaries
/plugin install nolte-claude-dev@nolte-shared     # optional; only if you author Claude Code skills or agents
/plugin install nolte-planning@nolte-shared      # optional; only if you plan in project/ (mission/roadmap/feature/sprint)
/plugin install nolte-linux@nolte-shared         # optional; only if you build Linux images or appliances
```

Für lokales Testen ohne Marketplace-Flow lädst du die Plugins direkt aus einem lokalen Klon, mit einem `--plugin-dir` je Plugin:

```bash
claude --plugin-dir /path/to/claude-shared --plugin-dir /path/to/claude-shared/plugins/nolte-media --plugin-dir /path/to/claude-shared/plugins/nolte-engineering --plugin-dir /path/to/claude-shared/plugins/nolte-claude-dev --plugin-dir /path/to/claude-shared/plugins/nolte-planning --plugin-dir /path/to/claude-shared/plugins/nolte-linux
```

Skills sind über den Namespace ihres Plugins aufrufbar:

```
/nolte-shared:spec
/nolte-claude-dev:skill-management
```

!!! tip "Symlink statt Kopie"
    Optional: Skills per Symlink einbinden. Damit liegt `claude-shared` neben deinem eigenen `.claude/`-Ordner:
    ```bash
    ln -s /path/to/claude-shared/skills/<name> .claude/skills/<name>
    ```
    Damit tauchen sie im `/skills`-Dialog auf und überleben `claude --plugin-dir`-Wechsel.

## An den Plugins selbst arbeiten (Dogfooding)

Beim Entwickeln im `claude-shared`-Repository übergibst du jedes Plugin des Repositorys mit eigenem `--plugin-dir` (genau das führt `task plugin:reload` aus). Claude Code findet die Skills dann automatisch, ohne Datei-Duplikate:

```bash
claude --plugin-dir . --plugin-dir ./plugins/nolte-media --plugin-dir ./plugins/nolte-engineering --plugin-dir ./plugins/nolte-claude-dev --plugin-dir ./plugins/nolte-planning --plugin-dir ./plugins/nolte-linux
```

Änderungen während einer Session übernimmst du mit:

```
/reload-plugins
```

## Überprüfen, dass die Plugins geladen wurden

Nach dem Start zeigt `/skills` die Einträge aus diesem Repository — z. B. `nolte-shared:spec` und `nolte-claude-dev:skill-management`. Fehlt etwas, prüfe:

1. `.claude-plugin/plugin.json` ist valides JSON
2. Der Ordner enthält `skills/<name>/SKILL.md` mit gültigem Frontmatter
3. Claude Code wurde mit dem korrekten `--plugin-dir` gestartet
