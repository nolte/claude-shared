# Example 01 — Starting the first feature promotes a planned sprint to active

Exercises operation 2 (`ready → in_progress`) cascading into operation 1 (`planned → active`) as a side effect, per `spec/project/sprint/` §Lifecycle. Confirms that the skill performs the sprint promotion implicitly when the operator starts the first feature, and surfaces a one-line "Starting sprint" confirmation before mutating the feature.

## Input prompt

> Start feature `F-12` — I'm picking up the auth-flow refactor today.

## Input files

`project/sprints/0007-auth-hardening.md` (planned, lowest-numbered planned sprint, no other sprint currently `active`; frontmatter and `## Features` shown):

```markdown
---
number: 7
status: planned
started: null
ended: null
value_statement: Operators can rotate session secrets without downtime.
artifact_ref: null
last_commit: null
roadmap_items: [R-3, R-5]
features: [F-12, F-13]
---

## Features

- [F-12](../features/auth-flow-refactor.md) — status: ready
- [F-13](../features/session-secret-rotation.md) — status: ready
```

`project/features/auth-flow-refactor.md` (the feature the operator is starting):

```markdown
---
id: F-12
title: Auth flow refactor
status: ready
roadmap_item: R-3
sprint: 7
created: 2026-04-28
ended: null
verifies_sprint_value: acceptance-1
consistency_check:
  performed_at: 2026-04-28
  agent_version: feature-consistency-reviewer
  findings:
    - kind: clean
      target: project/features/
      resolution: proceed
---
```

`project/features/session-secret-rotation.md`:

```markdown
---
id: F-13
title: Session secret rotation
status: ready
roadmap_item: R-5
sprint: 7
created: 2026-04-28
ended: null
verifies_sprint_value: null
consistency_check:
  performed_at: 2026-04-28
  agent_version: feature-consistency-reviewer
  findings:
    - kind: clean
      target: project/features/
      resolution: proceed
---
```

`project/roadmap.md` lists `R-3` and `R-5` with `mvp: true`; `project/mission.md` carries `mvp_status: in_progress`.

No other sprint file under `project/sprints/` has `status: active`.

## Expected behaviour

1. Skill reads every `project/sprints/*.md` frontmatter, confirms no sprint is currently `active`, and confirms `0007` is the lowest-numbered `planned` sprint.
2. Skill reads `R-3` in `project/roadmap.md`; it carries `mvp: true`, so the post-MVP gate (operation 2, step 3) doesn't apply. It then detects that `F-12`'s `sprint` field points at a `planned` sprint and that operation 1's preconditions hold; invokes operation 1 first.
3. Skill mutates `project/sprints/0007-auth-hardening.md` frontmatter: `status: active`, `started: 2026-05-10`.
4. Skill surfaces a one-line confirmation to the user verbatim: `Starting sprint 0007 — auth-hardening`.
5. Skill then performs operation 2 on `F-12`: confirms `F-12` appears in sprint `0007`'s `features` list (it does), then mutates the feature frontmatter to `status: in_progress`.
6. Skill marks the roadmap item active: if `R-3` is still `proposed`, flips it to `active` per `spec/project/roadmap/` §Lifecycle. (Out of scope for this example to model the roadmap file.)
7. Skill does **not** touch `last_commit` (operation 3 is the only canonical writer per the Hard rules).
8. Skill does **not** touch `F-13` and does **not** sync the body bullet for `F-13` (no operation 4 triggered).
9. Final user-facing summary names the new sprint state (`active`, `started: 2026-05-10`) and the new feature state (`F-12: in_progress`).

Failure modes that MUST be surfaced instead of silently succeeding:

- If `R-3` carried `mvp: false` while `project/mission.md` had any `mvp_status` other than `stabilised`, refuse before the sprint promotion, naming `R-3` and the current `mvp_status`; do not mutate `0007`, `F-12`, or `R-3`.
- If any other sprint file has `status: active`, refuse with a verbatim error naming that sprint's number and slug; do not mutate `0007` and do not transition `F-12`.
- If `0007` isn't the lowest-numbered `planned` sprint, refuse and name the lower-numbered `planned` sprint that should activate first.
- If `F-12` isn't in `0007`'s `features` list, stop and report the broken back-reference per `spec/project/sprint/` §Roadmap and feature linkage.
