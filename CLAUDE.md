# CLAUDE.md

Orientation for Claude Code and contributors working inside this repository.

## What this repo is

`claude-shared` is a Claude Code **plugin monorepo**: six plugins sharing one `spec/` corpus, one Taskfile, and one CI pipeline. A split needs a **distribution-contract** difference (`spec/claude/plugin-scoping/` §"When to split into a separate plugin"), never topic or count.

| Plugin | Path | Scope (split signal) |
| --- | --- | --- |
| `nolte-shared` | repo root | delivery lifecycle: planning, specs, PR & release, docs/prose, portfolio; every adopter installs it |
| `nolte-media` | `plugins/nolte-media/` | image generation, media processing (runtime: Cloudflare/Gemini/Pollinations credentials, `vtracer`) |
| `nolte-engineering` | `plugins/nolte-engineering/` | implementation, test tiers, quality gate, frontend, code-security/dependency/license audits (audience: code repos) |
| `nolte-claude-dev` | `plugins/nolte-claude-dev/` | skill/agent authoring (audience: skill/agent authors) |
| `nolte-planning` | `plugins/nolte-planning/` | mission→roadmap→feature→sprint chain plus its reviewers, kept whole (audience) |
| `nolte-linux` | `plugins/nolte-linux/` | Linux image/appliance audit, authoring, VM boot verification (audience; runtime: QEMU + UEFI) |

Every non-root plugin installs on top of `nolte-shared`. The `spec/` corpus stays repo-wide. All six version in **lockstep** with the release tag: `.github/release-automation.yml` declares each `plugin.json` `version` plus `marketplace.json` `metadata.version`; marketplace `plugins[].version` is intentionally absent.

## Layout

- `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` — `nolte-shared` manifest; marketplace catalog listing all six plugins
- `skills/<name>/SKILL.md`, `agents/<name>.md` — `nolte-shared` skills and agents; `plugins/<plugin>/` holds the other five, each with its own `.claude-plugin/plugin.json`
- `spec/` — bilingual specs governing all plugins (shipped only inside the `nolte-shared` payload)
- `docs/` — bilingual MkDocs source; catalog per plugin, configured in `docs/catalog-sources.yml`
- `project/` — this repo's planning surface (mission, goals, roadmap, features, sprints, blog-triggers)
- `portfolio/` — portfolio-level data; `scripts/` — automation behind the Taskfile (`validate_skills.py` auto-discovers every plugin)
- `.claude/` — this repo's own config, not shipped: `settings.json` hooks and allowlist; `rules/*.md` load every session, or only on matching paths when they declare `paths:`

Skills are namespaced by plugin, e.g. `/nolte-shared:spec`, `/nolte-engineering:quality-gate`.

## Command entry points

- `task setup` — build `.venv` from the hashed lock (`task install`), then install the pre-commit hooks from it, in the primary checkout only (once after cloning; `source .venv/bin/activate` before the other tasks)
- `task lint` / `task test` / `task docs` — pre-commit checks / frontmatter validation / MkDocs build
- `task plugin:reload` — launch Claude Code with all six in-repo plugins loaded (dogfooding; `/reload-plugins` picks up changes in-session)
- `task worktree:add -- <branch> [slug]` — spec-conformant worktree off `origin/develop` with its own `.venv`
- `task resume` — list this working copy's resumable sessions

## Conventions

Skills: scaffold via `/nolte-claude-dev:skill-management`. Specs: `/nolte-shared:spec`. Structure drift: `/nolte-shared:project-structure-apply`. PRs: `/nolte-shared:pull-request-create` per `spec/project/pull-request-workflow/`.

## Authoring rules

- Keep `CLAUDE.md`, `spec/`, and the plugin manifests in sync with what the repo ships.
- Never copy plugin-owned skills into a consumer's `.claude/skills/`; distribution is via the marketplace.
- Generated configuration (`.github/*.yml`, `Taskfile.yml`, workflow YAML) is written in English, regardless of the conversation language.

## Parallel working copies (worktrees)

`spec/project/parallel-working-copies/` is the single source of truth.

- **The primary checkout (`~/repos/github/claude-shared/`) is for integration only and MUST stay on `develop`.** Every feature change happens in a dedicated worktree off `develop`, created with `task worktree:add -- <branch> [slug]` under `${NOLTE_WORKTREE_ROOT:-~/repos/.worktrees}/claude-shared/<slug>/` (agent-initiated: `.../agents/<slug>/`), never under `.claude/worktrees/`; before the first `Agent({isolation: "worktree"})` call, set `CLAUDE_AGENT_WORKTREE_ROOT` to a root under `.../agents/`. A primary checkout found on a feature branch is drift to repair.
- **Plan before work:** `.resume/<slug>/plan.md` (seeded by `task worktree:add`) MUST exist before substantive work, which then runs in a fresh top-level session started from the worktree, since only those are resumable. Exception: an orchestrating skill's checkpoint under `.resume/` that names branch, worktree, goal, steps, and state may stand in for the plan while one session carries the work to the PR.
- Enforced by the `PreToolUse` hook `scripts/guard_feature_branch_hook.py` and the `guard-primary-checkout` pre-commit hook; both no-op inside linked worktrees.

## Crash recovery / resuming interrupted work

Session transcripts persist under `~/.claude/projects/<encoded-cwd>/`: `task resume` lists them, then `claude --resume <id>`. `scripts/wip_journal.py` keeps a trail in `.resume/session-journal.md`; in-scope skills checkpoint to `.resume/<name>/<run-id>.yml` per `spec/claude/resumable-work/`. For crash-safe multi-source research prefer a Workflow run (`resumeFromRunId`) over `deep-research`.

## Blog-author trigger (feature → done)

Roles and rules load from `.claude/rules/blog-author-trigger.md` when working under `project/features/`, `project/sprints/`, or `project/blog-triggers/`; contract in `spec/project/blog-author-trigger/`.
