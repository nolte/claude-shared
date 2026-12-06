---
title: Development
audience: [external-contributor, maintainer]
content_mode: meta
track: developer-docs
last_updated: 2026-05-19
---

# Development

This section is for contributors working on the `claude-shared` repository itself—adding new skills, new agents, or maintaining the specifications.

- [Project Structure](project-structure.md): where things live and why
- [Contributing](contributing.md): workflow, conventions, commits

## Dogfooding

Dogfooding means using the plugins inside this repository's own development workflow.

When working on the repo, launch Claude Code with every in-repo plugin, one `--plugin-dir` each (`task plugin:reload` runs exactly this):

```bash
claude --plugin-dir . --plugin-dir ./plugins/nolte-media --plugin-dir ./plugins/nolte-engineering --plugin-dir ./plugins/nolte-claude-dev --plugin-dir ./plugins/nolte-planning --plugin-dir ./plugins/nolte-linux
```

`/reload-plugins` picks up changes during a session.

## Read the spec first

Before writing a new skill or agent, read the relevant specification:

- [Skill Authoring](../references/specs/skill-management.md)
- [Agent Authoring](../references/specs/agent-management.md)

Create new skills through the [Skill Management](../skills/nolte-claude-dev/skill-management.md) skill itself—that guarantees conformance.
