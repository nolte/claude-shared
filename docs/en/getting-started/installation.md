---
title: Installation
audience: [maintainer, external-contributor]
content_mode: how-to
track: developer-docs
last_updated: 2026-05-19
---

# Installation

`claude-shared` ships six Claude Code plugins from one marketplace: `nolte-shared`, `nolte-engineering`, `nolte-planning`, `nolte-claude-dev`, `nolte-media`, `nolte-linux`. Every adopting repository installs **`nolte-shared`**; the others are installed alongside it as needed. Layout:

- Plugin manifests: `.claude-plugin/plugin.json` (`nolte-shared`) and `plugins/<plugin>/.claude-plugin/plugin.json`
- Marketplace descriptor: `.claude-plugin/marketplace.json`
- Skills: `skills/<name>/` (`nolte-shared`) or `plugins/<plugin>/skills/<name>/`
- Agents: `agents/<name>.md` (`nolte-shared`) or `plugins/<plugin>/agents/<name>.md`

## Prerequisites

- [Claude Code](https://docs.claude.com/en/docs/claude-code) installed
- A local checkout of this repository (or a location Claude Code can access)

## Load in a downstream project

Add this repository as a marketplace and install the plugins you need:

```bash
/plugin marketplace add nolte/claude-shared
/plugin install nolte-shared@nolte-shared
/plugin install nolte-engineering@nolte-shared   # code repos: implementation + test + code audits
/plugin install nolte-media@nolte-shared         # optional; needs image-generation credentials/binaries
/plugin install nolte-claude-dev@nolte-shared     # optional; only if you author Claude Code skills or agents
/plugin install nolte-planning@nolte-shared      # optional; only if you plan in project/ (mission/roadmap/feature/sprint)
/plugin install nolte-linux@nolte-shared         # optional; only if you build Linux images or appliances
```

For local testing without the marketplace flow, load the plugins directly from a local checkout, one `--plugin-dir` per plugin:

```bash
claude --plugin-dir /path/to/claude-shared --plugin-dir /path/to/claude-shared/plugins/nolte-media --plugin-dir /path/to/claude-shared/plugins/nolte-engineering --plugin-dir /path/to/claude-shared/plugins/nolte-claude-dev --plugin-dir /path/to/claude-shared/plugins/nolte-planning --plugin-dir /path/to/claude-shared/plugins/nolte-linux
```

Skills are invocable under their plugin's namespace:

```
/nolte-shared:spec
/nolte-claude-dev:skill-management
```

!!! tip "Symlink instead of copying"
    Optionally symlink individual skills. That keeps `claude-shared` alongside your own `.claude/` directory:
    ```bash
    ln -s /path/to/claude-shared/skills/<name> .claude/skills/<name>
    ```
    They show up in the `/skills` dialog and survive `claude --plugin-dir` switches.

## Work on the plugins themselves (dogfooding)

When you develop inside the `claude-shared` repo, pass every in-repo plugin with its own `--plugin-dir` (`task plugin:reload` runs exactly this). Claude Code then discovers the skills in place—no file duplication needed:

```bash
claude --plugin-dir . --plugin-dir ./plugins/nolte-media --plugin-dir ./plugins/nolte-engineering --plugin-dir ./plugins/nolte-claude-dev --plugin-dir ./plugins/nolte-planning --plugin-dir ./plugins/nolte-linux
```

Reload changes during a session with:

```
/reload-plugins
```

## Verify the plugins loaded

After startup, `/skills` lists the entries from this repo—for example `nolte-shared:spec` and `nolte-claude-dev:skill-management`. If something is missing, check:

1. `.claude-plugin/plugin.json` is valid JSON
2. Each folder contains `skills/<name>/SKILL.md` with valid frontmatter
3. Claude Code was started with the correct `--plugin-dir`
