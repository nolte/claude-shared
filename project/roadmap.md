# Roadmap

The queue of work for the `claude-shared` repository. See `project/goals.md` for the Vision and the outcomes this queue serves. Items are ordered top-to-bottom by priority; phase headings are documentation, not schema.

## Phase 1 — Planning suite dogfood adoption

### R-1 — Planning-suite dogfood adoption complete

```yaml
id: R-1
title: Planning-suite dogfood adoption complete
detail: fine
outcomes: [O-3]
target_sprint: 1
mvp: true
status: done
```

The plugin demonstrates its own planning-suite specs by self-application: `project/goals.md`, `project/roadmap.md`, `project/features/`, `project/sprints/`, and `project/mission.md` exist as a reference adopter, and at least one sprint runs end-to-end (`planned → active → review → closed`) delivering the mission statement against a verifying acceptance criterion. This satisfies O-3 ("every spec the plugin ships is dogfooded before downstream adoption") because the proof-of-life happens here first.

- [x] F-1 — Mission statement published

## Phase 2 — Release & Quality Discipline

### R-2 — Release pipeline automated end-to-end

```yaml
id: R-2
title: Release pipeline automated end-to-end
detail: fine
outcomes: [O-1, O-2]
target_sprint: 2
mvp: false
status: done
```

Consumers of the `nolte-shared` plugin install a published, non-draft release of `claude-shared` whose publication was performed by the repo's own pipeline rather than by a manual `gh release edit`. The path runs from a develop merge through `release-drafter` (changelog aggregation) and `release-publish.yml` (the publish workflow), gated by the `release-publish-trigger` skill which validates every pre-publish condition locally before dispatching. Closing the remaining `ci.yml` `workflow_dispatch` gap lets the skill's required-checks gate pass and produces the first end-to-end published release.

- [x] F-2 — Plugin published via automated release pipeline

### R-3 — Develop branch quality gate hardened

```yaml
id: R-3
title: Develop branch quality gate hardened
detail: fine
outcomes: [O-2, O-3]
target_sprint: 3
mvp: false
status: done
```

The lint/test/docs gate already runs on every `develop`-bound PR (per `.github/workflows/ci.yml` jobs `lint`, `test`, `docs` and `.github/settings.yml` `required_status_checks.contexts`), and `.pre-commit-config.yaml` mirrors the lint category locally. The remaining gap is conformance against `spec/project/quality-gate/` §Acceptance criteria #7 (README names the gate target plus expected output shape) and the documented pre-commit-vs-CI scope, so a new contributor can reproduce the gate on day one without reading the source tree.

- [x] F-3 — Quality-gate documentation and Taskfile composite close the spec gaps

**Notes.** Lifecycle deviation: `proposed → done` skipped the intermediate states when sprint 3 closed on 2026-05-29 (`5cc4dded`, #230); recorded on 2026-12-31, history unchanged.

### R-8 — Reviewer agent coverage across every skill cluster

```yaml
id: R-8
title: Reviewer agent coverage across every skill cluster
detail: fine
outcomes: [O-1, O-2]
target_sprint: 4
mvp: false
status: done
```

Every skill cluster gets a read-only reviewer agent paired with its existing "apply"-style skill. The six agents follow two templates: `feature-consistency-reviewer` for plan / sprint / quality clusters, and `vocab-drift-scanner` / `docs-freshness-checker` for drift-style audits. Delivers systematic review depth for roadmap, project structure, sprint, quality-gate, Mermaid diagrams, and tech-stack drift — a gap that "apply"-only skills leave open today.

- [x] F-4 — Reviewer agent coverage across every skill cluster

**Notes.** F-4 delivered these agents:

- roadmap-coherence-reviewer (#152)
- project-structure-reviewer (#153)
- sprint-readiness-reviewer (#154)
- quality-gate-enforcer (#155)
- mermaid-diagram-reviewer (#156)
- tech-stack-drift-reviewer (#157)

## Phase 3 — Documentation Reach

### R-4 — Bilingual docs published with skill-agent catalog

```yaml
id: R-4
title: Bilingual docs published with skill-agent catalog
detail: backlog
outcomes: [O-1, O-3]
target_sprint: null
mvp: false
status: proposed
```

Publish the bilingual MkDocs site with a generated skill-and-agent catalog so consumers can discover every shipped capability without reading the source tree.

### R-5 — Portfolio inventory rendered and audited

```yaml
id: R-5
title: Portfolio inventory rendered and audited
detail: backlog
outcomes: [O-1, O-2]
target_sprint: null
mvp: false
status: proposed
```

Render and audit the cross-repository capability inventory across `nolte/*` so duplicate or gap-causing capabilities surface portfolio-wide.

### R-7 — Tech-stack capture per repo wired into portfolio inventory

```yaml
id: R-7
title: Tech-stack capture per repo wired into portfolio inventory
detail: backlog
outcomes: [O-1, O-2, O-3]
target_sprint: null
mvp: false
status: proposed
```

Capture each repository's tech stack as a two-layer model — a portfolio-wide global stack authored in `claude-shared` itself (e.g. MkDocs as the standard documentation stack, Renovate as the standard dependency-bot) plus per-repository extensions declared in each consumer's `project/portfolio.yml` — driven by a new spec and a Claude Code skill that detects entries from repo signals and confirms them interactively.

**Notes.** Three outcomes, by reason: the captured stack gives consumers reproducible workflows (O-1), gives the maintainer one inventory across the portfolio (O-2), and is captured in this repository first (O-3); splitting the item would separate one manifest from its own first use.

## Phase 4 — Consumer Adoption Proof

### R-6 — Plugin install path validated against a downstream consumer

```yaml
id: R-6
title: Plugin install path validated against a downstream consumer
detail: backlog
outcomes: [O-1]
target_sprint: null
mvp: false
status: proposed
```

Validate the `nolte-shared` install path by running at least one slash command end to end inside a separate nolte portfolio repository.

## Phase 5 — Shared-plugin structural health

### R-9 — Shared-plugin agent-description budget brought under a governed, guardrailed contract

```yaml
id: R-9
title: Shared-plugin agent-description budget brought under a governed, guardrailed contract
detail: fine
outcomes: [O-1, O-2]
target_sprint: 5
mvp: false
status: done
```

The three shared plugins load ~9k of Claude Code's ~15k agent-description routing budget into every consumer's context on every turn, leaving repos like `kamerplanter` too little headroom for their own agents. Analyse the marketplace/plugin/agent/skill layout with measured token costs, decide and document the `nolte-shared` boundary (split vs. slim, bound by the distribution-contract rule in `spec/claude/plugin-scoping/`), normalise shared agent descriptions to a documented contract, and add a per-plugin regression guardrail in `scripts/validate_skills.py`; deeper agent/skill rework is deferred to follow-on features. Grounded in issue #371 (pre-analysis retired to git history; `project/requirements/shared-plugin-restructure.md`).

Features (sprint 5):

- [x] F-5 — Structural analysis + plugin-boundary decision
- [x] F-6 — Agent-description contract
- [x] F-7 — Shared agent-description remediation
- [x] F-8 — Agent-description budget guardrail (sprint value-verifier)

### R-10 — Optional GitHub MCP integration across GitHub-touching skills and agents

```yaml
id: R-10
title: Optional GitHub MCP integration across GitHub-touching skills and agents
detail: coarse
outcomes: [O-1, O-2]
target_sprint: null
mvp: false
status: proposed
```

GitHub-touching skills and agents optionally prefer a connected GitHub MCP server for reads and always fall back to `gh`. No artefact ever requires MCP, and the `gh`-only path produces identical output.

**Notes.** Today these artefacts shell out to the `gh` CLI and parse its text output; a connected GitHub MCP server exposes the same operations as typed, paginated tools that are cheaper and more reliable for read-heavy comprehension (issue and comments, workflow-run logs, cross-repo issue and PR collection). Grounded in issue #378 (pre-analysis retired to git history; work packages P1–P9, MVP-first: an authoring-convention spec plus a single Tier-1 pilot before broadening).

### R-11 — Shared-plugin deep agent/skill rework and finer-grained plugin boundary

```yaml
id: R-11
title: Shared-plugin deep agent/skill rework and finer-grained plugin boundary
detail: coarse
outcomes: [O-1, O-2]
target_sprint: null
mvp: false
status: done
```

Rework shared skills and agents beyond their descriptions where a candidate sweep finds a reason, and decide whether the authoring slice becomes its own plugin.

**Notes.** The R-9 follow-on: the two strands deferred out of sprint 0005 (which delivered the analysis, description contract, remediation, and budget guardrail, released in v0.1.11). First a candidate-surfacing `skills-agents-sweep` as the analysis gate (F-5 found no duplicate capabilities, so deep rework is candidate-driven, not a blanket sweep), then per-candidate deep rework — merge / split / retire / rewrite beyond descriptions, one feature each, routing preserved. Independently, re-evaluate the finer-grained plugin boundary: whether the plugin/skill-authoring slice should be carved into its own plugin so consumers who never author a plugin stop loading it, decided on a skill-mechanism-budget / consumer-audience axis (F-5 declined it for the agent-description budget; open on the skill axis) and bound by the distribution-contract rule in `spec/claude/plugin-scoping/`. Backlog — not sprint-ready until the candidate sweep runs. Grounded in issue #416 (pre-analysis retired to git history), roadmap R-9 (done), and the F-5 structural analysis (retired to git history); requirements covered by `project/requirements/shared-plugin-restructure.md` (R2/R3/R8).

**Delivered 2026-07-20 (ad hoc / operator-driven; R-11 stayed Backlog, never sprint-activated).** *Lifecycle deviation acknowledged (2026-Q3 audit, `project-roadmap.r11-direct-proposed-to-done`, #498): `proposed → done` skipped the legal intermediate states because no feature ever entered `in_progress`; recorded here per the feature files' deviation records, history unchanged.* Both strands closed: **F-17** ran the full `skills-agents-sweep` over all 113 shared artefacts and found **0 deep-rework candidates** (the R-11 deep-rework report (retired to git history)), so the per-candidate-rework strand (P2) closes with no features. **F-18** decided the authoring-slice carve-out is **keep** on the skill axis — the ~10.4 % skill-description saving does not outweigh the standing fourth-plugin lockstep cost absent an acute skill-budget limit; re-open on a stated trigger (the F-18 carve-out decision (retired to git history)). A deferrable Info-level polish backlog (PB-1..PB-6) from the sweep remains, tracked in the sweep report.

**F-18 re-opened & flipped 2026-07-22 (ad hoc / operator-driven).** The operator fired a **new** revision trigger (c): the standing ~10.4 % skill-list overhead every non-authoring consumer carries is now judged worth the fourth-plugin cost — a **consumer-audience** split per `spec/claude/plugin-scoping/`, reversing the `keep` verdict. Original triggers stay honest in the record: (a) skill-budget warning not observed; (b) slice growth measured **not** fired (10.43 % ≈ 10.4 % baseline). Decision-revision: the F-18 reopen decision record (PR #422; retired to git history); requirement: `project/requirements/claude-authoring-plugin.md`. Execution (carve the slice into the fourth plugin **`nolte-claude-dev`** = 5 authoring skills + `claude-plugin-developer`) is the successor work now in flight on branch `feat/claude-authoring-plugin`.

## Phase 6 — Delivery-flow ergonomics

### R-12 — Delivery skills: standing authorisation, visible waiting, per-repository verification policy

```yaml
id: R-12
title: "Delivery skills: standing authorisation, visible waiting, per-repository verification policy"
detail: fine
outcomes: [O-1]
target_sprint: null
mvp: false
status: active
```

Operators who run the delivery skills (`backlog-delivery-orchestrate`, `issue-orchestrate`, `issue-batch-orchestrate`, the pull-request skills, `quality-gate`) approve a run once, after its analysis, and are asked again only for a plan deviation, a boundary, or an unclassified red check; while the run waits, one background watcher reports each state change with an estimate; and each repository declares in `project/portfolio.yml` whether its heavy tests run locally or on the draft pull request's CI. Grounded in issue #777 (retrospective on nolte/kamerplanter-appliance, 2026-11-12…17); requirements in `project/requirements/delivery-flow-ergonomics.md` (R1–R12, `U_gate` 0.8). Promoted to `fine` and targeted at sprint 6 on 2026-12-10; F-20 lands before F-21. Sprint 6 was cancelled on 2026-12-30 with F-20 and F-21 done; F-19 is a carry-over (open: acceptance-2) and waits for a later sprint.

- [ ] F-19 — One approval gate per orchestrated delivery run (sprint value-verifier)
- [x] F-20 — Status lines instead of silent waits during long checks and merges
- [x] F-21 — Per-repository verification policy for the delivery skills

## Phase 7 — Spec corpus readiness

### R-13 — Spec corpus requirement-to-acceptance-criterion coverage closed

```yaml
id: R-13
title: Spec corpus requirement-to-acceptance-criterion coverage closed
detail: coarse
outcomes: [O-2, O-3]
target_sprint: null
mvp: false
status: active
```

Every MUST and SHOULD bullet in the spec corpus has a testable acceptance criterion in the same spec or a reasoned exception. The specs the 2026-Q4 readiness audit flagged are closed in four tranches, one feature and one pull request each.

**Notes.** Apply the corpus rule for how MUST and SHOULD bullets map to acceptance criteria, anchored on `spec/project/spec-drift-audit/`, which requires a testable outcome per acceptance criterion rather than per MUST. Then sweep the 49 specs that the 2026-Q4 readiness audit flagged (`.audits/spec-readiness/2026-Q4.md` A-W12, B-W8–W18, C-W12–W21, D-W10), with one feature and one PR per tranche. Each tranche is done when a `spec-readiness-reviewer` run over its specs reports no coverage-gap Warning outside a reasoned exception; the next quarterly readiness audit confirms the result. Grounded in issue #893. Requirements: `project/requirements/spec-ac-coverage.md` (elicited 2026-12-13, `U_gate` 0.8). It found the corpus rule already recorded in `spec/project/spec-readiness/` (one testable criterion per requirement bullet), so the decision step becomes a small clarification pull request ahead of the four tranche sweeps. On 2026-12-30 the operator added `spec/project/spec-readiness/` to tranche B, `spec/project/parallel-working-copies/` to tranche D, and `spec/claude/resumable-work/` to tranche A, 52 specs in total, decided that only a criterion in the same spec covers a bullet (R9), and chose the order tranche B, then tranche D.

- [x] F-22 — Spec-readiness coverage rule names the bullet reading, the MAY exemption, and reasoned exceptions
- [ ] F-23 — Tranche A acceptance-criterion coverage closed
- [x] F-24 — Tranche B acceptance-criterion coverage closed
- [ ] F-25 — Tranche C acceptance-criterion coverage closed
- [x] F-26 — Tranche D acceptance-criterion coverage closed
