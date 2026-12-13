---
id: F-25
title: Tranche C acceptance-criterion coverage closed
status: draft
roadmap_item: R-13
sprint: null
created: 2026-12-13
ended: null
verifies_sprint_value: null
consistency_check:
  performed_at: 2026-12-13
  agent_version: feature-consistency-reviewer@38a68bc8
  findings:
    - kind: drift
      target: .audits/spec-readiness/2026-Q4.md
      resolution: proceed
    - kind: drift
      target: spec/project/feature/en.md
      resolution: proceed
    - kind: drift
      target: spec/project/feature/en.md
      resolution: proceed
---

## Description

The 10 tranche-C specs that the 2026-Q4 spec-readiness audit flags for coverage gaps (`.audits/spec-readiness/2026-Q4.md` C-W12–W21, under `spec/project/`) have MUST and SHOULD bullets that no acceptance criterion tests. After this feature, every such bullet in these specs is either tested by an acceptance criterion or carries a reasoned exception in the form F-22 defines. A reader who treats a spec's acceptance criteria as its gate, such as `spec-drift-audit`, then finds a testable outcome for every obligation the spec states.

The sweep applies the rule F-22 records and re-measures each spec's gaps against the current files, treating the audit's line lists as pointers only. Where a bullet can be made testable by sharpening its wording without changing its meaning, the sweep sharpens it. Every acceptance criterion it adds or changes in a spec's `en.md` is mirrored in its `de.md`. Specs in scope:

- `spec/project/feature/` (except the manual-fallback bullet at `en.md:72`, whose removal belongs to #892, C-W11)
- `spec/project/gdpr-audit-process/`
- `spec/project/github-actions-best-practices/`
- `spec/project/github-issue-templates/`
- `spec/project/image-boot-verification/`
- `spec/project/issue-batch-integration/`
- `spec/project/issue-orchestration/`
- `spec/project/linux-image-best-practices/`
- `spec/project/mission/`
- `spec/project/post-writing-style/`

## Acceptance criteria

- [ ] **acceptance-1** A `spec-readiness-reviewer` run over the 10 tranche-C specs reports no Requirement-to-acceptance-criterion coverage Warning, except for bullets carrying a reasoned exception in the F-22 form and the manual-fallback bullet at `spec/project/feature/en.md:72`, which #892 (C-W11) removes.
- [ ] **acceptance-2** The same run reports no stale-restatement Warning on a bullet the sweep added a criterion for or sharpened, so no new or changed criterion states a different rule than its bullet.
- [ ] **acceptance-3** Each tranche-C spec keeps the same requirement bullets and acceptance-criterion checkboxes in English and German.
- [ ] **acceptance-4** Every reasoned exception left in a tranche-C spec uses the F-22 form and states its reason.

## Test hooks

- **acceptance-1** — manual: dispatch `spec-readiness-reviewer` over the tranche-C spec list; count coverage Warnings outside reasoned exceptions and `feature/en.md:72` — pending
- **acceptance-2** — manual: the same run; count stale-restatement Warnings on bullets the sweep touched — pending
- **acceptance-3** — `tests/test_spec_translation_parity.py` — pending
- **acceptance-4** — manual: read each exception in the tranche-C specs, and confirm the list posted on #893 matches them — pending

## Consistency notes

The consistency check ran via the `feature-consistency-reviewer` agent (`agent_version: feature-consistency-reviewer@38a68bc8`) on 2026-12-13 over F-22 to F-26 together. It raised no `overlap` or `duplication` finding; no existing feature covers spec-readiness coverage or an acceptance-criterion sweep (F-1 to F-21 checked).

- **drift → `.audits/spec-readiness/2026-Q4.md`, #892 deferral** (`proceed`): established — `:259` defers C-W6 and C-W7 (`github-issue-templates`) and C-W8 (`github-actions-best-practices`, criterion at `:147` still exempts Renovate from the MUST at `:44`) to #892. Operator decision 2026-12-13: acceptance-2 is narrowed to bullets the sweep adds a criterion for or sharpens; #892 keeps its items.
- **drift → `spec/project/feature/en.md:72`** (`proceed`; the agent proposed `revisit-after #892 settles C-W11`): established — the manual-fallback MUST at `:72` says it must be removed once `feature-consistency-reviewer` ships, and it ships (audit C-W11 at `:180`, deferred at `:259`). Covering it would lock in a dead rule. Operator decision 2026-12-13: the bullet is excluded from this sweep and its removal stays with #892 (C-W11), so `proceed` replaces the proposal.
- **drift → `spec/project/feature/en.md`, acceptance-4** (`proceed`): established — `:66` requires acceptance criteria to be user-visible, not workflow gates. acceptance-4 first read "listed on issue #893", which is bookkeeping. It now checks the spec itself (every exception uses the F-22 form with a reason), and the #893 list moved to the test hook.

## Risks

- Depends on F-22: the exception form and the MAY exemption have to be in `spec/project/spec-readiness/` before this sweep starts.
- Sharpening a bullet's wording can change its meaning without anyone noticing. Each sharpening is named in the pull request so a reviewer can check it.
- The run keeps reporting the `feature/en.md:72` coverage gap until #892 removes that bullet; acceptance-1 excludes it explicitly.
- Stale restatements that #892 owns stay out of scope; a readiness run over these specs may still report them until #892 is decided.
- Size: 10 specs in two languages in one pull request may be hard to review.

## References

- `project/requirements/spec-ac-coverage.md` R2–R4, R6–R8
- `.audits/spec-readiness/2026-Q4.md` C-W12–W21
