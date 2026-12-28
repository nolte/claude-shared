---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "919"
classification: "bug"
secondary-classes: []
route: "direct"
status: approved
created: "2026-12-28"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- **Repository**: nolte/claude-shared
- **Issue**: #919 — skills: regenerate docs/requirements.lock.txt when a skill adds a docs dependency
- **URL**: https://github.com/nolte/claude-shared/issues/919
- **Labels**: none
- **Linked items**: origin #916/#917/#918 (closed via #920, `22457ea3`); rule owner #915 (`a41cc994`)
- **Prior art checked**: no open PR against `develop` (`gh pr list --state open --base develop` empty, 2026-12-28); no `project/requirements/` artefact for the issue; #920 carried the same rule into `skills/project-structure-apply/references/operations.md`, whose wording is the precedent
- **Working copy**: `/home/nolte/repos/.worktrees/claude-shared/919-docs-lock`; detect=0; created via `task worktree:add`; ignore check `git check-ignore -q` on this path: ignored=1
- **Requirements gate**: no artefact meets `τ_high`; operator override recorded at the single gate on 2026-12-28 (the issue states Problem and Expected, and the governing rule is `spec/project/project-structure/` §Requirements file format)

## Classification

- **Primary class**: bug
- **Secondary class(es)**: none
- **Rationale**: three shipped skills leave a consumer repository in a state its own hash-checked docs install rejects
- **Asserted cause verified**: confirmed on `origin/develop` @ `1d5adea5`: `skills/mermaid-diagrams-apply/SKILL.md:94`, `plugins/nolte-claude-dev/skills/skill-agent-catalog-apply/references/apply-changes.md:105`, and `skills/mkdocs-structure-apply/references/operations.md:47-49` each add a docs dependency; `git grep -n -i 'requirements\.lock\|lock\.txt\|generate-hashes' origin/develop -- <the three skill directories>` returns no line, so none of them names the lock

## Scope

- **In scope**:
  - the three skills' apply steps regenerate the hashed lock after editing a `requirements*.txt` input, or hand the operator the exact command when `uv` isn't available
  - the three skills' audit steps report an input entry that is absent from an existing lock as drift
  - the worked examples that show the append (`skill-agent-catalog-apply/examples/01`, `02`; `mermaid-diagrams-apply/examples/01`)
  - `agents/mermaid-diagram-reviewer.md:130`, the read-only twin whose `setup-drift` findings route to `mermaid-diagrams-apply`
  - a class guard under `tests/`
- **Out of scope**:
  - `spec/` changes: the rule already exists (`spec/project/project-structure/en.md:122`)
  - manifests other than a `requirements*.txt` set (`pyproject.toml` extras, `uv.lock`, `poetry.lock`): the spec rule doesn't cover them; `mkdocs-structure-apply` keeps reporting the manager's own command
  - this repository's own `docs/requirements.lock.txt`, which is consistent (#924)

## Route

- **Decision**: direct
- **Rationale**: one outcome (skills keep input and lock in step), one PR strand, no roadmap item

## Work packages

### P1 — mermaid-diagrams-apply and its reviewer

- **Problem statement**: setup apply appends `pymdown-extensions>=10` to `docs/requirements.txt` and stops; the audit never looks at the lock
- **Acceptance criteria**:
  - `SKILL.md` §"Setup apply": after the append, when `docs/requirements.lock.txt` exists the skill reruns the command its header names, otherwise it generates the lock with `uv pip compile --python-version=<x.y> docs/requirements.txt --output-file=docs/requirements.lock.txt --generate-hashes`; without `uv` it prints that command for the operator and leaves the item at drift
  - `SKILL.md` §"Setup audit": an existing lock that doesn't pin `pymdown-extensions` is `drift`
  - `examples/01-wire-up-mkdocs-fresh.md` shows the lock step
  - `agents/mermaid-diagram-reviewer.md`: an existing lock without the pin is a `setup-drift` finding; frontmatter `description` unchanged
- **Touched files / artifacts**: `skills/mermaid-diagrams-apply/SKILL.md`, `skills/mermaid-diagrams-apply/examples/01-wire-up-mkdocs-fresh.md`, `agents/mermaid-diagram-reviewer.md`
- **Specialist**: `nolte-claude-dev:claude-plugin-developer`
- **Depends on**: none

### P2 — skill-agent-catalog-apply

- **Problem statement**: §2.4 appends the catalog plugins to the docs dependency file without the lock; the audit checklist row reads only the input
- **Acceptance criteria**:
  - `references/apply-changes.md` §2.4: for the `docs/requirements.txt` and `requirements/docs.txt` shapes the lock step of P1 follows the append
  - `references/audit-checklist.md` row "Docs deps include…": an existing lock that lacks one of the required packages is drift
  - `examples/01` and `02` show the lock step
  - `SKILL.md` frontmatter `description` unchanged (1012 of 1024 characters)
- **Touched files / artifacts**: `plugins/nolte-claude-dev/skills/skill-agent-catalog-apply/references/apply-changes.md`, `references/audit-checklist.md`, `examples/01-plugin-mode-fresh-wireup.md`, `examples/02-consumer-mode-with-multiple-sources.md`
- **Specialist**: `nolte-claude-dev:claude-plugin-developer`
- **Depends on**: none

### P3 — mkdocs-structure-apply

- **Problem statement**: scaffold and patch add baseline-plugin pins to the detected manifest; for a `requirements*.txt` manifest nothing regenerates its lock
- **Acceptance criteria**:
  - `references/operations.md` scaffold and patch: when the manifest is a `requirements*.txt` set, the lock step of P1 follows the approved addition; the existing "never run `pip install`" rule stays, since a compile installs nothing
  - `references/operations.md` audit: an input entry absent from an existing lock is drift
  - `SKILL.md` frontmatter `description` unchanged (1024 of 1024 characters)
- **Touched files / artifacts**: `skills/mkdocs-structure-apply/references/operations.md`
- **Specialist**: `nolte-claude-dev:claude-plugin-developer`
- **Depends on**: none

### P4 — class guard

- **Problem statement**: nothing stops a fourth skill from instructing an edit to a requirements input without the lock
- **Acceptance criteria**:
  - `tests/test_requirements_input_lock_guard.py` walks the shipped skill and agent Markdown via `git ls-files`; a file that instructs a write to a `requirements*.txt` input, matched on a fixed verb vocabulary, has to name the `.lock.txt` regeneration
  - read-only mentions sit in an exact allowlist whose size the test asserts
  - a positive control fails the guard, and the guard fails on `origin/develop` for exactly the files P1–P3 repair
  - an empty walk fails the test
- **Touched files / artifacts**: `tests/test_requirements_input_lock_guard.py`
- **Specialist**: `nolte-engineering:unit-test-generator`
- **Depends on**: P1, P2, P3

## Existing installations / upgrade / rollback

P1–P4: not applicable — touches no persisted state, consumer configuration key, invocation name or artifact path. health gate: none (Claude plugin).

## Dependency ordering

P1 ; P2 ; P3 (independent) → P4

## Risks

- A fixed-vocabulary guard doesn't see a paraphrase: the touched pages are read whole in the diff review.
- `mkdocs-structure-apply` and `skill-agent-catalog-apply` sit at their description cap: body and reference edits only.
- The lock step needs `uv` and network on the consumer's machine: the fallback is the printed command, and the item stays at drift, so a missing tool is never reported as a pass.
- Not security-sensitive: no workflow, settings, shell or script path is touched.

## Open questions

none

## Findings

| Finding | Source | Outcome | Reproduction | Issue |
|---|---|---|---|---|

## Dispatch log
