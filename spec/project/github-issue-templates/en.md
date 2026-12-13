# GitHub Issue Templates

Status: draft

## Context

GitHub repositories in the nolte portfolio cover diverse project types: Claude Code plugins (skills, agents, specs), Python applications (for example `kamerplanter`), CLIs, libraries, documentation-only repos. A single generic "bug report" / "feature request" template gives maintainers and contributors too little context. A Claude-plugin bug needs the plugin version and the affected skill name; a `kamerplanter` bug needs the camera model, the firmware version, and the failing planting step. Without project-specific prompts, issues land incomplete and triage cost rises.

The `project-structure` spec leaves this gap explicitly open: community-health files (issue templates, CODEOWNERS) aren't yet prescribed. This spec closes the issue-template half of that gap and defines a methodology (not a fixed template) that a downstream skill can run on any repo to generate the right templates for that repo's project type.

Readers: authors of the downstream skill that generates project-type-specific issue templates, reviewers checking template fit, and the maintainers and contributors who triage the issues those templates shape.

## Goals

- Define a repeatable procedure for deriving project-specific issue templates from a repo's project type and audience profile.
- Establish a minimum baseline (which template kinds every repo MUST ship) and a structured way to add project-specific fields beyond it.
- Standardise on GitHub Issue Forms (YAML) so triage data is structured, validated, and filterable, not free-form prose.
- Provide enough detail that a skill can scaffold templates for a fresh repo and incrementally update templates for an existing repo without a human authoring each file.
- Stay aligned with the `audience-identification` spec; issue templates are a documentation artefact aimed at identified audiences (reporters, the triage role, maintainers).

## Non-Goals

- Pull-request templates. Those are governed by `pull-request-workflow`.
- Authoring concrete templates for every imaginable project type. This spec defines the *method*; templates themselves are generated per repo.
- Discussion templates (`.github/DISCUSSION_TEMPLATE/`). Out of scope; can be a follow-up spec.
- Localisation of issue templates. The GitHub issue UI is English-only in practice; templates remain English regardless of the repo's documentation language.
- CODEOWNERS, SECURITY.md, SUPPORT.md. Tracked separately under the `project-structure` open questions. Community-health ownership splits three ways: issue templates are owned here, pull-request templates by `pull-request-workflow`, and CODEOWNERS / SECURITY.md / SUPPORT.md by `project-structure`.

## Requirements

### Storage and format

- **MUST** place every issue template under `.github/ISSUE_TEMPLATE/` in the repo root.
<!-- vale Microsoft.Contractions = NO -->
- **MUST** use GitHub Issue Forms (`.yml`, top-level keys `name`, `description`, `body`, optional `title`, `labels`, `assignees`, `projects`, `type`) for any template that asks for structured information [R1], [R4], [R5]. Free-form Markdown templates (`.md`) are reserved for purely informational stubs and **SHOULD NOT** be used otherwise.
<!-- vale Microsoft.Contractions = YES -->
- **MUST** include a `.github/ISSUE_TEMPLATE/config.yml` with at minimum `blank_issues_enabled: false` unless the project type explicitly opts in to blank issues [R3], [R4].
- **MUST** keep all template content in English regardless of the repo's documentation language, because the GitHub issue UI doesn't translate.

### Baseline templates

Every repo **MUST** ship at least:

- **`bug_report.yml`**: captures observed vs expected behaviour, reproduction steps, environment.
- **`feature_request.yml`**: captures the proposed change, the user need behind it, and the alternatives considered.

Repos **SHOULD** add further templates only when the audience analysis or the project type makes them load-bearing. Common additions:

- `documentation.yml`: for repos whose primary deliverable is documentation, or whose docs are heavy.
- `question.yml`: only when GitHub Discussions aren't enabled; otherwise route to Discussions via `config.yml`.
- `chore.yml` / `maintenance.yml`: for repos with frequent dependency or housekeeping issues.
- `spec_finding.yml`: for a repository that holds portfolio-wide specs. It captures a failure form or a gap **measured in another repository** and pre-fills the repository's spec-finding label. The label isn't cosmetic. `spec/project/continuous-improvement/` §"Portfolio gap closure" counts these open issues as a gap signal, and one half of its detector reads that label. A finding filed without the label is still counted by the other half, but only if its body happens to name the other repository, which two of the five bodies in the corpus that motivated the rule never do (`nolte/claude-shared#649`).

### Project-type-driven derivation

A template-generation skill **MUST** follow this derivation procedure, in order:

1. **Identify project type.** Inspect the repository to classify it. Suggested signals (non-exhaustive):
   - Claude Code plugin → `.claude-plugin/plugin.json` exists, `skills/` and/or `agents/` folders present.
   - Python application → `pyproject.toml` with an application entry point, no library distribution metadata.
   - Python library → `pyproject.toml` declaring a distributable package.
   - Node / TypeScript library or app → `package.json` with `main` / `exports` (library) versus `bin` / `scripts.start` (app).
   - CLI tool → declared CLI entry point in `pyproject.toml` / `package.json` / `Cargo.toml`.
   - Documentation-only repo → presence of `mkdocs.yml`, `docusaurus.config.*`, or similar with no application code.
2. **Resolve audience profile.** If an audience artefact already exists per `audience-identification`, read it; otherwise dispatch the `audience-identify` skill on the repo first. Issue templates are written for the *reporter* audience and the *triage* audience; both must be identified.
3. **Derive triage questions.** For each baseline template plus any project-type-specific extras, list the questions a maintainer doing triage will ask within five minutes of receiving the issue. Those questions become required fields, except on `feature_request.yml`, where the required-field cap in §Field hygiene holds and every further triage question becomes an optional field. Examples:
   - Claude-plugin bug: which skill or agent, plugin version, Claude Code version, command transcript.
   - Python application bug: OS, Python version, install method, command / transcript, `traceback`.
   - Library API bug: library version, minimal reproducer snippet, runtime version.
   - Application feature: which user goal it serves, which audience segment, alternatives considered.
4. **Encode questions as Issue Forms components.** Use the minimum component complexity that fits [R2], [R4], [R5]:
   - Single short string → `input`.
   - Long free text → `textarea` (with `render: shell` for logs and `traceback` output).
   - One-of choice → `dropdown` with the actual valid values, not "Other / please specify."
   - Multiple-of choice → `checkboxes`.
   - Acknowledgement gates (code of conduct, search check) → `checkboxes` with `required: true`.
5. **Set labels and assignees.** Pre-fill `labels:` from the project's label taxonomy (often a `.github/labels.yml` or Probot `settings.yml`). Only pre-fill `assignees:` when the repo has a stable triage owner.
   A template whose issues are counted by a portfolio rule **MUST** pre-fill the label that rule reads, rather than leaving it to the filing author. A label a person has to remember reintroduces the human step the counting rule exists to remove. The label has to exist in the repository, because GitHub silently drops a pre-filled label that doesn't [R1].
6. **Wire the chooser.** Update `.github/ISSUE_TEMPLATE/config.yml` with `contact_links` for any external destinations (Discussions, support forum, security policy) so the chooser surfaces them alongside the templates. A security `contact_link` is **REQUIRED**: until `project-structure` specifies a `SECURITY.md` location, point it at GitHub private vulnerability reporting; once that location is specified, point it at the repo's `SECURITY.md` instead.
7. **Record the applied derivation.** The applied derivation **MUST** be recorded as a YAML comment block at the top of `config.yml` (project type, audience artefact path + date, generated-template list, audience-set identifier), so a re-run can re-read it inline.

### Field hygiene

Bug reports and feature requests share the same storage mechanism (`.github/ISSUE_TEMPLATE/*.yml` as Issue Forms) but **MUST NOT** share the same field-strictness profile. Bug reports carry triage-critical structured data and are strict by design; feature requests need room for half-formed ideas and stay permissive by design. The rules below split accordingly.

#### Common to every template

- **MUST** include a search-before-filing acknowledgement on every template (a single required `checkboxes` entry pointing at the issue tracker).
- **MUST NOT** ship a public security-vulnerability Issue Form; route security reports privately via `config.yml` `contact_links` (GitHub private vulnerability reporting or `SECURITY.md`).
- **SHOULD** keep each template under ten total components; longer forms reduce reporter completion rate.
- **MAY** pre-fill the issue title via the form's top-level `title:` key when the project type has a strong title convention (for example `[bug] <area>: <summary>` or `[feat] <summary>`).

#### Bug reports: Strict by design

- **MUST** mark every field that maintainers need for triage before they can act as `validations: required: true`.
<!-- vale Microsoft.Contractions = NO -->
- **SHOULD NOT** carry a free-form "additional context" field as the only structured input. At least one structured field per template must capture triage-critical data.
<!-- vale Microsoft.Contractions = YES -->
- **MAY** use `dropdown` and `checkboxes` liberally to enumerate concrete operational choices (install method, runtime, OS) so triage can filter on the values.

#### Feature requests: Permissive by design

A feature request often arrives as a half-formed thought that needs room to be discussed and refined before it converges on a shape. Tight required-field gates discourage submission and force premature commitment to one solution, so the spec biases feature templates toward openness:

- **MUST** keep total required fields on `feature_request.yml` at no more than two: the search-before-filing acknowledgement plus exactly one substantive input.
- **MUST** use `textarea` (not `dropdown` and not `checkboxes`) for the substantive required input, so the reporter can express the idea in their own words rather than picking from a pre-defined taxonomy.
- **MUST NOT** require the reporter to select from a closed taxonomy (severity, priority, target release, milestone, owner). Those are triage decisions made by the maintainer after the issue is read, not by the reporter at filing time.
- **SHOULD** expose project-type-specific extras (target artefact, audience segment, scope hint, …) as optional fields rather than required, even when the same field would be required on the matching `bug_report.yml`.
- **SHOULD** offer at most one optional `textarea` for additional context rather than three separate optional fields ("alternatives," "screenshots," "prior discussion"); fewer empty fields keeps the form scannable and signals that the reporter doesn't owe the maintainer a finished proposal.

### Skill contract

A downstream skill that applies this spec **MUST**:

- detect the project type per the procedure above.
- read or create the audience artefact before generating templates.
- surface its derivation (project type, audiences, chosen template kinds, project-specific fields, **and the per-template strictness profile**) to the user before writing files.
- write `.github/ISSUE_TEMPLATE/*.yml` and `.github/ISSUE_TEMPLATE/config.yml` together, never leaving the directory in a half-configured state.
- before writing `feature_request.yml`, validate that no more than the search-acknowledgement plus one substantive field is `required: true`, and that the substantive required field is a `textarea`; reject the write if either condition fails.
- be re-runnable: a re-run on a repo that already has templates **MUST** detect drift (project type changed, new audiences, missing required fields, **or feature_request.yml that has accumulated required fields beyond the cap**) and offer a diff rather than silently overwriting.

## Acceptance Criteria

- [ ] A repo audited under this spec has `.github/ISSUE_TEMPLATE/config.yml` with `blank_issues_enabled` set explicitly.
- [ ] A repo audited under this spec has at minimum `bug_report.yml` and `feature_request.yml` as Issue Forms.
- [ ] Each bug template's required fields can be traced back to a triage question identified in step 3 of the derivation procedure.
- [ ] Each template includes a required search-before-filing acknowledgement.
- [ ] `feature_request.yml` carries at most two required fields total (search-before-filing acknowledgement + one substantive input).
- [ ] `feature_request.yml`'s primary substantive required input is a `textarea`, not a `dropdown` or `checkboxes`.
- [ ] `feature_request.yml` doesn't require any closed-taxonomy field (severity, priority, target release, milestone, owner).
- [ ] For a Claude-plugin repo, the bug template asks for plugin version and the affected skill or agent.
- [ ] For an application repo (for example `kamerplanter`), the bug template asks for the runtime environment specific to that application (OS, Python / runtime version, relevant hardware where applicable).
- [ ] No template uses Markdown (`.md`) form unless the template is a purely informational stub.
- [ ] The applied derivation (project type, audience artefact path + date, generated-template list, audience-set identifier) is recorded as a YAML comment block at the top of `config.yml`, where the skill re-reads it on the next run.
- [ ] Re-running the generator on a repo that already conforms produces no diff.
- [ ] Where a repository that holds portfolio-wide specs has added a template for a finding measured in another repository, that template pre-fills the label the counting rule in `spec/project/continuous-improvement/` reads

## References

Source classes are labelled per `spec/claude/research-triangulate/`. Retrieval date for every source: 2026-12-12.

- [R1] *Syntax for issue forms* (GitHub Docs, **Primary**): required top-level keys `name`, `description`, `body`; optional `assignees`, `labels`, `title`, `type`, `projects`; a pre-filled label that doesn't exist in the repository isn't added: <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms>
- [R2] *Syntax for GitHub's form schema* (GitHub Docs, **Primary**, same origin as R1): element types `markdown`, `textarea`, `input`, `dropdown`, `checkboxes`, `upload`; `render` formats a `textarea` as a code block; `required` "Only for public repositories": <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema>
- [R3] *Configuring issue templates for your repository* (GitHub Docs, **Primary**, same origin as R1): `config.yml` in `.github/ISSUE_TEMPLATE`, `blank_issues_enabled`, `contact_links`, and the maintainers-only blank option that remains for write access: <https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository>
- [R4] *github-issue-forms.json* and *github-issue-config.json* (`schemastore.org`, **Secondary**, independent community-maintained schema): the same key set with `additionalProperties: false`, the element-type enum, and the `contact_links` item shape: <https://www.schemastore.org/github-issue-forms.json>, <https://www.schemastore.org/github-issue-config.json>
- [R5] *Issues forms beta for public repositories* (GitHub Changelog, **Primary**, dated 2021-06-23): YAML-configured issue forms with required fields: <https://github.blog/changelog/2021-06-23-issues-forms-beta-for-public-repositories/>
- [R6] *GitHub Issues & Projects – February 18th update* (GitHub Changelog, **Primary**, dated 2025-02-18): required fields on issue forms in private repositories; conflicts with R2's public-only note (§Open Questions): <https://github.blog/changelog/2025-02-18-github-issues-projects-february-18th-update/>

The top-level key set and the element types rest on three independent origins (R1–R3 as one, R4, R5). *Unverified per `spec/claude/research-triangulate/`: `type`, `projects`, and the `config.yml` behaviour rest on two independent origins (R1/R3, R4); a search for a third on 2026-12-12 found none.*

## Open Questions

_All previously deferred open questions were settled on 2026-06-06: each provisional default is now the standing rule. The per-item decisions and rationale are preserved in git history (decision log, 2026-06-06)._

- Is `required: true` enforced on issue forms in private and internal repositories? GitHub's form-schema documentation (R2, read 2026-12-12) says "Only for public repositories," while the 2025-02-18 changelog (R6) announces required fields for private repositories. Until this is settled, the acknowledgement gate is reliable only on public repositories.
