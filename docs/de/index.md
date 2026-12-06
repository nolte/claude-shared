---
title: Startseite
audience: [maintainer, downstream-user]
content_mode: meta
# track-override: this page mixes audiences that map to different tracks
# (maintainer → developer-docs, downstream-user → user-docs). As a
# content_mode: meta page it is exempt from the audience-to-track
# no-contradiction rule per spec/project/docs-audience-tracks/ §Per-page
# contract (meta pages route readers across tracks). track is set to the
# portfolio default for meta pages (developer-docs) per §Per-page contract.
track: developer-docs
last_updated: 2026-06-06
---

# Startseite

`claude-shared` ist eine gemeinsame Basis aus [Claude Code](https://docs.claude.com/en/docs/claude-code)-**Agents** und **Skills**, die über mehrere Projekte hinweg wiederverwendet wird. Paketiert als sechs Plugins – darunter **`nolte-shared`**, das jedes Projekt installiert –, damit Teams überall dieselben Review-Gewohnheiten, Coding-Richtlinien und Helfer-Workflows nutzen — ohne sie in jedem Repository neu zu bauen.

**Auslieferungsweg: vom Quell-Repository zu den konsumierenden Projekten**

Wie gelangen die Plugins aus diesem Repository in die Projekte, die sie nutzen?

<!-- diagram-source: user-described — claude-shared als sechs Plugins verpackt, die Skills/Agents/Specs an konsumierende Projekte ausliefern -->
```mermaid
flowchart LR
    CS["claude-shared\nsource repo"] -->|"bundled as"| PL["six plugins\nnolte-shared + 5"]
    PL -->|"delivers"| S["Skills\nslash commands"]
    PL -->|"delivers"| A["Agents\nsubagent_type"]
    PL -->|"references"| SP["Specs\nconventions"]
    S --> P1["Project A"]
    A --> P1
    S --> P2["Project B"]
    A --> P2
```

| Aspekt | Details |
|--------|---------|
| **Repository** | [nolte/claude-shared](https://github.com/nolte/claude-shared) |
| **Plugins** | `nolte-shared`, `nolte-engineering`, `nolte-planning`, `nolte-claude-dev`, `nolte-media`, `nolte-linux` |
| **Slash-Namespace** | `/<plugin>:<skill>` |
| **Quellbaum Skills** | `skills/<name>/` (`nolte-shared`), `plugins/<plugin>/skills/<name>/` |
| **Quellbaum Agents** | `agents/<name>.md` (`nolte-shared`), `plugins/<plugin>/agents/<name>.md` |
| **Spezifikationen** | `spec/claude/<topic>/<lang>.md` |
| **Status** | Aktive Entwicklung; Schnittstellen können sich ändern |

## Was ist enthalten

- :jigsaw: **Skills** — wiederverwendbare Slash-Commands und Workflows, aufgerufen über das `Skill`-Tool
- :robot: **Agents** — spezialisierte Sub-Agents mit fokussiertem Tool-Zugriff und System-Prompt
- :scroll: **Spezifikationen** — strukturelle Regeln für Skills und Agents, mehrsprachig (DE/EN)
- :hammer_and_wrench: **Konventionen** — geteilte `CLAUDE.md`-Bausteine und Prompt-Fragmente

!!! info "Was dieses Repository *nicht* ist"
    Es ist keine End-User-App, kein Framework und kein Ersatz für Claude Code. Es ist eine **Sammlung geteilter Konfigurationen**, die in Claude Code eingesteckt werden.

## Weiter

Wenn du das Plugin in deinem eigenen Projekt **nutzen** willst, beginne bei [nolte-shared nutzen](using.md). Wenn du an diesem Repository **entwickeln** willst, beginne bei [Erste Schritte](getting-started/index.md).

- [nolte-shared nutzen](using.md) — das Plugin downstream installieren und nutzen — _Zielgruppe:_ `downstream-user`
- [Erste Schritte](getting-started/index.md) — Plugins laden und eigene Skills nutzen — _Zielgruppe:_ `downstream-user`, `dogfooding-author`
- [Skills](skills/index.md) — Überblick der mitgelieferten Skills — _Zielgruppe:_ `downstream-user`, `maintainer`
- [Agents](agents/index.md) — Überblick der mitgelieferten Agents — _Zielgruppe:_ `downstream-user`, `maintainer`
- [Spezifikationen](references/specs/index.md) — verbindliche Regeln für Autoren — _Zielgruppe:_ `maintainer`, `external-contributor`
- [Entwicklung](guides/development.md) — am Repository selbst arbeiten — _Zielgruppe:_ `external-contributor`, `maintainer`
