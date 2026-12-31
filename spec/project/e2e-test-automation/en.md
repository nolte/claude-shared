# End-to-End Test Automation Standard

Status: draft

## Context

An end-to-end (E2E) test drives the real user-facing surface of a running system and asserts on what the user can observe. The valuable, reusable part of E2E work isn't the test code itself but the **discipline** that keeps a suite trustworthy: every interaction goes through a page object so selectors live in one place, every wait is a condition rather than a sleep so the suite isn't flaky, every test leaves a screenshot trail and a machine-generated protocol so a run is auditable, every test traces back to the requirement it verifies, and the suite as a whole covers all the test tiers rather than piling everything into slow browser tests. That discipline is framework-independent. The throwaway part is the stack glue: which library drives the browser, which directory holds the suite, which domain selectors and routes a given app exposes.

This spec governs that reusable discipline. It's the generalised core of a project-local E2E toolchain (kamerplanter's `NFR-008` test strategy and `NFR-008a` Selenium standard) that hard-coded one app's Python/Selenium/pytest stack, its German requirement-ID scheme (`REQ-NNN`), its routes (`/pflanzen/…`), and its `http://localhost:5173` dev server. The portfolio form states the discipline framework-neutrally as the binding core, then ships one concrete, fully worked **reference profile** (Selenium + pytest) as the default suggestion. A project that declares no stack gets a batteries-included starting point, while a project on another stack (Playwright, Cypress), in Python or not, implements the same core.

It's operationalised by three agents and one skill:

- `e2e-test-generator` (`distribution: plugin`)—scaffolds a spec-conformant E2E suite for a feature
- `e2e-test-reviewer` (`distribution: plugin`)—reviews and minimally repairs an existing suite against this spec
- `e2e-result-reviewer` (`distribution: plugin`)—visually reviews a run's screenshots and protocol against the requirement specs
- `test-pyramid-check` (skill)—audits a feature's test-tier completeness against the tier taxonomy in `spec/project/test-pyramid-foundation/` and the E2E discipline in this spec

**Relationship to `test-case-derivation`.** That spec deliberately scoped E2E-automation code generation/review, test-tier auditing, and screenshot review *out* of the plugin, on the grounds that they're "too stack-coupled" and "stay project-local." This spec revises that position. The only cited reason was stack coupling, and a framework-neutral binding core with the concrete library demoted to a reference profile resolves exactly that: the discipline is portfolio-reusable, only the profile is stack-specific. `test-case-derivation` is updated in lockstep so the two specs don't contradict each other; the boundary between them is now drawn by responsibility (derive abstract cases vs. automate, run-review, and audit them), not by "shared vs. project-local."

Readers: agent/skill authors maintaining this toolchain; QA engineers and developers who scaffold, review, or audit E2E suites; reviewers verifying that a suite is non-flaky, traceable, and tier-complete.

## Goals

- State the trustworthy-E2E discipline once, framework-neutrally, as the binding core every consuming project's suite must satisfy
- Keep the core executable on any browser-automation stack by demoting the concrete library to a swappable reference profile rather than a requirement
- Ship one fully worked **Selenium + pytest** reference profile as the default suggestion, so a project that declares no stack is productive immediately
- Make every E2E suite auditable (screenshot checkpoints + machine-generated protocol) and traceable (each test names the requirement it verifies)
- Keep the E2E tier reserved for user-journey verification, deferring the full tier model and taxonomy to `spec/project/test-pyramid-foundation/`
- Adapt to the project's stack, paths, routes, and language instead of assuming one app

## Non-Goals

- Deriving abstract, framework-agnostic **test cases** from a requirement document—owned by `spec/project/test-case-derivation/` and its `test-case-extractor` agent; this spec consumes such cases (via their TC-IDs) but doesn't produce them
- Running the unit/lint/typecheck gate and classifying its failures—owned by `spec/project/quality-gate/`; this spec covers the E2E tier's *shape and discipline*, not the gate that executes the fast tiers in CI
- Mandating a specific browser-automation library: the core is framework-neutral; Selenium is the shipped reference profile, not a requirement
- Authoring or editing the requirement/spec documents a suite traces to
- Generating production application code or `data-testid` hooks in the application under test (the suite *relies on* such hooks; adding them is application work). Provisioning those hooks is the provider-side complement, owned by `spec/frontend/testability-identifiers/`
- Authoring the business-readable **BDD scenario/specification layer** (Given-When-Then, feature files) that sits above these execution mechanics—owned by `spec/project/behavior-driven-development/` [R7]; a BDD scenario's steps delegate down into the page objects this spec owns, they don't restate them
- Specifying how a BDD step definition integrates with and stays decoupled from these page objects (the wiring and reusability contract): owned by `spec/project/bdd-page-object-integration/` [R8]; this spec owns the page objects, that spec owns how a BDD step consumes them without coupling back

## Requirements

### Framework neutrality

- The binding requirements of this spec outside the reference profile, apart from naming that profile as the default, **MUST** be expressed against capabilities every browser-automation stack provides (navigate, locate, wait-for-condition, act, capture screenshot), and **MUST NOT** name a concrete library, language, or runner
- A consuming project **MUST** declare which stack realises the core; absent a declaration, consumers and the consuming agents **MUST** assume the Selenium + pytest reference profile below
- The project's programming language doesn't decide the stack: a Python project **MAY** use a stack other than the reference profile when its declaration records that
- Every concrete artefact this spec ships (directory layout, fixtures, protocol generator, example tests) is part of the **reference profile** and **MAY** be replaced wholesale by a project on a different stack, provided the binding core still holds

### Test-tier completeness (the pyramid)

- The full tier model and the closed functional-tier taxonomy are owned by `spec/project/test-pyramid-foundation/`; this spec **MUST NOT** restate them. A feature's suite **MUST** be tier-complete per that foundation—each behaviour tested at the lowest tier that gives confidence—while this spec governs only the **E2E tier's** shape and discipline for application user interfaces. Booting a whole operating-system image is the E2E tier's other realisation, governed by `spec/project/image-boot-verification/`
- The **E2E tier MUST** be reserved for user-journey verification, not for logic better tested a tier down; this is the foundation's lowest-tier-that-gives-confidence rule applied at the apex
- The characteristic failure mode is an **over-populated apex**: single-surface, field-level assertions (a field shown/hidden, a button enabled/disabled, an empty state, a label, an i18n string, a validation message, a calculation result) run as slow browser tests instead of fast component/unit tests. A suite drifting into the hundreds of E2E tests is a symptom of this; each such test **MUST** be pushed down to the lowest tier that gives confidence, leaving E2E a lean set of cross-layer journeys
- Coverage governance (coverage as a guide not a target, mutation score as the stronger signal, no fixed cross-tier ratios) is owned by the foundation; this spec **MUST NOT** set numeric coverage targets
- The `test-pyramid-check` skill **MUST** audit the **E2E-tier discipline** defined below and report, per feature, whether the E2E tier follows it; the skill's **tier-completeness** axis (which tiers are present, missing, or `n/a`) is bound to `spec/project/test-pyramid-foundation/` [R6], which owns that mandate, and this spec **MUST NOT** restate it

### Isolation, test doubles, and verification

- The system under test **MUST** run with its own parts real: its user interface, its services, and its datastores. A test **MUST NOT** double any of them; answering the application's own API calls inside the browser is such a double, and a behaviour that needs it belongs at the component tier
- An external system the project doesn't control (a payment provider, an identity provider) **MAY** be doubled at the system's boundary. The suite **MUST** name each such double by its category in `spec/project/test-pyramid-foundation/` §"Test-double taxonomy" and hold it to that spec's §"Arrangement fidelity"
- A test **MUST** prefer **state verification**: it asserts the state a user can observe after the journey. **Behaviour verification** (asserting which calls were made) is reserved for the case where the interaction with a doubled external system is itself the contract. **Over-mocking** is the smell to reject: a suite that doubles parts of the system under test, or that asserts calls where an observable result exists, verifies its own setup instead of the system

### Speed and determinism budget

- A single test is expected to take on the order of seconds to minutes, a full suite on the order of minutes to tens of minutes per browser profile. This is an expectation, not a limit: when a suite outgrows it, check whether its tests belong at a lower tier
- A test **MUST** be deterministic: repeated runs against the same build give the same result, whatever the execution order or parallel runs. `spec/project/e2e-test-stability/` owns the runtime rules that achieve this, and a flaky test is handled per `spec/project/test-pyramid-foundation/` §"Determinism and flakiness"

### Execution placement

- The suite **SHOULD** run on a schedule (nightly) or in a dedicated stage, not on every pull request, consistent with the slow-tier placement that `spec/project/test-pyramid-foundation/` §"CI gating model" sets. A project **MAY** gate pull requests on it when its risk profile justifies the runtime

### Page-object encapsulation

- Every UI interaction in a test **MUST** go through a page object; tests **MUST NOT** call the driver's element-lookup primitives directly—raw locator calls live only inside page objects
- Page objects **MUST** share a common base providing the navigation, waiting, and interaction helpers, so a test reads as intent (open, act, assert) and never as raw automation plumbing
- A page object **MUST** expose page state and interactions as named methods; tests assert on returned state, they don't reach into the DOM

### Deterministic waiting

- Tests **MUST NOT** use fixed-duration sleeps to synchronise with the UI; every wait **MUST** be expressed as an explicit condition (presence, visibility, clickability, URL change, loading-indicator gone)
- A fixed sleep **MAY** appear only inside a page object, only for a genuinely time-based concern (a bounded animation or debounce), and **MUST** carry a comment justifying it and a small bound
- A **global implicit wait MUST NOT** be relied on as a synchronisation mechanism. It couples every element lookup to a hidden fixed timeout, composes non-deterministically with explicit condition waits (mixing the two is itself an anti-pattern), and, most costly, makes every *negative* lookup (an intentionally-absent element, a locator-fallback miss) block for the full timeout. Set the implicit wait to zero (or a small floor) and express every wait explicitly; a large implicit wait is the single most common hidden cause of a slow suite

### Locator strategy

- Locators **MUST** follow a robustness hierarchy, most-stable first: a dedicated test hook (for example `data-testid`) → element id → semantic/role selector → CSS → XPath as the last resort
- Position-based XPath (`//div[3]/span[2]`) **MUST NOT** be used; selectors **MUST** survive cosmetic markup changes
- A selector built on a structural or ARIA role alone (a bare dialog or listbox role, a bare table or cell selector) **MUST NOT** be used unscoped: component libraries assign the same role to different chrome at different breakpoints, so a role selector is scoped to its owning container or replaced by a dedicated test hook; the responsive hazard catalog behind this rule is `spec/project/e2e-test-stability/` §G

### Screenshot checkpoints

- Each test **MUST** capture at least one screenshot, and **MUST** capture the standard checkpoints where they apply: page-load, before a significant action, after it, and any visible error/validation state; a failure screenshot **MUST** be captured automatically by the harness on any test failure
- Screenshot names **MUST** begin with the test's TC-ID and end with a human-readable description of the visible state, so a screenshot is traceable on its filename alone
- Screenshot capture **MUST** be observation-neutral per `spec/project/e2e-test-stability/` §C: the capture helper restores viewport/window metrics and waits for layout settling before returning, because a `captureBeyondViewport`-style full-page capture stretches the layout viewport and re-renders media-query-dependent UI underneath the running test

### Test protocol (audit trail)

- A run **MUST** be able to emit a machine-generated, human-readable protocol (default: Markdown) capturing run metadata (at least timestamp, commit, branch, browser/runtime), a pass/fail/skip summary, per-test results, the requirement coverage, and the screenshot gallery with descriptions
- Protocol output **MUST** be opt-in via a run flag and **MUST** be written to a timestamped, git-ignored location, so protocols accrete as history without entering version control
- The protocol **MUST** report, per requirement, how many tests are attributed to it

### Test markers and suites

- Each test **MUST** carry at least one marker classifying it (at minimum a smoke tier for "loads without crashing" and a core-behaviour tier), so a project can run fast subsets (`smoke`) independently of the full suite

### Assertions and preconditions

- Every assertion **MUST** carry a descriptive failure message that includes the TC-ID and the observed value; empty or tautological assertions (`assert True`, `assert page is not None`) are forbidden
- A missing precondition (absent seed data) that the test can't establish itself, by self-provisioning where `spec/project/e2e-test-stability/` requires it, **MUST** cause an explicit, reasoned skip—never a silent early return that lets a test pass without exercising anything
- Test-created data **MUST** use a unique suffix to stay isolated and reproducible across runs; session-scoped seed data **MUST** be idempotent (check-before-create)
- Preconditions **MUST** be established through the fastest reliable path (a seeded API call or fixture), and **not** by a click-through of the UI. A test drives through the browser only the interaction it asserts; provisioning precondition state (accounts, entities, navigation) via the UI multiplies runtime and couples unrelated flows into every test
- A seeding fixture **MUST NOT** establish state the running system would refuse to create, along any dimension a test relies on. This is this tier's application of `spec/project/test-pyramid-foundation/` §"Arrangement fidelity"; that spec owns the rule and its exemption, and this bullet **MUST NOT** restate either. What's specific here is the **shape the exposure takes at this tier**: an E2E suite typically doubles no collaborator at all, so its arrangement is the fixture, and a fixture that writes straight into the store skips whatever the application's own creation path enforces—a caller-supplied identifier that path discards, a uniqueness rule only the application checks. The browser assertions above stay specific and falsifiable while certifying a state the system can't reach, and the run that finally fails does so in another test's setup rather than in the one that seeded it

### Spec traceability

- Every test **MUST** name, in its docstring/metadata, the TC-ID it realises and the requirement/spec case it traces to; the suite's TC-IDs and the requirement's TC-IDs **MAY** differ in numbering, in which case an explicit mapping **MUST** make the connection
- Traceability **MUST** be carried in the test artefacts themselves (docstrings, names, protocol coverage table); a separate machine-readable traceability index **MUST NOT** be emitted until a downstream reader declares the schema it needs

### Selenium + pytest reference profile (default suggestion)

This profile is the default suggestion for a project that declares no stack, and the consuming agents assume it in that case. It's a reference, not a requirement: the rules in this section apply only to a suite that uses the profile. A project on another stack, including a Python project that records a different choice (for example Playwright), replaces this section wholesale but still satisfies the core above.

- The suite **MUST** live under `tests/e2e/` with: `conftest.py` (session fixtures, CLI options, idempotent seed data, marker registration), `protocol_plugin.py` (the protocol generator), `requirements.txt`, a `pages/` package with `base_page.py` plus one `<entity>_<view>_page.py` per page, and `test_<req>_<topic>.py` test modules grouped by requirement
- The browser fixture **MUST** be session-scoped, default to headless Chrome, support Firefox via a `--browser` option, and expose `--base-url` and `--generate-protocol` CLI options; the base URL **MUST** be a configurable option, never a hard-coded host. A project that must drop to a **per-test (function-scoped) browser** to avoid cross-test state bleed **MUST** document the reason and treat the extra per-test session allocation as a known cost to offset elsewhere: fewer journey-only E2E tests and API-provisioned preconditions rather than UI click-through
- `BasePage` **MUST** provide the waiting/interaction helpers (`navigate`, `wait_for_element`, `wait_for_element_visible`, `wait_for_element_clickable`, `wait_for_loading_complete`, `wait_for_url_contains`, framework-compatible field clear/fill); markers `smoke`, `core_crud`, `requires_auth` **MUST** be registered
- The reference templates shipped alongside this spec (`templates/`) are the canonical Gen-standard starting point; `e2e-test-generator` **MUST** treat them as the scaffold to adapt, and `e2e-test-reviewer` **MUST** treat them as the conformance baseline

### Consuming agents and skill

- `e2e-test-generator` **MUST** cite this spec, scaffold against the declared stack (defaulting to the reference profile), wire data-testid-first locators, screenshot checkpoints, markers, and protocol integration, and keep raw locator calls inside page objects only
- `e2e-test-reviewer` **MUST** review an existing suite against this spec's core (and the reference profile when that's the stack), report a checklist-based conformance verdict, and apply only minimal, surgical fixes rather than regenerating
- `e2e-result-reviewer` **MUST** read a run's protocol and screenshots and review them visually against the requirement/TC specs, returning prioritised findings keyed to requirement/TC IDs; it **MUST NOT** edit code or tests (read-only)
- `test-pyramid-check` **MUST** audit tier completeness against `spec/project/test-pyramid-foundation/` and E2E discipline against this spec, returning a gap report; it **MUST NOT** generate or modify tests
- Each of the three agents and the skill **MUST** cite this spec, and its `description` **MUST** delimit it from the others and from `test-case-derivation` and `quality-gate`
- The boundary between this spec and `spec/project/test-case-derivation/` **MUST** be drawn by responsibility in both specs, not by whether a capability is shared or project-local

## Acceptance Criteria

- [ ] Every binding requirement outside the reference-profile section, apart from naming that profile as the default, is expressed in capabilities every browser-automation stack provides, without naming a concrete library, language, or runner
- [ ] A consuming project names the stack that realises the core; a project that names none is scaffolded and reviewed against the Selenium + pytest reference profile
- [ ] A Python project on a stack other than the reference profile has recorded that choice and is reviewed against the core alone; no finding demands the reference profile from it
- [ ] This spec cites `spec/project/test-pyramid-foundation/` as the owner of the tier model, the functional-tier taxonomy, the tier-completeness mandate, and the arrangement-fidelity rule with its exemption, defines none of them itself or differently, and sets no numeric coverage target
- [ ] Each feature's suite is tier-complete per `spec/project/test-pyramid-foundation/`, with each behaviour tested at the lowest tier that gives confidence: its E2E tests verify user journeys, and none of them checks logic or a single-surface, field-level detail (visibility, enabled state, label, validation message, calculation result) that a lower tier can verify with confidence
- [ ] The system under test runs with its own user interface, services, and datastores real, and no test doubles any of them; every double stands in for an external system the project doesn't control and is named by its category from `spec/project/test-pyramid-foundation/`
- [ ] Tests assert the state a user can observe after the journey; an assertion on the calls made appears only where the interaction with a doubled external system is itself the contract, and a review flags over-mocking
- [ ] A suite that outgrows the order of magnitude of the speed budget has been checked for tests that belong at a lower tier; repeated runs against the same build give the same result, whatever the execution order or parallel runs
- [ ] The suite runs on a schedule or in a dedicated stage and doesn't block every pull request, unless the project's risk profile justifies gating on it or another reason for the deviation is recorded
- [ ] No test calls the driver's element-lookup primitives: every UI interaction goes through a page object that derives from the shared base with its navigation, waiting, and interaction helpers and offers page state and interactions as named methods, and tests assert on the state those methods return
- [ ] Every wait is an explicit condition, and the implicit wait is zero or a small floor that no test relies on; a fixed sleep appears only inside a page object, for a genuinely time-based concern, with a justifying comment and a small bound
- [ ] Every locator uses the most stable option of the locator hierarchy that its element offers and survives a cosmetic markup change; none is a position-based XPath, and none built on a structural or ARIA role alone is used without the scope of its owning container
- [ ] Each test leaves at least one screenshot and one for every standard checkpoint that applies to it (page-load, before and after a significant action, visible error/validation state), and the harness adds a failure screenshot for any failing test; every screenshot name begins with the TC-ID and ends with a readable description of the visible state
- [ ] After a screenshot capture returns, the viewport and window metrics are the same as before it and the layout has settled, per `spec/project/e2e-test-stability/` §C
- [ ] A run with the protocol flag writes a machine-generated, human-readable protocol (Markdown by default) to a timestamped, git-ignored location, and a run without the flag writes none; the protocol contains the run metadata (at least timestamp, commit, branch, browser/runtime), a pass/fail/skip summary, per-test results, the number of tests attributed to each requirement, and the screenshot gallery with descriptions
- [ ] Every test carries at least one classifying marker, the markers include at least a smoke tier and a core-behaviour tier, and the smoke subset runs without the rest of the suite
- [ ] Every assertion's failure message shows the TC-ID and the observed value, and no assertion is empty or tautological
- [ ] A test that can't establish a precondition it needs, by self-provisioning where `spec/project/e2e-test-stability/` calls for it, ends as a skip with a stated reason, never as a pass
- [ ] Two consecutive runs against the same system need no cleanup in between: test-created data carries a unique suffix and never collides, and session-scoped seed data exists only once
- [ ] Every precondition comes from the fastest reliable path, a seeded API call or fixture, and no test clicks through the UI to reach a state it doesn't assert on; no seeding fixture creates state that the running system would refuse to create in a dimension a test relies on, unless the exemption `spec/project/test-pyramid-foundation/` defines applies
- [ ] Each test names the TC-ID it realises and the requirement case it traces to, and differing numbering is bridged by an explicit mapping; this traceability sits in the docstrings, names, and protocol coverage table, and the suite emits no separate machine-readable index before a downstream reader has declared the schema it needs
- [ ] The Selenium + pytest reference profile is complete enough that a Python project can scaffold a conformant suite from the shipped templates alone
- [ ] A reference-profile suite lives under `tests/e2e/` and contains `conftest.py`, `protocol_plugin.py`, `requirements.txt`, `pages/base_page.py`, one `<entity>_<view>_page.py` per page, and `test_<req>_<topic>.py` modules grouped by requirement, each with the content the profile assigns to it
- [ ] A reference-profile run without options starts one headless Chrome for the whole session, `--browser` switches it to Firefox, `--base-url` and `--generate-protocol` are accepted, and no host is hard-coded; a project with a function-scoped browser instead uses it to avoid cross-test state bleed, has documented that reason, and offsets the extra session cost through fewer, journey-only E2E tests and API-provisioned preconditions
- [ ] In a reference-profile suite, `BasePage` provides every waiting and interaction helper the profile names, and the markers `smoke`, `core_crud`, and `requires_auth` are registered
- [ ] `test-pyramid-check` returns a gap report that flags, per feature, E2E-discipline violations against this spec and present or missing tiers against `spec/project/test-pyramid-foundation/`, and its run creates or changes no test
- [ ] `e2e-test-generator` scaffolds against the declared stack, by default the reference profile by adapting the shipped `templates/`; its output has data-testid-first locators, screenshot checkpoints, markers, and protocol integration wired, and raw locator calls appear only inside page objects
- [ ] `e2e-test-reviewer` returns a checklist-based verdict against this spec's core and, for a reference-profile suite, against the profile with the shipped `templates/` as baseline; its edits are minimal, surgical fixes, never a regenerated suite
- [ ] `e2e-result-reviewer` reads a run's protocol, reviews its screenshots visually against the requirement/TC specs, and returns prioritised findings keyed to requirement/TC IDs, without editing code or tests
- [ ] Each of the three agents and the skill cites this spec, and each `description` delimits it from the others and from `test-case-derivation` and `quality-gate`
- [ ] `test-case-derivation/{en,de}.md` and this spec don't contradict each other: both draw the boundary between them by responsibility, not by "shared vs. project-local"

## References

- [R1] Agent authoring rules the three agents conform to: `spec/claude/agent-management/`
- [R2] Skill authoring rules and the skill-vs-agent decision: `spec/claude/skill-management/`, `spec/claude/skill-vs-agent/`
- [R3] Abstract test-case derivation, delimited against this spec: `spec/project/test-case-derivation/`
- [R4] Fast-tier execution gate, delimited against this spec: `spec/project/quality-gate/`
- [R5] Page Object Model (background methodology): <https://martinfowler.com/bliki/PageObject.html>
- [R6] Test pyramid foundation (the tier model and taxonomy the E2E tier sits atop; owner of tier-completeness and coverage governance): `spec/project/test-pyramid-foundation/`
- [R7] `spec/project/behavior-driven-development/`: owns the BDD scenario/specification layer above these execution mechanics; its scenario steps delegate to this spec's page objects
- [R8] `spec/project/bdd-page-object-integration/`: owns the BDD-to-Page-Object integration and decoupling contract; the page objects this spec owns are consumed there without depending on the BDD layer
- [R9] `spec/project/e2e-test-stability/`: the runtime-stability complement to this suite-shape standard; its §G owns the responsive/viewport hazard catalog the unscoped-role-locator rule guards against
- [R10] `spec/project/test-falsifiability/`: the cross-tier falsifiability taxonomy; it generalizes this spec's tautological-assertion ban and silent-early-return rule as its T2 category

## Open Questions

- Whether a second, equally worked Playwright reference profile should ship once a portfolio project needs it, or whether the Selenium profile plus the framework-neutral core is enough guidance for another stack. Provisional default until a consumer forces the question: ship only the Selenium profile and rely on the core for other stacks.
