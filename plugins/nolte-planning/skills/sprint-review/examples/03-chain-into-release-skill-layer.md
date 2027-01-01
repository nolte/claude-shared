# Example 03 — Operator opts in to chain into `release-notes-curate` and `release-publish-trigger`

Exercises step 4's chain dispatch under the **opt-in** branch on a
Python-library project. Operator confirms the chain explicitly, the
skill dispatches `release-notes-curate` first, then
`release-publish-trigger`, waits for the publish to finish, validates
the published artefact (step 5), closes the sprint, and records
the chain decision **verbatim** in `## Review notes`
per `spec/project/sprint/` §Acceptance Criteria and
`spec/project/release-skill-layer/` §Skill A / §Skill B. The recording
is mandatory — a sprint that closes without a captured operator
decision fails validation.

## Input prompt

> Schließe Sprint `0014` ab — Tag `v1.4.0` ist gecuttet, Draft-Release
> liegt vor. Bitte direkt im Anschluss `release-notes-curate` laufen
> lassen und dann `release-publish-trigger` dispatchen, damit der Draft
> heute noch live geht.

## Input files

`project/sprints/0014-batched-readers.md` (the sprint to close; frontmatter and `## Features` shown):

```markdown
---
number: 14
status: active
started: 2026-04-26
ended: null
value_statement: Bibliotheks-Konsumenten lesen Frontmatter-Batches mit
  einer einzigen API-Aufruf-Sequenz.
artifact_ref: [v1.4.0, batched-readers==1.4.0]
last_commit: 8e2bd913c4
roadmap_items: [R-19]
features: [F-31, F-32]
---

## Features

- [F-31](../features/batch-reader-api.md) — status: done
- [F-32](../features/batch-reader-perf-tests.md) — status: done
```

`project/features/batch-reader-api.md` (the `verifies_sprint_value`
feature; relevant excerpt only):

```markdown
---
id: F-31
title: Batch reader API
status: done
roadmap_item: R-19
sprint: 14
created: 2026-04-20
ended: 2026-05-07
verifies_sprint_value: acceptance-2
consistency_check:
  performed_at: 2026-04-20
  agent_version: feature-consistency-reviewer
  findings:
    - kind: clean
      target: project/features/
      resolution: proceed
---

## Acceptance criteria

- [x] **acceptance-1** — Public API ist im `__init__.py` exportiert.
- [x] **acceptance-2** — Ein End-to-End-Konsumentenbeispiel läuft mit
      einer einzigen `read_batch()`-Aufruf-Sequenz durch.
- [x] **acceptance-3** — Doku unter `docs/api/batch-readers.md` ist
      veröffentlicht.
```

`project/features/batch-reader-perf-tests.md` is `status: done`,
`verifies_sprint_value: null`.

`pyproject.toml` exists with a `[project]` table that declares the
package — project type: **Python library** per
`spec/project/release-artifact/` §Project-type detection.

The git tag `v1.4.0` doesn't exist yet: the publish creates it. The
draft's target commit is `8e2bd913c4` (matches `last_commit`). The PyPI distribution
`batched-readers==1.4.0` is **not yet
published** (publication is exactly what `release-publish-trigger` will
dispatch). A draft GitHub release for `v1.4.0` exists on develop
(release-drafter authored), and `gh release view v1.4.0` returns the
draft body successfully.

`.github/workflows/release-publish.yml` exists in the repo. Every
required status check on `develop` is currently SUCCESS. No
`.github/release-skill-layer.yml` override.

## Expected behaviour

1. **Preconditions.** All pass: sprint `active`, two-feature list,
   every feature `done`, `last_commit` on `develop`
   and containing every feature's last change, `artifact_ref`
   non-null.
2. **Operation 1 — `active → review`.** Skill writes `status: review`
   on the sprint frontmatter (no `ended` yet). Surfaces the sprint
   summary verbatim.
3. **Operation 2 — project-type detection.** Detects `pyproject.toml`
   with a populated `[project]` table → **Python library**.
4. **Operation 3 — `verifies_sprint_value` confirmation.** Skill walks
   the two feature files, finds exactly one (`F-31`) with a non-null
   `verifies_sprint_value` (`acceptance-2`), reads
   `features/batch-reader-api.md`, locates the
   `- [x] **acceptance-2** …` bullet, confirms it is checked.
5. **Operation 4 — release-skill-layer chain (operator OPTS IN).**
   The PyPI distribution isn't published yet, so the chain applies.
   Skill confirms the pre-publish checks: `artifact_ref` is the
   Python-library list form and names the draft's version, step 3
   passed, and the draft's target commit contains `last_commit`
   (`8e2bd913c4`). Operator's prompt already named both downstream
   skills. Skill dispatches in fixed order:
   - **`release-notes-curate`** runs first against the open
     `release-drafter` draft for `v1.4.0`. Returns a run summary or
     URL. Skill captures it.
   - **`release-publish-trigger`** runs second. It validates every
     gate from `spec/project/release-automation/` §Pre-publish
     verification (tag reachable from develop tip, version-bearing
     files aligned, alignment commit present if required, every
     required status check on develop SUCCESS, `release-publish.yml`
     exists). All gates pass. Dispatches
     `release-publish.yml` via `gh workflow run`. Returns the
     workflow-run URL. Skill captures it.
   Skill goes on only once the run has concluded successfully and
   `gh release view v1.4.0 --json isDraft` reports `false`; until then
   the sprint stays in `review`.
   Skill assembles the verbatim `## Review notes` chain entry — the
   recording must be exact, not paraphrased:
   > Chained: release-notes-curate (run summary: <captured>),
   > release-publish-trigger (workflow run URL: <captured>).
6. **Operation 5 — artefact validation.** Skill resolves both
   components after `git fetch origin develop --tags`: `git rev-parse v1.4.0` (exit 0, prints `8e2bd913c4…`,
   matches `last_commit`) and `pip index versions batched-readers`
   (lists `1.4.0`). Both pass. Records the verification transcript.
7. **Operation 6 — `review → closed`.** Skill writes
   `status: closed` and `ended: 2026-05-10` on the sprint
   frontmatter. Populates `## Review notes` with: the verification
   transcript from step 5 (commands and outcomes), the
   verifying-feature pointer (`features/batch-reader-api.md` plus
   `acceptance-2`), and the **verbatim** chain decision from step 4
   (both downstream invocations with their captured URLs).
8. **Roadmap-item lifecycle.** If every feature owned by `R-19` is
   `done` (or `cancelled` with its rationale, with at least one `done`)
   and falls inside this sprint, skill flips `R-19` to
   `status: done` per `spec/project/roadmap/` §Lifecycle.
9. **`target_sprint` hand-off.** Skill looks for roadmap items that still
   carry `target_sprint: 14` without a feature in this sprint; `R-19` was
   picked up, so nothing goes to `sprint-plan`.
10. **Closing summary.** Skill surfaces: path to the closed sprint,
   `ended: 2026-05-10`, both `artifact_ref` entries, the verifying feature
   (`F-31:acceptance-2`), the chain decision (chained, with both
   captured URLs).

Failure modes that **MUST** be surfaced instead of silently succeeding:

- If the operator's opt-in is implicit ("ja, mach mal") and not
  pinned to both downstream skill names, skill **MUST** ask
  explicitly which to chain — the chain decision needs to be
  recordable verbatim.
- If `release-publish-trigger` refuses to dispatch because a
  pre-publish gate fails (e.g. a required check went red), or the
  publish run itself fails, skill records the failure verbatim in
  `## Review notes`, routes a red check or failed run to
  `workflow-health-triage`, and leaves the sprint in `review`. It
  does **not** close: no published artefact exists to validate.
- The chain entry in `## Review notes` **MUST** be verbatim — a
  paraphrase ("Chain wurde durchgeführt") fails the
  `spec/project/sprint/` §Acceptance Criteria audit-trail check.
- Skill **MUST NOT** call `gh release edit --draft=false` directly
  at any point — `release-publish-trigger` is the only acceptable
  publish path.
