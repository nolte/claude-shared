# Repository Project Structure

Status: draft

## Context
Projects in this ecosystem share a recognizable shape on disk: a Python (or multi-language) codebase with MkDocs documentation, Taskfile-driven automation, pre-commit and Renovate hygiene, a `spec/` folder for requirements, and Claude Code integration via `CLAUDE.md` and `.claude/`. Reference implementations are [`nolte/kamerplanter`](https://github.com/nolte/kamerplanter) (multi-component repository with backend, frontend, knowledge service, and HA integration) and [`nolte/kamerplanter-ha`](https://github.com/nolte/kamerplanter-ha) (single-purpose Home Assistant custom integration). New repositories should follow the same structural conventions so that tooling expectations, CI wiring, onboarding, and AI-assisted workflows work the same way across the portfolio.

## Goals
- Every new git repository has a predictable top-level layout that humans and AI agents can navigate without per-project discovery
- Common tooling (pre-commit, Renovate, MkDocs, Taskfile) is wired in consistently and in the same locations
- Dependency hygiene is automated portfolio-wide: every repository runs Renovate against the shared `nolte/gh-plumbing` preset so security and version updates land as PRs without per-repository configuration drift, and Renovate is therefore an essential part of every project rather than an optional add-on
- Claude Code integration (`CLAUDE.md`, `.claude/`) is present from day one
- The shape scales from a single-purpose repository to a multi-component monorepo without reorganization
- Local developer commands and CI invocations run through the same entry points

## Non-Goals
- Programming language choice (Python, TypeScript, Go, etc.)
- Specific CI platform features or the contents of individual workflow jobs
- Domain or business logic
- Release, versioning, and publishing processes (separate spec)
- Branching / Git-flow conventions (separate spec)

## Requirements

### Top-level files
- **MUST** include a `README.md` at the repository root with project intro, feature overview, quickstart, and pointers to full documentation; the internal structure of that file (required sections, ordering, badges, cross-repository links) is governed by the `readme-structure` spec
- **MUST** include a `.gitignore`
- **MUST NOT** carry a `.gitignore` entry that ignores `.audits/issue-orchestrate/` or `.audits/issue-batch-integration/`, the paths the orchestration skills write their run-scoped artifacts to (per `spec/project/issue-orchestration/` §Pre-analysis artifact lifecycle (transient) and `spec/project/issue-batch-integration/` §D); a broad `/.audits/` entry ignores both. Entries for dated, accumulating audit records (for example `.audits/2026-Q*/`) stay permitted
- **MUST** include a `CLAUDE.md` that documents AI-assisted development conventions, architecture hints, and command entry points for the repository
- **MUST** include a `renovate.json5` (the canonical default—JSON5 is preferred because the portfolio presets rely on inline comments) or `renovate.json` (the fallback, permitted only where JSON5 tooling is unavailable) that `extends` the portfolio-wide preset `github>nolte/gh-plumbing//renovate-configs/common#<tag>`, pinned to a release tag (for example `#v1.1.12`), so Renovate configuration stays aligned across the portfolio; per-repository overrides **SHOULD** stay narrow (typically package-grouping or automerge rules)
- **MUST** have the Renovate GitHub App (<https://github.com/apps/renovate>) installed on the repository so that the `renovate.json5` configuration above actually drives dependency updates; without the app, the config file is inert and no PRs or Dependency-Dashboard issues are produced. The same Probot-style installation pattern applies as for `settings` / `boring-cyborg`, and the install action is human-only
- **MUST** include a `.pre-commit-config.yaml` pinning linters and formatters relevant to the stack
- **MUST** include a `LICENSE` file at the root when the repository is public or intended for redistribution; **SHOULD** otherwise

### Claude Code integration
- **MUST** include a `.claude/` directory containing project-level Claude Code configuration (any combination of `agents/`, `skills/`, `commands/`, and `settings*.json` as needed)
- **MUST** keep `CLAUDE.md` and `.claude/` in sync with what the repository actually uses; stale references are treated as bugs

### CI and automation
- **MUST** include a `.github/` directory with workflows under `.github/workflows/`
- **MUST** include a `Taskfile.yml` (or `Taskfile.yaml`) at the repository root exposing reproducible commands for at least test, lint, and documentation targets; the file's canonical target vocabulary, namespacing, argument passthrough, and shared-Taskfile conventions are governed by `spec/project/taskfile/`; beyond requiring the file's presence, this spec only pins the individual target names its own requirements rely on (`task check` and `task setup`, below) and leaves the canonical vocabulary and conventions to that spec
- **MUST**, in a repository with lint, type-check, or test code, expose the aggregate quality gate under the portfolio-canonical target name `task check` (the rule `spec/project/quality-gate/` owns), so the gate's invocation stays identical across the portfolio; the gate's composition and output contract are governed by `spec/project/quality-gate/` and this spec never restates them, only pins the canonical target name
- **SHOULD** expose a `setup` target that creates the project-local environment and installs hooks/deps, so first-clone onboarding is one command
- **SHOULD** invoke lint, test, and docs commands from CI through Taskfile targets so local and CI behavior stay identical
- **SHOULD** produce CI status badges in `README.md` for the primary workflows

### Release and documentation workflows
The `nolte/gh-plumbing` portfolio ships reusable workflows for release management and documentation delivery. `spec/project/branching-model/` §Required GitHub workflows is the canonical source for the mandatory list (currently four workflows). This spec additionally surfaces the documentation and packaging companions so that a project-structure audit catches them even when the branching-model spec is read in isolation, but it never restates the list itself—changes to the mandatory set happen in `branching-model`, never here.

- **MUST** include every release-management workflow mandated by `spec/project/branching-model/` §Required GitHub workflows, each wired to the corresponding reusable workflow under `nolte/gh-plumbing/.github/workflows/`. The current set is `release-drafter.yml`, `release-publish.yml`, `release-cd-refresh-master.yml`, and `automerge.yaml`; the authoritative enumeration lives in `branching-model`
- **SHOULD** include `.github/workflows/release-cd-deliver-docs.yml`: triggered on `release: [published]` and invoking `nolte/gh-plumbing/.github/workflows/reusable-mkdocs.yaml`: whenever `mkdocs.yml` is present, so documentation is republished on every release
- **MAY** include a repository-specific packaging workflow (for example a `release.yml` that patches `manifest.json`, builds a ZIP, and uploads it via `gh release upload`) triggered on `release: [published]` when the repository ships a delivery artifact such as an HACS integration
- **MUST** pin every reference to a reusable workflow outside the repository to a release by a full-length commit digest with a trailing comment naming the release tag (for example `@<full-length commit digest> # v1.1.12`), rather than to a bare tag or a moving branch, so release-pipeline behavior stays reproducible (the pin form `spec/project/workflow-health/` requires)

Versioning policy and the Draft→Published release mechanics are governed by `spec/project/release-automation/` and `spec/project/release-artifact/`; this spec references them and never restates them.

### GitHub repository configuration
- **MUST** manage GitHub repository settings—topics, description, homepage, branch protection, labels, collaborators, and merge-button options—as code via `.github/settings.yml`, consumed by the [Probot Settings app](https://probot.github.io/apps/settings/)
- **MUST** inherit the portfolio-wide defaults via `_extends: nolte/gh-plumbing:.github/commons-settings.yml` (the short form `gh-plumbing:.github/commons-settings.yml` is equivalent within the `nolte` organization) and keep per-repository content limited to repo-specific fields such as `name`, `description`, `homepage`, and `topics`
- **MUST NOT** maintain repository settings manually through the GitHub UI once `.github/settings.yml` is present; any UI edit is drift and has to be reconciled back into the file
- **MUST** keep every label `description` in `.github/settings.yml` (and in any `commons-settings.yml` it inherits from) at **100 characters or fewer** (counted as UTF-16 code units, matching JavaScript `String.length` and GitHub's API enforcement). GitHub's labels API rejects longer descriptions with HTTP 422 `description is too long (maximum is 100 characters)`, at which point the Probot Settings App silently skips that one label and the rest of the sync run completes without surfacing the failure. Observed on 2026-05-01 in `nolte/gh-plumbing`: a 117-character description on the `release` label kept it from being created in the live repo while the other 19 labels of the same sync run landed successfully
- **MUST** include a `.github/release-drafter.yml` extending `nolte/gh-plumbing:.github/commons-release-drafter-v8.yml` to feed the release-notes drafter (the accompanying workflow is specified by the branching-model spec)
- **SHOULD** include a `.github/boring-cyborg.yml` extending `nolte/gh-plumbing:.github/commons-boring-cyborg.yml` for newcomer onboarding, automatic labeling, and reviewer assignment via the [Boring Cyborg app](https://probot.github.io/apps/boring-cyborg/)
- A `.github/stale.yml` isn't required: `nolte/gh-plumbing` deleted the `commons-stale.yml` it extended on 2021-12-26 (`11deb9e`), so the file can only point at a missing source. Automatic handling of inactive issues and pull requests is a per-repository choice outside this spec (#626)
- Issue templates under `.github/` are governed by `spec/project/github-issue-templates/`; this spec only surfaces them and never restates their shape
- The pull-request template `.github/pull_request_template.md` is governed by `spec/project/pull-request-workflow/`; this spec only surfaces it and never restates its shape
- **MAY** override individual keys from the inherited `commons-*.yml` files when a repository's needs diverge from the portfolio defaults; keep such overrides narrow and explain them alongside the change

### Documentation
- **MUST** include a `docs/` directory as the MkDocs source
- **MUST** include an `mkdocs.yml` at the repository root
- **SHOULD** publish the documentation site via a CI workflow (for example GitHub Pages)
- **MUST** organise `docs/` into per-language subdirectories (`docs/en/`, `docs/de/`, …) per `spec/project/mkdocs-structure/` §i18n and parity, which mandates the per-language layout and cross-language file-tree parity for every repository
- **SHOULD** structure the MkDocs site per `spec/project/mkdocs-structure/`, which defines the canonical navigation, plugin baseline, per-page structure, i18n parity, and extension hooks for project-type-specific specs; when a repository is first scaffolded, this site skeleton **SHOULD** be produced in its `mkdocs-structure`-conformant form (the per-language tree, navigation, and plugin baseline) rather than as a flat `index.md` stub, so new projects bootstrap into the standard documentation shape from the start

### Specifications
- **MUST** include a `spec/` directory at the repository root for requirements, NFRs, style guides, and domain knowledge
- **SHOULD** organize `spec/` by topic subfolder (for example `req/`, `nfr/`, `ui-nfr/`, `style-guides/`, `knowledge/`) once more than a handful of specs exist
- **MAY** reuse the multilingual spec skill convention (`<slug>/<lang>.md`) when the project needs translated specifications

### Project planning artefacts (optional)
The portfolio tracks roadmap, sprint, feature, and release-artefact records as version-controlled markdown under a top-level `project/` directory when the repository runs the Claude-driven planning suite (`roadmap-init`, `sprint-plan`, `feature-decompose`, and the `sprint-execute` / `sprint-review` skills that read those artefacts). The internal shape of each artefact is governed by its own spec (`roadmap`, `sprint`, `feature`, `release-artifact`); this spec only declares the directory layout that hosts them, so a project-structure audit recognises the planning surface even when those skills haven't yet run.

- **MAY** include a top-level `project/` directory holding the planning artefacts; absence is permitted for repositories that don't run the planning suite
- **MUST**, when `project/` is present, organise files as `project/roadmap.md` (the queue), `project/goals.md` (vision plus outcomes), `project/sprints/<NNNN>-<slug>.md` (one file per sprint), `project/features/<slug>.md` (one file per feature), and (when out-of-band releases occur) `project/release-artifacts/out-of-band/<NNNN>-<slug>.md` plus a regenerated `project/release-artifacts/out-of-band/INDEX.md`; the per-file shape is governed by the `roadmap`, `sprint`, `feature`, and `release-artifact` specs respectively. The same tree also holds the files sibling specs place there, each governed by that spec: `project/mission.md` (`mission`), `project/portfolio.yml` (`portfolio-management`), `project/requirements/<slug>.md` (`requirements-elicitation`), `project/test-strategy.md` (`test-pyramid-foundation`), and `project/blog-triggers/` (`blog-author-trigger`)
- **MUST NOT** nest the `project/` tree under `docs/` or any other subdirectory; the planning surface is a top-level orientation point, parallel to `spec/` and `tests/`
- **MUST NOT** redefine here any rule declared by the `roadmap`, `sprint`, `feature`, or `release-artifact` specs; this section is layout-only

### Tests
- **MUST** include a `tests/` directory at the repository root
- For Claude Code plugin / prompt-only repositories (the `.claude-plugin/` + `skills/` layout) with no runtime source, `tests/` is **SHOULD** rather than **MUST**; the validation surface for that project type is the frontmatter/contract check (for example `scripts/validate_skills.py`) wired as the `task test` target
- **SHOULD** mirror the shape of the source tree inside `tests/`
- **MAY** place end-to-end tests in a dedicated subfolder such as `tests/e2e/`

### Source layout
- **MUST** place primary source code under one of these conventional layouts:
  - `src/` for a single-component library or service
  - `src/<component>/` per subproject in a multi-component repository (for example `src/backend/`, `src/frontend/`, `src/knowledge-service/`)
  - `custom_components/<name>/` for a Home Assistant custom integration
  - `.claude-plugin/` together with `skills/<name>/` (and optionally `agents/<name>.md`) for a Claude Code plugin repository, where prompt and skill content is the primary deliverable and no runtime source exists
  - `playbooks/` and an inventory tree (`inventories/<env>/` per environment in the default *multi-environment-fleet* profile, or `inventory/` for the *single-environment-bootstrap* profile per `spec/ansible/playbook-development/` §Repository profiles) plus optional `group_vars/` and `host_vars/`, alongside `ansible.cfg` and `requirements.yml` at the repository root for an Ansible bootstrap or provisioning repository, where configuration and automation code is the primary deliverable and no runtime source exists. A top-level `roles/` here is **profile-dependent, not unconditional**: the default *multi-environment-fleet* profile **MUST NOT** carry one (roles arrive via `requirements.yml`), and only the *single-environment-bootstrap* profile **MAY** keep device-specific inline roles under `roles/<name>/`. Ansible's standard conventions can't be wrapped under a `src/` shell without breaking `ansible-playbook`'s default role and inventory discovery
  - the Galaxy-conformant role directories (`defaults/`, `vars/`, `tasks/`, `handlers/`, `templates/`, `files/`, `meta/`) at the repository root for a standalone Ansible role repository per `spec/ansible/role-development/`, optionally packaged as a collection under `<namespace>/<collection>/roles/<role>/` when shipping several related roles together; like the playbook variant, a role repo's layout can't be wrapped under a `src/` shell without breaking Ansible's role discovery
- **MUST NOT** keep primary source files loose at the repository root; only tooling configs, metadata, and small scripts may live there; the two Ansible variants above (playbook/provisioning repository and standalone role repository) are a deliberate exception to this rule
- **MAY** include a `scripts/` and/or `tools/` folder for repository-local automation helpers

### Python development (optional)
- **MUST** install and run all Python project dependencies inside a project-local Python virtual environment, regardless of whether that environment is created via `python -m venv`, `uv venv`, `virtualenv`, or an equivalent tool; system-wide or user-global installation of project dependencies isn't permitted
- **MUST** keep the local virtual-environment directory (typically `.venv/`) out of version control by listing it in `.gitignore`
- **MUST** include a `pyproject.toml` (at the repository root for a single-component repository, or under each `src/<component>/` for a multi-component repository) declaring `[build-system]`, project metadata (`name`, `version`, `license`, `authors`, `classifiers`, `urls`), and Python tooling configuration (`[tool.ruff]`, `[tool.pytest.ini_options]`, and similar); `pyproject.toml` carries distribution metadata and tooling configuration, while runtime dependencies remain in `requirements.txt` (see below) so the two files don't overlap beyond the installable-package case below
- **MUST** track direct runtime dependencies in a `requirements.txt`, located at the repository root for a single-component repository or under `src/<component>/requirements.txt` per component in a multi-component repository; the runtime install set is sourced from `requirements.txt`, not from a `[project.dependencies]` block in `pyproject.toml`
- **MAY** additionally declare the runtime dependencies in `[project.dependencies]` when the component is an installable package, because an installer reads only the package metadata; both declarations **MUST** then name the same packages, each version pinned in `requirements.txt` **MUST** satisfy the declared range, and an automated check **MUST** compare the two
- **SHOULD** track development- and test-only dependencies separately in a `requirements-dev.txt` (or `src/<component>/requirements-dev.txt`) so that production installs don't pull in tooling
- **SHOULD** wire Taskfile targets (for example `task install`, `task test`, `task lint`) so they create or use the project-local virtual environment and install into it, so local and CI execution share one entry point
- **MUST**, wherever a Taskfile target or script bootstraps the project-local virtual environment, install each dependency set from its committed hashed lock (see §Requirements file format below) with `pip install --require-hashes -r <set>.lock.txt` (or an equivalent hash-enforcing install such as `uv pip install --require-hashes`), never from the unpinned `requirements*.txt` input. An install without hash checks builds every environment from whatever the package index serves that day, and CI runs the same target, which `spec/project/continuous-integration/` §C already requires to resolve from a committed lock. A comment-only placeholder (see §Requirements file format) has no lock and is installed directly, still with `--require-hashes`, so the first pin that lands in it without a lock fails the install instead of passing unverified
- **MUST NOT** upgrade `pip`, or install any other tool, from the index without hash verification as part of that bootstrap (for example `pip install --upgrade pip`, or seeding `pip` into a `uv venv` with `--seed`). The `pip` that `python -m venv` bundles supports hash checking, and a `uv venv` needs no `pip` when the sets are installed with `uv pip install`, so either fetch is the one unverified step left in an otherwise hashed bootstrap
- **SHOULD** pass `--only-binary :all:` to those installs, so a dependency without a wheel aborts the install instead of building from a source distribution whose build backend pip fetches without hashes; a set that needs a source build records that exception next to its install command

### Requirements file format (optional, applies when `requirements*.txt` exist)
These rules apply to every `requirements.txt` and `requirements-dev.txt` written under this spec and to the locks and Renovate wiring that accompany them, and exist so that scaffolding and drift checks can validate the file structure—not just its presence.

- **MUST** list every dependency on its own line with an explicit version specifier (for example `pkg>=1.2`, `pkg==1.2.3`, or `pkg~=1.2`); bare package names without a specifier aren't permitted because they let transitive resolution drift silently across installs
- **MUST NOT** chain `requirements-dev.txt` to `requirements.txt` via a `-r requirements.txt` (or equivalent `--requirement`) directive; the Taskfile pattern in the section above installs both sets independently, so the chain is redundant, hides the dev-only contract, and silently follows a stale runtime list when one accidentally lands
- **MUST** pair every `requirements*.txt` set that the virtual-environment bootstrap installs and that lists at least one dependency with a committed lock beside it, named `<set>.lock.txt` (for example `requirements.lock.txt`, `requirements-dev.lock.txt`) and generated from that input with hashes (`uv pip compile <set>.txt --output-file=<set>.lock.txt --generate-hashes`, or `pip-compile <set>.txt --output-file=<set>.lock.txt --generate-hashes`), so every pinned distribution, transitive ones included, carries a `--hash`. The `.txt` input stays the hand-edited list; the lock is regenerated from it and never edited by hand. The rules above about version specifiers and chaining apply to that input, not to the generated lock. A lock resolves for one platform and Python version unless told otherwise, and a dependency that only another platform or version needs is then missing from it, which `--require-hashes` turns into a failed install there; pin the target with `uv pip compile --python-version` (or run `pip-compile` under the target interpreter), or use `uv pip compile --universal` where contributors and CI differ
- **MUST** keep the lock's generated header naming its output in the `--output-file=<lock>` form, not `-o <lock>`: Renovate's `pip-compile` manager refreshes a lock by re-running the command it reads from that header and skips a lock whose header uses the short form, so its pins would never move
- **SHOULD** enable Renovate's `pip-compile` manager for the locks (it matches no file by default, so `managerFilePatterns` has to name them) and disable the `pip_requirements` manager for the locks and their `.txt` inputs, which would otherwise bump a single pin without regenerating the lock; without both, a correct header still leaves the lock unrefreshed
- **MAY** use `#` comment lines for headers, rationale, or upstream-tracking pointers; a comment-only `requirements.txt` is permitted as a temporary placeholder when no runtime dependency has been published yet (for example, an SDK still pre-release), but the placeholder **MUST** be replaced with real entries as soon as the first runtime dependency lands

### Home Assistant integrations (optional)
- **MAY** include a `hacs.json` at the repository root when the repository ships an HA custom integration
- **MUST** place integration code in `custom_components/<domain>/` using the integration's lowercase ASCII HA domain as the folder name when `hacs.json` is present
- **MAY** include an `info.md` for HACS-rendered repository metadata

### Containerization and orchestration (optional)
- **MAY** include `docker-compose.yml` (and variants such as `docker-compose.e2e.yml`, `docker-compose.release.yml`) for local stack bring-up
- **MAY** include a `docker/` folder holding per-service Dockerfiles and build contexts
- **MAY** include `helm/` and `skaffold.yaml` for Kubernetes-based development loops
- **MUST** provide a `.env.example` documenting every required environment variable when the stack is configured through env files
- **MUST NOT** track a real `.env` in version control; `.env` **MUST** be listed in `.gitignore`

### Branding and assets (optional)
- **MAY** include a `brand/` folder for source brand assets (logos, banners) that are referenced by docs or README

## Acceptance Criteria
- [ ] `README.md`, `.gitignore`, `CLAUDE.md`, `.pre-commit-config.yaml`, and `renovate.json5` (or, only where JSON5 tooling is unavailable, `renovate.json`) exist at the repository root
- [ ] `README.md` introduces the project, gives a feature overview and a quickstart, and points to the full documentation
- [ ] `CLAUDE.md` documents the repository's AI-assisted development conventions, architecture hints, and command entry points
- [ ] `CLAUDE.md` and `.claude/` match what the repository actually uses: every path, command, skill, and agent they reference resolves, and no description contradicts the current state
- [ ] `.pre-commit-config.yaml` configures the linters and formatters relevant to the stack, each pinned to a fixed version
- [ ] `renovate.json5` (or `renovate.json`) extends `github>nolte/gh-plumbing//renovate-configs/common#<tag>` pinned to a release tag, not a moving branch
- [ ] Repository-specific overrides in the Renovate configuration stay narrow (typically package-grouping or automerge rules), or the deviation and its reason are recorded
- [ ] The Renovate GitHub App (slug `renovate`) is installed on the repository, verifiable via the App's repository selection, a Dependency-Dashboard issue or Renovate-authored PRs that the App still updates, or the Mend Renovate dashboard at `https://developer.mend.io/github/<owner>/<repo>`
- [ ] `.claude/` exists and contains at least one of `agents/`, `skills/`, `commands/`, or a `settings*.json` file
- [ ] `.github/workflows/` contains at least one workflow file
- [ ] The workflows invoke lint, test, and docs commands through Taskfile targets, or the deviation and its reason are recorded
- [ ] `.github/workflows/` contains every workflow listed in `spec/project/branching-model/` §Required GitHub workflows (currently `release-drafter.yml`, `release-publish.yml`, `release-cd-refresh-master.yml`, `automerge.yaml`), each wired to the matching `nolte/gh-plumbing` reusable workflow
- [ ] Where `mkdocs.yml` is present, `.github/workflows/release-cd-deliver-docs.yml` exists, triggers on `release: [published]`, and invokes `nolte/gh-plumbing/.github/workflows/reusable-mkdocs.yaml`, or the deviation and its reason are recorded
- [ ] Every reference in `.github/workflows/` to a reusable workflow outside the repository is pinned to a full-length commit digest with a trailing comment naming the release tag, not to a bare tag or a moving branch
- [ ] `.github/settings.yml` is present and extends `nolte/gh-plumbing:.github/commons-settings.yml` (or the equivalent short form); apart from permitted overrides of inherited keys, it holds only repository-specific fields such as `name`, `description`, `homepage`, and `topics`
- [ ] The live GitHub repository settings match `.github/settings.yml` including its inherited defaults; an edit made in the GitHub UI is reconciled back into the file
- [ ] Every label `description` field in `.github/settings.yml` and the inherited `commons-settings.yml` is 100 characters or fewer
- [ ] `.github/release-drafter.yml` is present and extends `nolte/gh-plumbing:.github/commons-release-drafter-v8.yml`
- [ ] `.github/boring-cyborg.yml` is present and extends `nolte/gh-plumbing:.github/commons-boring-cyborg.yml`, or the deviation and its reason are recorded
- [ ] `Taskfile.yml` or `Taskfile.yaml` is present and `task --list` enumerates test, lint, and docs targets
- [ ] In a repository with lint, type-check, or test code, `task --list` also shows the aggregate `check` target
- [ ] On a fresh clone, `task setup` alone creates the project-local environment and installs the hooks and dependencies, or the deviation and its reason are recorded
- [ ] `docs/` and `mkdocs.yml` exist, and `mkdocs build` completes without errors
- [ ] `docs/` is organised into per-language subdirectories (`docs/en/`, `docs/de/`, …) that satisfy `spec/project/mkdocs-structure/` §i18n and parity
- [ ] The MkDocs site follows `spec/project/mkdocs-structure/`, and a newly scaffolded repository starts with that site skeleton (per-language tree, navigation, and plugin baseline) instead of a flat `index.md` stub, or the deviation and its reason are recorded
- [ ] A CI workflow publishes the documentation site, or the deviation and its reason are recorded
- [ ] `spec/` exists at the repository root
- [ ] Once more than a handful of specs exist, `spec/` is organized by topic subfolder, or the deviation and its reason are recorded
- [ ] `tests/` exists at the repository root; a Claude Code plugin / prompt-only repository (`.claude-plugin/` + `skills/`) with no runtime source lacks it only because its `task test` target runs a frontmatter/contract validation instead (for example `scripts/validate_skills.py`)
- [ ] `tests/` mirrors the shape of the source tree, or the deviation and its reason are recorded
- [ ] Primary source lives under `src/`, `src/<component>/`, `custom_components/<name>/`, `.claude-plugin/` + `skills/<name>/`, **or** the repository is an Ansible bootstrap / provisioning repository with `playbooks/`, `ansible.cfg`, `requirements.yml`, and its profile's inventory tree at the root (`inventories/<env>/` in the multi-environment profile, `inventory/` and optionally top-level `roles/` only in the `single-environment-bootstrap` profile), **or** an Ansible role repository with the Galaxy role directories at the root or, packaged as a collection, under `<namespace>/<collection>/roles/<role>/`; not loose at the root
- [ ] If the repository contains Python source code (`*.py` files, `custom_components/<name>/`, or `pyproject.toml`), a `requirements.txt` is present at the repository root (single-component) or under each `src/<component>/` that ships Python code (multi-component) and lists every direct runtime dependency, and the runtime install takes its dependency set from it, through its hashed lock where one exists, rather than from a `[project.dependencies]` block in `pyproject.toml`; a comment-only placeholder stands only until the first runtime dependency lands
- [ ] A `[project.dependencies]` block exists only for an installable package, names the same packages as `requirements.txt` with ranges its pins satisfy, and an automated check compares the two
- [ ] Development- and test-only dependencies are listed in a separate `requirements-dev.txt` (or `src/<component>/requirements-dev.txt`), not in `requirements.txt`, or the deviation and its reason are recorded
- [ ] If the repository contains Python source code, a `pyproject.toml` exists at the repository root (single-component) or under each `src/<component>/` (multi-component) and declares `[build-system]`, project metadata, and any Python tooling configuration in use
- [ ] If the repository contains Python source code, `.gitignore` excludes the local virtual-environment directory (for example `.venv/`)
- [ ] Python project dependencies are installed and run only inside a project-local virtual environment; no Taskfile target, script, workflow, or documented command installs them system-wide or user-globally
- [ ] Taskfile targets that need the Python dependencies (for example `task install`, `task test`, `task lint`) create or use that environment and install into it, or the deviation and its reason are recorded
- [ ] If `requirements.txt` or `requirements-dev.txt` is present, every non-comment, non-blank line carries a version specifier (no bare package names)
- [ ] If `requirements-dev.txt` is present, it doesn't contain a `-r requirements.txt` (or `--requirement`) directive
- [ ] If a Taskfile target or script bootstraps the project-local virtual environment, it installs every dependency set from its `*.lock.txt`, or from a comment-only placeholder, with `--require-hashes` or an equivalent hash-enforcing install, and fetches neither `pip` nor any other tool from the index without hash verification
- [ ] Each of those installs passes `--only-binary :all:`, or the exception is recorded next to its install command
- [ ] Every `requirements*.txt` set that bootstrap installs and that lists at least one dependency has a committed `<set>.lock.txt` beside it, generated from that set and never edited by hand, in which every pinned distribution carries a `--hash`, and whose header names its output with `--output-file=`
- [ ] Renovate's `pip-compile` manager is enabled with a `managerFilePatterns` entry that matches the locks, and its `pip_requirements` manager is disabled for the locks and their `.txt` inputs, or the deviation and its reason are recorded
- [ ] If the stack is configured through env files, a `.env.example` documents every required environment variable
- [ ] Git tracks no real `.env`, and a literal `.env` entry appears in `.gitignore`
- [ ] If `hacs.json` is present, `custom_components/<domain>/` exists and matches the HA integration domain
- [ ] If `project/` is present, planning artefacts live under the layout `project/roadmap.md`, `project/goals.md`, `project/sprints/<NNNN>-<slug>.md`, `project/features/<slug>.md`, or `project/release-artifacts/out-of-band/<NNNN>-<slug>.md` (with `project/release-artifacts/out-of-band/INDEX.md` when at least one out-of-band entry exists); the sibling-spec files `project/mission.md`, `project/portfolio.yml`, `project/requirements/<slug>.md`, `project/test-strategy.md`, and `project/blog-triggers/` are part of the layout, and any other nested or alternative location fails validation
- [ ] §Project planning artefacts (optional) of this spec declares only the directory layout and redefines no rule of the `roadmap`, `sprint`, `feature`, or `release-artifact` specs
- [ ] `README.md` shows CI status badges for the primary workflows, or the deviation and its reason are recorded
- [ ] A `LICENSE` file exists at the root if the repository is public or intended for redistribution; any other repository has one too, or the deviation and its reason are recorded
- [ ] `git check-ignore .audits/issue-orchestrate/0/analysis.md .audits/issue-batch-integration/probe/analysis.md` prints nothing (exit 1)

## Open Questions
- Should the spec additionally prescribe community-health files `CODEOWNERS`, `SECURITY.md`, and `SUPPORT.md` for `.github/`? Issue templates (`github-issue-templates`) and the pull-request template (`pull-request-workflow`) are now covered by dedicated specs; the remaining community-health files `CODEOWNERS` / `SECURITY.md` / `SUPPORT.md` are owned here and stay open.
