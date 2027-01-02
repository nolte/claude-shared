# Business Criticality Assessment

Status: draft
Portfolio-Scope: portfolio

## Context

A team treats all requirements alike until something forces a choice: which cases to test first, whether a coverage gap may ship, which defect to fix tonight. Without a shared rating, each of those choices is made separately, by whoever is in the room, on a different idea of what matters. The same requirement is "must not break" in release planning and "nice to have" in test planning. What's missing is **one assessment of how much it costs when a business requirement isn't met**, made once, written down, and read by every sub-process that has to scale its effort.

This spec defines that assessment. It governs how each business requirement is **rated** on three impact dimensions, how a **criticality level** is derived from the ratings by a fixed rule, how the levels **roll up** to the capabilities the requirements belong to, where the result is **recorded** (`project/criticality/<slug>.md`), and, as its second half, **what happens to a rating afterwards**: which sub-processes read it and what each one does differently per level (§G).

The construction follows three established practices. Risk-based testing treats the level of a risk as a function of likelihood and impact and uses it to set the intensity of testing [R9]. Failure mode and effects analysis rates the severity of an effect separately from how often its cause occurs, and weights severity highest when deciding where to act [R10]. Avionics software assurance derives a level from the severity of the failure condition and scales the number of verification objectives with that level [R11]. All three keep **impact** apart from **likelihood**, and all three let the level change the rigour of later work. This spec rates impact only. The external sources were retrieved on 2026-12-10; §References records what was and wasn't reachable.

Boundaries: which functions the application exists for is decided by `spec/project/core-function-identification/` [R1], and this spec consumes that result. Requirements come from `spec/project/requirements-elicitation/` [R2]. Likelihood, and with it the full risk of a change or a test case, stays with the consumer that needs it, first of all `spec/project/test-cycle-case-determination/` [R3]. Build maturity is graded by `spec/project/capability-maturity-assessment/` [R4]. The pass/fail merge decision stays with `spec/project/quality-gate/` [R5].

Readers: teams that need one agreed rating per requirement; the authors of the future assessment skill; the maintainers of the consumer specs named in §G, who wire the effects into their own processes; reviewers checking a criticality artifact.

## Goals

- Every business requirement carries **one criticality level**, derived from recorded ratings by a fixed rule, so the same requirement is weighted the same way in every sub-process
- The level expresses **impact only**: what it costs when the requirement isn't met. Likelihood stays with the consumers
- A reader can see **what follows from a level**: every sub-process affected is named, together with what it does differently and who owns it
- The assessment **builds on the core functions** instead of re-deciding them, and flags a rating that contradicts them
- Harm that has nothing to do with the application's purpose (legal, financial, data loss) is rated **on its own dimension**, so a requirement on a minor function can still be critical
- The rating is a **human decision**: tooling proposes, the operator confirms
- A changed rating is **traceable**: a re-assessment shows which levels moved, why, and which sub-processes are affected by the move

## Non-Goals

- **Identifying core functions.** Owned by [R1]; this spec takes the capability classes as given
- **Estimating likelihood or computing risk.** How likely a failure is depends on the change, the code, and the history; consumers such as [R3] combine their own likelihood with the level defined here
- **Prioritising work.** The level is an input to ordering in `spec/project/roadmap/` and `spec/project/sprint/`; it isn't the order itself
- **Changing the quality gate.** The gate stays binary [R5]; no level loosens or tightens it (G8)
- **Grading build maturity.** How well a capability is built is owned by [R4]; this spec supplies the target it's measured against (G3)
- **Rewriting the consumer specs.** §G states the effects as this spec's side of the contract; adopting them is a change to each consumer spec, made there

## Requirements

### P. Preconditions

- P1. **Hard preconditions.** Before any requirement is rated, a core-function artifact `project/core-functions/<slug>.md` [R1] **MUST** exist, and at least one requirement artifact under `project/requirements/` [R2] **MUST** exist. When either is missing, the method **MUST** stop, **MUST NOT** write an artifact, and **MUST** name the capability that produces the missing input (`core-function-identify`, `requirements-elicit`)
- P2. **Soft preconditions.** The method **SHOULD** find core-function entries with the status `confirmed` and requirements tagged `confirmed`. A rating that rests on a `proposed` entry or an `assumed` requirement **MUST** stay `proposed` until an operator settles it for that requirement
- P3. The method **MUST** check all preconditions before the first rating and **MUST** record for each one whether it was met

### A. Unit and mapping

- A1. The unit of assessment **MUST** be the single **business requirement**: one entry of a requirement artifact [R2], functional or non-functional. Code artifacts, tickets, and test cases **MUST NOT** be rated
- A2. Every requirement **MUST** be mapped to the capabilities it belongs to, using the identifiers of the core-function artifact. A requirement that constrains several capabilities without belonging to one (a security or data-protection rule, for example) **MUST** be marked `cross-cutting` and list the capabilities it constrains
- A3. A requirement that maps to no capability and isn't `cross-cutting` is a defect in one of the two inputs. The method **MUST** report it and **MUST NOT** rate it

### B. The three impact dimensions

- B1. Every requirement **MUST** be rated on exactly these three dimensions, each with a one-sentence reason. The question is always the same: what happens in production when this requirement isn't met?
  - **Outcome**: what happens to the outcome an audience uses the application for? `blocking` (a primary audience can't reach it), `degrading` (it's reached, but slower, partially, or with extra effort), `cosmetic` (it's reached unimpaired)
  - **Harm**: what damage arises beyond the lost outcome? `severe` (a legal or regulatory breach, financial loss, harm to a person, or loss or disclosure of data that can't be undone), `limited` (damage that can be fully repaired), `none`
  - **Workaround**: how can the audience reach the outcome anyway? `none`, `costly`, `easy`
- B2. Usage frequency, implementation effort, and the likelihood of a failure **MUST NOT** enter any of the three ratings
- B3. Outcome `blocking` **MUST** only be recorded for a requirement mapped to at least one `core` or `enabling` capability. When the operator rates a requirement `blocking` that maps only to `supporting` capabilities, the two artifacts contradict each other: the method **MUST** record the contradiction, keep the rating `proposed`, and **SHOULD** recommend revisiting the core functions
- B4. Where the workaround was already noted in the core-function artifact, the method **SHOULD** start from that note instead of asking again

### C. Deriving the level

- C1. Every requirement **MUST** receive exactly one of four levels, derived from its ratings by the first rule that matches:
  1. `vital`: harm is `severe`, or outcome is `blocking` and workaround is `none`
  2. `high`: outcome is `blocking`
  3. `moderate`: outcome is `degrading`, or harm is `limited`
  4. `low`: everything else
- C2. The level **MUST** follow from the recorded ratings. An operator who disagrees with a level changes a rating and its reason; a level that contradicts its ratings is a defect
- C3. Ratings **MUST NOT** be averaged or offset against each other; the rule in C1 lets the worst consequence decide
- C4. The level names are a vocabulary of their own. They **MUST NOT** be mapped onto the finding severities of `spec/claude/review-plan/` (Critical / Warning / Suggestion / Info), which grade review findings, not requirements
- C5. Every capability **MUST** receive a **roll-up level**: the highest level among the requirements mapped to it, `cross-cutting` ones included

### D. Human decision

- D1. Rating is a judgement. Tooling **MAY** propose ratings; a rating **MUST NOT** be recorded as `confirmed` without an explicit operator decision
- D2. Every requirement **MUST** carry the status `confirmed` or `proposed`, and a consumer **MUST** be able to tell them apart without reading the reasons
- D3. A consumer **MUST** treat a `proposed` level as unsettled: it **MAY** apply the stricter treatment, and **MUST NOT** use a `proposed` level to justify a weaker one

### E. The output artifact

- E1. The result **MUST** be written to `project/criticality/<slug>.md`, using the slug of the core-function artifact it consumes
- E2. The header **MUST** name the scope, the date, the consumed core-function artifact and requirement artifacts, and the result of the precondition check (P3)
- E3. Each requirement entry **MUST** carry: the requirement's identifier and a reference to its statement, the mapped capabilities or the `cross-cutting` mark, the three ratings with their reasons, the derived `level`, and the `status`
- E4. The artifact **MUST** contain a capability table with each capability's class [R1] and roll-up level (C5)
- E5. The artifact **MUST** contain a section that states, per level present in the result, which effects of §G apply, so a reader sees what follows from the ratings without opening this spec
- E6. The artifact **MUST** be human-readable Markdown ordered from `vital` to `low`

### F. What happens to a rating over time

- F1. A rating **MUST** be re-assessed when its requirement changes, when a capability it maps to is reclassified in the core-function artifact, or when the operator asks for it. A production incident that shows a rating was too low **SHOULD** also trigger a re-assessment
- F2. A re-run **MUST** report which requirements were added or removed and which levels moved, each with the changed rating and its reason, instead of silently replacing the previous result
- F3. For every level that moved, the re-run **MUST** name the effects of §G that now apply or no longer apply, so the owner of each affected sub-process learns of the change from the report
- F4. A level **MUST NOT** be lowered by tooling alone. Lowering requires an operator decision with a recorded reason, and the entry stays at the higher level until that decision is made
- F5. The artifact **MUST** keep the list of level changes with their dates and reasons

### G. Effects on sub-processes

- G0. The effects below are this spec's side of the contract: what each sub-process does with a level once it reads the criticality artifact. An effect binds a sub-process from the moment its own spec references this one. As of 2026-12-10 no consumer spec does: `grep -rl business-criticality-assessment spec/` returns only this spec's own files, the core-function spec, and the index `spec/README.md`. Until a consumer is wired, its effect is applied by the operator from the artifact's section E5. Where no criticality artifact exists, every sub-process behaves as before
- G1. **Requirements elicitation** [R2]. A requirement at `vital` or `high` still tagged `assumed` **MUST** be listed as an open item in the artifact, and **SHOULD** be confirmed by teach-back before work on it starts. At `moderate` and `low` an `assumed` tag has no consequence here
- G2. **Test-case determination** [R3]. The level **MUST** be used as the *impact* factor of risk-based selection; the consumer supplies the likelihood. Cases for `vital` requirements are determined first and **SHOULD** include failure and boundary cases; `low` requirements **MAY** be left at the happy path
- G3. **Test tiers and build maturity** [R4], [R6]. A capability's roll-up level sets its **target tier** in the maturity assessment: `vital` targets Gold, `high` Silver, `moderate` Bronze, `low` none. A capability below its target **SHOULD** be reported as a gap. The mapping is a default a project **MAY** change, as long as a higher level never gets a lower target
- G4. **Release regression scope** [R7]. A missing verifying test for an impacted area that contains a `vital` or `high` requirement **MUST** be surfaced as a release blocker, not as an accepted risk. For `moderate` and `low` the consumer's own choice between blocker and explicit risk stands. Residual-risk notes **SHOULD** be ordered by level. The level never adds an area that the change-set doesn't impact
- G5. **Code review** (`spec/project/source-code-review/`). A change that touches the code of a `vital` capability **SHOULD** receive human review in addition to automated review, and findings on `vital` and `high` capabilities **SHOULD** be listed first. The finding severities themselves don't change (C4)
- G6. **Planning** (`spec/project/roadmap/`, `spec/project/sprint/`, `spec/project/issue-orchestration/`). The level is an input to ordering: a defect against a `vital` requirement, and a maturity gap (G3) on a `vital` capability, **SHOULD** be raised for planning ahead of lower levels. The level **MUST NOT** be read as the priority itself; value, cost, and dependencies stay planning inputs
- G7. **Observability and error tracking** (`spec/project/monitoring-observability/`, `spec/project/error-tracking/`). Every `vital` capability **SHOULD** have a service-level objective and an alert of its own, and the triage service level for errors **SHOULD** be shortest for `vital` and **MAY** be relaxed step by step down to `low`
- G8. **Quality gate** [R5]. Unaffected. A level **MUST NOT** excuse a failing gate, and **MUST NOT** add a gate condition

### H. Portfolio scope and inheritance

- H1. This spec carries `Portfolio-Scope: portfolio` and **MUST** remain inheritable by reference per `spec/project/portfolio-inherited-spec-layer/` [R8]: a consumer repository declares `inherits:` at a pinned hub `ref` and assesses its own application's requirements against this contract, never copying the spec text
- H2. The normative content **MUST** stay application-agnostic: it prescribes the dimensions, the derivation rule, the artifact contract, and the effects, never a fixed list of requirements or levels for a particular application

## Acceptance Criteria

- [ ] `spec/project/business-criticality-assessment/` exists with `en.md` (canonical) and `de.md` (translation), carries `Portfolio-Scope: portfolio`, and is listed in `spec/README.md`
- [ ] Without a core-function artifact or without a requirement artifact the method stops and writes nothing; ratings resting on `proposed` or `assumed` inputs stay `proposed` (P1–P3)
- [ ] The unit is the single business requirement, each mapped to capabilities or marked `cross-cutting`; an unmapped requirement is reported, not rated (A1–A3)
- [ ] The three dimensions (outcome, harm, workaround) and their values are defined, each rating carries a reason, and frequency, effort, and likelihood are barred (B1, B2)
- [ ] A `blocking` rating on a requirement that maps only to `supporting` capabilities is recorded as a contradiction and stays `proposed` (B3)
- [ ] The four levels are derived by an ordered first-match rule, without averaging, and are kept apart from the review-finding severities (C1–C4)
- [ ] Every capability receives the highest level of its requirements as roll-up (C5)
- [ ] No rating is `confirmed` without an operator decision, and a `proposed` level never justifies weaker treatment (D1–D3)
- [ ] The artifact path, header, per-requirement fields, capability table, and the per-level effects section are specified (E1–E6)
- [ ] Re-assessment triggers are named; a re-run reports moved levels with the effects that change; lowering a level needs an operator decision (F1–F5)
- [ ] Each affected sub-process is named with its owning spec and its per-level effect, the binding rule is stated, and the quality gate is declared unaffected (G0–G8)
- [ ] The spec is application-agnostic and inheritable by reference (H1, H2)
- [ ] EN and DE versions are structurally identical (same headings, requirement count, and acceptance-criteria count)

## References

- Sources retrieved 2026-12-10.
- [R1] `spec/project/core-function-identification/`: produces `project/core-functions/<slug>.md` with the capability classes this spec consumes
- [R2] `spec/project/requirements-elicitation/`: produces the requirement artifacts and the `confirmed` / `assumed` tagging
- [R3] `spec/project/test-cycle-case-determination/`: owns risk-based case selection by likelihood × impact
- [R4] `spec/project/capability-maturity-assessment/`: owns the Bronze / Silver / Gold tiers
- [R5] `spec/project/quality-gate/`: owns the binary merge gate
- [R6] `spec/project/test-pyramid-foundation/`: owns the test tier taxonomy
- [R7] `spec/project/release-regression-scope/`: owns the release regression scope and its coverage-gap rule
- [R8] `spec/project/portfolio-inherited-spec-layer/`: defines how a consumer repository inherits this spec by reference
- [R9] ISTQB, risk level and risk-based testing. The official glossary wasn't retrieved; the entry rests on secondary copies of its definitions
  - Software Test Pilot, ISTQB glossary entry "risk level": the importance of a risk as defined by its characteristics, such as likelihood and impact (Secondary): <https://softwaretestpilot.com/istqb/glossary/risk-level>
  - `imbus`, ISTQB glossary entry "product risk" (Secondary): <https://www.imbus.de/en/glossar/term/product-risk>
- [R10] AIAG & VDA FMEA Handbook, 1st edition 2019. The handbook sits behind a paywall; the entry rests on secondary descriptions of its separate severity, occurrence, and detection ratings and of the action priority that weights severity highest
  - IBM, overview article on FMEA (Secondary): <https://www.ibm.com/think/topics/fmea>
  - `Umbrex`, "AIAG & VDA Seven-Step FMEA," noting that action priority sets the urgency of action and isn't a release decision (Secondary): <https://umbrex.com/resources/frameworks/automotive-mobility-frameworks/aiag-vda-seven-step-fmea/>
- [R11] RTCA DO-178C, software levels A to E. The standard sits behind a paywall; the entry rests on secondary tables that map the levels to failure-condition severities (catastrophic, hazardous, major, minor, no effect) and give 71, 69, 62, 26, and 0 objectives
  - `Ansys`, overview article on DO-178C (Secondary): <https://www.ansys.com/simulation-topics/what-is-do-178c>
  - Overview article with the objective counts per level (Secondary): <https://en.wikipedia.org/wiki/DO-178C>

## Open Questions

- **Wiring the consumers.** §G states the effects, and G0 records that no consumer spec references this one yet. Each of the specs named in G1 to G7 needs its own change to adopt its effect; which of them are wired first is undecided
- **Tooling shape.** A likely shape is an interactive skill (working name `criticality-assess`) in `nolte-engineering`, next to `core-function-identify`. Whether it needs a read-only helper to map requirements to capabilities is open until the skill is authored
- **Four levels.** Four levels and their names are an engineering choice. Whether a project may reduce them to three is open until the method has been applied to real applications
- **Harm thresholds.** What counts as `severe` financial loss differs by organisation. The spec names the categories and leaves the amounts to the operator; whether projects should record their own thresholds in the artifact header is open
- **Who rates.** The spec requires an operator decision and doesn't say which role makes it. For requirements with `severe` harm a product or compliance owner may be the right rater; this is open
