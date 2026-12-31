---
name: test-pyramid-check
description: Audits a feature's or module's test-tier completeness against the closed functional-tier taxonomy in spec/project/test-pyramid-foundation/ (are the applicable tiers — static analysis, unit, component, integration, contract, E2E — present, and are tests at the lowest tier that gives confidence?) and whether the E2E tier follows the disciplines in spec/project/e2e-test-automation/ (page objects, waits, locators, screenshots, markers, TC-IDs). Detects the stack, globs the test files per tier, and returns a gap report. Invoke when the user asks to "check the test pyramid," "audit test-tier completeness," "verify all test levels exist," after a feature is implemented, or before a release; also German. Don't use to scaffold E2E tests (use e2e-test-generator), to review/repair an E2E suite (use e2e-test-reviewer), to review a run's screenshots (use e2e-result-reviewer), to derive test cases (use test-case-extractor), or to run the lint/typecheck/test gate (use quality-gate).
argument-hint: "[feature or module, e.g. REQ-013 or checkout]"
tags: [quality-gate, audit]
phase: quality
summary: "Audits a feature against the six tiers of the test-pyramid-foundation taxonomy, checks tier fit and suite shape, and grades E2E discipline against e2e-test-automation; returns a gap report."
summary_de: "Prüft ein Feature gegen die sechs Stufen der test-pyramid-foundation-Taxonomie, dazu Stufen-Passung, Suite-Form und E2E-Disziplin nach e2e-test-automation; liefert einen Lückenbericht."
use_when:
  - "you want to verify a feature has all applicable test tiers present"
  - "you want the E2E tier audited for the spec's disciplines before a release"
dont_use_when:
  - situation: "you want to scaffold a new E2E suite"
    alternative: e2e-test-generator
  - situation: "you want to run the lint/typecheck/test gate"
    alternative: quality-gate
see_also:
  - e2e-test-generator
  - e2e-test-reviewer
  - quality-gate
---

# Test Pyramid Check: $ARGUMENTS

Audit whether `$ARGUMENTS` (a feature or module) carries the test tiers it should, and whether its E2E tier follows the disciplines the spec requires. This skill **reads and reports** — it generates and modifies nothing.

Implements the closed functional-tier taxonomy of `spec/project/test-pyramid-foundation/` (tier completeness) and the E2E-discipline requirements of `spec/project/e2e-test-automation/`. The foundation owns coverage governance — coverage is a guide, not a target — so this skill reports coverage as information and never as a gap.

## German trigger phrases

Also triggers on equivalent German-language requests, including "Testpyramide prüfen", "Teststufen-Vollständigkeit auditieren", "prüfe ob alle Testebenen vorhanden sind". Detect the user's language and respond in it; the report table uses English headers so it stays diffable.

## Operations

### 1. Read the spec and detect the stack

Read `spec/project/test-pyramid-foundation/` (the closed functional-tier taxonomy), `spec/project/e2e-test-automation/` (the E2E disciplines), and `spec/project/test-falsifiability/` (the T-categories behind operation 5). Detect the project's stack from its manifests and layout (e.g. `pyproject.toml` + `tests/`, `package.json` + `*.test.ts`, `go.mod` + `*_test.go`) so you glob the right paths for each tier. Read `project/test-strategy.md` when it exists: it records a deviating suite shape and each omitted tier with its reason.

### 2. Locate each tier (in parallel)

Glob the test files for `$ARGUMENTS` across the applicable tiers, scoping by the feature/module name. Map each to a tier:

| Tier | Scope | Typical signal |
|---|---|---|
| Static analysis | lint, type-check, format-check, static security rules | the gate's configuration covers the feature's paths (lint / typecheck targets, pre-commit, CI job) |
| Unit | one unit of behaviour in isolation | unit test files next to / mirroring the module |
| Component | a single shippable component in isolation (externals doubled) | component / render test files; service-in-isolation tests |
| Integration | code against one real external collaborator | integration test dir, Testcontainers, DB fixtures |
| Contract | a service-boundary agreement, no live partner | contract / pact test files (only where a service boundary exists) |
| E2E | the real user-facing surface of a running system: journeys through an application UI, or booting a whole operating-system image | the E2E suite (reference profile: `tests/e2e/`), or an image boot test per `spec/project/image-boot-verification/` |

These are the foundation's six functional tiers. For **static analysis**, report only whether the tier is present, and point at the gate for the rest: `quality-gate` runs the checks and `quality-gate-enforcer` audits their wiring. A tier that does not apply (no service boundary → no contract tier; no user-facing surface and no image to boot → no E2E) is **not** a gap; record it as `n/a` with the reason from `project/test-strategy.md`, which `spec/project/test-pyramid-foundation/` requires as soon as a project omits a tier or deviates from the anchor shape. Report a missing file, or an omission it doesn't name, as a gap; a project with the anchor shape and every tier needs no such file.

### 3. Check fast-tier gating

Confirm that the fast tiers the project has (static analysis, unit, component, narrow integration, contract) exist for `$ARGUMENTS`'s logic and gate a pull request, so that a failure in one of them blocks the merge; one that doesn't is a gap.

Report **coverage as information only**: the declared target if the project states one (CI config, `pyproject.toml` `[tool.coverage]`, a project test spec), and whether a gate enforces it. A missing target or a missing coverage gate is never a gap. Where uncovered code stands out, ask whether that risk is worth a test.

### 4. Check E2E discipline

If an application-UI E2E tier exists for `$ARGUMENTS` (an image boot test follows `spec/project/image-boot-verification/` instead), check it against the spec's disciplines (grep-level, not a deep code review — that is `e2e-test-reviewer`):

- System under test real — no double of its own user interface, services, or datastores (the application's own API calls answered in the browser count as one)
- Page-object encapsulation — no raw driver element-lookups in test bodies
- Condition-based waits — no fixed-duration sleeps in tests, no global implicit wait relied on for synchronisation
- Locators — test hook first, XPath last; no position-based XPath, no unscoped structural or role selector
- Screenshot checkpoints present, names starting with the TC-ID
- At least one marker per test
- Assertions — each carries a failure message with the TC-ID and the observed value
- Preconditions — provisioned through an API call or a fixture, not by clicking through the UI; a missing one ends in a reasoned skip, never in a silent early return
- Protocol — a run flag emits it to a timestamped, git-ignored location, with the test count per requirement
- TC-ID traceability in docstrings

Flag violations by file; for a deep per-line review or repairs, hand off to `e2e-test-reviewer`.

### 5. Flag falsifiability suspects

Per `spec/project/test-falsifiability/`, a tier whose tests can't fail isn't coverage. Sweep each located tier at grep level (not a deep review — that is the owning tier reviewer's falsifiability dimension):

- Empty exception handlers in test files — an `except`/`catch` whose body is only `pass`/empty (T1)
- Tautological assertions — `assert True`, comparisons true for every value such as `>= 0` on a count or length (T2)
- Assertions consisting solely of a negative ("no error shown") with no paired positive assertion (T2)
- Duplicate selector values under differently named locator constants in E2E page objects (T6)
- Test functions whose body holds no assertion statement and no call to an asserting helper, and assertions sitting after an unconditional early return (T8) — a documented smoke test naming that contract is exempt
- A pre-state captured into a local that no later assertion reads (`before = page.count()`), so the after-vs-before comparison the test claims never executes (T8) — **not** part of this grep sweep: the static-analysis tier's unused-local rule (`ruff F841` or the linter's equivalent) catches it per `spec/project/test-falsifiability/` §"Detection: Static criteria". When that tier is missing or disabled for test code, the report's "Falsifiability suspects" section points at that lane rather than claiming the sweep covered it

Flag each hit by file with its T-category, exclude flagged tests from every tier's effective count in the report, and route each hit to the owning tier reviewer for the graded review.

### 6. Check tier fit and suite shape

Judge both against `spec/project/test-pyramid-foundation/`, from test names, docstrings, and what the assertions read, not by deep review:

- **Misplaced tests** — a test for which a lower tier would give the same confidence. At the apex this is a browser test that asserts one field-level fact on one surface (a field shown or hidden, a button enabled, an empty state, a label, a validation message, a calculation result) instead of a user journey; at the integration tier it's re-tested business logic. List each by file with the tier it belongs at and that tier's generator. The higher-tier test goes only once its replacement exists.
- **Suite shape** — count tests per tier for the whole suite, using the effective counts from operation 5 where they exist. An **ice-cream cone** (more E2E than unit and component tests) is an anti-pattern and a gap. Another shape that deviates from the pyramid is fine when `project/test-strategy.md` records it with its evidence, and a gap when it doesn't. Never grade against a fixed cross-tier ratio.

### 7. Report

```markdown
# Test pyramid review: {feature/module}

## Tier overview
| Tier | Present | Tests | Assessment |
|------|---------|-------|------------|
| Static analysis | yes/no/n-a | — | {gate that covers it; details via `quality-gate`} |
| Unit | yes/no/n-a | N | ... |
| Component | yes/no/n-a | N | ... |
| Integration | yes/no/n-a | N | ... |
| Contract | yes/no/n-a | N | ... |
| E2E | yes/no/n-a | N | ... |

## Fast-tier gating
{fast tiers that gate a pull request yes/no, source; coverage as information: declared target, enforced yes/no}

## E2E discipline
{real system under test / page objects / waits / locators / screenshots / markers / assertions / preconditions / protocol / TC-IDs — per check, with file refs}

## Tier fit and suite shape
{misplaced tests: file, current tier, tier it belongs at, or "none found"; suite shape with counts per tier and, for a deviating shape, whether `project/test-strategy.md` records it}

## Falsifiability suspects
{per tier: file + T-category per spec/project/test-falsifiability/, or "none found"; flagged tests are excluded from the Tier overview's effective counts and routed to the owning tier reviewer}

## Gaps (prioritised)
{numbered list of missing tiers / ungated fast tiers / misplaced tests / undocumented shape or ice-cream cone / discipline violations}

## Verdict
{spec-conformant, or N gaps — with the highest-priority gap named}
```

## Hard rules

1. Read and report only — never scaffold, edit, or run tests. Scaffolding is `e2e-test-generator`; repair is `e2e-test-reviewer`; running the gate is `quality-gate`.
2. A non-applicable tier is `n/a` with a reason, never a gap — don't demand an API tier from a system with no API.
3. Coverage is information: report a *declared* target and whether it is enforced, never invent a percentage, and never list a missing target or coverage gate as a gap.
4. Keep the E2E check at grep/structure level; route deep review and fixes to `e2e-test-reviewer`. The falsifiability sweep is grep-level too: suspects route to the owning tier reviewer for the named-dimension grading, and a flagged suspect never counts toward a tier's effective coverage.
5. When `spec/project/test-pyramid-foundation/` (tier taxonomy / completeness / tier fit), `spec/project/e2e-test-automation/` (E2E discipline), or `spec/project/test-falsifiability/` (falsifiability sweep) and this skill disagree, the spec wins; this skill needs the update.

## Why this is a skill, not an agent

- **Orchestration role:** tier auditing is one step in a pre-release / post-feature flow; the gap report is meant to flow back into the conversation so the caller decides which gaps to close.
- **Interactivity:** the caller typically triages the gaps (fill now, defer) in the same conversation — skill bias.
- **Context-window impact is acceptable:** the work is glob + grep + a compact table, so subagent isolation would not pay for itself.
- **Counter-dimension (context-window, which favours an agent):** a very large suite means many file reads, but they are shallow (globs and greps, not full reads), so the volume stays manageable in-thread.
