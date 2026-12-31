# Example 02 — Unrecoverable artefact-validation failure routes `review → cancelled`

Exercises the cancellation path (step 7). The operator triggers a sprint
close, the skill promotes `active → review`, but the per-kind verification
command for the declared `artifact_ref` (a Claude-plugin version) fails
because the marketplace no longer lists it. The operator
confirms recovery is not feasible at this time. The skill routes to
`review → cancelled`, populates `## Review notes` with the mandatory
one-paragraph rationale naming the lifecycle stage, hands every
roadmap item that still points at this sprint to `sprint-plan`, and explicitly does **not**
advance any roadmap item to `done` despite every feature being
individually `done` per `spec/project/sprint/` §Acceptance Criteria
and `spec/project/roadmap/` §Sprint and feature linkage.

## Input prompt

> Schließe Sprint `0008` ab — alle Features sind `done`, der Tag
> `v0.8.0` war veröffentlicht.

## Input files

`project/sprints/0008-observability-baseline.md` (the sprint to review; frontmatter and `## Features` shown):

```markdown
---
number: 8
status: active
started: 2026-04-12
ended: null
value_statement: Operatoren sehen pro Plugin-Run, welche Skills geladen
  und welche Tools aufgerufen wurden.
artifact_ref: example-plugin@0.8.0
last_commit: 2d77b41eaa
roadmap_items: [R-9, R-10]
features: [F-15, F-16]
---

## Features

- [F-15](../features/run-trace-emitter.md) — status: done
- [F-16](../features/trace-format-spec.md) — status: done
```

`project/features/run-trace-emitter.md`:

```markdown
---
id: F-15
title: Run trace emitter
status: done
roadmap_item: R-9
sprint: 8
created: 2026-04-05
ended: 2026-05-02
verifies_sprint_value: acceptance-2
consistency_check:
  performed_at: 2026-04-05
  agent_version: feature-consistency-reviewer
  findings:
    - kind: clean
      target: project/features/
      resolution: proceed
---

## Acceptance criteria

- [x] **acceptance-1** — JSONL-Schema dokumentiert.
- [x] **acceptance-2** — End-to-End-Run emittiert eine valide Trace-Datei.
```

`project/features/trace-format-spec.md` is `status: done`,
`verifies_sprint_value: null`.

`project/roadmap.md` excerpt — `R-9` and `R-10` both
`target_sprint: 8`, `status: active`.

`.claude-plugin/plugin.json` exists. `.claude-plugin/marketplace.json`
**does not** list version `0.8.0` (the marketplace was rolled back). The
git tag `v0.8.0` exists locally and points at `2d77b41eaa`. The GitHub
release `v0.8.0` still exists and isn't a draft.

(The project type is Claude plugin, so the per-kind verification rule
runs `git rev-parse <tag>`, the release check, the `plugin.json`
version check, and the marketplace-resolution probe per
`spec/project/release-artifact/` §Validation at sprint closure. Only
the marketplace probe fails.)

No `.github/release-skill-layer.yml` override.

## Expected behaviour

1. **Preconditions.** All pass: sprint `active`, two-feature list,
   every feature `done`, `last_commit` on `develop`
   and containing every feature's last change, `artifact_ref`
   non-null.
2. **Operation 1 — `active → review`.** Skill writes `status: review`
   on the sprint (no `ended` yet). Surfaces the sprint summary
   verbatim.
3. **Operation 2 — project-type detection.** Detects
   `.claude-plugin/plugin.json` → Claude plugin.
4. **Operations 3 and 4.** Skill confirms that `F-15` carries
   `verifies_sprint_value` and that `acceptance-2` is checked. The
   artefact was published earlier, so nothing is left to publish; the
   chain is recorded as skipped with that reason.
5. **Operation 5 — artefact validation FAILS.** Skill runs the
   Claude-plugin verification:
   - `git rev-parse v0.8.0` → exit 0, prints `2d77b41eaa…`. Pass.
   - `gh release view v0.8.0 --json isDraft` → exit 0, `isDraft` is
     `false`. Pass.
   - `git show v0.8.0:.claude-plugin/plugin.json` → `version` is
     `0.8.0`. Pass.
   - Marketplace-resolution probe: reads
     `.claude-plugin/marketplace.json` at HEAD, **does not** find
     version `0.8.0`. Fail.
   Skill records the failed check verbatim and surfaces it to the
   operator: the marketplace listing is missing for the declared
   artefact. Skill asks the operator which case applies: fixable
   without a source change (stay in `review`), fixable by a source
   change (back to `active`), or **unrecoverable** (cancel the sprint).
   Operator confirms
   unrecoverable: the rollback was deliberate, the artefact will not
   be re-published in this sprint window.
6. **No step 6.** Skill does **not** promote `review → closed`. The
   unrecoverable failure leads straight to step 7.
7. **Operation 7 — `review → cancelled`.** Skill writes
   `status: cancelled` and `ended: 2026-05-10` on the sprint
   frontmatter. Populates `## Review notes` with a one-paragraph
   rationale that **MUST** name (a) the lifecycle stage at which
   cancellation occurred (`review`) and (b) why recovery wasn't
   feasible at this time. Example wording (operator language):
   > Sprint `0008` wurde im Stadium **review** abgebrochen.
   > Artefakt-Validierung ist fehlgeschlagen, weil
   > `.claude-plugin/marketplace.json` Version `0.8.0` nicht mehr
   > listet (Rollback war beabsichtigt). Eine erneute
   > Marketplace-Veröffentlichung ist im aktuellen Sprint-Fenster nicht
   > vorgesehen, deshalb ist Recovery aktuell nicht praktikabel; die
   > offenen Roadmap-Posten werden auf einen Folge-Sprint umgehängt.
   Missing rationale or missing lifecycle-stage citation is a hard
   validation failure.
8. **Roadmap re-targeting hand-off.** Skill names `R-9` and `R-10`, both
   still pointing at sprint `0008`, and hands them to `sprint-plan`
   operation 9, which owns the update per `spec/project/roadmap/`
   §Sprint and feature linkage and asks the operator for `null` or a
   `planned` successor per item. This skill doesn't edit
   `target_sprint` itself.
9. **Roadmap items stay `active`.** Even though `F-15` and `F-16` are
   both `done`, skill does **NOT** advance `R-9` or `R-10` to
   `status: done`. The `cancelled` sprint cannot carry roadmap items
   across the finish line per `spec/project/roadmap/` §Lifecycle and
   the skill's Hard rules.
10. **Closing summary.** Skill surfaces: path to the cancelled sprint,
   `ended: 2026-05-10`, the rationale paragraph, the
   `sprint-plan` hand-off for `R-9` and `R-10`, and an
   explicit note that no roadmap item was advanced to `done`.

Failure modes that **MUST** be surfaced instead of silently succeeding:

- Going on to step 6 after a verification failure is a Hard-rules
  violation; an unrecoverable failure must lead to step 7.
- Writing `status: cancelled` without the mandatory
  lifecycle-stage citation in `## Review notes` is a Hard-rules
  violation per `spec/project/sprint/` §Acceptance Criteria.
- Advancing `R-9` or `R-10` to `done` from this `cancelled` sprint
  is a Hard-rules violation; the items remain `active` until a
  successor sprint reaches `closed`.
- Skill **MUST NOT** call `gh release edit --draft=false` at any
  point; the failure mode here forbids any draft-state mutation.
