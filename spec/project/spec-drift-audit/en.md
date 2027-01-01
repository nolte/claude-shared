# Spec Drift Audit

Status: draft

## Context
The portfolio maintains a growing set of specifications under `spec/<topic>/<slug>/`. At the same time, the actual repository state changes through pull requests, dependency bumps, platform evolution (GitHub, Claude Code, Taskfiles) and ad-hoc hotfixes, and it does so faster than specs are kept current. Without a binding reconciliation process, silent drift builds up in both directions: either repositories diverge from their specs (spec MUST rules aren't implemented) or specs document a target state that practice has, for good reason, moved past. Both forms of drift undermine the whole point of using specs as a trustworthy reference for humans and AI agents. This spec therefore defines the binding, recurring audit process: when it runs, which scope it covers, how results are handled, and how the feedback loop returns as either a spec revision or an implementation fix.

Readers: auditors running the recurring spec-versus-implementation reconciliation, the `spec-drift-audit` skill authors who operationalise it, and maintainers acting on each finding as either a spec revision or an implementation fix.

## Goals
- Every repository in the portfolio runs a spec-versus-implementation reconciliation at documented trigger intervals
- Findings are either fixed in code or config, or intentionally lifted into a spec revision, within a documented response window—no "known bug, next quarter" limbo
- The audit ties existing specialized checkers (skills, linters, actions) together into a single view of reality, instead of letting them run in isolation
- New specs arrive with a testable audit strategy (who checks, how often, with which tool) from day one
- The audit history is visible inside the repository (a short audit note as commit, issue, or audit file) so iterative improvement is traceable

## Non-Goals
- Internal mechanics of the individual audits themselves—for example how `project-structure-apply` operates or how `vocab-drift-audit` compares upstream vocabularies (each covered by its own skill or spec)
- Replacement of existing linters and CI checks—they remain the continuous guardrail; this audit is the periodic deep dive
- Release-cadence policy or sprint rituals—not prescribed here; audits are event-driven or quarterly, fitted to the repository context
- Mandating a concrete tooling pipeline—the spec requires documented execution, not any particular technology
- Not a check that the implementation a spec describes reaches anything. This audit reads both sides, which catches a spec naming a config key that doesn't exist and doesn't catch a function whose body reaches nothing. `spec/project/capability-reach-audit/` covers the second case by executing a probe.

## Requirements

### Audit scope
- **MUST** treat "implementation" for the purpose of this spec as covering: source code (`src/`, `skills/`, `agents/`), configuration files (`.github/`, `.claude/`, `Taskfile.yml`, `mkdocs.yml`, `pyproject.toml` / `package.json` / equivalents), documentation (`docs/`, `README.md`, `CLAUDE.md`), and workflows plus hooks
- **MUST** include every spec under `spec/<topic>/<slug>/<canonical_language>.md` that carries a non-empty `## Requirements` or `## Acceptance Criteria` section; specs with `Status: draft` **aren't** exempt
- **MUST** include the inheritance drift class of `spec/project/portfolio-inherited-spec-layer/` §Drift detection: in a repository whose `spec/.spec-config.yml` carries an `inherits:` key, the findings of the `spec` skill's local-vs-inherited drift check; in the hub, which carries none, the `Portfolio-Scope:` header validation that `scripts/check_spec_inheritance.py` runs there. An undeclared divergence from an inherited spec, or a malformed scope header the consumers inherit, is drift no implementation file shows
- **MAY** narrow the scope to one thematic area when the audit trigger is itself narrow (for example a `pull-request-workflow`-only audit triggered by a change to that spec); the narrowing **MUST** be recorded in the audit result

### Triggers and cadence
- **MUST** perform a full-scope audit at least once per calendar quarter; the audit calendar follows calendar quarters, not individual availability
- **MAY** pull a quarter's full-scope audit forward into the preceding quarter. The artifact is then named after the quarter it covers and records why it was pulled forward, and the quarter after the covered one **MUST** have its full-scope audit within its own calendar dates, so two audits in a row are never pulled forward
- **MUST** additionally trigger a thematically matching partial audit whenever a spec changes significantly (a new MUST rule, a modified acceptance criterion, a shift in scope boundaries): at the latest in the follow-up merge after the spec update
- **SHOULD** include the spec coupling of every newly introduced skill or agent in the same audit cycle, so new artifacts don't start their life already drifting
- **MUST** run as a local, operator-invoked audit per repository (quarterly plus spec-change-triggered); cross-repository aggregation is out of scope here and is governed by `spec/portfolio/portfolio-management`, so this audit **MUST NOT** be wired to a cron-triggered central run

### Execution
- **MUST** run each audit reproducibly: the audit result **MUST** name the tools used (`project-structure-apply`, `vocab-drift-audit`, `task lint`, and equivalents) and the exact Git revision of the repository under audit
- **MUST** produce a testable outcome per spec acceptance criterion: `pass`, `fail`, `blocked` (for example missing tooling installation), or `not-applicable` (the criterion doesn't apply to this repository, with a reason given)
- **SHOULD** hand automatable parts (Vale drift, project-structure reconciliation, branch-protection queries via the GitHub API) to a skill or workflow; manual checks are permitted, but their results **MUST** be recorded in the same structure

### Feedback loop—handling findings
- **MUST** address every `fail` finding within a documented response window: critical findings (security, release blockers) immediately, other findings at the latest by the next quarter
- **MUST** record one of three decisions per finding: (a) adjust the implementation so it satisfies the spec, (b) adjust the spec because reality has a good reason to diverge, or (c) document the finding as an Open Question when the decision needs outside input; the decision **MUST** be captured in writing
- **MUST NOT** silently ignore a `fail`, defer it to an unbounded future, or let it fall between audits; the audit history in the repository has to make every decision traceable
- **SHOULD** address repeating findings at the same location with a structural fix (an automated check, a stricter pre-commit rule, a spec clarification) after the second occurrence, instead of shipping another one-off fix

### Audit result artifact
- **MUST** persist the result of every audit as a Markdown file tracked in git at `.audits/spec-drift/<YYYY>-Q<n>.md`, or `.audits/spec-drift/<YYYY>-Q<n>-<topic>.md` for a partial audit (a PR body counts only when the PR is merged); this is the portfolio-wide standard artifact location, replacing any prior `docs/audits/` convention
- **MUST** structure the artifact per the four required sections (`## Scope`, `## Summary`, `## Findings`, `## Processing log`, in that order, with those exact English headings) and the canonical four-level severity scale (`Critical`, `Warning`, `Suggestion`, `Info`) mandated by `spec/claude/review-plan` §Severity scale and §Plan body structure (the same artifact contract that `spec/portfolio/portfolio-management` persists under `.audits/portfolio/`), so spec-drift findings read identically to every other audit artifact in the portfolio
- **MAY** additionally surface the result as a GitHub issue with label `audit` as a secondary, human-facing form, but the git-tracked `.audits/spec-drift/` file remains the authoritative artifact
- **MUST** record at least: date, trigger (quarterly, spec-change, new skill), scope, tools executed, per-criterion results, and the decisions taken per §Feedback loop

### Delimitation from other specs and skills
- **MUST** treat `spec/project/workflow-health/` as the *continuous* health check (keeping CI consistently green, triaging flakes) while this spec is the *periodic* deep audit; the two complement each other and **MUST NOT** be conflated
- **SHOULD** run the skills `project-structure-apply` and `vocab-drift-audit` as partial auditors inside the audit, while noting that each of them covers only one slice of the overall surface
- **MUST NOT** use this audit process as a justification to undermine other specs (for example `pull-request-workflow`) at the spec level—audit findings flow through the regular pull-request process
- **MUST** defer cross-repository, portfolio-wide aggregation to `spec/portfolio/portfolio-management` (the centralized, quarterly + on-demand portfolio audit that runs from `claude-shared`, never via cron); this spec stays repo-local and the two **MUST NOT** be conflated

## Acceptance Criteria
- [ ] The repository contains a traceable audit history of git-tracked `.audits/spec-drift/<YYYY>-Q<n>.md` files, optionally `<YYYY>-Q<n>-<topic>.md` for partial audits, with at least one full-scope audit per calendar quarter since this spec was introduced; an audit that ran in the preceding quarter counts for the quarter it's named after when it records the reason, and the audit of the following quarter ran within that quarter; the result of every other audit, partial ones included, is in such a file too
- [ ] The most recent audit entry covers every spec under `spec/<topic>/<slug>/` whose `## Requirements` or `## Acceptance Criteria` section is non-empty, drafts included, plus the inheritance drift class: the findings of the `spec` skill's local-vs-inherited drift check where `spec/.spec-config.yml` carries `inherits:`, and those of `scripts/check_spec_inheritance.py` in the hub. Only an audit with a narrow trigger covers less, and its entry records the narrowing
- [ ] Every `fail` finding in the audit history has a documented decision (adjust implementation / adjust spec / open question) and was addressed within the documented response window, critical findings immediately and others at the latest by the next quarter; none is deferred without an end date, and none drops out of the next audit without a decision
- [ ] Every significant spec change (new MUST rule, modified acceptance criterion, or shift in scope boundaries) has a thematically matching partial audit recorded at the latest in the follow-up merge after the spec update
- [ ] Audit entries name the exact Git revision of the audited repository state and the tools used, so the audit can be reproduced
- [ ] The scope recorded for a full-scope audit covers source code, configuration files, documentation, and workflows plus hooks, as far as the repository has them
- [ ] The spec coupling of every newly introduced skill or agent is checked in the audit cycle of its introduction, or the reason for postponing the check is recorded
- [ ] An operator started every audit locally in the repository it covers; no cron-triggered central run starts this audit, and none of its entries aggregates findings across repositories, which `spec/portfolio/portfolio-management` does
- [ ] Every acceptance criterion of an audited spec has the outcome `pass`, `fail`, `blocked`, or `not-applicable` in the audit entry, `not-applicable` with a reason, and the results of manual checks are recorded in the same structure as those of tools
- [ ] The audit runs its automatable parts through a skill or workflow, with `project-structure-apply` and `vocab-drift-audit` among the partial auditors, and its entry notes that each of the two covers only one slice of the surface; otherwise the entry records the reason for deviating
- [ ] A finding that occurs a second time at the same location is addressed with a structural fix (an automated check, a stricter pre-commit rule, a spec clarification), or the reason for another one-off fix is recorded
- [ ] Every audit artifact has the sections `## Scope`, `## Summary`, `## Findings`, and `## Processing log` in that order and with those exact headings, rates its findings only as `Critical`, `Warning`, `Suggestion`, or `Info`, and records the date, trigger, scope, tools executed, per-criterion results, and decisions taken
- [ ] No audit entry counts as the continuous health check of `spec/project/workflow-health/`, and no CI triage under that spec counts as a drift audit
- [ ] Every change that resolves an audit finding reached the repository through the regular pull-request process, and no audit entry is cited as grounds for bypassing another spec

## Open Questions
_None at this time._
