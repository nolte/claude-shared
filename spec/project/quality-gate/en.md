# Quality Gate

Status: draft
Portfolio-Scope: portfolio

## Context
Every repository in the portfolio runs lint, type-check, and test commands in some form, but the when, the what, and the shape of the output diverge across projects. Some repositories wire it all into a single `task check` target; others expect contributors to remember four separate commands; still others run parts of the gate only in CI and never locally. The cost is twofold: contributors can't tell whether the repo is shippable from their terminal, and CI becomes the first place failures surface—slowing feedback and burning review cycles on issues a local gate would have caught. This spec defines the contract the gate has to meet so the same invocation works anywhere in the portfolio, the output shape is parseable, and Taskfile conventions (governed by `spec/project/taskfile/`, which owns the canonical target names this gate is invoked through) plus tool-specific ignore lists remain in charge of the details.

## Goals
- A contributor in any portfolio repository can run one recognisable gate (a Taskfile target) before a commit, a PR, or a release and get a parseable pass/fail result
- The gate's composition (lint + type-check + tests) is the same across repositories; only the tools change per language
- Taskfile targets remain the authoritative local entry point—repository conventions and ignore lists aren't second-guessed by a higher-level runner
- The output of the gate is deterministic enough that diffs of the rendered result stay stable across runs, so CI logs and PR comments are comparable
- The gate is clearly distinct from continuous CI (`workflow-health`) and from security scanning (`dependency-audit`); each concern owns its own surface

## Non-Goals
- Picking the specific linting / typechecking / testing tool for a given language (ruff vs flake8, mypy vs pyright, Vitest vs jest): that's a per-repository decision
- Defining the content of any given test suite or lint rule set—those live in the repositories' own configs
- Replacing CI: the gate is a local-or-invocable pre-check that mirrors what CI will also run; CI remains the source of truth for merge protection
- Declaring operational details of the skill that implements the gate (`plugins/nolte-engineering/skills/quality-gate/`)—those can evolve without a spec change
- Not a measurement of whether a capability reaches the scope it declares. Four defects recorded in `spec/project/capability-reach-audit/` shipped through these checks while they were green, because a scaffold that returns normally passes a lint, a type check, and its own tests. That audit establishes reach by execution and doesn't run here.

## Requirements

### Composition
- **MUST** include three categories when the repository has relevant code for each: lint, type-check, tests; categories without relevant code (for example type-check in a pure shell repo) aren't required
- **MUST** run every category the repository does have; partial gates that silently drop a category **MUST NOT** report `pass`
- **MUST** expose the aggregate gate as `task check`; the per-category targets (`task lint`, `task test`, `task typecheck`) and per-subroot targets compose into it. A single recognisable name across the portfolio is what makes the documented invocation identical everywhere (§Goals)
- **SHOULD** compose the gate from those existing Taskfile targets rather than duplicating their work; adding a new top-level target that re-implements lint / type-check / tests is redundant
- **MAY** extend the gate with additional categories when the repository's nature warrants it (schema validation for a data project, Helm lint for an infra project); additions **MUST** be declared explicitly in the Taskfile and visible in the gate's output. When the schema-validation category runs JSON-Schema meta-validation, it **MUST** reject a schema that composes via `allOf` while relying only on `additionalProperties: false` to close its shape, because `additionalProperties: false` is unsound under `allOf`; the closed-shape guarantee requires `unevaluatedProperties: false`
- Coverage thresholding is, by design, **NOT** a required gate category; it stays a CI-side concern so the local and CI runs satisfy the "run identically" invariant (§Invocation contract) without forcing coverage instrumentation on every local run. A repository **MAY** expose it as an additional category (per the MAY-extend rule) reported in its own row; when it does, the same target **MUST** run identically locally and in CI
- When a repository's CI **already enforces** a coverage threshold as a **required status check**, that repository **SHOULD** expose the same coverage run as a gate category (per the MAY-extend rule above) so a contributor's local gate surfaces a threshold regression before CI does—otherwise coverage becomes exactly the "CI becomes the first place failures surface" cost this spec's §Context sets out to remove. This doesn't make coverage a target: the guide-not-target stance of `spec/project/test-pyramid-foundation/` §"Coverage and suite-quality metrics" still holds, and this bullet only mirrors a gate the repository has already chosen to enforce so the "run identically" invariant covers it too. Where CI enforces no coverage threshold, the default (coverage stays out of the local gate) is unchanged

### Invocation contract
- **MUST** run the gate identically from a local workstation and from CI—no environment branching that makes one stricter than the other
- **MUST** honour Taskfile targets when they exist; direct tool invocation is a fallback for a repository without a Taskfile or a category that no Taskfile target covers, not a bypass of project-specific ignore lists
- **MUST NOT** apply repository-local ignore rules (lint exclusions, coverage thresholds) that aren't declared in the repository's own configs; the gate runs the tools as the repository has configured them
- **SHOULD** run the three categories in parallel when the ecosystem permits it; sequential fallback is acceptable when a category produces inputs another category consumes (rare in practice)

### Output shape
- **MUST** produce a single table with columns `Check`, `Status`, `Runner`, `Details` (one row per category) so consumers can parse the result mechanically
- **MUST** use one of the statuses `pass`, `fail`, `skipped`, `timeout` per row; no other values
- **MUST NOT** report `pass` for a category that was `skipped` because its tooling wasn't detected; `skipped` stays distinct in the output
- **MUST** record in the `Runner` column the exact command that was invoked (`task lint`, `ruff check .`, `pnpm lint`) so the run is reproducible
- **SHOULD** append, below the table, a bounded excerpt (≤10 lines) of the first failure per `fail` / `timeout` row so a reviewer can triage without re-running
- **MUST** include an overall verdict line: green summary when every row is `pass`, red summary naming the failing rows otherwise, and an explicit note when any row is `skipped`

### Timeouts and failure handling
- **MUST** apply a bounded timeout per category: lint ≤ 2 minutes, type-check ≤ 5 minutes, tests ≤ 10 minutes; a longer timeout is acceptable only when the repository's own Taskfile target documents the longer runtime
- **MUST** report a timeout as `timeout`, not as `fail`; the distinction matters because a timeout is a triage signal (tests hang vs tests fail)
- **MUST NOT** retry a timed-out category automatically; retry is a human decision once the root cause is known
- **SHOULD** surface the exit code of the underlying tool in the `Details` column so consumers can tell the difference between "lint found 3 errors" (exit 1) and "lint crashed" (exit > 1)

### Triggers
- **MUST** be runnable at three distinct points, even if the invocation looks the same: (a) a contributor's local pre-commit / pre-PR step, (b) CI on every push to a PR branch, (c) release gating before a tag; under `verification: remote` (`spec/portfolio/verification-policy/`) a delivery run invokes point (a) with the `fast` scope and leaves the heavy tiers to point (b)
- **SHOULD** be invocable from a pre-commit hook when the repository uses pre-commit; repositories that don't use pre-commit rely on the contributor's explicit invocation
- **MAY** expose a `fast` scope (lint + type-check, tests skipped) for pre-commit use; a `fast` run **MUST** report the tests row as `skipped` (per §Output shape) and the verdict **MUST** note the skip. Whether pre-commit invokes the full or the `fast` gate stays the repository's decision, except that under `verification: local` the unit tier runs in pre-commit too (`spec/project/test-tier-unit/`)
- **MUST NOT** gate the gate itself behind a CI-only runner (for example a self-hosted GPU runner needed for the tests); if a suite truly can't run locally, split it out of the gate and document the split in the repository's README

### Enforced lane per tier
`spec/project/pull-request-workflow/` §"CI gate into `develop`" owns *how* the required status checks are declared: as code in `.github/settings.yml`, never through the GitHub UI. It doesn't say *which* checks have to be there. A repository can satisfy every rule in that section while enforcing nothing the gate actually runs, and the declaration-versus-platform audit in `nolte/gh-plumbing` (`reusable-branch-protection-audit.yaml`) stays green throughout, because it compares the declaration against what GitHub enforces rather than against what the repository tests.

That gap is what this section closes. It's a sufficiency rule over the required set, and it belongs here rather than in `pull-request-workflow` because the tiers it quantifies over are the gate's categories (§Composition) and the test tiers of `spec/project/test-pyramid-foundation/`.

- **MUST** have, for every tier the gate runs, at least one required status check for `develop` that runs that tier. A tier is a gate category per §Composition, and, where the repository's tests are tiered per `test-pyramid-foundation`, each test tier the gate runs counts separately. One lane per tier is the bar; a repository doesn't need a check per suite
- **MUST** treat a check that runs a *different* tier as no coverage for this one. A required frontend build lane doesn't enforce a backend test tier, and a lint lane doesn't enforce either. The mapping from tier to lane is what's asserted, so it **MUST** be readable from the declaration: where the lane's context name doesn't name its tier, the declaration carries a comment that does
- **MUST** record an exemption, where a tier has no enforced lane, next to the required-check declaration in `.github/settings.yml`, and that exemption **MUST** carry both a reason and the condition under which it's taken back. An exemption without a take-back condition is a permanent hole with an apology attached
- **MUST NOT** record an exemption for a tier that runs a check the repository relies on to block a specific defect class. An exemption says "this tier may be red at merge time"; over such a check that reads as "this defect class may return." That's the opposite of why the check was written. When the tier as a whole is genuinely too unstable to require, the guard is split into its own lane and that lane is required, rather than the guard riding along in an exempted one
- **MUST** make the take-back condition checkable by someone other than its author: a named issue, a named defect, or a condition an outsider can evaluate against the repository. "Once the suite is stable" is a mood, not a condition
- **MUST NOT** count an advisory lane as an enforced one. A job that runs the tier but reports outside the required set, or runs under `continue-on-error`, can't block a merge, which is the only property this section is about
- **SHOULD** name the required contexts after the Taskfile targets they invoke, so the tier-to-lane mapping needs no comment to be legible
- A repository whose CI enforces a tier the local gate doesn't run has the reverse gap, and §Invocation contract already forbids it: the gate runs identically in both places

The stronger form of this rule is a workflow-level sufficiency check that detects a foreign repository's tiers and compares them against its required set. It's deliberately deferred: the detection predicate has to prove itself through the `quality-gate-enforcer` agent across several repositories before it's worth freezing into shared CI, and a detector that guesses a tier wrong fails a repository for a tier it doesn't have.

### Delimitation
- **MUST** stay separate from `spec/project/workflow-health/`: workflow-health covers the continuous CI state over time (flake triage, trend), the gate is the per-invocation pass/fail
- **MUST** stay separate from dependency/vulnerability scanning: that scanning has its own cadence and severity scale; the gate doesn't assume responsibility for it
- **MUST** be independent of `spec/project/release-automation/` in the sense that a green gate is a precondition for a release cut, not a replacement for the release workflow
- **MUST** keep suite-quality signals derived from `spec/project/test-falsifiability/` (mutation score in particular) out of the required categories; they stay advisory by default, and a repository **MAY** expose a mutation run as an additional declared category per §Composition's MAY-extend rule—the same reasoning as the coverage-thresholding exclusion

### Monorepo and subroot behaviour
- **MUST** scope each category to the subroots that actually own the relevant manifest (for example run `ruff` in `backend/` only, `eslint` in `frontend/` only) when the repository is a monorepo; a monolithic invocation that walks the whole tree would pick up unrelated code
- **SHOULD** expose per-subroot Taskfile targets (`task lint:backend`, `task test:frontend`) alongside the aggregate targets so contributors can scope fast
- **MUST** aggregate subroot results under the corresponding category row in the output table rather than exploding the table into a row per subroot; the per-subroot detail goes into the `Details` column. This holds even when subroots use divergent language stacks—readability is served by the `Details` column, not by row explosion

## Acceptance Criteria
- [ ] Every repository with lint / type-check / test code exposes the aggregate gate as `task check`, composed from the per-category targets (`task lint`, `task test`, `task typecheck`) of the categories it has code for and from any per-subroot targets
- [ ] The documented invocation for the gate is identical between the repository's README and its CI workflow, and a run with the same scope applies the same categories, rules, and limits locally and in CI, with no branch on the environment
- [ ] The gate's output is a single table with the `Check` / `Status` / `Runner` / `Details` column contract across every invocation path, with one row per category; subroot results are aggregated in their category's row with the per-subroot detail in `Details`, even when the subroots use different language stacks
- [ ] Outside the `fast` scope, the gate runs every category the repository has relevant code for, and no repository reports the gate as `pass` while silently skipping one
- [ ] The gate's overall timeout budget per category doesn't exceed the limits in §Timeouts and failure handling, or the Taskfile target explicitly documents a longer runtime; a category that timed out isn't retried automatically
- [ ] Monorepos scope each category to the owning subroot (not the repo root) and expose at least one aggregate Taskfile target covering every subroot; per-subroot targets (`task lint:backend`) exist alongside it, or the reason for leaving them out is recorded
- [ ] The repository's README names the gate target and the expected output shape, so new contributors can reproduce it on their first day
- [ ] A repository whose CI enforces a coverage threshold as a required status check exposes the same coverage run as a local gate category, so a threshold regression can be caught locally before it reaches CI, or records why it doesn't
- [ ] Every row's `Status` is `pass`, `fail`, `skipped`, or `timeout`; a category whose tooling wasn't detected and the tests row of a `fast` run read `skipped`, never `pass`, and a category that timed out reads `timeout`, never `fail`
- [ ] For every category that ran, `Runner` holds the exact command that was invoked, and `Details` shows the exit code of the underlying tool, or the reason for leaving the exit code out is recorded
- [ ] The output ends in an overall verdict line: a green summary when every row is `pass` and a red summary naming the failing rows otherwise, with an explicit note for any `skipped` row, including the tests row of a `fast` run
- [ ] Below the table, every `fail` and `timeout` row has an excerpt of its first failure of at most 10 lines, or the reason for leaving it out is recorded
- [ ] Lint, type-check, and tests run in parallel, or the reason for running them sequentially is recorded, such as a category that needs the output of another
- [ ] Every additional category, a coverage or mutation run included, is declared in the Taskfile and has its own row in the output, and an exposed coverage category runs the same target locally and in CI
- [ ] Where the schema-validation category runs JSON-Schema meta-validation, it rejects a schema that composes via `allOf` and closes its shape only with `additionalProperties: false`
- [ ] No gate category is a dependency or vulnerability scan, and no required category reports a suite-quality signal derived from `spec/project/test-falsifiability/`, such as the mutation score
- [ ] The gate's verdict depends on the current invocation alone; flake triage and the CI trend over time stay with `spec/project/workflow-health/` and don't change it
- [ ] The gate can be run as a contributor's local pre-commit or pre-PR step, in CI on every push to a PR branch, and before a release tag; under `verification: remote`, a delivery run's local step uses the `fast` scope and the heavy tiers run in CI
- [ ] In a repository that uses pre-commit, the gate can be invoked from a pre-commit hook, or the reason it can't is recorded
- [ ] No release is cut without a green gate, and a green gate alone doesn't release anything: the release still runs through the workflow of `spec/project/release-automation/`
- [ ] No part of the gate needs a CI-only runner; a suite that can't run locally is split out of the gate, and the repository's README documents the split
- [ ] Every tier the gate runs, with each test tier counted separately where the tests are tiered, has at least one required status check for `develop` declared in `.github/settings.yml` that runs this tier rather than a different one, or an exemption recorded next to that declaration carrying a reason and a take-back condition
- [ ] For each declared required context, the tier it runs is readable from its name or from an adjacent comment, so the tier-to-lane mapping can be checked without opening the workflow; the context is named after the Taskfile target it invokes, or the reason for a different name is recorded
- [ ] No tier is counted as enforced on the strength of a lane that reports outside the required set or runs under `continue-on-error`
- [ ] No exemption covers a tier that runs a check the repository relies on to block a defect class; where such a check sits in an unstable tier, it has its own required lane instead
- [ ] Every exemption's take-back condition names an issue or a condition a reader other than its author can evaluate
- [ ] The skill `plugins/nolte-engineering/skills/quality-gate/` invokes the repository's Taskfile targets wherever they exist and invokes tools directly only in a repository without a Taskfile or for a category that no Taskfile target covers; on either path it applies no lint exclusion or coverage threshold the repository's own configs don't declare, and it bypasses none they do declare

## Open Questions
_None at this time._

## Sources

The JSON Schema meta-validation assertion in §Composition (that `additionalProperties: false` is unsound under `allOf` and the closed-shape guarantee requires `unevaluatedProperties: false`) is an author-time external assertion triangulated per `spec/claude/research-triangulate/` §Author-time assertions (author-time tier: at least three independent sources, ordered Primary-first). Retrieval date for every source below: 2026-07-24.

- **`additionalProperties: false` only recognises properties in the same *subschema*, so it can't close a shape composed via `allOf`/`$ref`; `unevaluatedProperties: false` (introduced in draft 2019-09) is the keyword that closes the shape across composition**: JSON Schema, "Understanding JSON Schema" object reference (*"additionalProperties only recognizes properties declared in the same subschema as itself"* and can restrict extending a schema via combining keywords such as `allOf`, whereas `unevaluatedProperties` recognises properties declared in *subschemas*) (Primary), `https://json-schema.org/understanding-json-schema/reference/object`; Learn JSON Schema, the `additionalProperties` (2020-12) reference cross-linking to `unevaluatedProperties` (Secondary), `https://www.learnjsonschema.com/2020-12/applicator/additionalproperties/`; Simon Mikulcik, "Bulletproof Your Input Validation: Understanding `unevaluatedProperties`" (*"additionalProperties ... only knows about its siblings"*; the fix is *"add `unevaluatedProperties: false`"*) (Secondary), `https://medium.com/@smikulcik/bulletproof-your-input-validation-understanding-unevaluatedproperties-c6e7a0eb6ddd`
