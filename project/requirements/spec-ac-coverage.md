# Requirements — Closing the requirement-to-acceptance-criterion coverage gaps in the spec corpus

<!--
Produced via the `requirements-elicit` skill, following
spec/project/requirements-elicitation/.
`c_d` is an uncertainty proxy (self-consistency-derived), not a calibrated
probability. A requirement is `confirmed` only after an explicit teach-back.
-->

## Bounded context

- **What is being built:** roadmap item R-13. It closes the requirement-to-acceptance-criterion coverage
  gaps that the 2026-Q4 spec-readiness audit deferred as a class (`.audits/spec-readiness/2026-Q4.md`
  A-W12, B-W8–W18, C-W12–W21, D-W10: 49 specs, tranche A 17, B 11, C 10, D 11). It applies the
  coverage bar the corpus already has, with three refinements: the MAY exemption
  (R3) and a reasoned-exception form (R4), written into the spec by R5, and the same-spec condition (R9).
- **For whom:** spec authors, the `spec-readiness-reviewer` agent and the quarterly readiness audit, and
  `spec-drift-audit`, which needs a testable outcome per acceptance criterion
  (`spec/project/spec-drift-audit/en.md:40`).
- **Trigger:** nolte/claude-shared#893, follow-up of #881.
- **Out of scope:** specs that the 2026-Q4 audit didn't flag, except the three that R10 adds; a coverage bar other than one testable
  criterion per requirement (beyond the refinements in R5 and R9); changes to a
  requirement's meaning (sharpening wording without changing meaning is in scope, see R4).
- **Precondition found during elicitation:** the decision that #893 asks for already exists.
  `spec/project/spec-readiness/en.md:55-57` (since `84aafe74`, #228) sets the bar at "at least one testable
  Acceptance Criterion per Requirement" and puts a per-MUST quota out of scope. The spec template
  (`skills/spec/templates/spec.template.md`) defines one atomic requirement per bullet and allows an
  acceptance criterion that rolls several requirements together, provided it says so.

## Understanding KPI

- Thresholds: `τ_low = 0.4`, `τ_high = 0.8`, self-consistency `k = 2`, question budget = 8 (spec defaults)
- `U_gate = min_d c_d` over required dimensions = **0.8**
- Termination: `saturation` (6 questions used; teach-back of the full set R1–R8 confirmed on 2026-12-13)

### Gap matrix

| Dimension | Applicable | `c_d` | Uncertainty source | Evidence event |
|---|---|---|---|---|
| `functional` | yes | 0.9 | specification | Q1 answer (existing rule applies), Q2 answer (rollup semantics) |
| `non_functional` | yes | 0.8 | interpretation | full-set teach-back (R8, bilingual parity) |
| `constraints` | yes | 0.85 | specification | issue #893 (one PR per tranche), full-set teach-back (R5 ordering) |
| `domain_objects` | yes | 0.9 | interpretation | Q2 and Q3 answers; `k = 2` check of "Requirement" as bullet vs. lettered section, settled by Q2 |
| `actors` | yes | 0.85 | interpretation | bounded context, unchallenged in the teach-back |
| `acceptance_criteria` | yes | 0.85 | specification | Q5 answer (reviewer run per tranche PR) |
| `edge_cases` | yes | 0.8 | specification | Q4 answer (untestable bullet) |
| `scope_boundaries` | yes | 0.85 | specification | Q3 answer (MAY excluded), bounded context |

## Requirements

- **R1** — WHEN R-13 records the coverage rule, the work SHALL cite the existing rule in
  `spec/project/spec-readiness/en.md:55-57` (at least one testable acceptance criterion per requirement
  bullet, no per-MUST quota) and SHALL keep that bar, except for the MAY exemption (R3) and the
  reasoned-exception form (R4) that R5 adds, and the same-spec condition (R9) added on 2026-12-30. R3 and R4 depart from `:55` as written today, which reads "every
  Requirement" and so includes MAY bullets and offers no exception. The spec says "per Requirement", and
  Q2 settled the reading "per requirement bullet"; R5 SHALL record that reading in the spec too. Together
  with R5, this satisfies #893's acceptance item "decision recorded in the spec corpus".
  - _dimension_: `functional` · _status_: `confirmed` · _source_: Q1 "Bestehende Regel gilt"
- **R2** — WHEN an acceptance criterion carries a rollup reference such as `(rolls up §C)`, the sweep SHALL
  count a requirement bullet as covered only if the criterion's text makes that bullet's behaviour testable
  (a measurable outcome, an observable state, or an enforceable gate). A bare section reference covers
  nothing on its own; where no criterion tests a bullet, the sweep SHALL write a real one.
  - _dimension_: `domain_objects` · _status_: `confirmed` · _source_: Q2 "Nur wenn das AC es prüft"
- **R3** — The coverage obligation SHALL apply to MUST, MUST NOT, SHOULD, and SHOULD NOT bullets. MAY
  bullets SHALL be exempt, because a permission carries no obligation to test.
  - _dimension_: `scope_boundaries` · _status_: `confirmed` · _source_: Q3 "MUST + SHOULD, MAY nicht"
- **R4** — WHEN no testable acceptance criterion can be written for a MUST or SHOULD bullet, the sweep SHALL
  first sharpen the bullet's wording so that it becomes testable without changing its meaning, and SHALL
  name each such sharpening in the pull-request body. IF that isn't possible, the bullet SHALL stay, the
  spec SHALL carry a reasoned exception in the form R5 defines, and the remaining list SHALL be reported on
  #893.
  - _dimension_: `edge_cases` · _status_: `confirmed` · _source_: Q4 "Bullet schärfen, sonst Ausnahme"
- **R5** — Before any tranche pull request, a first small pull request SHALL write the MAY exemption (R3)
  and a recognisable reasoned-exception form (R4) into `spec/project/spec-readiness/` (en and de) and
  align `spec-readiness-reviewer` with it. Only after this pull request merges SHALL the tranche pull
  requests open.
  - _dimension_: `constraints` · _status_: `confirmed` · _source_: full-set teach-back, confirmed 2026-12-13
- **R6** — The sweep SHALL deliver one feature and one pull request per tranche (A, B, C, D). WHEN a tranche
  pull request is ready, a `spec-readiness-reviewer` run over exactly that tranche's specs SHALL report
  zero requirement-to-acceptance-criterion coverage Warnings, except reasoned exceptions per R4; that run
  is the feature's acceptance gate. The next quarterly audit confirms the result but doesn't gate it.
  - _dimension_: `acceptance_criteria` · _status_: `confirmed` · _source_: Q5 "Reviewer je Tranche-PR"
- **R7** — WHEN a tranche starts, the sweep SHALL re-measure the coverage gaps of its specs against the
  current files and SHALL treat the line lists in `.audits/spec-readiness/2026-Q4.md` as pointers only,
  because #894 changed several of those specs after the audit.
  - _dimension_: `constraints` · _status_: `confirmed` · _source_: full-set teach-back, confirmed 2026-12-13
- **R8** — WHEN the sweep adds or changes an acceptance criterion in a spec's canonical `en.md`, it SHALL
  mirror the change in the spec's `de.md`, so both languages keep the same number of acceptance-criterion
  checkboxes (translation parity per the `spec` skill).
  - _dimension_: `non_functional` · _status_: `confirmed` · _source_: full-set teach-back, confirmed 2026-12-13
- **R9** — A requirement bullet SHALL count as covered only by an acceptance criterion in the same spec. WHEN a
  bullet obliges the reader to follow another spec, the spec SHALL carry a criterion of its own that tests the
  adherence, or a reasoned exception per R4; a criterion in the other spec covers nothing here. The tranche B pull request SHALL write this into
  `spec/project/spec-readiness/` (en and de) and align `spec-readiness-reviewer` with it.
  - _dimension_: `domain_objects` · _status_: `confirmed` · _source_: operator decision 2026-12-30 "Nein, nur eigene"
- **R10** — The sweep SHALL also cover three specs that no tranche listed: `spec/project/spec-readiness/` in tranche B,
  `spec/project/parallel-working-copies/` in tranche D, and `spec/claude/resumable-work/` in tranche A. The first doesn't meet the rule it defines (30 uncovered
  bullets and two criteria that differ from their requirement, found by the F-22 run on 2026-12-30); the other
  two exempt requirements in prose instead of the R4 form.
  - _dimension_: `scope_boundaries` · _status_: `confirmed` · _source_: operator decisions 2026-12-30 "In B und D aufnehmen" and "In A aufnehmen"

## Surviving assumptions / open risks

- **Rollup-evidence judgement (R2):** "the criterion's text makes the bullet testable" is a reviewer
  judgement, not a mechanical check. Agreement between the sweep author and `spec-readiness-reviewer` isn't
  measured yet; the first tranche shows whether the two read it the same way.
- **Exception form (R4/R5):** settled by F-22 (#941): `(coverage exception: <reason>)` at the end of the
  bullet. The precondition and R1 above quote `spec/project/spec-readiness/en.md` as it read before #941.
- **Stale restatements from sharpening (R4):** sharpening a bullet's wording can leave an existing
  acceptance criterion restating the old wording, which `spec/project/spec-readiness/en.md:57` flags as a
  stale restatement. Each sharpening has to walk the criteria that restate the bullet.
- **Sweep size:** each tranche will be large (10–18 specs, en and de). Whether one pull request per tranche
  stays reviewable is unmeasured; `feature-decompose` may split a tranche, which would deviate from #893's
  "one PR per tranche".
