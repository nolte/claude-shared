# Local Release Skill Layer

Status: draft
Portfolio-Scope: portfolio

## Context

Two existing specs frame how releases work in the portfolio. `release-automation` defines **how** the Draft → Published transition happens (a `workflow_dispatch`-triggered `release-publish.yml` consuming a `release-drafter` draft) and explicitly forbids body edits inside that workflow: per its §Operational contract, body edits **MUST** happen via `gh release edit` outside the workflow, or via `release-drafter` re-runs. `release-notes-audience-analysis` defines **what** the body should contain, by applying the audience-identification method to the bounded context "release notes of a GitHub release." Neither spec covers the operational layer that sits in the operator's terminal: a local procedure that reads the open draft, augments its body with project-context-aware sections derived from the audience artefact and the repo's architecture, and a separate local procedure that validates every pre-publish gate before dispatching `release-publish.yml`. This spec defines that layer as two reusable skills shipped from this plugin, so every adopting repo gets the same local entry point for the release decision without bypassing the workflow audit trail.

Readers: authors of the two release skills (`release-notes-curate`, `release-publish-trigger`) this spec defines, and operators driving the release decision from their terminal without bypassing the `release-automation` audit trail.

## Goals

- Provide a local skill (Skill A) that augments the open `release-drafter` draft with project-context-aware sections derived from the repo's project type and the audience artefact, idempotent on re-runs.
- Provide a local skill (Skill B) that validates every pre-publish gate locally and dispatches `release-publish.yml` via `gh workflow run`, never `gh release edit --draft=false` directly.
- Reuse the project-type taxonomy already established by `github-issue-templates-apply` (Claude plugin, Python application, Python library, Node / TypeScript, CLI tool, documentation-only) so portfolio-wide skill behaviour stays consistent.
- Anchor curated content to the audience artefact produced by `release-notes-audience-analysis`, so every section the skill writes traces back to a documented audience need.
- Stay portfolio-reusable: any repo that ships `release-drafter.yml` and `release-publish.yml` can adopt this skill layer without per-repo configuration beyond the existing audience artefact.

## Non-Goals

- Substituting `release-drafter`. The Conventional-Commits categorisation, version-derivation, and tag generation remain a workflow job.
- Substituting `release-publish.yml`. The workflow is and remains the audit-trail point for the Draft → Published transition.
- Calling `gh release edit --draft=false` directly from any local skill. Forbidden by `release-automation` and explicitly out of scope here; the only acceptable publish path is dispatching the workflow.
- Generating release notes from scratch. Skill A augments existing `release-drafter` output; it doesn't replace it.
- Versioning policy. Inherited from `release-drafter` configuration in `nolte/gh-plumbing:.github/commons-release-drafter-v8.yml`.
- Post-publish operations (`release-cd-refresh-master.yml`, packaging workflows). Those are downstream of `release-publish.yml`.
- Identifying audiences. `release-notes-audience-analysis` (and its parent `audience-identification`) own that; Skill A consumes the artefact, never invents entries.

## Requirements

### Skill split and shared shape

- **MUST** ship as two distinct skills under `skills/<name>/SKILL.md` per `skill-management`, each with a passing `skill-review` at adoption, not as one combined skill: a curation skill (Skill A) and a publish-trigger skill (Skill B). The split is justified because the two operations have different blast radius (body edit is reversible; workflow dispatch fires an externally visible publish chain), different precondition surfaces (audience artefact vs version-bearing-file alignment), and naturally serve different points in the release decision (review-and-shape vs commit-to-ship).
- **MUST** list concrete user-trigger phrases that cover English and German requests, and explicit anti-triggers against the workflows it doesn't replace in each skill's frontmatter `description`.
- **MUST** both follow the same project-type detection signals used by `github-issue-templates-apply`: `.claude-plugin/plugin.json` for Claude plugin, `pyproject.toml` shape for Python application vs library, `package.json` for Node / TypeScript, declared CLI entry for CLI tool, `mkdocs.yml` / equivalent for docs-only.
- **MAY** support a per-repo override at `.github/release-skill-layer.yml` when autodetection misses (hybrid repos, monorepos with multiple package roots).

### Skill A: Draft notes curation

#### Operational contract

- **MUST** identify the open `release-drafter` draft on the default branch (`develop`) via `gh release list --json isDraft,tagName,targetCommitish,createdAt` and filter to the draft whose `targetCommitish` is `develop` (or the repo's declared default branch).
- **MUST** refuse to operate when no draft exists, when multiple drafts exist with ambiguous tags, or when the draft's tag isn't reachable from the default branch; surface each failure case with a concrete remediation path.
- **MUST** consume the audience artefact produced by `release-notes-audience-analysis` (typically `AUDIENCES.md`, an "Audiences" section in `README.md`, or a dedicated `docs/release-audiences.md`); when no audience artefact exists, dispatch the `audience-identify` skill to produce one before continuing.
- **MUST NOT** invent audience entries inline; the spec forbids it. Missing audiences raise a single open-question note in the curated body, not fabricated content.
- **MUST**, when the audience artefact and the autodetected project type conflict (for example the artefact lists "downstream Python integrators" but the repo is detected as a Claude plugin), prefer the audience artefact as the human-confirmed signal, and emit the conflict into the body's `### Open questions` subsection (§Content placement) so the reviewer sees the disagreement; **MUST NOT** silently override the artefact with the autodetected type.
- **MUST** derive project-context sections from the detected project type. Concrete bundles:
  - **Claude Code plugin**: `Skills changed` (added / renamed / removed under `skills/`), `Agents changed` (under `agents/`), `Specs changed` (under `spec/`), `Breaking changes for plugin consumers` (renamed slash commands, removed skills, plugin manifest version bump), `Required plugin re-install` (only when skill / agent artefacts moved or were renamed).
  - **Python application** (with hardware-touching variant per `github-issue-templates-apply` references): `Hardware support` (changes to supported devices, sensors, firmware-version constraints), `Runtime requirements` (Python version, OS, container base image), `Migration notes for operators` (config changes, breaking environment-variable renames).
  - **Python library**: `API changes`, `Compatibility breaks` (SemVer-major changes), `Deprecations` (with the deprecation removal target).
  - **Node / TypeScript library or app**: `API changes`, `Compatibility breaks`, `Runtime requirements` (Node version, package-manager version pin) when the package declares them.
  - **CLI tool**: `Command-line changes` (new commands, renamed flags), `Flag deprecations`, `Default-value changes`.
  - **Documentation-only repo**: `Restructured pages` (path moves), `Removed pages`, `New translations`.
- **MUST** add specialised or per-repo bundle extensions (for example a HACS-integration bundle or an OCI-image bundle) to `skills/release-notes-curate/references/project-bundles.md`, not to a separate spec; the normative core table above stays inline here.
- **SHOULD** attribute every section entry to a concrete commit SHA, PR number, or touched path so reviewers can validate without re-walking `git log`.
- **MUST** surface the planned augmentation to the user before any write (diff format showing the existing draft body, the additions, and the boundary markers), and block the write until the user confirms.
- **MUST** write the augmented body via `gh release edit <tag>` with `--notes` or `--notes-file`. **MUST NOT** call `gh release edit --draft=false`, ever; that path is reserved for `release-publish.yml`.

#### Re-run safety and markers

- **MUST** wrap the project-context augmentation in stable HTML-comment markers exactly: `<!-- release-skill-layer:project-context-start -->` and `<!-- release-skill-layer:project-context-end -->`. The markers are the contract that lets re-runs detect and update in place.
- **MUST** detect existing markers on every run and replace the content between them; **MUST NOT** create a second marker pair, append outside the markers, or duplicate sections.
- **MUST NOT** modify any content outside the marker boundaries on re-runs. `release-drafter` owns the body above the markers; the skill owns only the augmentation block.
- **MUST** verify after every write that the resulting body still contains exactly one marker pair; refuse to declare success otherwise.

#### Content placement

- **MUST** place the augmentation block **below** the `release-drafter` Conventional-Commits sections, separated by a clear divider (a horizontal rule plus a level-2 heading like `## Project context` is the recommended shape).
- **SHOULD** add a `### Audiences served` subsection at the top of the augmentation block when the audience artefact lists primary audiences, mapping each primary audience to the sections of the curated body that address its content dimensions per `release-notes-audience-analysis`.
- **MAY** include a final `### Open questions` subsection inside the augmentation block when audience-coverage gaps were detected; gaps are content the skill would have produced if the audience artefact had been more complete.

### Skill B: Release publish trigger

#### Pre-dispatch validation

- **MUST** validate every gate from `release-automation` §Pre-publish verification locally before dispatch:
  - exactly one open `release-drafter` draft exists on `develop`, or the operator names the tag of one of several open drafts explicitly, per `release-automation` §Operational contract;
  - the draft's tag is reachable from the current `develop` tip;
  - every version-bearing file declared by `release-automation` §Version-bearing files (default table by repo type, or override at `.github/release-automation.yml`) equals the target tag at the draft's `target_commitish` under its declared transform;
  - the alignment commit on `develop` (when present) has the subject prefix `chore(release): <tag>`;
  - every required status check declared for `develop` reports `SUCCESS` on the commit where branch protection actually enforced it: the head of the pull request that the `develop` tip squash-merges, resolved via `gh api repos/<owner>/<repo>/commits/<tip-sha>/pulls`. Validating the tip itself is unsound and **MUST NOT** be done while a pull request is resolvable. Branch protection enforces its contexts on the pull-request head, and a required check whose workflow carries a `paths:` filter on its `push` trigger never reports on a tip whose merge touched none of those paths, so the context is routinely *absent* there. Absent isn't green: under the strict reading the gate blocks every release whose final commit missed those paths, and under a lenient one it silently validates a subset while appearing to validate the whole set. The tip's tree is nonetheless the tree those checks ran against, because `pull-request-workflow` §Branch freshness requires `required_status_checks.strict: true`, so a pull request can only merge while up to date with `develop`;
  - when the `develop` tip has no resolvable pull request (a direct push, or a merge the API doesn't associate), the tip itself is the only commit available and the gate **MUST** be evaluated there, with an absent required context counted as a **failure**. A repository that publishes from direct pushes has no commit on which its required contexts were ever enforced, and the gate **MUST NOT** paper over that;
  - `.github/workflows/release-publish.yml` exists in the repo.
- **MUST** refuse to dispatch when any of the gates above fails. The refusal message **MUST** name the failed gate and point at the remediation path (`chore(release): <tag>` PR for fallback alignment, `release-drafter` re-run for missing draft, etc.).
- **MUST** present the validated state to the user (tag, target SHA, version-bearing-file diff summary, audience-coverage summary if Skill A has run on the draft), and require explicit confirmation before dispatch.

#### Dispatch

- **MUST** dispatch `release-publish.yml` via `gh workflow run release-publish.yml --ref develop -f tag=<tag>`; the `tag` input is mandatory per `release-automation` §Operational contract regardless of how many drafts are open.
- **MUST NOT** call `gh release edit --draft=false`, `gh api -X PATCH /repos/.../releases/<id>` with `draft=false`, or any other body that flips the draft state outside the workflow. There is no admin-override path; this is identical in spirit to `pull-request-merge`'s `enforce_admins: true` rule.
- **SHOULD** support a `--dry-run` mode that runs every precondition validation and dispatches with `dry_run=true` workflow input per `release-automation` §Operational contract.
- **MUST NOT** let `--dry-run` write to the draft body (no "would-publish" comment or any other mutation); `--dry-run` stays strictly side-effect-free. The draft-body edit is Skill A's blast radius (§Skill split and shared shape); Skill B's only side effect is the workflow dispatch.
- **MUST** follow the dispatched run until it has left the queue, and **MUST NOT** report a landed dispatch as the skill's terminal state. `gh workflow run` exiting zero means the run was accepted, not that it will execute: while a run is `queued` it can be superseded and `cancelled` without ever starting, because GitHub supersedes a *pending* run as soon as a newer one queues into the same concurrency group. `cancel-in-progress: false` doesn't prevent this—that flag governs only whether an *already running* run is cancelled. Where `release-publish.yml` shares a concurrency group with a workflow that fires on every push to the integration branch, the window is every merge to that branch, which is why a landed dispatch says so little.
- **MUST** treat `status: in_progress` as the point at which a single-shot report becomes honest, because a run that has started can no longer be superseded while `cancel-in-progress` stays false. Until the run reaches that state the skill **MUST** follow it with the one background watcher of `pull-request-merge`'s wait mode, which prints a status line on each state change of the run and nothing in between, under that watcher's bounded interval and cap, and **MUST** report a run still `queued` at the cap as an **unresolved dispatch** rather than as a success.
- **SHOULD**, once the run has started, report the run URL plus its current status (`gh run list --workflow=release-publish.yml --limit 1 --json status,conclusion,url`); polling to *completion* stays outside the default and belongs to wait mode (matching `pull-request-merge`'s wait-mode contract).

#### Failure routing

- **MUST**, when a pre-dispatch validation fails because a required check on `develop` is red, route to `workflow-health` triage rather than retry the dispatch, same protocol as `pull-request-merge` step 4.
- **MUST**, when the workflow run itself fails after a successful dispatch, defer to `release-automation` §Observability and audit and `workflow-health` rather than attempting a second dispatch from the skill.
- **MUST**, when the dispatched run ends `cancelled` without publishing, report it as a **superseded dispatch** whose remedy is a re-dispatch, and **MUST NOT** route it to `workflow-health` triage. A cancellation under a shared concurrency lane isn't a workflow defect and leaves no red check to diagnose, so triage finds nothing and the operator learns nothing. The report **MUST** name the re-dispatch as the next action and **MUST NOT** present the release as published. This is the one failure mode the skill may resolve by dispatching a second time; every other one keeps the no-blind-retry rule above.

### Composition

- **MUST** allow Skill A to run independently of Skill B (curation without publish) and Skill B to run on a draft that hasn't been augmented (publish without curation). Neither skill is a precondition of the other in the spec; the operator decides the order.
- **SHOULD**, when Skill B detects a draft without a `release-skill-layer:project-context-start` marker, surface a non-blocking note offering to dispatch Skill A first; the operator MAY proceed without curation.
- **MAY** chain Skill A → Skill B in a single operator request when the operator says "curate and publish"; the chain is two sequential skill invocations, not a third combined skill.
- **MUST** be cross-linked from `release-automation` §Non-Goals or §Relationship to other specs as the local-skill counterpart for body curation and dispatch ergonomics.
- **MUST** be discoverable as the dispatch target of `release-artifact` §Dispatch boundary to release machinery: when sprint-review at sprint closure decides to publish, it dispatches the two skills defined here, not the underlying `release-publish.yml` workflow directly. The relationship is one-way (this spec is the lower layer, `release-artifact` is the higher), and the consuming spec **MUST NOT** redefine any rule declared here. `release-artifact` is the authority for which sprint state triggers the dispatch and how the operator-opt-in is recorded.

## Acceptance Criteria

- [ ] Two skills exist under `skills/release-notes-curate/` and `skills/release-publish-trigger/` (or equivalent ASCII kebab-case names) shipped by the `nolte-shared` plugin; each has a passing `skill-review` plan recorded under `.audits/skill-review/` at adoption time, or, once that plan is closed and deleted, its closing commit in `git log` per `spec/claude/review-plan/`.
- [ ] Each skill's frontmatter `description` lists concrete user-trigger phrases that cover English and German requests, and explicit anti-triggers against the workflows it doesn't replace.
- [ ] Both skills detect project type via the same signals as `github-issue-templates-apply`, verifiable by reading the detection step of each `SKILL.md`.
- [ ] Skill A consumes the `release-notes-audience-analysis` artefact when present and dispatches `audience-identify` when absent, verifiable by the operator's transcript on a fresh repo.
- [ ] Skill A works on the open draft that `gh release list` shows with `targetCommitish` set to `develop` or the repo's declared default branch. When no draft exists, when several exist with ambiguous tags, or when the draft's tag isn't reachable from the default branch, it writes nothing and names a concrete remediation path for that case.
- [ ] Every audience the augmentation block names is in the audience artefact, and missing audiences appear as a single open-question note. Where the artefact and the detected project type conflict, the block follows the artefact and lists the conflict under `### Open questions`.
- [ ] The augmentation block's project-context sections come from the bundle listed in §Operational contract for the detected project type, or from an extension in `skills/release-notes-curate/references/project-bundles.md`, and a change in the release that falls under one of these sections is listed there; no separate spec declares a bundle extension.
- [ ] Every section entry in the augmentation block names a commit SHA, a PR number, or a touched path, or the deviation and its reason are recorded.
- [ ] Before every write, Skill A shows a diff with the existing draft body, the additions, and the boundary markers, and the transcript shows no write before the user's confirmation.
- [ ] Skill A writes the body only via `gh release edit <tag>` with `--notes` or `--notes-file` and never calls `gh release edit --draft=false`; after every write it checks that the body contains exactly one marker pair and doesn't declare success otherwise.
- [ ] Skill A's augmentation is wrapped in `<!-- release-skill-layer:project-context-start -->` and `<!-- release-skill-layer:project-context-end -->` markers in every produced draft body, and sits below the `release-drafter` Conventional-Commits sections, separated from them by a clear divider.
- [ ] A re-run of Skill A on an already-curated draft replaces the content between the existing markers, without a second marker pair or a duplicated section, and produces no diff in the augmentation block when neither the commits in the release nor the audience artefact nor any other input to the block has changed since the previous run.
- [ ] A re-run of Skill A changes nothing outside the marker boundaries, and no run changes the `release-drafter` body above them, verifiable by diffing the body before and after a run.
- [ ] Skill B validates each of these gates locally before dispatch: exactly one open draft on `develop`, or an explicit tag that matches one of several, a draft tag reachable from the `develop` tip, version-bearing files equal to the target tag under their declared transform, the alignment commit's subject prefix where such a commit exists, every required status check reporting `SUCCESS`, and the existence of `release-publish.yml`. When any one fails, it refuses to dispatch and names the failed gate and its remediation path.
- [ ] While the pull request that the `develop` tip squash-merges can be resolved, Skill B evaluates the required status checks on that pull request's head and never on the tip; without a resolvable pull request it evaluates them on the tip. In both cases a required context absent from the evaluated commit fails the gate.
- [ ] Before dispatch, Skill B shows the tag, the target SHA, the version-bearing-file diff summary, and, if Skill A has run on the draft, the audience-coverage summary; the transcript shows no dispatch before the user's explicit confirmation.
- [ ] Skill B's run transcript shows `gh workflow run release-publish.yml --ref develop -f tag=<tag>` (plus the `dry_run` input in a dry run) as the only mutation; searching it for `gh release edit --draft=false`, a `gh api` release patch with `draft=false`, or any other call that flips the draft state finds no hit.
- [ ] Skill B's `--dry-run` mode runs every pre-dispatch validation and dispatches with `dry_run=true`, or the reason for not supporting the mode is recorded; the draft body is identical before and after a dry run.
- [ ] Skill B follows the dispatched run until it has left the queue, using the one background watcher of `pull-request-merge`'s wait mode under that watcher's bounded interval and cap, which prints a status line on each state change and nothing in between; it never reports a landed dispatch as its terminal state, and reports no success for a run that hasn't reached `status: in_progress`.
- [ ] Once the run has started, Skill B reports its URL and current status and doesn't poll to completion (unless the operator opted in to wait mode, mirroring `pull-request-merge`), or the deviation and its reason are recorded.
- [ ] Skill B can't report success for a dispatch whose run ended `cancelled` without publishing; a run still `queued` when the caps are reached is reported as unresolved rather than as a dispatch that worked.
- [ ] A superseded publish is reported with the re-dispatch as its stated next action, distinct from the red-check routing to `workflow-health`, and verifiable by reading the skill's post-dispatch step against this spec.
- [ ] `release-automation` §Non-Goals (or §Relationship to other specs) cross-links to this spec as the local-skill counterpart for body curation and dispatch ergonomics.
- [ ] When a pre-dispatch validation fails on a red required check, Skill B routes to `workflow-health` triage and doesn't retry the dispatch; when a dispatched run itself fails, it defers to `release-automation` §Observability and audit and `workflow-health`, and the transcript shows no second dispatch.
- [ ] Skill A completes without a run of Skill B, and Skill B dispatches a draft that Skill A never augmented. On a draft without the start marker, Skill B offers to dispatch Skill A first in a note that doesn't block the operator from proceeding, or the deviation and its reason are recorded.
- [ ] `release-artifact` §Dispatch boundary to release machinery names the two skills defined here, not the `release-publish.yml` workflow, as what `sprint-review` dispatches to publish, and redefines no rule declared here.
- [ ] When the audience artefact lists primary audiences, the first subsection of the augmentation block, after any divider and block heading, is `### Audiences served` and maps each of them to the sections addressing its content dimensions, or the deviation and its reason are recorded; with that subsection, a reviewer can verify primary audience coverage before `release-publish.yml` is dispatched, as the Acceptance Criteria of `release-notes-audience-analysis` ask.

## Open Questions

_All previously deferred open questions were settled on 2026-06-06: each provisional default is now the standing rule. The per-item decisions and rationale are preserved in git history (decision log, 2026-06-06)._

## Sources

The GitHub platform behaviour in §"Skill B: Release publish trigger" (the `paths:`-filtered required check and the superseded pending run) is an author-time external assertion per `spec/claude/research-triangulate/`. Retrieval date: 2026-12-13, except where noted.

- **A workflow skipped by path filtering leaves its required check pending (absent) rather than reporting success, while a job skipped by a conditional reports success**: GitHub Docs, *Troubleshooting required status checks* (Primary, read 2026-12-12 for `spec/project/github-actions-best-practices/` [R25]): <https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks>.
- **A new run queued into a concurrency group cancels the group's existing pending run, which the new run replaces; `cancel-in-progress: true` is what additionally cancels a running one**: GitHub Docs, *Control the concurrency of workflows and jobs* ("By default, any existing `pending` job or workflow in the same concurrency group will be canceled"; "To also cancel any currently running job or workflow in the same concurrency group, specify `cancel-in-progress: true`.") (Primary): <https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency>. The page adds an optional `queue` property whose default `single` behaves as quoted.

*Unverified per `spec/claude/research-triangulate/`: both claims rest on one origin (`docs.github.com`); no independent second source was sought (operator decision 2026-12-13, #892: accepted, rules unchanged).*
