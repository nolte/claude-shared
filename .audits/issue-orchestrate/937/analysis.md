# Pre-analysis — issue #937

- **Issue:** #937 "release-publish: a license record without a `**Pass` verdict line blocks the publish unnoticed" (OPEN, author `nolte`, trusted; no comments, no linked pull request)
- **Run:** `937-2026-12-29`, worktree `~/repos/.worktrees/claude-shared/937-license-verdict`, branch `fix/license-verdict-publish-gate` off `origin/develop` @ `e85fcdae` (created with `task worktree:add`)
- **Requirements:** no artefact under `project/requirements/`; **operator override recorded 2026-12-29** at the single gate (the issue carries its own measurement, repeated below). Plan and the nine standing actions approved in the same gate; the stricter newest-record guard was offered and not chosen.

## Classification

**Primary: `bug`.** A publish refused by a gate nobody could see coming, twice in one release. Secondary: `docs` (skill text). No spec requirement changes: `spec/project/license-check/` §"Triggers, cadence, and CI" already says a full check runs before every release tag.

## What the measurement shows

Established, each from a command run on `origin/develop` @ `e85fcdae`:

- The gate: `.github/workflows/release-publish.yml:79-85` takes the newest `.audits/license-check/license-*.md` and requires the first non-empty line under `## Verdict` to match `^\*\*Pass`.
- The producer: `plugins/nolte-engineering/skills/license-check/SKILL.md:132-133` prescribes `## Verdict` followed by `<pass | blocked> — <one-line rationale>`, lower case and without bold. A record written to that shape fails the gate. `license-2026-12-12.md` (`**pass** — …`) is that case.
- The pre-flight: `skills/release-publish-trigger/SKILL.md` validates five gates and none is the license verdict (`grep -n -i license` over the skill and its examples: no hit). It reported "all gates pass" for `v1.0.0` and run 52550293757 then failed in `license-verdict`.
- Delta records (`license-2026-12-14.md`, `license-2026-12-28.md`) adjudicate one identifier and carry no overall verdict. The issue text treats them as a second defect. Read against the spec they aren't: after a license change, a full check before the next release is exactly what §"Triggers, cadence, and CI" requires, and the gate refusing is the intended outcome. What was missing is the early signal, not a different gate.
- Per-record result of the gate's expression: 2026-07-24 match, 2026-09-13 match, 2026-12-12 no match, 2026-12-14 no match, 2026-12-28 no match, 2026-12-29 match.

Unestablished: whether any consumer repository copied the lower-case shape into its own records. Would be settled by a portfolio search; not made, out of scope here.

## Scope

In: the producer's verdict form, the pre-flight's missing gate, a guard tying producer and consumer together.
Out: rewriting dated records (2026-12-12 stays as written); a second record kind or file-name scheme for delta records; changing the workflow's expression; `spec/` edits.

## Work packages

| Id | Problem | Acceptance criteria | Files | Specialist | Depends on |
|---|---|---|---|---|---|
| WP1 | The `license-check` report shape yields a verdict line the publish gate rejects | The report shape's verdict line reads `**Pass.** <rationale>` or `**Blocked.** <rationale>`; operation 6 says the publish gate reads that line; the skill says a single-identifier delta record carries no overall verdict, so a full check is due before the next release; `validate_skills.py` output shows no new finding for the skill | `plugins/nolte-engineering/skills/license-check/SKILL.md`, its examples where they show a verdict | `nolte-claude-dev:claude-plugin-developer` | — |
| WP2 | `release-publish-trigger` doesn't pre-flight the license verdict | The skill lists a license-verdict gate that mirrors the workflow job (newest record, first non-empty line under `## Verdict`, must start with `**Pass`), with remediation "run `license-check`"; body stays under the 5,000-token cap (now ~4,924 by the validator's estimate, so the detail goes into `references/`) | `skills/release-publish-trigger/SKILL.md`, a new or existing file under its `references/`, the example that lists the gates | `nolte-claude-dev:claude-plugin-developer` | — |
| WP3 | Nothing refuses the class: producer and consumer can drift apart again | A test fails when (a) the workflow job's expression no longer contains the strings the test mirrors, (b) the `license-check` report shape's verdict line doesn't satisfy that expression, or (c) `release-publish-trigger` no longer names the gate; a mutation of each of the three makes the test fail | `tests/test_license_verdict_gate_guard.py` | `nolte-engineering:unit-test-generator` | WP1, WP2 |

Ordering: WP1 and WP2 are independent; WP3 after both.

## Route

**Direct.** One outcome, one pull request, no roadmap item.

## Class and guard

Class: a workflow gate parses a document whose producer prescribes a different form. Guard: WP3. Deliberately not guarded: "the newest record on `develop` always passes". That would turn every license-changing lock refresh into a full check on its pull request; today a delta record is enough there, and the full check falls due at release. This is the one design choice for the operator at the gate.

## Risks

- `release-publish-trigger` body is ~76 tokens under the cap; WP2 must net out near zero in the body.
- `license-check` `description` is at 977 of 1,024 characters; WP1 doesn't touch it.
- The guard mirrors a shell expression in Python; it asserts the workflow still carries the mirrored strings so the mirror can't go stale silently.

## Findings

_Filled by the verify step._
