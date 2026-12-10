---
name: core-function-identify
description: Identifies an application's core functions per spec/project/core-function-identification/, writing project/core-functions/<slug>.md. `identify` checks preconditions (stops without a written mission, goals, or requirements), reuses or builds the capability inventory, applies the purpose, removal, and audience tests, and classifies each capability core, enabling, or supporting with operator confirmation; `revisit` reports additions, removals, and reclassifications. Never grades criticality (nothing ships for that yet), prioritises, or gates. Invoke for "identify the core functions of this app", "which functions is this application for", "what are our core functions / critical user journeys", "define the core functionality before we assess criticality", "revisit the core functions after the goals changed"; also handles equivalent German-language requests. Don't use for maturity grading (maturity-assess), KPIs (kpi-derive), requirements (requirements-elicit), audiences (audience-identify). Supports resume.
tags: [requirements]
phase: plan
summary: "Names the functions an application exists for: tests each capability (purpose, removal, audience), classifies it core/enabling/supporting, and writes project/core-functions/<slug>.md."
summary_de: "Benennt die Funktionen, für die eine Anwendung da ist: prüft jede Capability (Zweck, Wegfall, Zielgruppe), stuft sie als core/enabling/supporting ein, schreibt project/core-functions/<slug>.md."
use_when:
  - "you want a written, agreed answer to which functions your application exists for"
  - "you want to settle the core functions or critical user journeys before anyone assesses criticality"
  - "you want to re-check the core functions after the mission, goals, requirements, or audience ranking changed"
dont_use_when:
  - situation: "You want to grade how completely, well, and verifiably each function is built"
    alternative: maturity-assess
  - situation: "You want to define the application's business KPIs"
    alternative: kpi-derive
  - situation: "You have no written purpose yet and need the requirements elicited"
    alternative: requirements-elicit
  - situation: "You want to enumerate and rank the application's audiences"
    alternative: audience-identify
see_also:
  - maturity-assess
  - kpi-derive
  - requirements-elicit
  - audience-identify
  - mission-define
examples:
  - prompt: "Identify the core functions of this app before we assess criticality."
    outcome: "Checks the preconditions, tests each capability with the operator, and writes project/core-functions/<slug>.md listing core, then enabling, then supporting."
  - prompt: "Revisit the core functions, the goals changed."
    outcome: "Re-runs the tests against the existing artifact and reports added, removed, and reclassified capabilities with reasons before rewriting it."
resumable: true
---

# Core Function Identify

Name the functions an application **exists for**. Each business-facing capability is put to three fixed tests (purpose, removal, audience), classified `core`, `enabling`, or `supporting`, confirmed by the operator, and recorded with its reasons in `project/core-functions/<slug>.md`, so later work consumes one shared answer instead of re-deciding it.

Implements `spec/project/core-function-identification/`. The spec owns the tests, the classes, and the artifact contract; this skill binds its lettered requirements (P, A–F) to an on-disk procedure and owns the dialogue, the operator confirmation, and the write. Requirement letters below point into that spec; read the requirement there when its wording matters.

## German trigger phrases

This skill also triggers on equivalent German-language requests, including:

- "die Kernfunktionen dieser Anwendung identifizieren"
- "wofür ist diese Anwendung da?" / "was sind unsere Kernfunktionen?"
- "die Kernfunktionalität festlegen, bevor wir die Kritikalität bewerten"
- "die Kernfunktionen nach der Zieländerung überprüfen" (→ `revisit`)

## User-language policy

Detect the user's language from their message and conduct the dialogue in it; every classification is a judgement made with the operator. The written artifact uses the surrounding repository's primary language (English by default; follow the precedent of the existing `project/` docs). The field keys (`id`, `name`, `description`, `audiences`, `class`, `purpose-test`, `removal-test`, `audience-test`, `traces`, `status`, `gates`) and the values `core | enabling | supporting`, `confirmed | proposed`, `yes | no | not answerable` stay verbatim.

## The hard boundary (load-bearing)

This skill **identifies and stops**. It yields a three-way classification, never a scale: no criticality level, impact class, likelihood, ranking among the core functions, priority, or merge/release gate (spec §Non-Goals). Criticality grading is the next step, defined by `spec/project/business-criticality-assessment/`; no skill ships for it yet, so say that instead of improvising a grade or naming a tool. Prioritisation belongs to the roadmap and sprint planning skills, build-maturity grading to `maturity-assess`.

## Inputs

- **Application scope** and a `<slug>` for the artifact. Default: the slug of an existing `project/maturity/<slug>.md`, else of the requirement artifact.
- **Operation**: `identify` (default) or `revisit`. When `project/core-functions/<slug>.md` already exists, `identify` switches to `revisit`; it never overwrites a previous result (F1).
- **Purpose sources** (P1): `project/mission.md`, `project/goals.md`, `project/requirements/*.md`.
- **Audience artifact** (P3a): `AUDIENCES.md` or the project's ratified alternative, with its primary / secondary / peripheral ranking.
- **Capability inventory** (A2): `project/maturity/<slug>.md` when present.

The skill reads these artifacts itself; it dispatches no scanner.

## Operations

### `identify` (default)

1. **Check the preconditions before anything else (P4).** Record one result line per precondition; they go into the artifact header.
   - **P1, hard gate.** Look for the three purpose sources. When **none** exists: stop, write nothing (no artifact, no checkpoint), and name what produces a purpose source: `requirements-elicit`, or `mission-define` from the `nolte-planning` plugin, if installed. A purpose taken from source code, a README, or the conversation does not satisfy the gate (P2), including one the operator offers on the spot; it has to become a written artifact first.
   - **P3a, soft gate.** Is there an audience artifact that ranks its audiences? If it is missing or unranked, warn, recommend `audience-identify`, and continue.
   - **P3b, soft gate.** Does each requirement artifact's recorded `U_gate` meet the `τ_high` threshold stated in that artifact? If not, warn, recommend `requirements-elicit`, and continue.
   - **Other missing sources (A4).** A missing mission, goals file, or requirement artifact (while another purpose source exists) warns, recommends its producer, and is recorded with the baseline used instead.
2. **Reuse or build the inventory (A1, A2).** When `project/maturity/<slug>.md` exists, take its capabilities and `C<n>` identifiers unchanged. Otherwise inventory top-down by `spec/project/capability-maturity-assessment/` §"The capability inventory": user-meaningful functions a named audience recognises, each traceable to a requirement, drawn from requirements, features, and the user-facing surface, numbered `C1`, `C2`, … so a later maturity assessment adopts them. Confirm the inventory with the operator before testing.
3. **Put every capability to the three tests (B1).** Record each answer (`yes` / `no`) with a **one-sentence reason**, and for the purpose test the `traces` it rests on.
   - **Purpose test**: does it ladder directly to a mission, goal, or requirement statement about what the application is for?
   - **Removal test**: without it, could at least one primary audience no longer reach the outcome it uses the application for? Answer for the *outcome*: a workaround outside the application keeps the answer `yes` and is noted as context (B2).
   - **Audience test**: does it serve at least one audience ranked `primary`? With no ranked audience artifact, record `not answerable` plus the baseline used (B3).
4. **Classify (C1).** `core`: all three tests `yes`. `enabling`: not `core`, and at least one `core` capability can't be used without it. `supporting`: everything else, listed with the test it failed (C5).
5. **Close the dependency set (C2, C3).** For each `core` capability ask what it can't run without (sign-in, persistence, …). Add any such capability the inventory lacks, classify it `enabling` when it isn't `core` itself, and give every `enabling` entry its `gates` list. An `enabling` entry gating nothing is a defect: reclassify it.
6. **Re-challenge an oversized core set (C4).** When more than half of the inventoried capabilities are `core`, walk the removal test again with the operator for each of them before writing. The share is a prompt for a second look, not a cap; a set that survives the second look stands.
7. **Confirm each entry with the operator (D1, D2).** Present every entry (class, three answers, reasons) and ask for an explicit decision: confirm, change, or leave open. A confirmed entry gets `status: confirmed`; everything else stays `proposed`. An operator who disagrees changes a **test answer** with a reason, and the class follows from step 4, so the recorded answers and the class never contradict each other. Entries that depend on an unmet soft precondition stay `proposed` (P3, B3) unless the operator settles that specific point for that entry: the audience test without a ranking, or a purpose test that traces only to `assumed` requirements or to an artifact below the threshold. A blanket "confirm all" doesn't settle them.
8. **Resolve references, then write (E1–E6).** Every audience named must resolve to an audience in the consumed audience artifact and every trace to an existing statement; fix or drop what resolves to nothing. Write `project/core-functions/<slug>.md` in the shape below, `core` first, then `enabling`, then `supporting`, and confirm the path back.

### `revisit`

Re-run against an existing `project/core-functions/<slug>.md` (F1–F3); with no artifact present, run `identify` instead.

1. Repeat steps 1–6 of `identify`, starting from the artifact's entries and identifiers. A new capability gets the next number never used before; a removed capability's identifier is retired, never reassigned (F3).
2. Report the diff before changing anything: capabilities **added**, **removed**, and **reclassified**, each with its reason. A reclassification names one of three causes (F2): a changed source statement, a changed audience ranking, or an operator decision. Mention entries that only moved between `proposed` and `confirmed` separately.
3. The operator accepts or rejects each diff item; an accepted reclassification is `confirmed`, an undecided one `proposed`.
4. Rewrite the artifact with a new date, the accepted changes under `## Changes`, and removed capabilities under `## Retired identifiers` (E6).

## Artifact shape

`project/core-functions/<slug>.md`:

```text
# Core Functions — <application / scope>

## Identification context
- scope: <application / module>   ·   date: <YYYY-MM-DD>
- preconditions:
  - P1 purpose source: met — <paths found>
  - P3a ranked audience artifact: <met | unmet — what is missing>
  - P3b requirement understanding gate: <met | unmet — artifact, U_gate vs τ_high>
- sources consumed: <mission · goals · requirement artifacts · audience artifact · inventory>
- baseline substitutions: <missing source → baseline used instead>   (or: none)

## Core
### C1 — <name>   [confirmed | proposed]
- description: <one sentence>
- audiences: <audience id(s) from the consumed audience artifact>
- class: core   ·   status: <confirmed | proposed>
- purpose-test: yes — <one-sentence reason>
- removal-test: yes — <one-sentence reason>
- audience-test: yes — <one-sentence reason>
- traces: <path + statement id or heading, one per supporting statement>
- context: <optional: workaround outside the application, usage or size notes>

## Enabling
### C7 — <name>   [confirmed | proposed]
- … same fields; at least one test carries `no` and its reason
- gates: C1, C3

## Supporting
### C5 — <name>   [confirmed | proposed]
- … same fields; the failed test carries `no` and its reason

## Changes            (revisit only)
- <date> · C5 reclassified supporting → core — <changed source statement | changed audience ranking | operator decision>: <detail>

## Retired identifiers   (revisit only)
- C4 — <name>, removed <date>: <reason>
```

The status sits in the entry heading as well as in the field list so a consumer can tell `proposed` from `confirmed` without reading the rationale (D3).

Per `spec/claude/claim-provenance/` §B, the header's precondition results and every `traces` entry are load-bearing claims about the working copy. Establish each by opening the file and cite the path plus the statement identifier or heading a reader can open; never write a trace or a "met" from memory of the conversation.

## Gotchas

- **A capability is not a code artifact, and frequency is not a criterion (A1, A5).** Modules, endpoints, usage counts, code size, and effort never decide a class. A rarely used function can be the reason the application exists. Such figures may appear under `context` only.
- **`enabling` is not "less important".** Sign-in or persistence fail the purpose test because no audience comes for them, yet a core function is dead without them. Leaving them out breaks the dependency closure (C3); promoting them to `core` blurs what the application is for.
- **A dependency that passes the purpose test.** A capability a `core` function can't run without is `enabling` whenever it isn't `core` itself (C1, C3), even when it passes the purpose test and fails only the removal or audience test. Record the failed test in its reason.
- **No audience artifact means no resolvable audiences.** Record `audiences` as not resolvable together with the baseline names used (for example the roles a requirement artifact names); don't invent audience identifiers (E5), and answer the removal test against that same baseline (B3).
- **Don't re-cut an inherited inventory.** Granularity changes what passes the removal test. When the identifiers come from `project/maturity/<slug>.md`, splitting or merging capabilities here detaches the two artifacts; raise it with the operator and change the inventory at its source.
- **The hard gate is deliberate.** The sibling skills `maturity-assess` and `kpi-derive` only ever warn. This one stops without a purpose source, because the purpose test would have nothing to ladder to.

## Resumability

Per `spec/claude/resumable-work/`, this skill is `resumable: true`. State is persisted to `.resume/core-function-identify/<run-id>.yml` after every operator decision and at each named phase boundary (preconditions, inventory, tests, classification, confirmation, write), carrying the precondition results, the inventory, and each entry's answers, class, and status, so an interrupted run resumes without re-asking confirmed entries. On re-invocation, scan that directory for files with `status: in_progress` whose `inputs:` snapshot (the `<slug>`, scope, and operation) matches the current invocation; if one matches, prompt `Resume run <run_id> from phase <phase> (last checkpoint <last_checkpoint_at>)? [resume / start-new / discard]`. The state-file envelope and fail-closed semantics on schema or YAML errors are load-bearing in the spec; don't duplicate those rules here.

## Hard rules

- **Never** test a capability, write an artifact, or write a checkpoint when no purpose source exists (P1), and never accept a purpose inferred from code, a README, or the conversation in its place (P2).
- **Never** record `status: confirmed` without an explicit operator decision on that entry (D1).
- **Never** grade criticality, rank or prioritise the core functions, or turn the artifact into a gate.
- **Never** classify code artifacts, and never use usage frequency, code size, or implementation effort as a criterion (A1, A5).
- **Never** invent or re-derive audiences, requirements, or a mission; consume the artifacts, warn on a missing one, and record the baseline (A3, A4).
- **Never** replace an existing artifact silently, renumber capabilities, or reuse a retired identifier (F1, F3).
- **Always** record all three test answers with a one-sentence reason, and keep `supporting` entries listed with the test they failed (B1, C5).
- **Always** write `core`, then `enabling`, then `supporting`, with the precondition results, the sources consumed, and every baseline substitution in the header (E2, E4).
- When `spec/project/core-function-identification/` and this skill disagree, the spec wins; this skill needs the update.

## Why this is a skill, not an agent

- **Mid-flow interactivity is the contract**: the inventory, each test answer, the core-share re-challenge, and the per-entry confirmation are judgement dialogues with the operator, and D1 forbids a `confirmed` class without one. An agent's fire-and-forget contract would lose them.
- **Persistent on-disk artifact**: the deliverable is the checked-in `project/core-functions/<slug>.md` that a later criticality assessment consumes; skills own persistent state.
- **Counter-dimension**: reading the mission, goals, requirement artifacts, and audience artifact is a self-contained read pass, the context pressure that favours an agent. These are a handful of planning documents, not a source tree, so the skill reads them itself; the spec leaves open whether a read-only scanner for the user-facing surface is needed later.
