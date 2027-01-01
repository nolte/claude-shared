# Core Function Identification

Status: draft
Portfolio-Scope: portfolio

## Context

Every statement about how *critical* a part of an application is rests on an unstated premise: that someone has decided which functions the application exists for. Without that decision, criticality collapses into whoever argues loudest, or into a proxy such as usage frequency or code size. A rarely used function ("restore from backup," "file the annual return") can be the reason the application exists, and a heavily used one ("change the colour theme") can be dispensable. What's missing is a **repeatable, top-down method** that names the application's **core functions**, justifies each one, and writes the result down so later assessments consume one shared answer instead of re-deciding it.

This spec defines that method. It governs how to take the application's business-facing capabilities, **test** each against a small fixed set of questions, **classify** it as `core`, `enabling`, or `supporting`, and **record** the classification with its rationale in `project/core-functions/<slug>.md`. It fixes the *tests and the contract*, not a list of functions: every application produces its own set.

The method isn't invented from nothing. Three established practices ask the same question from different angles: IT service management singles out the **vital business function**, the part of a business process critical to the success of the business [R6]; site reliability engineering scopes its objectives to **critical user journeys**, the interactions a user performs to reach an end result [R7]; business-continuity practice runs a **business impact analysis** to determine which activities are prioritized [R8]. All three separate *naming the functions that matter* from *measuring how much they matter*. The external sources were retrieved on 2026-12-10; §References records what was and wasn't reachable.

Boundaries: this spec identifies core functions and stops. Grading *how* critical each one is (levels, impact, likelihood) belongs to `spec/project/business-criticality-assessment/`, which consumes this spec's artifact. The capability unit and its inventory rules are owned by `spec/project/capability-maturity-assessment/` [R1]; audiences by `spec/project/audience-identification/` [R2]; requirements by `spec/project/requirements-elicitation/` [R3]; the mission by `spec/project/mission/` [R4], and the goals by `spec/project/roadmap/`.

Readers: teams that need an agreed answer to "which functions is this application for"; the authors of the `core-function-identify` skill and of the criticality assessment that consumes its output; reviewers checking a core-function artifact.

## Goals

- The application's core functions are **named explicitly** and written down, so criticality, test selection, and regression scope build on a shared premise instead of private assumptions
- Core functions are identified **top-down** from mission, goals, requirements, and audiences, never bottom-up from code structure or usage counts
- Every classification is **justified by recorded answers** to a fixed set of tests, so a reader can follow and challenge it
- Functions that no audience values on their own but that core functions can't run without (sign-in, persistence) are captured as **enabling**, so they aren't lost and aren't mistaken for the application's purpose
- The core set stays **small enough to discriminate**: a result in which nearly everything is core carries no information
- The method **refuses to run without a written purpose**, and marks what rests on weak inputs as unsettled, so the result never looks firmer than its sources
- The classification is a **human decision**: tooling proposes, the operator confirms
- The result is **re-runnable**: a later pass shows what was added, removed, or reclassified

## Non-Goals

- **Grading criticality.** Assigning levels, impact classes, or likelihoods to a core function is the next step and belongs to `spec/project/business-criticality-assessment/`; this spec yields a three-way classification, not a scale
- **Prioritisation and planning.** Deciding what to build or fix next stays with `spec/project/roadmap/` and `spec/project/sprint/`
- **Grading build maturity.** How completely, well, and verifiably a function is built is owned by `spec/project/capability-maturity-assessment/` [R1]
- **Eliciting requirements or defining audiences.** This spec consumes those artifacts [R2], [R3]; it doesn't produce them
- **A universal list of core functions.** The method is application-agnostic; the functions always come from *this* application
- **Gating.** The artifact is advisory input; this spec blocks no merge and no release

## Requirements

### P. Preconditions

- P1. **Hard precondition.** At least one **purpose source** **MUST** exist before any capability is tested: `project/mission.md`, `project/goals.md`, or at least one requirement artifact under `project/requirements/`. When none exists, the method **MUST** stop, **MUST NOT** write an artifact, and **MUST** name the capabilities that produce a purpose source (`mission-define`, `requirements-elicit`). Without a purpose source the purpose test (B1) has nothing to ladder to, which is why this gate is hard although the sibling specs [R1] use soft gates only
- P2. The method **MUST NOT** satisfy P1 with a purpose inferred from source code, a README, or the conversation; the purpose source is a written, reviewable artifact
- P3. **Soft preconditions.** The method **SHOULD** find (a) an audience artifact [R2] that ranks its audiences, and (b) requirement artifacts whose understanding gate meets the `τ_high` threshold of [R3] §D. When a soft precondition is unmet, the method **MUST** continue, and every entry whose classification depends on the unmet precondition **MUST** stay `proposed` until an operator settles it. For (b) these are the entries whose purpose test traces only to `assumed` requirements or to an artifact below the threshold
- P4. The method **MUST** check all preconditions before the first test and **MUST** record for each one whether it was met

### A. Unit and sources

- A1. The method **MUST** classify **business-facing capabilities** as defined by [R1] §"The capability inventory": user-meaningful functions a named audience recognises, each traceable to a requirement. It **MUST NOT** classify code artifacts (modules, classes, endpoints)
- A2. When a capability inventory already exists (`project/maturity/<slug>.md`), the method **MUST** reuse its capabilities and their identifiers. When none exists, the method **MUST** inventory the capabilities top-down by the rules of [R1] and assign identifiers in the same `C<n>` scheme, so a later maturity assessment adopts them unchanged
- A3. The method **MUST** read, where present, the mission and goals [R4], the requirement artifacts under `project/requirements/` [R3], and the audience artifact [R2], and **MUST** name in the output which of them it consumed
- A4. When a source is missing, the method **MUST** warn, **SHOULD** recommend the capability that produces it, and **MUST** record which baseline the classification used instead. Beyond the hard precondition P1, a missing source is a **soft gate**: it doesn't block the run
- A5. Usage frequency, code size, and implementation effort **MUST NOT** be used as identification criteria. They **MAY** be recorded as context

### B. The identification tests

- B1. Every capability **MUST** be put to these three tests, and each answer **MUST** be recorded with a one-sentence reason:
  - **Purpose test**: does the capability ladder directly to a statement in the mission, a goal, or a requirement that describes what the application is for?
  - **Removal test**: if the capability were unavailable, would at least one primary audience be unable to reach the outcome it uses the application for?
  - **Audience test**: does the capability serve at least one audience ranked `primary` in the audience artifact [R2]?
- B2. The removal test **MUST** be answered for the capability's *outcome*, not its current implementation: an available workaround outside the application doesn't turn a "yes" into a "no"; it's recorded as context for the later criticality assessment
- B3. When the audience artifact is missing or carries no ranking, the audience test **MUST** be recorded as `not answerable` together with the baseline used (A4), the removal test **MUST** be answered against that same baseline, and the classification **MUST** be marked `proposed` until an operator settles it

### C. Classification

- C1. Every capability **MUST** receive exactly one class:
  - `core`: all three tests are answered "yes"
  - `enabling`: the capability isn't `core`, but at least one `core` capability can't be used without it
  - `supporting`: everything else
- C2. Every `enabling` capability **MUST** list the `core` capabilities it gates. An `enabling` capability that gates none is a classification defect
- C3. The method **MUST** check each `core` capability for capabilities it can't run without and classify those as `enabling` when they aren't `core` themselves, so the dependency closure of the core set is complete
- C4. When more than half of the inventoried capabilities end up `core`, the method **SHOULD** re-apply the removal test to each of them with the operator before the result is written. The share is a prompt for a second look, not a limit
- C5. Every `supporting` capability **MUST** stay listed with the test it failed, so an exclusion is as auditable as an inclusion

### D. Human decision

- D1. Classification is a judgement. Tooling **MAY** propose answers and classes; a class **MUST NOT** be recorded as `confirmed` without an explicit operator decision
- D2. Every capability **MUST** carry the status `confirmed` or `proposed`, mirroring the `confirmed` / `assumed` distinction of [R3]
- D3. A consumer of the artifact **MUST** be able to tell `proposed` entries apart from `confirmed` ones without reading the rationale

### E. The output artifact

- E1. The result **MUST** be written to `project/core-functions/<slug>.md`, pluralised like `project/requirements/` so several scopes coexist
- E2. The header **MUST** name the scope, the date, the result of the precondition check (P4), the sources consumed (A3), and every baseline substitution (A4)
- E3. Each capability entry **MUST** carry: `id`, `name`, a one-sentence `description`, the `audiences` served, the `class`, the three test answers with their reasons, the `traces` to the mission, goal, or requirement statements that support the purpose test, the `status`, and for `enabling` entries the `gates` list
- E4. The artifact **MUST** be human-readable Markdown that lists the `core` capabilities first, then `enabling`, then `supporting`
- E5. Every audience named in an entry **MUST** resolve to an audience in the consumed audience artifact, and every trace **MUST** resolve to an existing statement; a reference that resolves to nothing is a defect. When no audience artifact was consumed, the entry names the baseline audiences and marks them as not resolvable instead
- E6. An artifact produced by a re-run (§F) **MUST** also carry the list of changes with their reasons and the list of retired identifiers

### F. Re-identification

- F1. The method **MUST** be re-runnable against an existing artifact, and a re-run **MUST** report which capabilities were added, removed, or reclassified, instead of silently replacing the previous result
- F2. A reclassification **MUST** record the reason: a changed source statement, a changed audience ranking, or an operator decision
- F3. Identifiers **MUST** remain stable across runs; a removed capability's identifier **MUST NOT** be reused

### G. Consumers

- G1. The criticality assessment of `spec/project/business-criticality-assessment/` **MUST** take its set of functions from this artifact instead of deriving its own, and **MUST** treat `proposed` entries as unsettled
- G2. Other capabilities, such as risk-based test selection per `spec/project/test-cycle-case-determination/` [R5], **MAY** consume the classification as an input. This spec changes none of them

### H. Portfolio scope and inheritance

- H1. This spec carries `Portfolio-Scope: portfolio` and **MUST** remain inheritable by reference per `spec/project/portfolio-inherited-spec-layer/` [R9]: a consumer repository declares `inherits:` at a pinned hub `ref` and identifies its own application's core functions against this contract, never copying the spec text
- H2. The normative content **MUST** stay application-agnostic: it prescribes the tests, the classes, and the artifact contract, never a fixed list of capabilities or audiences

## Acceptance Criteria

- [ ] `spec/project/core-function-identification/` exists with `en.md` (canonical) and `de.md` (translation), carries `Portfolio-Scope: portfolio`, and is listed in `spec/README.md`
- [ ] The unit is the business-facing capability of [R1]; code artifacts are barred; an existing inventory and its identifiers are reused (A1, A2)
- [ ] The three tests (purpose, removal, audience) are stated, each answer is recorded with a reason, and usage frequency, code size, and effort are barred as criteria (A5, B1)
- [ ] The three classes `core`, `enabling`, `supporting` are defined with a decision rule, `enabling` entries list what they gate, and `supporting` entries stay listed with the failed test (C1, C2, C5)
- [ ] Without any purpose source the method stops and writes no artifact, and a purpose inferred from code or conversation doesn't count (P1, P2)
- [ ] An unmet soft precondition lets the run continue, leaves the dependent entries `proposed`, and the check result is recorded per precondition (P3, P4)
- [ ] Beyond P1, a missing source warns and records a baseline without blocking; an unanswerable audience test leaves the entry `proposed` (A4, B3)
- [ ] No class is `confirmed` without an operator decision, and `proposed` is distinguishable from `confirmed` (D1–D3)
- [ ] The artifact path, header, and per-entry fields are specified, and unresolved audience or trace references count as defects, and a re-run's artifact carries its changes and retired identifiers (E1–E6)
- [ ] A re-run reports added, removed, and reclassified capabilities with reasons, and identifiers stay stable (F1–F3)
- [ ] Criticality grading, prioritisation, maturity grading, and gating are stated as out of scope
- [ ] The spec is application-agnostic and inheritable by reference per [R9] (H1, H2)
- [ ] EN and DE versions are structurally identical (same headings, requirement count, and acceptance-criteria count)

## References

- Sources retrieved 2026-12-10.
- [R1] `spec/project/capability-maturity-assessment/`: owns the capability unit and the top-down inventory rules
- [R2] `spec/project/audience-identification/`: produces the audience list and its primary / secondary / peripheral ranking
- [R3] `spec/project/requirements-elicitation/`: produces `project/requirements/<slug>.md` and the `confirmed` / `assumed` tagging
- [R4] `spec/project/mission/`: owns `project/mission.md`; `project/goals.md` is defined by its sibling `spec/project/roadmap/`
- [R5] `spec/project/test-cycle-case-determination/`: requires risk-based case selection by likelihood × impact
- [R9] `spec/project/portfolio-inherited-spec-layer/`: defines how a consumer repository inherits this spec by reference
- [R6] ITIL, vital business function. The official ITIL text wasn't reachable; the entry rests on a mirrored copy of the ITIL V3 glossary and one secondary article
  - ITIL V3 Glossary, mirrored by the University of Utah; its business-impact-analysis entry describes the analysis as identifying vital business functions and their dependencies (Secondary): <https://it.utah.edu/_resources/documents/itil/ITILV3_Glossary.pdf>
  - `Advisera`, "Vital Business Function according to ITIL principles," quoting the definition and noting that it leaves "critical" undefined (Secondary): <https://advisera.com/20000academy/?p=4476>
- [R7] Google SRE, critical user journey
  - Google SRE, "Product-Focused Reliability for SRE," modelling a journey as a user goal with a set of tasks or steps (Primary): <https://sre.google/resources/practices-and-processes/product-focused-reliability-for-sre/>
  - Google Cloud Blog, "A practical guide to setting SLOs," describing a critical user journey as a set of interactions a user has with a service to achieve an end result (Primary): <https://cloud.google.com/blog/products/management-tools/practical-guide-to-setting-slos>
- [R8] ISO/TS 22317:2021, guidelines for business impact analysis. The normative text sits behind a paywall; the entry rests on ISO's catalogue page and the published table of contents, whose clause 5.5 is "Determine the prioritized activities"
  - ISO catalogue entry (Primary): <https://www.iso.org/standard/79000.html>
  - ANSI preview of ISO/TS 22317:2021 with the table of contents (Primary): <https://webstore.ansi.org/preview-pages/ISO/preview_ISO+TS+22317-2021.pdf>

## Open Questions

- **Scanner.** The interactive part is decided: the `core-function-identify` skill in `nolte-engineering` (next to its consumers) owns the tests, the operator confirmation, and the write, and reads the planning artifacts itself. Whether it needs a read-only scanner for the application's user-facing surface stays open until the skill has been applied to real applications
- **Shared inventory.** A2 lets this method and the maturity assessment each create the capability inventory. Whether the inventory should become an artifact of its own that both consume is open; [R1] lists the same question
- **Granularity.** How coarse a capability is ("order management" versus "cancel an order") changes what passes the removal test. [R1] leaves granularity to the project, and this spec inherits that gap
- **Core-share prompt.** The one-half share in C4 is an engineering choice without a literature basis; whether it should be project-configurable is open until the method has been applied to real applications
