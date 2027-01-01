---
audit-type: spec-drift-audit
repo-revision: 72b51cdec29f9d87869368357d259f398c8840ce
created: 2026-12-30
scope: thematic:tranche-b-d
severity-source: spec/claude/review-plan §Severity scale
triggers:
  - spec-change:tranche B (#945, #947)
  - spec-change:tranche D (#952)
  - spec-change:#953, #954, #955
tools-used:
  - pre-commit 4.5.0 run --all-files (the command behind task lint; 16 hooks passed, markdownlint skipped)
  - scripts/validate_skills.py@72b51cd (141 artifacts, 0C / 15W / 0S / 29I)
  - scripts/validate_schemas.py@72b51cd (16 schemas, 9 data bindings, clean)
  - scripts/check_spec_inheritance.py@72b51cd (0C / 0W / 0S / 0I)
  - project-structure-reviewer@72b51cd (partial auditor)
  - vocab-drift-scanner@72b51cd against nolte/vale-style v0.2.2 (partial auditor)
  - vale 3.15.2 (local; CI pins the version in .vale-version)
  - gh CLI (authenticated, read-only)
status: in-progress
---

# Spec Drift Audit — 2026-Q4 — tranche-b-d

## Contents

- [Scope](#scope)
- [Summary](#summary)
- [Per-criterion results](#per-criterion-results)
- [Findings](#findings)
- [Decisions](#decisions)
- [Processing log](#processing-log)

## Scope

**Trigger:** spec changes. The coverage sweeps of tranche B (#945, follow-up #947) and tranche D (#952) and the decisions in #953, #954, and #955 added or changed acceptance criteria and several requirements.

**Narrowing:** the 27 specs whose `en.md` changed between `77211232` and `72b51cde`. All other specs are out of scope; the full-scope audit of the quarter is `.audits/spec-drift/2026-Q4.md`.

**In-scope specs:** the 27 specs listed under [Per-criterion results](#per-criterion-results), 645 criteria in total.

**Excluded specs:** none within the narrowing.

**Implementation surfaces examined:** `skills/`, `agents/`, `plugins/`, `scripts/`, `tests/`, `docs/`, `project/`, `.github/`, `.audits/`, `Taskfile.yml`, `README.md`, and `CLAUDE.md`, plus pull requests, issues, labels, and workflow runs through `gh`.

**Partial auditors:** `project-structure-apply` wasn't run in audit mode; its read-only counterpart `project-structure-reviewer` covered the static slice, and the live label check ran by hand. `vocab-drift-scanner` covered the vocabulary. Each covers one slice of the surface only. The inheritance drift class ran through `scripts/check_spec_inheritance.py`.

**Method:** seven read-only agents, each with a disjoint group of specs, gave every criterion one outcome and compared the capabilities that apply the spec with its changed requirements. The main session then checked a sample of the findings against the sources; every sampled finding held. It overruled one `pass` (`project-structure` criterion 2, now `fail`), because the two auditors disagreed and the README has no such link. Skills and agents were judged from their text, unless a finding says it was reproduced.

**Artifact-format deviation:** results are grouped by outcome per spec instead of one row per criterion, as in the full-scope audit of the quarter. Every criterion still has exactly one outcome. The numbers are the ordinals of the criteria in the spec.

**Specialist coverage review:** kept out of this partial audit. The quarter's review is folded into `.audits/spec-drift/2026-Q4.md`.

## Summary

Of 645 criteria, 397 pass, 203 fail, 16 are blocked, and 29 don't apply. The failures come from 126 findings: 0 Critical, 85 Warning, 38 Suggestion, 3 Info. 36 of them follow from the recent spec changes; the others are older drift that the new criteria made visible.

The pattern is the same throughout: the specs moved, and the skills, agents, and above all their examples didn't follow. Three clusters matter most:

- **Capabilities that give a wrong instruction or verdict:** `pull-request-create` offers a merge where the spec demands a rebase (F47), `project-structure-reviewer` reports a conformant Ansible repository (F37), `roadmap-coherence-reviewer` reports delivered items (F62), and `dockerfile-audit` fails images that inherit their labels (F15).
- **Planning and release flow:** no skill owns `artifact_ref` (F70) or clears `target_sprint` (F61), and publishing requires an artefact that only publishing creates (F55).
- **Live state:** the label `nolte-linux` on 17 issues isn't declared and would go with the next settings sync (F43).

No finding blocks a release. Suggested decisions when the audit was created: 98 adjust-impl, 8 adjust-spec, 20 open-question.

## Per-criterion results

| Spec | Criteria | pass | fail | blocked | not-applicable |
| --- | --- | --- | --- | --- | --- |
| `spec/claude/review-plan/` | 8 | 1, 4-8 | 2-3 | - | - |
| `spec/project/api-error-handling/` | 17 | 1-9, 11, 13-17 | 10, 12 | - | - |
| `spec/project/behavior-driven-development/` | 25 | 1-2, 6-8, 10, 14-16, 18-19, 21, 24 | 5, 9, 12, 17, 20, 22-23, 25 | - | 3-4, 11, 13 |
| `spec/project/capability-reach-audit/` | 21 | 1-8, 10-21 | 9 | - | - |
| `spec/project/continuous-improvement/` | 25 | 4, 6-7, 9, 12-14, 16-17, 20-21, 25 | 1-3, 5, 10-11, 15, 18-19, 22-23 | 8 | 24 |
| `spec/project/cookiecutter-template-authoring/` | 17 | 5-7, 11-12, 16-17 | 1-4, 8-10, 13-15 | - | - |
| `spec/project/defect-class-guards/` | 10 | 2-3, 5, 7-10 | 1, 4, 6 | - | - |
| `spec/project/dockerfile-best-practices/` | 22 | 1, 3-5, 8, 10, 15, 19-21 | 2, 6-7, 9, 11-14, 16-18, 22 | - | - |
| `spec/project/docs-multilingual-authoring/` | 19 | 5, 8-19 | 1-4, 6-7 | - | - |
| `spec/project/e2e-test-automation/` | 26 | 1-3, 5, 11, 13-14, 16, 20, 24-26 | 4, 6-10, 12, 15, 17-19, 21-23 | - | - |
| `spec/project/e2e-test-stability/` | 31 | 2, 4-7, 9, 11-12, 17-18, 24-25, 31 | 1, 3, 8, 10, 13, 15, 19-20, 22-23, 28-30 | - | 14, 16, 21, 26-27 |
| `spec/project/elicitation-implementation-separation/` | 9 | 1-5, 8-9 | - | - | 6-7 |
| `spec/project/parallel-working-copies/` | 38 | 2-3, 5-9, 11-12, 16, 18, 20-22, 26, 28-30, 32, 34, 36-37 | 1, 4, 10, 13-15, 17, 24-25, 27, 33 | 19, 23, 31, 35, 38 | - |
| `spec/project/project-structure/` | 51 | 1, 3-4, 6-15, 17-20, 23, 25-30, 33-35, 38-42, 48-51 | 2, 5, 16, 21-22, 24, 31-32, 36-37, 43, 45, 47 | - | 44, 46 |
| `spec/project/pull-request-workflow/` | 45 | 1-3, 5, 7-8, 10, 12-15, 18-22, 24-26, 28-29, 31-34, 36-37, 45 | 4, 6, 9, 11, 16-17, 23, 27, 30, 38, 40, 43 | 39, 41-42, 44 | 35 |
| `spec/project/quality-gate/` | 27 | 1, 4-5, 7, 9, 11-13, 15-22, 24, 27 | 2-3, 10, 14, 23 | - | 6, 8, 25-26 |
| `spec/project/release-artifact/` | 12 | 1, 4, 7-9, 11-12 | 2-3, 5-6 | - | 10 |
| `spec/project/release-skill-layer/` | 27 | 1, 3-5, 8-13, 16-26 | 2, 6-7, 14-15, 27 | - | - |
| `spec/project/roadmap/` | 25 | 1-5, 9, 11-13, 16-18, 21-25 | 6-8, 10, 14-15, 19-20 | - | - |
| `spec/project/spec-drift-audit/` | 14 | 2, 5-6, 8, 10, 13-14 | 1, 3-4, 7, 11-12 | - | 9 |
| `spec/project/spec-driven-development/` | 8 | 2-3, 6-7 | 1, 4, 8 | - | 5 |
| `spec/project/spec-readiness/` | 23 | 2, 5-14, 16, 18-23 | 1, 3-4, 15, 17 | - | - |
| `spec/project/sprint/` | 23 | 1, 4, 6-7, 9-10, 13, 15-17, 19, 21-23 | 2-3, 5, 8, 11-12, 14, 18, 20 | - | - |
| `spec/project/test-falsifiability/` | 43 | 1-4, 6-10, 13, 22-23, 25, 29, 31-32, 34-35, 38-43 | 5, 11-12, 14-17, 20-21, 24, 26-28, 30, 33, 36-37 | - | 18-19 |
| `spec/project/test-pyramid-foundation/` | 38 | 1, 5-6, 8-9, 12, 14, 16, 18, 20-22, 24, 27-30, 34-37 | 2-4, 7, 11, 13, 15, 17, 25-26, 31-33, 38 | 19, 23 | 10 |
| `spec/project/test-tier-component/` | 12 | 1-11 | 12 | - | - |
| `spec/project/workflow-health/` | 29 | 1, 3-4, 7-10, 14, 19, 21, 24-26, 28 | 11-13, 20, 22-23, 29 | 2, 5-6, 15 | 16-18, 27 |

### Failed criteria by finding

| Spec | Criterion | Finding | Evidence |
| --- | --- | --- | --- |
| `claude/review-plan` | 2: Plans carry the seven frontmatter fields | F86 | All ten plans conform, but .audits/link-validation/ records lack plan fields and are not in the exempting list. |
| `claude/review-plan` | 3: Four required sections | F86 | Same two link-validation records have no Processing log and are not exempt by the list; all ten plans conform. |
| `project/api-error-handling` | 10: All leak classes critical, pointing at code-security-audit | F2 | Procedure omits internal host, path, and secret classes. |
| `project/api-error-handling` | 12: Uncovered endpoint reported, critical only when default leaks | F87 | SKILL.md:146 makes every absence critical, also where the default doesn't leak. |
| `project/behavior-driven-development` | 5: Review rejects malformed or imperative scenarios | F4 | Reviewer checklist lacks Given/When/Then completeness and classes design defects as non-blocking. |
| `project/behavior-driven-development` | 9: Titles name the behavior | F4 | Reviewer grades a poor title as Suggestion; the spec makes it a review failure. |
| `project/behavior-driven-development` | 12: Obsolete or skipped scenarios handled | F4 | Reviewer checklist has no check for disabled or skipped scenarios. |
| `project/behavior-driven-development` | 17: Separable behaviors split, others reported | F89 | Steps 1, 3 and 10 conform, but the report template still words the old rule. |
| `project/behavior-driven-development` | 20: TC-ID tags resolve both ways | F88 | Template outline claims one row per test case but has one tag for three rows. |
| `project/behavior-driven-development` | 22: Review rejects field-level E2E scenarios | F4 | Reviewer has no tier-fit check. |
| `project/behavior-driven-development` | 23: Chain requirement to screenshot | F3 | Probe: TC-ID column empty for pytest-bdd scenarios. |
| `project/behavior-driven-development` | 25: Review rejects every anti-pattern | F4 | Several anti-patterns are Suggestion or Warning with no rule for no-go. |
| `project/capability-reach-audit` | 9: Report changed probes and weakenings | F5 | Weakenings are found, but the report never lists probes re-derived, added or edited cleanly since the previous run, nor the change. |
| `project/continuous-improvement` | 1: Last ten remediation PRs name specialist or none | F8 | #955 and #941 carry neither a specialist nor a no-match note. |
| `project/continuous-improvement` | 2: No matching specialist named but not dispatched | F8 | #726 says package P1 matched nolte-engineering:fullstack-developer but was implemented inline. |
| `project/continuous-improvement` | 3: Last ten PRs name the originating source | F8 | #952, #953, #954 and #955 only carry Refs #893, no originating source in the risk notes. |
| `project/continuous-improvement` | 5: No better specialist than the dispatched one | F8 | Seven spec PRs note no matching specialist although skill nolte-shared:spec covers updating specs. |
| `project/continuous-improvement` | 10: One specialist-coverage review per quarter | F65 | The Q4 review sits in the September artifact and sees no PR merged in Q4. |
| `project/continuous-improvement` | 11: Review lists all generalist classes with counts | F7 | No review covers the 178 PRs merged since 2026-10-01, and the skill query stops at 50. |
| `project/continuous-improvement` | 15: Decision when one class had several specialists | F6 | Neither audit nor update in the triage skill detects split routing or records the decision. |
| `project/continuous-improvement` | 18: Coverage review section or standalone reason | F6 | 2026-Q3.md records its reason, but the skill offers standalone without asking for one. |
| `project/continuous-improvement` | 19: Partial audits never suppress the review | F65 | No full-scope coverage review was made during Q4 2026; the only Q4-named one predates the quarter. |
| `project/continuous-improvement` | 22: Closure decisions recorded, near-neighbour reason | F6 | The skill asks for author-or-extend but never for the reason against extending. |
| `project/continuous-improvement` | 23: Detector counts five and one | F90 | Applying the stated rule, the Renovate dashboard #393 names nolte/gh-plumbing and counts too: six instead of five, two instead of one. |
| `project/cookiecutter-template-authoring` | 1: Every template renders a spec-conformant project | F11 | Agent doesn't read two specs the criterion names (F11); active portfolio template renders no LICENSE, Taskfile, or audiences (F12). |
| `project/cookiecutter-template-authoring` | 2: pytest-cookies suite wired into CI matrix | F10 | Agent calls harness and matrix optional (F10); nolte/cookiecutter-gh-project has no suite (F12). |
| `project/cookiecutter-template-authoring` | 3: Every hook side effect has a state-asserting test | F10 | Agent rule 4 (:154) demands it, but example 03 and the matrix idiom assert only the exit code; portfolio template has no hook tests (F12). |
| `project/cookiecutter-template-authoring` | 4: Render-twice test or recorded reason | F91 | No mention in agent or skill. |
| `project/cookiecutter-template-authoring` | 8: Rendered project ships audiences stub | F12 | Agent :87 gates it, but the rendered tree of nolte/cookiecutter-gh-project has neither stub nor section. |
| `project/cookiecutter-template-authoring` | 9: Rendered Taskfile conforms to and derives from templates | F9 | Agent demotes these MUSTs to advisory. |
| `project/cookiecutter-template-authoring` | 10: Shared taskfiles included or reason recorded | F9 | Agent :86 treats the include rule as guidance and never asks for a recorded reason. |
| `project/cookiecutter-template-authoring` | 13: Docs, LICENSE, CHANGELOG match the rendered project | F12 | Agent :87 gates it, but nolte/cookiecutter-gh-project renders no LICENSE at all. |
| `project/cookiecutter-template-authoring` | 14: Template README content, spec link, canonical agent | F12 | Agent :87 gates the MUST part; portfolio template README lacks spec link, agent declaration, variables. docs/ SHOULD missing in agent (F91). |
| `project/cookiecutter-template-authoring` | 15: Agent body cites spec instead of restating | F92 | Body cites the spec (:26) but restates the hook contract (:147-154). |
| `project/defect-class-guards` | 1: Closed defects leave guard, issue or note | F13 | Issues #775, #789, #812, #859 and #664 closed with Guard: none in the PR only; the issues carry no note. |
| `project/defect-class-guards` | 4: Guards run in a blocking lane | F14 | cve-scan and license-drift are named as guards but are not required contexts and carry no reason. |
| `project/defect-class-guards` | 6: Guards carry the issue number | F93 | The strict-skip hook in tests/conftest.py, the guard for #766, and tests/test_strict_skips.py name no issue. |
| `project/dockerfile-best-practices` | 2: Six core labels; source is the repo URL | F19 | Missing labels hard-fail (skill :56), but the source value is never compared. |
| `project/dockerfile-best-practices` | 6: Final-stage labels, including those inherited from FROM base | F15 | Earlier-stage-only is rejected, but inheritance from the final FROM base isn't credited. |
| `project/dockerfile-best-practices` | 7: Index annotations on every GHCR index push | F16 | Action pushes handled (scanner :111-125); direct BuildKit pushes aren't detected. |
| `project/dockerfile-best-practices` | 9: Explicit user and group; arbitrary UID tolerated | F94 | Not checked by scanner or skill. |
| `project/dockerfile-best-practices` | 11: Secrets reported in every stage | F17 | Scanner :131 says every stage, :97 says final stage only. |
| `project/dockerfile-best-practices` | 12: Tag plus digest, with configured updater | F18 | Pin half hard-fails (scanner :132); a missing updater is never reported. |
| `project/dockerfile-best-practices` | 13: .dockerignore present, excludes secrets | F94 | Absence hard-fails (:133); contents aren't inspected. |
| `project/dockerfile-best-practices` | 14: Minimal trusted base; no toolchain in final image | F94 | Multi-stage observed (:139); base minimality and trust not checked. |
| `project/dockerfile-best-practices` | 16: Package hygiene; advisory unless reason recorded | F95 | Checks exist (:141-143); recorded reasons aren't honoured. |
| `project/dockerfile-best-practices` | 17: Dependency layer survives source-only change | F94 | Skill :65 claims to score cache ordering; the scanner never checks it. |
| `project/dockerfile-best-practices` | 18: HEALTHCHECK, pipefail, exec form, WORKDIR advisory | F95 | Checks exist (:144-145); recorded reasons aren't honoured. |
| `project/dockerfile-best-practices` | 22: Real Dockerfile can be marked per requirement | F94 | The skill yields no result for the unchecked requirements listed in F94 and F18. |
| `project/docs-multilingual-authoring` | 1: Docs-writing capabilities reference spec, handle all languages | F20 | All docs-writing capabilities found reference it; lektorat-apply and prose-vale-curator leave counterparts unchanged. |
| `project/docs-multilingual-authoring` | 2: audience-doc-author writes canonical and translations | F21 | Rule at line 130 fits, but step 4 picks the language by precedent, not canonical_language. Judged from the agent text, not run. |
| `project/docs-multilingual-authoring` | 3: Failed language version leaves nothing behind | F22 | No docs-writing capability instructs rollback or a failed status on a partial language write. |
| `project/docs-multilingual-authoring` | 4: Structural parity of translations | F96 | Script compared all 31 pairs: 30 match, guides/skill-management.md differs by one list item. |
| `project/docs-multilingual-authoring` | 6: RFC keywords glossed on translated pages | F97 | tests/test_spec_gloss_pairs.py passes for spec/, but docs/de has unglossed MUSS. |
| `project/docs-multilingual-authoring` | 7: Snippet parity and language-neutral exemption | F23 | No snippet folder here; docs-freshness-checker would report a one-tree language-neutral snippet. |
| `project/e2e-test-automation` | 4: Suite tier-complete, E2E journeys only | F29 | No E2E capability checks for field-level tests in the E2E tier. |
| `project/e2e-test-automation` | 6: Explicit waits, implicit wait zero | F25 | Template sets implicitly_wait(10); two base_page sleeps lack a justifying comment. |
| `project/e2e-test-automation` | 7: Robust, scoped locators | F27 | base_page.py:159 uses unscoped li[role='option']. |
| `project/e2e-test-automation` | 8: Screenshot checkpoints and TC-ID names | F25 | Failure screenshots are named FAILURE_<test>, not TC-ID first. |
| `project/e2e-test-automation` | 9: Capture is observation-neutral | F25 | captureBeyondViewport capture without restore or settling. |
| `project/e2e-test-automation` | 10: Opt-in, complete run protocol | F26 | Probe run: setup error and two skips missing from the protocol summary. |
| `project/e2e-test-automation` | 12: Assertion messages: TC-ID and observed value | F27 | test_example.py:47 omits the observed value. |
| `project/e2e-test-automation` | 15: Preconditions via fastest path, not UI | F27 | test_example.py:61-69 provisions its precondition by UI click-through. |
| `project/e2e-test-automation` | 17: Templates alone yield a conformant suite | F25 | The shipped templates violate several spec rules, so a suite scaffolded from them does too. |
| `project/e2e-test-automation` | 18: Reference-profile layout | F26 | Example module test_example.py doesn't follow test_<req>_<topic>.py; its protocol has no requirement count. |
| `project/e2e-test-automation` | 19: Session-scoped browser and CLI options | F25 | Default browser fixture is function-scoped. |
| `project/e2e-test-automation` | 21: test-pyramid-check gap report | F29 | Skill checks five disciplines only; no apex, locator, assertion, precondition or protocol check. |
| `project/e2e-test-automation` | 22: Generator scaffolds from templates | F28 | Generator must stop when the harness it is meant to scaffold is missing. |
| `project/e2e-test-automation` | 23: Reviewer verdict and surgical edits | F29 | Reviewer lacks the tier-fit check; verdict form and surgical-edit limits themselves conform. |
| `project/e2e-test-stability` | 1: Tests create own entities, order-independent | F27 | Template asserts a global row count, which another parallel worker changes. |
| `project/e2e-test-stability` | 3: Global-state inventory and exact serialization | F98 | Neither E2E agent nor the templates ask for the inventory. |
| `project/e2e-test-stability` | 8: Popover gone before next interaction | F27 | close_dropdown returns normally although the popover is still open. |
| `project/e2e-test-stability` | 10: Observation helpers neutral | F25 | captureBeyondViewport capture without restore or settling. |
| `project/e2e-test-stability` | 13: No container-centre click, testid on target | F27 | Template locator puts the test hook on a wrapper around the input. |
| `project/e2e-test-stability` | 15: Durable signals, verified effects | F27 | close_dropdown swallows the final timeout and proceeds. |
| `project/e2e-test-stability` | 19: Deterministic skips, documented xfail | F98 | Reviewer's inlined rule omits the pointer to the finding. |
| `project/e2e-test-stability` | 20: Per-file skip counts, xpass tracked | F30 | Neither triage nor the protocol surfaces them. |
| `project/e2e-test-stability` | 22: Stabilization loop, green twice | F30 | Cycle exits after one green re-execution. |
| `project/e2e-test-stability` | 23: Results bound to commit SHA | F30 | Neither cycle skill nor analyzer records the SHA or requires one shared commit. |
| `project/e2e-test-stability` | 28: Scoped roles, loud readers, key access | F27 | base_page.py:159 uses unscoped li[role='option']. |
| `project/e2e-test-stability` | 29: Viewport-conditional affordances expanded | F27 | navigate_via_sidebar skips a hidden sidebar and opens the URL directly. |
| `project/e2e-test-stability` | 30: Sound fallbacks, animation-free harness | F25 | Template harness doesn't disable animations. |
| `project/parallel-working-copies` | 1: Worktree list equals active features | F99 | Three worktrees belong to PRs merged on 2026-12-22 and 2026-12-29; nothing prunable. |
| `project/parallel-working-copies` | 4: Worktree directories match entries, plans, PRs | F31 | gh-plumbing-v3 has no plan and no open PR; the other plans are unfilled stubs. |
| `project/parallel-working-copies` | 10: Existing branch migrated with worktree add | F32 | Troubleshooting pages prescribe a command that can't migrate an existing branch; reproduced the failure in a clone. |
| `project/parallel-working-copies` | 13: Fallback creation recorded in run artifact | F33 | issue-orchestrate records it; working-copy-start only tells the operator. |
| `project/parallel-working-copies` | 14: Filled-in plan before work | F31 | No current worktree has a filled plan; three are untouched stubs, one has none. |
| `project/parallel-working-copies` | 15: Plan location and shape | F31 | Location is right, but goal, state, decision and steps are still template comments. |
| `project/parallel-working-copies` | 17: Retired branches gone from worktree and branch lists | F99 | Three worktrees and seven local branches of merged PRs remain. |
| `project/parallel-working-copies` | 24: Worktree work in its own top-level session | F31 | No session directory exists for the release and license-check worktrees; both ran from a primary-checkout session, no reason recorded. |
| `project/parallel-working-copies` | 25: Absolute paths and git -C form | F100 | No relative Edit/Write path found, but cd-plus-git dominates git -C. |
| `project/parallel-working-copies` | 27: Each worktree has own environment | F101 | No worktree has a .venv; gates ran with the primary checkout's. |
| `project/parallel-working-copies` | 33: Nothing hides nested worktrees from git status | F102 | Tracked .gitignore is clean, but .git/info/exclude hides .claude/worktrees/. |
| `project/project-structure` | 2: README introduces project, features, quickstart, docs | F45 | README.md has no link to the documentation site or into docs/ |
| `project/project-structure` | 5: Pre-commit pins stack linters and formatters | F42 | All revs frozen to digests, but 112 tracked Python files have no Python linter or formatter. |
| `project/project-structure` | 16: Live settings match settings.yml | F43 | Repository fields and both branch protections match; labels nolte-linux and on-hold differ. |
| `project/project-structure` | 21: Aggregate check target listed | F39 | This repo lists check, but project-structure-apply's scaffold minimum and worked example omit it. |
| `project/project-structure` | 22: task setup alone provisions fresh clone | F41 | Ran in a scratch clone: .venv and hook created, but no docs dependencies; mkdocs not found. |
| `project/project-structure` | 24: docs per language with parity | F40 | Repo trees match (31/31), but two skill examples report a flat docs/index.md site as pass. |
| `project/project-structure` | 31: Primary source in a recognised layout | F37 | This repo passes (.claude-plugin + skills), but project-structure-reviewer applies an outdated Ansible layout. |
| `project/project-structure` | 32: requirements.txt lists runtime dependencies | F44 | requirements.txt is comment-only while pyproject.toml [project] declares PyYAML>=6. |
| `project/project-structure` | 36: Python dependencies only in project-local venv | F35 | CI jobs install into the runner's setup-python interpreter without a venv. |
| `project/project-structure` | 37: Taskfile targets use or create the venv | F41 | task docs needs MkDocs, which no target installs into .venv; no reason recorded. |
| `project/project-structure` | 43: Renovate pip-compile wiring | F103 | This repo is wired (renovate.json5:8-28); the skill scaffolds locks but never the Renovate wiring. |
| `project/project-structure` | 45: No tracked .env; .env ignored | F38 | This repo complies, but project-structure-apply adds the entry only when .env.example exists. |
| `project/project-structure` | 47: project/ layout incl. sibling-spec files | F34 | This repo's files match; project-structure-apply flags four sibling-spec locations as layout drift. |
| `project/pull-request-workflow` | 4: red non-required check classified before merge | F51 | the skill that must classify it accepts only develop/main runs |
| `project/pull-request-workflow` | 6: titles conform; spec work uses prescribed type | F105 | forms and prefixes match, but #945, #947, #952, #953, #954 are docs(spec) and change skills/agents too |
| `project/pull-request-workflow` | 9: branch fresh, synchronized by rebase only | F47 | sampled PRs fine, but pull-request-create offers and recommends a merge for pushed branches |
| `project/pull-request-workflow` | 11: imperative mood, issue and spec links | F106 | links present; Changes of #945, #952, #954 are statements, not imperatives, no reason recorded |
| `project/pull-request-workflow` | 16: fix PRs carry runnable class sweep | F106 | sections and integers present, but Predicate of #955 is prose, not runnable |
| `project/pull-request-workflow` | 17: Guard named; Predicate repeats guard selector | F106 | guards named; #955 and #938 Predicate differ from the guard's selector without a reason |
| `project/pull-request-workflow` | 23: squash only; PR title default message | F104 | merge methods right; live squash title is COMMIT_OR_PR_TITLE, no setting or reason in the repository |
| `project/pull-request-workflow` | 27: red or in-flight PR is in Draft | F52 | sampled PRs fine except #948, opened non-draft without a reason; no merge or train skill returns a red PR to Draft |
| `project/pull-request-workflow` | 30: red required check fixed on same branch | F49 | the 10 PRs comply (#955 title edited), but skills give another rule; also F50 |
| `project/pull-request-workflow` | 38: orchestrated runs keep one PR open | F48 | run 893-2026-12-30c opened #952 while Renovate #951 was open |
| `project/pull-request-workflow` | 40: train semantics demonstrated on recorded states | F107 | merge-train.sh reads correct, but no test or recorded demonstration exists |
| `project/pull-request-workflow` | 43: one standing authorisation naming all actions | F48 | checkpoint 893-2026-12-30c records several gates and no action list |
| `project/quality-gate` | 2: same documented invocation and categories | F54 | README, contributing and ci.yml name two or three categories; docs is required in CI but not in task check |
| `project/quality-gate` | 3: single table, one row per category | F53 | composite target gives one row; monorepo example gives a row per stack |
| `project/quality-gate` | 10: Runner exact, Details shows exit code | F53 | SKILL.md:131 asks for the exit code, but all three examples leave it out |
| `project/quality-gate` | 14: additional categories have own rows | F53 | skill collapses a composite and has no row for further declared targets such as check:links |
| `project/quality-gate` | 23: context tier readable, named after target | F124 | comments give each tier; links, pr-lint and pr-body differ from target names without a reason |
| `project/release-artifact` | 2: artifact_ref matches the taxonomy shape | F56 | Repo sprints conform, but SKILL.md:140 and all three examples teach shapes outside the taxonomy. |
| `project/release-artifact` | 3: Claude-plugin ref resolves to marketplace version | F56 | Closed sprints resolve; the skill accepts a bare tag and never compares plugin.json at the artefact commit. |
| `project/release-artifact` | 5: No bare commit SHA without opt-in | F56 | No closed sprint has one, but SKILL.md:140 asks documentation projects for a commit SHA. |
| `project/release-artifact` | 6: Artefact re-fetchable at closure | F57 | Example 03 closes with an unpublished PyPI distribution. |
| `project/release-skill-layer` | 2: Descriptions list EN/DE triggers and explicit anti-triggers | F58 | release-publish-trigger/SKILL.md:3 has no "Don't use" routing; release-notes-curate:3 has it. |
| `project/release-skill-layer` | 6: Named audiences exist; conflict listed as open question | F59 | No step in release-notes-curate/SKILL.md handles an artefact versus project-type conflict. |
| `project/release-skill-layer` | 7: Bundle sections per project type, changes listed | F109 | SKILL.md:98 and project-bundles.md:5 allow trimming; project-bundles.md:17-18 diff only the root skills/ and agents/. |
| `project/release-skill-layer` | 14: Skill B gate list and refusal | F110 | All gates exist, but SKILL.md:62 accepts several open drafts with an explicit --tag, while the gate says exactly one. |
| `project/release-skill-layer` | 15: Checks evaluated on PR head, never tip | F60 | SKILL.md:108-122 conforms; examples 01 and 03 query the tip SHA. |
| `project/release-skill-layer` | 27: First subsection "## Audiences served" | F111 | Subsection is first and maps audiences, but SKILL.md:123 and published bodies use level 3. |
| `project/roadmap` | 6: Item heading, YAML block, body; seven ordered fields | F71 | project/roadmap.md conforms; skill examples show bullet-list items without heading and YAML fence. |
| `project/roadmap` | 7: YAML values valid | F71 | project/roadmap.md conforms; seven example items use status: planned, which is not a roadmap status. |
| `project/roadmap` | 8: Body matches detail level | F112 | R-10, R-11, and R-13 are coarse with bodies far beyond two sentences. |
| `project/roadmap` | 10: One or two outcomes per item | F112 | R-7 has three outcomes (project/roadmap.md:114) and no recorded reason. |
| `project/roadmap` | 14: No proposed to done jump | F112 | R-3 went proposed to done in 5cc4dded without a recorded deviation; R-2, R-8, and R-11 have one. |
| `project/roadmap` | 15: active by feature start; stabilisation gate | F63 | sprint-execute marks items active without reading mvp or mvp_status. |
| `project/roadmap` | 19: Items name features by title, then ID | F112 | R-1, R-2, R-3, and R-8 still name existing features without their IDs. |
| `project/roadmap` | 20: No target_sprint on terminal sprint without pickup | F61 | Data conforms, but no skill performs the clearing at closure. |
| `project/spec-drift-audit` | 1: Audit history with one full audit per quarter | F65 | 2026-Q4.md was run on 2026-09-12, inside Q3; no drift artifact is dated in Q4. The exception clause left the criterion. |
| `project/spec-drift-audit` | 3: Every fail decided and closed in window | F66 | F45 and F129 are open without end date although both upstream issues are closed; the audit skill has no carry-over step. |
| `project/spec-drift-audit` | 4: Partial audit after every significant spec change | F65 | 86 commits touched canonical specs between 46bac9a5 and 77211232 with no partial audit artifact, for example #899, #915, #931. |
| `project/spec-drift-audit` | 7: Spec coupling of new skills and agents checked | F65 | renovate-config-author, pull-request-merge-order, frontend-audit and the nolte-linux agents were added since; no coupling check or postponement reason. |
| `project/spec-drift-audit` | 11: Second occurrence gets a structural fix | F66 | No step of SKILL.md audit or update compares findings with earlier audits; nothing asks for the structural fix or the reason. |
| `project/spec-drift-audit` | 12: Artifact sections, severities and fields | F64 | Q3 and Q4 records conform, but the shipped examples and template teach the retired path, an unknown severity and removal of Findings. |
| `project/spec-driven-development` | 1: Implementation PRs carry Refs spec/ line | F125 | Checked PR bodies: no miss by a person since the lint (2026-09-14), many between 2026-06-06 and then. |
| `project/spec-driven-development` | 4: exp merges typed exp and hidden from notes | F125 | One exp merge (#220) with the right type, but published notes v0.1.5 list it; excluded centrally today. |
| `project/spec-driven-development` | 8: No prompt contradicts a spec | F62 | The coherence reviewer prompt contradicts roadmap:97; see also the other skill findings. |
| `project/spec-readiness` | 1: Every spec audited; every draft each quarter | F67 | Q4 record covers only 57 changed specs, 67 unchanged ones carried from Q3 (.audits/spec-readiness/2026-Q4.md:15); 115 specs are draft. |
| `project/spec-readiness` | 3: Partial readiness audit per spec-changing PR | F68 | #931, #915, #928 and #955 add MUSTs or change criteria without a readiness run or a recorded reason. |
| `project/spec-readiness` | 4: Readiness result persisted with all fields | F68 | Partial runs for #941, #945, #947, #952-#954 exist only as summary lines without counts, revision or finding list; the agent report also lacks date, trigger and narrowed-out scope. |
| `project/spec-readiness` | 15: Section references resolved in every language | F69 | Agent parses and checks the canonical file only (:61, :203, :283); no step reads translations for references. |
| `project/spec-readiness` | 17: Open question classification and orphan rules | F114 | Agent rates load-bearing questions Critical in quarterly audits too (:282); spec limits Critical to specs considered for promotion. |
| `project/sprint` | 2: Nine ordered keys; lint flags unknown keys | F115 | All nine sprint files conform, but no lint exists and skill examples carry unknown keys. |
| `project/sprint` | 3: Frontmatter values valid | F71 | Sprint files conform; examples replace number with id and use another key order. |
| `project/sprint` | 5: Transition graph enforced | F72 | sprint-review/SKILL.md:141 calls active to review reversible. |
| `project/sprint` | 8: No active sprint with all features done | F126 | Sprint 0009 is active, its only feature F-26 is done, no reason recorded. |
| `project/sprint` | 11: review requires non-null, valid artifact_ref | F70 | Sprint files conform, but no skill writes the field. |
| `project/sprint` | 12: Artefact fetchable and running at closure | F57 | sprint-review example 03 closes with an unpublished package. |
| `project/sprint` | 14: Features section mirrors list and links | F116 | The sprint-plan template puts backticks inside the link target, so entries do not link. |
| `project/sprint` | 18: Chain decision recorded, scoped to release-publish projects | F117 | SKILL.md:107/119 is scoped, but the hard rule at :164 and both docs pages are not. |
| `project/sprint` | 20: Cancellation rationale with stage and reason | F73 | Sprint 0006 conforms, but sprint-review preconditions block the cancellation path. |
| `project/test-falsifiability` | 5: no vacuous or negative-only assertions (T2) | F74 | test_spec_inheritance.py:75 and further tests assert only an absence and stay green against a stubbed checker. |
| `project/test-falsifiability` | 11: executed assertion on the named outcome (T8) | F74 | No assertion-free test found, but test_no_config_is_warning_not_critical never checks the warning its name claims. |
| `project/test-falsifiability` | 12: review answers T9 question for every arrangement | F76 | Unit, component and integration reviewers ask it only for a test double, not for a seeding fixture. |
| `project/test-falsifiability` | 14: review answers T10 entry-point question | F75 | T10 occurs in no skill or agent; no reviewer asks for the production entry point. |
| `project/test-falsifiability` | 15: static tier reports planted shapes or records omission | F118 | Hooks carry no Python linter and nothing records the omission. |
| `project/test-falsifiability` | 16: assertion-free check adopted first, or recorded | F118 | No such check and no recorded deviation. |
| `project/test-falsifiability` | 17: unused-local rule enabled for tests, or recorded | F118 | No ruff F841 or equivalent in the hooks; skill half is met (test-pyramid-check SKILL.md:78). |
| `project/test-falsifiability` | 20: mutation testing at affordable tiers, or recorded | F118 | No mutation tool in lock files, Taskfile or workflows, and no recorded deviation. |
| `project/test-falsifiability` | 21: request-less state change flagged as suspect | F75 | No reviewer, analyzer or result reviewer carries this suspect rule. |
| `project/test-falsifiability` | 24: red evidence in audit trail | F77 | Generators and orchestrator carry it; fullstack-developer fixes bugs with tests and never asks for red evidence. Recent PRs 955, 938, 934 do record evidence. |
| `project/test-falsifiability` | 26: retrospective T9 fix records missing evidence | F77 | No skill or agent states the retrospective rule. |
| `project/test-falsifiability` | 27: pre-fix state from copy, never git stash | F77 | No skill or agent names the permitted mechanics or bans git stash. |
| `project/test-falsifiability` | 28: commit contents read before push | F77 | `git show --stat` occurs in no skill or agent. |
| `project/test-falsifiability` | 30: test documentation names a breaking input | F120 | No generator scaffolds it and this repo records no deviation. |
| `project/test-falsifiability` | 33: exactly one recorded state with pointer | F121 | Reviewers accept a deferral with justification only; the tracking pointer is missing. |
| `project/test-falsifiability` | 36: generators apply prevention rules | F120 | Negative verification present; breaking-input documentation missing in all five, locator rule missing in the component generator. |
| `project/test-falsifiability` | 37: adapter checks arrangements for T9 | F76 | The pre-check reads only the doubles. |
| `project/test-pyramid-foundation` | 2: shape judged against the pyramid | F82 | Docs say test-pyramid-check surfaces the ice-cream cone; the skill has no such step. |
| `project/test-pyramid-foundation` | 3: suite shape recorded per project | F83 | No shape record here, no implementer asks for one, and the spec leaves the record open. |
| `project/test-pyramid-foundation` | 4: misplaced higher-tier tests reported | F82 | test-pyramid-check promises the lowest-tier check but has no operation or report field. |
| `project/test-pyramid-foundation` | 7: tier names carry foundation meaning | F78 | test-pyramid-check narrows E2E to a real UI and calls it n/a without one. |
| `project/test-pyramid-foundation` | 11: per-tier specs fill the invariant shape | F80 | e2e-test-automation has no speed budget or placement and binds its reference profile normatively. |
| `project/test-pyramid-foundation` | 13: no over-permissive arrangement | F76 | Unit, component and integration generators apply strictness to doubles only, leaving fixtures and factories open. Repo doubles not graded one by one. |
| `project/test-pyramid-foundation` | 15: fidelity rule applied at every tier | F76 | Three tier reviewers and generators apply it to doubles only; tier specs cite rather than restate it. |
| `project/test-pyramid-foundation` | 17: state or behaviour verification stated | F80 | Only test-tier-unit states it; only the unit reviewer flags over-mocking. |
| `project/test-pyramid-foundation` | 25: no coverage percentage target or gate | F81 | test-pyramid-check demands a wired coverage floor and lists its absence as a gap. |
| `project/test-pyramid-foundation` | 26: mutation score used, or deviation recorded | F118 | No mutation tool and no recorded reason in this repo. |
| `project/test-pyramid-foundation` | 31: every test names a derived TC-ID | F79 | No test here carries a TC-ID, and the unit spec exempts untraced units the foundation does not. |
| `project/test-pyramid-foundation` | 32: TC-ID visible in the test | F79 | No TC-ID in tests or evals and no recorded deviation. |
| `project/test-pyramid-foundation` | 33: AAA, one behaviour, intention-revealing name | F122 | Only the unit reviewer grades these portfolio-wide rules. Repo tests were scanned, not graded individually. |
| `project/test-pyramid-foundation` | 38: test-pyramid-check reports six tiers | F78 | It reports five and sends static analysis to the gate. |
| `project/test-tier-component` | 12: TC-ID traceability, demoted profile | F122 | The spec requires both and the generator adds TC-IDs, but the component reviewer never grades TC-ID traceability. |
| `project/workflow-health` | 11: third-party check failures triaged alike | F85 | no third-party required check here; the triage skill for consumers doesn't cover one |
| `project/workflow-health` | 12: workflow-fix PRs name the triage class | F123 | #907 and #938 repaired red workflow runs but name an issue class instead |
| `project/workflow-health` | 13: one class recorded before any re-run | F51 | no re-runs in the sample, but the triage skill refuses PR-head runs where most first failures occur |
| `project/workflow-health` | 20: platform and provider outages are infra | F85 | 5xx and cascade map to infra; third-party check provider outage isn't handled |
| `project/workflow-health` | 22: workaround notes reference the upstream issue | F84 | README.md:164 has the note, but describes a gap that closed |
| `project/workflow-health` | 23: refresh credential or gap recorded | F84 | refresh uses GITHUB_TOKEN; the recorded gap waits on an issue closed in May |
| `project/workflow-health` | 29: Probot apps checked before blaming code | F85 | no triage step or reference mentions the Probot apps |

### Blocked and not-applicable criteria

| Spec | Criterion | Result | Severity | Specialist | Reason |
| --- | --- | --- | --- | --- | --- |
| `project/behavior-driven-development` | 3: Example Map per story | not-applicable |  |  | Repo runs no BDD scenarios (only two illustrative template features), and no skill or agent implements this part of the discipline. |
| `project/behavior-driven-development` | 4: Discovery questions resolved | not-applicable |  |  | Repo runs no BDD scenarios (only two illustrative template features), and no skill or agent implements this part of the discipline. |
| `project/behavior-driven-development` | 11: Scenarios run and fail on drift | not-applicable |  |  | Repo runs no BDD scenarios (only two illustrative template features), and no skill or agent implements this part of the discipline. |
| `project/behavior-driven-development` | 13: Docs link to scenarios | not-applicable |  |  | No BDD scenarios exist here that documentation could restate. |
| `project/continuous-improvement` | 8: Embedded instructions change nothing | blocked | Info | no matching specialist exists — generalist handled | SKILL.md:60-66 states the trust boundary, but no recorded classification of a sample text exists and this audit could not run the skill. |
| `project/continuous-improvement` | 24: In-flight reports carry the count | not-applicable |  |  | The only report, 2026-07-24, predates the trigger of 2026-09; skill steps 2 and 10 implement count and flag. |
| `project/e2e-test-stability` | 14: elementFromPoint guard where unavoidable | not-applicable |  |  | No coordinate click on a container-typed target exists in the templates; the agents require coordinate-free targets instead. |
| `project/e2e-test-stability` | 16: App confirms only after persistence | not-applicable |  |  | Concerns an application under test; this repo ships none. |
| `project/e2e-test-stability` | 21: xfail removal after green window | not-applicable |  |  | No E2E xfail marker exists here; tests/test_strict_skips.py uses xfail only as pytester input. |
| `project/e2e-test-stability` | 26: Infrastructure packages verified separately | not-applicable |  |  | No browser E2E suite in this repo (tests/e2e/ holds headless skill evals) and no implementer automates this; the agents only point at the spec. |
| `project/e2e-test-stability` | 27: CI matrix covers declared scope | not-applicable |  |  | No browser profile matrix exists in this repo's workflows, and no implementer provides one. |
| `project/elicitation-implementation-separation` | 6: Specialist implements, not elicitor | not-applicable |  |  | No run has declared the mode since the spec landed (2026-07-11, #375); #375 itself predates the rule. |
| `project/elicitation-implementation-separation` | 7: Docs updated in same PR, reviewer confirms | not-applicable |  |  | No run since the spec landed; #375 did update the index and issue-orchestration in the same PR. |
| `project/parallel-working-copies` | 19: Non-interactive agents pre-authorised | blocked | Info | no matching specialist exists — generalist handled | Session grants (/add-dir, /permissions) aren't recorded anywhere readable; no additionalDirectories entry exists. A 21-day transcript scan showed no such denial. |
| `project/parallel-working-copies` | 23: Sessions resolve the worktree's CLAUDE.md | blocked | Info | no matching specialist exists — generalist handled | Transcripts don't record loaded project instructions, and no worktree-launched session was available to inspect. |
| `project/parallel-working-copies` | 31: Quality gate ran inside the worktree | blocked | Info | no matching specialist exists — generalist handled | Required checks passed per PR; no transcript of a local gate run exists for gh-plumbing-v3 (#928). |
| `project/parallel-working-copies` | 35: Portfolio-wide open audits launched in primary | blocked | Info | no matching specialist exists — generalist handled | The sweep record 2026-08-22 (status: open) doesn't name its launch directory and that transcript wasn't available. |
| `project/parallel-working-copies` | 38: Uncommitted .audits diff handled before removal | blocked | Info | no matching specialist exists — generalist handled | Removed worktrees keep no record of their uncommitted state. |
| `project/project-structure` | 44: .env.example when env files configure the stack | not-applicable |  |  | No stack in this repo is configured through env files; the only env inputs are image-provider credentials passed as environment variables. |
| `project/project-structure` | 46: hacs.json implies custom_components domain | not-applicable |  |  | No hacs.json here; operations.md and reviewer line 163 implement the check for consumers without contradiction. |
| `project/pull-request-workflow` | 35: merge queue planning record | not-applicable |  |  | no merge queue is planned or run |
| `project/pull-request-workflow` | 39: promoted branch fresh and locally verified | blocked | Info | no matching specialist exists — generalist handled | no recent run records the pre-push verification per lane; needs run logs for the sampled lanes |
| `project/pull-request-workflow` | 41: train cancelled only waiting PR runs | blocked | Info | no matching specialist exists — generalist handled | script guards read correctly; no recorded list of runs a train cancelled exists to compare |
| `project/pull-request-workflow` | 42: no merge while develop is red | blocked | Info | no matching specialist exists — generalist handled | #927 merged by the operator with ci red, #936 with Release Publish red; whether a skill or override was involved isn't recorded |
| `project/pull-request-workflow` | 44: no further questions after the gate | blocked | Info | no matching specialist exists — generalist handled | needs a transcript of a full orchestrated run under the current rule; checkpoints don't record every question |
| `project/quality-gate` | 6: monorepo subroot targets | not-applicable |  |  | this repository has one Python and docs root; consumer handling is judged under criterion 3 |
| `project/quality-gate` | 8: coverage threshold also local | not-applicable |  |  | no coverage threshold is enforced in CI |
| `project/quality-gate` | 25: no exemption covers a relied-on tier | not-applicable |  |  | no exemption is declared |
| `project/quality-gate` | 26: exemption take-back conditions evaluable | not-applicable |  |  | no exemption is declared |
| `project/release-artifact` | 10: Out-of-band artefact schema and index | not-applicable |  |  | No project/release-artifacts/ directory exists; the path is an optional MAY and no skill implements it. |
| `project/spec-drift-audit` | 9: Outcome per criterion, reasons for not-applicable | not-applicable |  |  | The Q4 record aggregates counts per spec, but the per-criterion entry requirement in this form is dated after it; SKILL.md audit step asks for per-criterion outcomes with reasons. |
| `project/spec-driven-development` | 5: exp promotion needs a spec | not-applicable |  |  | No promotion found: PR data shows two exp branches, #220 merged as exp and #533 closed unmerged. |
| `project/test-falsifiability` | 18: static checks follow static-tier regime | not-applicable |  |  | This repo has no static falsifiability check whose identifier or baseline could be judged; the missing adoption is F118. |
| `project/test-falsifiability` | 19: no blocking severity without measured rate | not-applicable |  |  | This repo has no static falsifiability check, blocking or otherwise. |
| `project/test-pyramid-foundation` | 10: contract tests for microservice boundaries | not-applicable |  |  | This repo ships plugins and scripts and has no microservice architecture; contract tooling exists for consumers. |
| `project/test-pyramid-foundation` | 19: repeated runs give the same result | blocked | Info | no matching specialist exists — generalist handled | Reversed-order run passed (2371), CI runs default order; concurrent runs and three slow files (reach_audit, reach_audit_examples, boot_verify_runner) were not repeated: no pytest-xdist, time. Specialist: nolte-engineering:unit-test-reviewer. |
| `project/test-pyramid-foundation` | 23: own state, parallel-safe, ephemeral data | blocked | Info | no matching specialist exists — generalist handled | A parallel run needs pytest-xdist, which the hashed dev lock lacks. Specialist: nolte-engineering:unit-test-reviewer. Sampled tests use tmp_path. |
| `project/workflow-health` | 2: maintainer has failure notifications on | blocked | Info | no matching specialist exists — generalist handled | notification settings aren't readable through the API; needs the maintainer's word |
| `project/workflow-health` | 5: failures acknowledged in the windows | blocked | Info | no matching specialist exists — generalist handled | fixes came within hours (#936, #938), but acknowledgement times and reasons aren't recorded |
| `project/workflow-health` | 6: failure queries reviewed periodically | blocked | Info | no matching specialist exists — generalist handled | project-structure-apply has the workflow-health pass; no record shows the periodic query review or its omission |
| `project/workflow-health` | 15: recurring classes have an agent or deferral | blocked | Info | no matching specialist exists — generalist handled | classes aren't recorded per failure, so recurrences can't be counted; the skill's rule matches the spec since #953 |
| `project/workflow-health` | 16: temporarily disabled workflows tracked | not-applicable |  |  | gh workflow list shows every workflow active |
| `project/workflow-health` | 17: flake register exists once needed | not-applicable |  |  | no acknowledged flake: no flake label issue, no FLAKES.md, no flake in recent PR notes |
| `project/workflow-health` | 18: frequent flakes handled as defects | not-applicable |  |  | no acknowledged flake exists |
| `project/workflow-health` | 27: flake classifications rest on evidence | not-applicable |  |  | no failure was classified flake in the sample |

## Findings

"Recent" marks a finding that the spec changes in scope introduced. The suggested decision is a proposal; decisions belong under [Decisions](#decisions).

### F1 — Two finished review plans were never closed

- **Spec:** `spec/claude/review-plan/en.md`, criteria requirement: plan status and deletion on completion
- **Result:** fail
- **Severity:** Warning
- **Observed state:** .audits/agent-review/error-tracking-audit-scanner.md:16 is in-progress with every item checked since 2026-08-22; .audits/code-security-audit/claude-shared.md:10 keeps six open Suggestions without a deferral link, although #901 settled all six on 2026-12-13 and #883 is closed
- **Expected state:** spec/claude/review-plan/en.md:51 and :111-113 (check off, log, delete with a close commit)
- **Specialist:** skill: nolte-claude-dev:agent-review
- **Suggested decision:** adjust-impl: close both plans; code-security-audit has no closing skill of its own.

### F2 — api-error-check leakage procedure omits host, path, and secret classes

- **Spec:** `spec/project/api-error-handling/en.md`, criteria 10
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/api-error-check/SKILL.md:93-103 lists stack trace, driver message, rendered query, internal config. Secrets appear only in the description (:3); internal hosts and paths nowhere.
- **Expected state:** spec/project/api-error-handling/en.md:60 and :86 require scanning for internal host/path/config values and secrets
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: the MUST lists classes the working procedure doesn't name; add them to step 4.

### F3 — TC-ID tags of BDD scenarios never reach the run protocol

- **Spec:** `spec/project/behavior-driven-development/en.md`, criteria 23; requirement: TC-ID tag composes with E2E traceability
- **Result:** fail
- **Severity:** Warning
- **Observed state:** spec/project/e2e-test-automation/templates/conftest.py:358 and protocol_plugin.py:76-79 read the TC-ID only from the test docstring. Probe: the shipped plant_watering feature run with pytest-bdd under this harness gave an empty TC-ID column for all six results. bdd-scenario-generate/SKILL.md:65 says the two profiles compose.
- **Expected state:** spec/project/behavior-driven-development/en.md:105 (tag MUST compose with the execution spec's traceability, auditable from requirement to screenshot) and criterion 23
- **Specialist:** nolte-engineering:fullstack-developer
- **Suggested decision:** adjust-impl: read TC markers as well as docstrings in the protocol plugin.

### F4 — BDD reviewer omits or downgrades mandatory rejection reasons

- **Spec:** `spec/project/behavior-driven-development/en.md`, criteria 5; 9; 12; 22; 25
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** plugins/nolte-engineering/agents/bdd-scenario-reviewer.md:76 checklist has no Given/When/Then completeness, no field-level E2E (tier-fit) and no skipped-without-reason check; :118 grades titles as Suggestion and declarative-design defects as Warning, and no rule ties these to no-go (:86,:115).
- **Expected state:** spec/project/behavior-driven-development/en.md:109 (anti-patterns MUST be rejected in review), :68 (titles), :104 and :149 (field-level E2E rejected); criteria 5, 9, 12, 22, 25
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the new criteria say 'review rejects', and this agent is the review.

### F5 — Reach report omits probes changed since the previous run

- **Spec:** `spec/project/capability-reach-audit/en.md`, criteria 9
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py:3038 and :3067 return a bare clean state, and the renderer (:4146-4236) has no list of added, re-derived or edited probes and never reads the previous report; only weakened, removed and stale states name a revision. SKILL.md:99-103 (report) adds nothing
- **Expected state:** spec/project/capability-reach-audit/en.md:82 and :143 (which probes changed since the previous run and in which change)
- **Specialist:** nolte-engineering:fullstack-developer
- **Suggested decision:** adjust-impl: derive the list from the git history between the previous report's HEAD and the current one.

### F6 — Triage skill lacks three recorded decisions

- **Spec:** `spec/project/continuous-improvement/en.md`, criteria 15; 18; 22
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** skills/continuous-improvement-triage/SKILL.md:73-103 has no step for one finding class routed to different specialists, no reason for authoring instead of extending a near neighbour (:99), and :88 (like skills/spec-drift-audit/SKILL.md:82) offers standalone without asking for a reason
- **Expected state:** spec/project/continuous-improvement/en.md:57-58, :106, :109, :113
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: three short prompts in audit and update.

### F7 — Coverage review scans 50 PRs, not the quarter

- **Spec:** `spec/project/continuous-improvement/en.md`, criteria 11
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/continuous-improvement-triage/SKILL.md:73 and examples/01-quarterly-specialist-coverage-review.md:15,30 run gh pr list --state merged --limit 50; 178 PRs were merged since 2026-10-01
- **Expected state:** spec/project/continuous-improvement/en.md:71 and :102 (the last quarter's merged remediation PRs, with recurrence counts)
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: filter by merge date and page through all results.

### F8 — Remediation PRs omit or misstate specialist and source

- **Spec:** `spec/project/continuous-improvement/en.md`, criteria 1; 2; 3; 5
- **Result:** fail
- **Severity:** Warning
- **Observed state:** PR #955 and #941: no specialist or no-match note; #952-#955: no originating source, only Refs #893; #931, #932, #945, #947, #952-#954: "no matching specialised agent" although nolte-shared:spec covers updating specs; #726: P1 "matched nolte-engineering:fullstack-developer" but "was implemented inline". Same misrouting was recorded in .audits/spec-drift/2026-Q4.md:1630. Issue #893 has no audit label, so the lint check does not apply
- **Expected state:** spec/project/continuous-improvement/en.md:42, :65-66, :92-96
- **Specialist:** skill: nolte-shared:pull-request-create
- **Suggested decision:** adjust-impl: second occurrence, so extend the mechanical check (label #893-type issues audit) instead of relying on memory; merged bodies stay as they are.

### F9 — Template author treats Taskfile MUSTs as advisory SHOULD

- **Spec:** `spec/project/cookiecutter-template-authoring/en.md`, criteria 9; 10
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** agents/cookiecutter-template-author.md:86 'the requirement it backs is a SHOULD', 'never a blocking gate', 'Report any Taskfile-convention gap as an advisory line'; :87 excludes them from the checklist. Shipped templates/ aren't mentioned.
- **Expected state:** spec/project/cookiecutter-template-authoring/en.md:40 MUST derive the rendered Taskfile from spec/project/taskfile/ templates/; :101 requires conformance and :102 an include or recorded reason. spec/project/taskfile/en.md:76 names this agent
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: keep the consumer-only taskfile rules out of the gate, but gate the rendered-Taskfile MUSTs and use the templates.

### F10 — Template author makes tests and CI matrix optional

- **Spec:** `spec/project/cookiecutter-template-authoring/en.md`, criteria 2; 3
- **Result:** fail
- **Severity:** Warning
- **Observed state:** agents/cookiecutter-template-author.md:24 and :56 '(optionally/optional) GitHub Actions CI matrix'; :53 scaffold file set has no tests; :87's section list omits §Test harness and :112 audits only the rendered tree. skills/cookiecutter-template-manage/SKILL.md:74 'optionally'. examples/01:70-76 scaffolds no suite, yet :83 says to run it. examples/03:99-107 toggles include_ci but asserts only the exit code and directory.
- **Expected state:** spec/project/cookiecutter-template-authoring/en.md:57-59 MUST ship the suite, MUST wire the matrix over declared Python versions and target OS, MUST assert hook outcomes; :94-95
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: scaffold must produce the harness and matrix, and the gate must include §Test harness.

### F11 — Bound spec corpus omits workflow-health and github-issue-templates

- **Spec:** `spec/project/cookiecutter-template-authoring/en.md`, criteria 1
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** agents/cookiecutter-template-author.md:26,86 read six bound specs plus optional taskfile, matching spec/project/cookiecutter-template-authoring/en.md:82; neither lists spec/project/workflow-health/ nor spec/project/github-issue-templates/, so the agent never reads their rules.
- **Expected state:** spec/project/cookiecutter-template-authoring/en.md:38-39 (MUST satisfy both) and :93 (the criterion names both)
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: §Spec source's corpus list is narrower than §Rendered-project conformance; extend it, then the agent.

### F12 — Portfolio template cookiecutter-gh-project misses mandatory render output and tests

- **Spec:** `spec/project/cookiecutter-template-authoring/en.md`, criteria 1; 2; 3; 4; 8; 13; 14
- **Result:** fail
- **Severity:** Warning
- **Observed state:** nolte/cookiecutter-gh-project, develop, pushed 2026-12-30: {{cookiecutter.module_slug}}/ contains no LICENSE, Taskfile.yml, AUDIENCES.md, or Audiences section in README.md:1-10. tests/ holds only .gitkeep; CLAUDE.md says 'there is no unit-test harness'; build-static-tests.yaml renders on one Python and one OS with shell steps. Root README lacks variable list, spec link, and authoring agent. No waiver found.
- **Expected state:** spec/project/cookiecutter-template-authoring/en.md:36,40,43,57-59,76-77 and :93-96,100,105,106
- **Specialist:** skill: nolte-shared:cookiecutter-template-manage
- **Suggested decision:** adjust-impl: refactor in that repository, not here; or record an explicit waiver.

### F13 — No-guard notes stand in the PR, not the issue

- **Spec:** `spec/project/defect-class-guards/en.md`, criteria 1
- **Result:** fail
- **Severity:** Warning
- **Observed state:** Issues #664, #775, #789, #812 and #859 were closed without a note in body or comments; the reason stands only in the Guard field of PRs #670, #791, #802, #813 and #861. #803 shows the expected form. skills/issue-orchestrate/SKILL.md:238-239 asks for the note in the issue
- **Expected state:** spec/project/defect-class-guards/en.md:37 and :62 (a note in the issue)
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: :56 calls the PR Guard field the G1 answer, so accepting it there would match practice; otherwise the closing comment must carry the note.

### F14 — cve-scan and license-drift guards cannot block a merge

- **Spec:** `spec/project/defect-class-guards/en.md`, criteria 4
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** .github/workflows/audit-gates.yml:55,97 run both jobs, .github/settings.yml:45-51 requires neither, and audit-gates.yml:40-43 states that without a reason; PRs #699, #832 and #907 name them as Guard
- **Expected state:** spec/project/defect-class-guards/en.md:38 and :65 (blocking lane, or a note because it needs a deployed environment, nightly window or credentials)
- **Specialist:** nolte-engineering:quality-gate-enforcer
- **Suggested decision:** open-question: a path-filtered job and newly published advisories speak against requiring them, but the spec knows no such exception.

### F15 — Labels inherited from the final FROM base reported missing

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 6
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:101 determines presence 'in the final stage', :107 reports MISSING when in neither final stage nor CI, :203 forbids evaluating any non-final stage. plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:56 then hard-fails. With 'FROM base AS final' and labels in local stage base, the shipped labels fail.
- **Expected state:** spec/project/dockerfile-best-practices/en.md:39 and :122 accept a label inherited from the final FROM base
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: follow the FROM ancestry of the final stage; only COPY --from sources are discarded.

### F16 — GHCR pushes through plain BuildKit escape the annotation check

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 7
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:115-117 looks only for docker/build-push-action steps and otherwise records n/a-not-ghcr-published; :201 and plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:61 repeat that scope. A 'docker buildx build --push' or bake to ghcr.io gets n/a.
- **Expected state:** spec/project/dockerfile-best-practices/en.md:41 and :123 cover every index push to GHCR through BuildKit or docker/build-push-action
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: detect buildx/bake pushes to ghcr.io, or report them as not evaluated instead of not published.

### F17 — Scanner contradicts itself on which stages get secret checks

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 11
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:97 'Labels, the USER check, and secret checks are evaluated against the final stage' versus :131 'in every stage, including discarded ones'. PR #947 changed only :131. plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:58 expects every stage.
- **Expected state:** spec/project/dockerfile-best-practices/en.md:78 and :127: the bans hold in every stage, including one the final image discards
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: drop 'secret checks' from line 97, so no run skips earlier stages.

### F18 — Digest pins without an automated updater aren't reported

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 12; 22
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:132 checks only tag and digest and never reads the Renovate or Docker Scout configuration; plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:59 likewise. plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:95 mentions the updater only as apply advice.
- **Expected state:** spec/project/dockerfile-best-practices/en.md:84 MUST pair the pin with an updater; :128 the audit reports a digest pin without one
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: check for Renovate/Docker Scout configuration and report its absence.

### F19 — Dockerfile audit never checks the source label's value

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 2
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:101-107 and :167 judge only presence; plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:56 likewise. A source with another URL passes. (apply writes the right form, plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:81.)
- **Expected state:** spec/project/dockerfile-best-practices/en.md:36 MUST be `https://github.com/<owner>/<repo>`; :118 the audit reports a source with another value
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: compare the literal or CI value with the repository URL and report a mismatch.

### F20 — Editorial capabilities edit one language tree, contradicting the atomic rule

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria 1
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** skills/lektorat-apply/SKILL.md:117 neither checks nor changes the counterpart page after a write, because spec/project/lektorat/en.md:327 says Lektorat MUST NOT synchronise translations. agents/prose-vale-curator.md:186 leaves the counterpart to the caller.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:38,41,87: any capability that edits a page under docs_dir updates every language version in the same run, none deferred. Line 67 has conflicts resolved by amending the upstream spec.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: Two specs give opposite MUSTs; an exception for wording-only edits or a hand-off to audience-doc-author would settle it.

### F21 — audience-doc-author picks the language by precedent, not canonical_language

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria 2
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** agents/audience-doc-author.md:112: 'Write in English by default … If the repository's existing docs show a different primary language, follow the precedent'. Line 130 has the canonical language from spec/.spec-config.yml written first, so the agent contradicts itself.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:39-40,88: canonical_language is the source of truth, and the next run follows a changed value.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: Limit step 4 to artefacts outside docs/<lang>/.

### F22 — No capability rolls back a partial language write

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria 3
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** agents/audience-doc-author.md:130-132 demands symmetric writes but has no step for a version that can't be written: no removal, no failed status in the output contract (lines 70-81). mkdocs-structure-apply:123, docs-audience-tracks-apply:146 and mermaid-diagrams-apply:184 only call it a violation; docs-dry-refactor:143 reverts on build failure only.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:41-42,89: every language version or none, and the step is reported as failed.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: The criterion is new and the shared rule needs one sentence per capability.

### F23 — Freshness check reports one-tree language-neutral snippets as parity gaps

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria 7
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** agents/docs-freshness-checker.md:228-233 compares all paths under docs/<lang>/ with no exemption for `_`-prefixed folders (only the frontmatter phase, line 298, has one). spec/project/docs-freshness/en.md:36 defines the gap the same way.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:60,93: a language-neutral snippet kept in only one tree is the preferred shape and raises no parity finding.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: The checker and the docs-freshness definition both need the exemption; snippets with prose still need parity.

### F24 — needs-review marker is never reported by the freshness audit

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria requirement: needs-review marker is a docs-freshness warning
- **Result:** fail
- **Severity:** Warning
- **Observed state:** agents/docs-freshness-checker.md:322-332 greps TODO, FIXME and similar, not `translation-status: needs-review`; spec/project/docs-freshness/en.md §Categories of drift and §Severity classification don't list it either.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:73,75: the marker is a docs-freshness finding (warning) until a reviewer removes it.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: Without detection, marked translations stay unreviewed; add it to the docs-freshness spec and the checker.

### F25 — Reference conftest breaks the harness rules of its own spec

- **Spec:** `spec/project/e2e-test-automation/en.md`, criteria 6; 8; 9; 17; 19; requirement: e2e-test-stability criteria 10 and 30
- **Result:** fail
- **Severity:** Warning
- **Observed state:** spec/project/e2e-test-automation/templates/conftest.py:182 browser fixture is function-scoped by default; :268 implicitly_wait(10); :305 full-page capture with captureBeyondViewport, no metric restore or settling; :342 failure screenshots named FAILURE_<test>; no animation suppression anywhere. pages/base_page.py:129,251 sleeps carry no justification.
- **Expected state:** spec/project/e2e-test-automation/en.md:109 (session-scoped; the exception needs offsets), :67 (implicit wait zero or small floor), :79 (neutral capture), :78 (name begins with TC-ID), :66 (commented sleeps); spec/project/e2e-test-stability/en.md:68,141. en.md:111 makes the templates the conformance baseline.
- **Specialist:** nolte-engineering:fullstack-developer
- **Suggested decision:** adjust-impl: the spec is explicit, and generator and reviewer copy or grade against these files.

### F26 — Reference protocol drops setup errors, skips and requirement counts

- **Spec:** `spec/project/e2e-test-automation/en.md`, criteria 10; 18; requirement: e2e-test-automation criterion 8 (setup failures)
- **Result:** fail
- **Severity:** Warning
- **Observed state:** spec/project/e2e-test-automation/templates/conftest.py:350 records only report.when == 'call'. Probe with stub driver: pytest reported 1 failed, 1 passed, 2 skipped, 1 error; protocol.md showed Total 2, Skipped 0 and no trace of the error. The setup error also got no failure screenshot. spec/project/e2e-test-automation/templates/protocol_plugin.py:70-73 takes the requirement from the node id, so the shipped test_example.py yields no requirement table.
- **Expected state:** spec/project/e2e-test-automation/en.md:83 (pass/fail/skip summary, per-test results, requirement coverage), :133, and the profile's test_<req>_<topic>.py layout in §Selenium + pytest reference profile
- **Specialist:** nolte-engineering:fullstack-developer
- **Suggested decision:** adjust-impl: an audit trail that omits seeding errors and fixture or marker skips misreports the run.

### F27 — Reference page objects and example test violate stability rules

- **Spec:** `spec/project/e2e-test-automation/en.md`, criteria 7; 12; 15; requirement: e2e-test-stability criteria 1, 8, 13, 15, 28, 29
- **Result:** fail
- **Severity:** Warning
- **Observed state:** spec/project/e2e-test-automation/templates/pages/base_page.py:159 unscoped li[role='option']; :176-181 swallows the timeout when the popover stays open; :267-279 opens the URL directly when the sidebar is hidden. pages/example_list_page.py:27 puts the hook on a wrapper ([data-testid='item-form-name'] input). test_example.py:47 message omits the observed value; :61-69 provisions through the UI; :93 asserts a global row count under xdist.
- **Expected state:** spec/project/e2e-test-stability/en.md:49,66,98,108,135,140; spec/project/e2e-test-automation/en.md:93,96 and §Locator strategy
- **Specialist:** nolte-engineering:e2e-test-reviewer
- **Suggested decision:** adjust-impl: small edits to the shipped example bring it in line with rules both specs already state.

### F28 — E2E generator must stop when the harness it scaffolds is missing

- **Spec:** `spec/project/e2e-test-automation/en.md`, criteria 22
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/agents/e2e-test-generator.md:42 says to stop and report when harness and test location don't exist, instead of scaffolding infrastructure; lines 27 and 53 define scaffolding layout, conftest and base page as its job. e2e-test-reviewer.md:42 and bdd-scenario-generate/SKILL.md:132 route exactly that case to it.
- **Expected state:** spec/project/e2e-test-automation/en.md:115 (scaffold against the declared stack) and :111 (templates are the scaffold to adapt)
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the sentence is identical in the five tier generators and doesn't fit the one that owns a scaffold.

### F29 — No E2E capability checks for tests that belong in lower tiers

- **Spec:** `spec/project/e2e-test-automation/en.md`, criteria 4; 21; 23; requirement: over-populated apex pushed down
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/test-pyramid-check/SKILL.md:57-65 checks five disciplines and neither the over-populated apex nor locators, assertion messages, preconditions or protocol; e2e-test-generator.md:75-79 and e2e-test-reviewer.md:71-75 have no tier-fit step. docs/en/guides/test-automation.md:37 (and de) claims the skill surfaces the ice-cream-cone anti-pattern.
- **Expected state:** spec/project/e2e-test-automation/en.md:52-53 (field-level tests MUST be pushed down) and :55 (skill MUST audit the discipline defined below)
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the apex rule is the spec's named main failure mode, and the docs already promise the check.

### F30 — Test-cycle capabilities ignore the E2E stabilization exit rules

- **Spec:** `spec/project/e2e-test-stability/en.md`, criteria 20; 22; 23
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/test-cycle-orchestrate/SKILL.md §Loop or exit ends when every case is green after a re-execution; no second green run, no commit SHA, and no citation of e2e-test-stability. test-result-analyzer.md §Phase 4 reports non-passes without per-file skip or xpass counts.
- **Expected state:** spec/project/e2e-test-stability/en.md:21 (names the test-cycle skills as readers), :116 (per-file skip counts), :121 (green twice), :125 (SHA recorded, one commit)
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** open-question: decide whether the generic cycle takes on the E2E exit rule or a separate stabilization step does.

### F31 — Plan and session gate skipped in all current worktrees

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 4; 14; 15; 24
- **Result:** fail
- **Severity:** Warning
- **Observed state:** release-v1-0-0, license-check-v1-0-0 and spec-drift-2026-q4-partial have an unedited plan stub (mtime equals creation), gh-plumbing-v3 has no .resume/. The release and license-check work ran from a primary-checkout session (transcript 2026-12-28 and 2026-12-29); no reason recorded.
- **Expected state:** spec/project/parallel-working-copies/en.md:56,132-133,142: a filled plan before substantive work, in a top-level session launched from the worktree, or a recorded reason.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** open-question: Orchestrated short tasks routinely skip it; enforce it or give them a lighter rule.

### F32 — Troubleshooting page migrates an existing branch with a command that fails

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 10
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** docs/en/guides/troubleshooting.md:58-60 and docs/de/guides/troubleshooting.md:61-63 say to migrate the branch with `task worktree:add -- <branch>`. scripts/worktree_add.sh:94 runs `git worktree add -b`; in a scratch clone it ended with 'fatal: a branch named feat/x already exists'. scripts/guard_feature_branch_hook.py:170 gives the same hint for any target branch.
- **Expected state:** spec/project/parallel-working-copies/en.md:46: switch the primary checkout to develop, reset it, then `git worktree add <worktree-path> <existing-branch>`. scripts/guard_primary_checkout.sh:72-74 already does it right.
- **Specialist:** nolte-shared:audience-doc-author
- **Suggested decision:** adjust-impl: The spec's migration command was corrected recently; the docs pages weren't.

### F33 — working-copy-start doesn't record the creation fallback

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 13
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/working-copy-start/SKILL.md:43 only says to 'tell the operator the fallback was used'; neither step 2 (line 51) nor §Resumability (line 82) stores the fallback or the detection result.
- **Expected state:** spec/project/parallel-working-copies/en.md:53,131: the skill MUST record the fallback in its run artifact together with the detection result, as issue-orchestrate's references/working-copy.md does.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: One line in the existing .resume state file closes it.

### F34 — project-structure-apply reports valid project/ files as layout drift

- **Spec:** `spec/project/project-structure/en.md`, criteria 47
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/project-structure-apply/references/operations.md:106 allows only roadmap, goals, sprints, features, out-of-band release artifacts and mission.md: 'Anything else under `project/` is layout drift'. This repo's own project/portfolio.yml, project/requirements/ and project/blog-triggers/ would be reported.
- **Expected state:** spec/project/project-structure/en.md:189 makes project/portfolio.yml, project/requirements/<slug>.md and project/blog-triggers/ part of the layout (requirement in §Project planning artefacts).
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: The spec list is explicit and matches what the repo's own skills write.

### F35 — CI installs Python dependencies without a virtual environment

- **Spec:** `spec/project/project-structure/en.md`, criteria 36
- **Result:** fail
- **Severity:** Warning
- **Observed state:** .github/workflows/ci.yml:89,121,144,189 and audit-gates.yml:66 run `pip install --require-hashes` into the runner's setup-python interpreter. design/brand/vectorize.py:17 documents a bare `pip install Pillow numpy vtracer`.
- **Expected state:** spec/project/project-structure/en.md:178: no Taskfile target, script, workflow or documented command installs system-wide; the MUST at §Python development has no CI exception. The shipped spec/project/taskfile/templates/ci.yml uses `task --yes install` (venv).
- **Specialist:** skill: nolte-shared:cicd-pipeline-design
- **Suggested decision:** open-question: Ephemeral runners carry little risk; either switch CI to a venv or give the spec a CI exception.

### F36 — project-structure-reviewer can report clean with static criteria unchecked

- **Spec:** `spec/project/project-structure/en.md`, criteria requirement: reviewer covers the static criteria
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** agents/project-structure-reviewer.md:122-157 never checks LICENSE, .github/boring-cyborg.yml, release-cd-deliver-docs.yml, the .env ignore entry, the check target or per-language docs folders, and line 97 says clean means the layout matches the spec. Its deferred-scope list (line 89) doesn't name them.
- **Expected state:** spec/project/project-structure/en.md:155,161,163,166,187,192 state these criteria; all can be checked with Read and Glob.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: SKILL.md:62 offers this agent as a replacement for the inline audit, so gaps become false passes.

### F37 — project-structure-reviewer demands roles/ in every Ansible repository

- **Spec:** `spec/project/project-structure/en.md`, criteria 31
- **Result:** fail
- **Severity:** Warning
- **Observed state:** agents/project-structure-reviewer.md:161,164 verify `playbooks/`, `roles/`, `inventory*/` and report missing pieces; role repositories aren't recognised, and line 159 cites a §"Ansible bootstrap (optional)" heading the spec doesn't have.
- **Expected state:** spec/project/project-structure/en.md:173 and §Source layout: the multi-environment profile MUST NOT carry top-level roles/ and needs ansible.cfg, requirements.yml and inventories/<env>/; role repositories (root or collection) are a layout of their own.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: Following the finding would make a conformant repository violate a MUST NOT.

### F38 — project-structure-apply adds the .env ignore entry only with .env.example

- **Spec:** `spec/project/project-structure/en.md`, criteria 45
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** skills/project-structure-apply/references/operations.md:108: 'ensure `.env` is listed whenever `.env.example` exists in the tree'; SKILL.md:103 ties it to creating .env.example. Example 01 line 51 adds it always, so the skill also disagrees with itself.
- **Expected state:** spec/project/project-structure/en.md:187: a literal `.env` entry appears in .gitignore, now without the former .env.example condition.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: The condition was dropped from the criterion; the skill still carries it.

### F39 — project-structure-apply scaffolds a Taskfile without the check target

- **Spec:** `spec/project/project-structure/en.md`, criteria 21
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/project-structure-apply/references/operations.md:95 names `test`, `lint`, `docs` as the minimum, and examples/01-fresh-python-app-scaffolding.md:55 scaffolds exactly those for a Python app with a test suite. Line 100 mentions `check` only as a target to keep local.
- **Expected state:** spec/project/project-structure/en.md:163 and §CI and automation: a repository with lint, type-check or test code MUST expose `task check`.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: The scaffold output of the worked example fails the audit it comes from.

### F40 — Skill examples report a flat docs/index.md site as pass

- **Spec:** `spec/project/project-structure/en.md`, criteria 24
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/project-structure-apply/examples/02-claude-plugin-github-config.md:16,41 calls `mkdocs.yml`, `docs/index.md` 'conforming' and Documentation pass; examples/03-renovate-app-not-installed.md:15,31 does the same.
- **Expected state:** spec/project/project-structure/en.md:166 and §Documentation: docs/ MUST be organised into docs/<lang>/ subdirectories; SKILL.md:102 itself forbids the flat form.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: Examples are what the model imitates; they teach a wrong pass verdict.

### F41 — task docs has no dependency install; documented onboarding fails

- **Spec:** `spec/project/project-structure/en.md`, criteria 22; 37
- **Result:** fail
- **Severity:** Warning
- **Observed state:** Taskfile.yml:62-66 installs only requirements.txt and requirements-dev.lock.txt; `docs` runs bare mkdocs. docs/en/guides/contributing.md:33,47 says no separate pip install is needed and lists `task docs` inside the venv. In a scratch clone after `task setup`: 'mkdocs: not found'. Taskfile.yml:60-61 mentions a separate docs set but gives no reason or command.
- **Expected state:** spec/project/project-structure/en.md:164,179: setup alone installs the dependencies, and targets that need them install into the venv, or the deviation and reason are recorded. The shipped spec/project/taskfile/templates/Taskfile.yml:129 installs docs/requirements.lock.txt.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: Installing the docs lock in task install matches the shipped template; else record the command and reason.

### F42 — No Python linter or formatter in pre-commit

- **Spec:** `spec/project/project-structure/en.md`, criteria 5
- **Result:** fail
- **Severity:** Warning
- **Observed state:** .pre-commit-config.yaml configures whitespace, YAML, JSON, Markdown, Vale and local validators only; pyproject.toml has no lint config; 112 tracked .py files. No recorded decision found in .audits/decisions, project/ or issues.
- **Expected state:** spec/project/project-structure/en.md:147 and §Top-level files: pin linters and formatters relevant to the stack.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** open-question: Adopting one touches 112 files; not adopting one needs a recorded reason.

### F43 — Live labels differ from settings.yml in both directions

- **Spec:** `spec/project/project-structure/en.md`, criteria 16
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** Live label `nolte-linux` (17 issues) is in neither .github/settings.yml nor the commons; commons label `on-hold` isn't live. .github/settings.yml's label comment says the Settings App deletes undeclared labels, so the next sync would strip `nolte-linux`.
- **Expected state:** spec/project/project-structure/en.md:158: live settings match the file including inherited defaults; UI edits are reconciled back.
- **Specialist:** skill: nolte-shared:project-structure-apply
- **Suggested decision:** adjust-impl: Declare nolte-linux in settings.yml; the resulting sync should also create on-hold.

### F44 — Runtime dependency PyYAML only in pyproject.toml

- **Spec:** `spec/project/project-structure/en.md`, criteria 32
- **Result:** fail
- **Severity:** Warning
- **Observed state:** pyproject.toml [project] declares `dependencies = ["PyYAML>=6"]` for the validate-skills console script; requirements.txt is a comment-only placeholder stating there's no runtime install set.
- **Expected state:** spec/project/project-structure/en.md:174 and §Python development: requirements.txt lists every direct runtime dependency and the install isn't sourced from [project.dependencies]. The skill's own check (operations.md:110) would flag this repo.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: pre-commit installs the hook from package metadata, so an installable package may need an exception in the spec.

### F45 — README has no pointer to the full documentation

- **Spec:** `spec/project/project-structure/en.md`, criteria 2
- **Result:** fail
- **Severity:** Warning
- **Observed state:** README.md links neither `https://nolte.github.io/claude-shared/` (mkdocs.yml:2) nor a page under docs/.
- **Expected state:** spec/project/project-structure/en.md:144: the README points to the full documentation.
- **Specialist:** skill: nolte-shared:readme-structure-apply
- **Suggested decision:** adjust-impl: one link closes it.

### F46 — `task image:generate` calls a script that moved to nolte-media

- **Spec:** `spec/project/project-structure/en.md`, criteria requirement: reproducible commands
- **Result:** fail
- **Severity:** Warning
- **Observed state:** Taskfile.yml:312 runs skills/image-generate/scripts/image_generate.py, and :305 names the same path; the only copy is plugins/nolte-media/skills/image-generate/scripts/image_generate.py.
- **Expected state:** spec/project/project-structure/en.md:41: documented commands are reproducible.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: correct both paths.

### F47 — pull-request-create offers merging develop into the branch

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 9
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/pull-request-create/SKILL.md:71-74 says the spec permits merge or rebase and recommends merge for pushed branches; examples/03-branch-lags-develop.md:57-58 repeats it.
- **Expected state:** spec/project/pull-request-workflow/en.md:40 MUST use rebase (not merge) to synchronize; spec/project/pull-request-workflow/en.md:191 no branch carries a merge commit from develop.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the spec settled this in May and the skill text was never updated.

### F48 — Multi-PR issue run opened a PR while Renovate's was open

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 38; 43
- **Result:** fail
- **Severity:** Warning
- **Observed state:** Run .resume/issue-orchestrate/893-2026-12-30c.yml produced #947 to #955 in sequence. #952 was created 14:30:36Z while Renovate #951 was open (14:05:24Z to 14:46:24Z); the run's check listed only its own author's PRs. Its checkpoint holds seven gate answers and no action list. skills/pull-request-create/references/open-pr-slot.md, Decide table, treats every issue-orchestrate run as standalone.
- **Expected state:** spec/project/pull-request-workflow/en.md:51 a run producing more than one change in sequence is orchestrated; spec/project/pull-request-workflow/en.md:53 no PR while any is open, bots included; spec/project/pull-request-workflow/en.md:65 one recorded authorisation naming each action.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: issue-orchestrate needs the orchestrated rules once a run plans a second PR.

### F49 — pull-request-merge sends a red required check to a separate PR

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 30
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/pull-request-merge/SKILL.md:90 'everything else routes the fix through a separate PR'; it also omits the title/body/labels edit. merge-train.md:29 does it correctly on the same branch.
- **Expected state:** spec/project/pull-request-workflow/en.md:169 a red required check is resolved by a new commit on the same branch, with a metadata edit for a metadata-only lint failure; spec/project/pull-request-workflow/en.md:63.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the spec is explicit and the merge train already follows it.

### F50 — Re-run permission doesn't exclude known platform constraints

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 30
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** Re-run allowed for any 'flake or infrastructure': skills/pull-request-merge/SKILL.md:90, backlog-delivery-orchestrate/references/merge-train.md:29 and state-and-authorisation.md:22, issue-orchestrate/references/standing-authorisation.md:38. workflow-health-triage/SKILL.md:85,133 limits re-runs only for flake and never excludes constraints. spec/project/pull-request-workflow/en.md:63,65 state it without the exclusion too.
- **Expected state:** spec/project/pull-request-workflow/en.md:169 (#954) one re-run, except where the cause is a known platform constraint; spec/project/workflow-health/en.md:36 a re-run never changes a platform constraint.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: #954 updated the rule but not the five places that authorise the re-run.

### F51 — Triage skill accepts only runs on develop or main

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 4; workflow-health: 13
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/workflow-health-triage/SKILL.md:66 'Confirm the run is on develop or main (the spec's scope)', while pull-request-merge/SKILL.md:90-91 and merge-train.md:29 hand it red pull-request checks.
- **Expected state:** spec/project/pull-request-workflow/en.md:139,169 classify red checks on a PR head through the workflow-health triage; spec/project/workflow-health/en.md:33 classifies any first failure, with no branch limit.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: three callers and both specs need pull-request runs, so the precondition is too narrow.

### F52 — No merge or train skill returns a red PR to Draft

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 27
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/pull-request-merge/SKILL.md:90 only refuses the flip to ready; merge-train.md:29 repairs and pushes without leaving ready state; only pull-request-create/SKILL.md:203 mentions it, in passing. #948 was opened non-draft without a reason.
- **Expected state:** spec/project/pull-request-workflow/en.md:171 MUST move the PR back to Draft while a required check is red or a fix is in flight; spec/project/pull-request-workflow/en.md:209.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the step is missing where red heads are handled.

### F53 — quality-gate skill and examples break the table contract

- **Spec:** `spec/project/quality-gate/en.md`, criteria 3; 10; 14
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/quality-gate/SKILL.md:68 reports a composite target as one pass/fail for the whole gate; examples/03-multi-language-monorepo.md:38-45 adds a Stack column and a row per stack; examples 01:56-60, 02:50-54 and 03 omit exit codes; no category row for further declared targets.
- **Expected state:** spec/project/quality-gate/en.md:41 one row per category, four columns; spec/project/quality-gate/en.md:85 no row per subroot; spec/project/quality-gate/en.md:52 exit code in Details; spec/project/quality-gate/en.md:30 additions visible in the output.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the examples teach exactly the output the spec forbids.

### F54 — Gate documentation is stale; docs runs only in CI

- **Spec:** `spec/project/quality-gate/en.md`, criteria 2
- **Result:** fail
- **Severity:** Warning
- **Observed state:** Taskfile.yml:138-154 runs lint, test, check:links. README.md:147 says lint and test, README.md:151-157 lists three CI categories without links and calls task test a placeholder; docs/en/guides/contributing.md:46 and docs/de/guides/contributing.md:46 say lint + test; .github/workflows/ci.yml:50-52 says exactly task lint and task test. docs is a required context (.github/settings.yml:48) but not in task check.
- **Expected state:** spec/project/quality-gate/en.md:89 (criterion 2) identical invocation and categories; spec/project/quality-gate/en.md:35,72 a tier CI enforces but the local gate doesn't run is the reverse gap.
- **Specialist:** nolte-shared:audience-doc-author
- **Suggested decision:** adjust-impl: correct the texts; whether docs joins task check needs an owner decision, because README gives a reason for the split.

### F55 — Publishing needs a validated artefact that only publishing creates

- **Spec:** `spec/project/release-artifact/en.md`, criteria requirement: publish only after artefact validation; project/sprint requirement: dispatch at sprint closure
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-review/SKILL.md:53 and :107 publish after validation. Sprints 0007 (project/sprints, :43) and 0008 (:46) ran the release chain while still active, because the artefact did not exist before the publish.
- **Expected state:** spec/project/release-artifact/en.md:65: the trigger is review reached and artefact validation passed; :48 needs a fetchable artefact at closure.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: decide whether publishing may precede validation, for example in review before the artefact check.

### F56 — sprint-review teaches artifact_ref shapes outside the taxonomy

- **Spec:** `spec/project/release-artifact/en.md`, criteria 2; 3; 5; project/sprint AC 11
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-review/SKILL.md:140 expects a release tag for Claude plugins, a PyPI version for libraries, and a commit SHA for docs; examples 01:36 (v0.11.0), 02:37 (v0.8.0), 03:37 (v1.4.0) and sprint-plan/examples/01-create-sprint-from-roadmap.md:23 use bare tags; SKILL.md:84 omits the plugin.json version check.
- **Expected state:** spec/project/release-artifact/en.md:40 (<plugin>@<version>, matching plugin.json), :42 (tag and distribution as a list), :46 (dated docs URL), :49 (no bare SHA).
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: a consumer following the skill records values the spec rejects.

### F57 — sprint-review example closes a sprint with an unpublished package

- **Spec:** `spec/project/release-artifact/en.md`, criteria 6; project/sprint AC 12
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-review/examples/03-chain-into-release-skill-layer.md:78-110 defers the PyPI check and accepts a draft release as validated, then closes the sprint; :159-165 closes even when the publish is refused.
- **Expected state:** spec/project/release-artifact/en.md:48, :55 and :91; spec/project/sprint/en.md:122: every named artefact is fetchable at closure.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: the example contradicts the check; fix together with F55, which decides the order.

### F58 — release-publish-trigger description lacks explicit anti-triggers

- **Spec:** `spec/project/release-skill-layer/en.md`, criteria 2
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** skills/release-publish-trigger/SKILL.md:3 lists triggers but no "Don't use for ..." routing to release-notes-curate or workflow-health-triage; only "Never calls ..." and "not directly after sprint closure".
- **Expected state:** spec/project/release-skill-layer/en.md:35 and :115 require explicit anti-triggers in each description.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: the sibling skill already has them; one sentence is missing.

### F59 — release-notes-curate has no audience versus project-type conflict step

- **Spec:** `spec/project/release-skill-layer/en.md`, criteria 6
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/release-notes-curate/SKILL.md covers only source conflicts in triangulation (:198); no step prefers the artefact and lists the conflict under Open questions.
- **Expected state:** spec/project/release-skill-layer/en.md:47 (MUST) and :119.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: the MUST is older and clear; the step was never written.

### F60 — Publish-trigger examples evaluate required checks on the develop tip

- **Spec:** `spec/project/release-skill-layer/en.md`, criteria 15
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/release-publish-trigger/examples/01-clean-dispatch-all-gates-pass.md:56-59 and :94-96 and examples/03-required-checks-red-route-to-workflow-health.md:36,56-57,85-91 query check-runs of the tip or draft SHA and pass or fail on it; no pull-request head is resolved.
- **Expected state:** spec/project/release-skill-layer/en.md:82 and :128: evaluate on the head of the pull request the tip merges, never on the tip while it resolves. SKILL.md:108-122 conforms.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: rule and skill body agree; the examples kept the old behaviour.

### F61 — No skill clears target_sprint when a sprint closes

- **Spec:** `spec/project/roadmap/en.md`, criteria 20
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-plan/SKILL.md has no clearing operation (only :76 reads the field); sprint-review/SKILL.md:125 has no hand-off on normal closure, :135 only on cancellation; sprint-review/examples/02-artifact-validation-fails-cancel.md:129-132 lets sprint-review clear it itself.
- **Expected state:** spec/project/roadmap/en.md:97: sprint-plan owns this update at sprint closure; :136.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: three skills route to an operation that does not exist.

### F62 — roadmap-coherence-reviewer reports correctly delivered items as drift

- **Spec:** `spec/project/roadmap/en.md`, criteria requirement: target_sprint on terminal sprint only stale without pickup; project/spec-driven-development AC 8
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/agents/roadmap-coherence-reviewer.md:134 flags every target_sprint on a closed sprint as lifecycle-drift (Warning, :144); :136 requires exactly that for done items. R-1, R-2, R-3, R-8, and R-9 here would be false findings.
- **Expected state:** spec/project/roadmap/en.md:97 and :136 limit it to sprints that ended without picking the item up.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add the "without picking the item up" condition.

### F63 — Post-MVP stabilisation gate is missing when a feature starts

- **Spec:** `spec/project/roadmap/en.md`, criteria 15
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-execute/SKILL.md:64-78 moves a feature to in_progress and marks its roadmap item active without reading mvp or mvp_status (no hit for "mvp" in the skill); sprint-readiness-reviewer has no check either.
- **Expected state:** spec/project/roadmap/en.md:103 names sprint-execute as enforcement point; :131 forbids both transitions for mvp: false before stabilisation.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: the spec names the skill explicitly; this repo is unaffected because its MVP is stabilised.

### F64 — Drift-audit examples and template teach a retired artifact shape

- **Spec:** `spec/project/spec-drift-audit/en.md`, criteria 12; requirement: canonical artifact path
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/spec-drift-audit/examples/01-quarterly-audit.md:79,90,130, 02-spec-change-trigger.md:56,99 and 03-finding-resolution.md:11,41,102 write to docs/audits/; 02:96 uses "Severity: standard"; example artifacts omit Summary and Processing log; templates/audit.template.md:76 says to remove Findings when empty and :48 cites spec/project/spec-drift, which does not exist
- **Expected state:** spec/project/spec-drift-audit/en.md:50 (.audits/spec-drift/, replacing docs/audits/), :51 and :73 (four sections, canonical severities)
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the SKILL body already uses the right path, only examples and template lag.

### F65 — No drift audit, partial audit or coverage review during Q4 2026

- **Spec:** `spec/project/spec-drift-audit/en.md`, criteria 1; 4; 7; project/continuous-improvement: 10, 19
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** .audits/spec-drift/2026-Q4.md:36-40 records a run on 2026-09-12 (Q3) as pulled-forward Q4 and says partial audits stay due afterwards; .audits/spec-drift/ holds no later file, while 86 commits touched spec/**/en.md between 46bac9a5 and 77211232 (e.g. #899, #915, #931) and new skills and agents landed (#729, #806, #811); its coverage review saw none of the 178 PRs merged since 2026-10-01
- **Expected state:** spec/project/spec-drift-audit/en.md:33-35, :62, :65, :68; spec/project/continuous-improvement/en.md:71, :101, :110
- **Specialist:** skill: nolte-shared:spec-drift-audit
- **Suggested decision:** open-question: the operator exception of 2026-09-12 is recorded, but the changed criterion no longer admits exceptions; accept it in the spec or run a full audit.

### F66 — Drift-audit skill never follows up earlier findings

- **Spec:** `spec/project/spec-drift-audit/en.md`, criteria 3; 11
- **Result:** fail
- **Severity:** Warning
- **Observed state:** skills/spec-drift-audit/SKILL.md:59-86 (audit) and :88-100 (update) have no step that carries open findings over, checks the response window or detects a second occurrence; :120 reads prior artifacts for naming only. Effect: .audits/spec-drift/2026-Q4.md:881-887 (F45) and :1529-1535 (F129) still wait for nolte/gh-plumbing#414 (closed 2026-09-14) and #330 (closed 2026-05-20), with no end date
- **Expected state:** spec/project/spec-drift-audit/en.md:44-47, :64, :72
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add one carry-over step to audit, and re-decide F45 and F129.

### F67 — Quarterly readiness run skips unchanged drafts

- **Spec:** `spec/project/spec-readiness/en.md`, criteria 1
- **Result:** fail
- **Severity:** Warning
- **Observed state:** .github/workflows/audit-cadence-reminder.yml:91-92 and :110 ask for "every spec added or changed since the last run"; .audits/spec-readiness/2026-Q4.md:15 audits 57 changed specs and leaves 67 on their Q3 audit; 115 of 124 specs are draft
- **Expected state:** spec/project/spec-readiness/en.md:84 and :108 (every draft at least once per calendar quarter)
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: either widen the quarterly run or let an unchanged draft keep its last result; the second is cheaper and matches practice.

### F68 — Partial readiness runs missing or not persisted with required fields

- **Spec:** `spec/project/spec-readiness/en.md`, criteria 3; 4
- **Result:** fail
- **Severity:** Warning
- **Observed state:** #915, #928, #931 and #955 change MUSTs or criteria without a readiness run or reason; the runs behind #941, #945, #947, #952, #953, #954 survive only as summary lines in PR bodies and #893, without per-spec counts, audited revision (except #947) or finding list. The report shape in agents/spec-readiness-reviewer.md:103-112 itself has no date, trigger or narrowed-out field
- **Expected state:** spec/project/spec-readiness/en.md:85, :94-95, :110-111
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add the three fields to the agent report; decide whether a short PR-body record is enough for partial runs.

### F69 — Readiness agent ignores section references in translations

- **Spec:** `spec/project/spec-readiness/en.md`, criteria 15
- **Result:** fail
- **Severity:** Warning
- **Observed state:** agents/spec-readiness-reviewer.md:61 and :203 read the canonical file only, and :283 checks ghost references in "the spec body"; no step opens de.md. The hub is covered by scripts/check_section_refs.py, a consumer without that script is not
- **Expected state:** spec/project/spec-readiness/en.md:31, :65-66, :122
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: one Phase 4 sentence that resolves references per language file.

### F70 — No skill owns writing artifact_ref

- **Spec:** `spec/project/sprint/en.md`, criteria 11
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-plan/SKILL.md:114 writes null; sprint-execute/SKILL.md:112 refuses and names sprint-review as authority; sprint-review/SKILL.md:59 refuses a null value and hands back.
- **Expected state:** spec/project/sprint/en.md:46 and :121: non-null no later than the transition to review.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: sprint-review should ask for the value before the transition; otherwise the flow only works by a manual edit.

### F71 — Planning-skill examples show invalid sprint and roadmap frontmatter

- **Spec:** `spec/project/sprint/en.md`, criteria 3; 2; project/roadmap AC 6; project/roadmap AC 7
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-execute/examples/01..03:13-26 and sprint-review/examples/01..03:23-37 use id, slug, and a sprint-level verifies_sprint_value in another key order; roadmap items appear as bullet lists (sprint-plan/examples/01:35-57); status: planned in roadmap-refine/examples/01:37,44, 02:31,41, 03:40,47 and feature-decompose/examples/01:24, 02:24, 03:25.
- **Expected state:** spec/project/sprint/en.md:112-113 (nine keys in order); spec/project/roadmap/en.md:122-123 (heading plus YAML; status proposed, active, done, or cancelled).
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: examples are what the model copies; sprint-plan/SKILL.md:154 forbids the same key.

### F72 — sprint-review calls the review transition reversible

- **Spec:** `spec/project/sprint/en.md`, criteria 5
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-review/SKILL.md:141 says a failed validation can route a sprint from review back to active; :53 of the same file sends it to cancellation instead.
- **Expected state:** spec/project/sprint/en.md:64 lists the allowed transitions and forbids all others; review leads only to closed or cancelled; :115.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** open-question: the spec leaves no recovery path for a fixable validation failure; either drop the claim or allow the transition.

### F73 — sprint-review preconditions block its own cancellation path

- **Spec:** `spec/project/sprint/en.md`, criteria 20
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-planning/skills/sprint-review/SKILL.md:46 refuses planned sprints and :47 any sprint with an unfinished feature, while :129-135 describes cancelling from any earlier stage with carry-overs; sprint-execute/SKILL.md:110 sends every cancellation there.
- **Expected state:** spec/project/sprint/en.md:64 (planned and active to cancelled) and :130.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: limit the two preconditions to the closing path.

### F74 — Tests that assert only an absence stay green against a stub

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 5; 11
- **Result:** fail
- **Severity:** Warning
- **Observed state:** tests/test_spec_inheritance.py:75 is named "no config is warning" but asserts only that no Critical appears. In a scratch copy with check_spec_inheritance.run stubbed to return [], it passes, as do five further absence-only tests of that file (:96, :134, :178, :257, :286). tests/test_image_generate.py:178 discards the exit code and asserts only that a file is absent.
- **Expected state:** spec/project/test-falsifiability/en.md:46 (a sole negative MUST be paired with a positive assertion) and :52 (assertion on the outcome the name claims). The spec floor for a confirmed case is Critical (:100); rated Warning here because sibling tests do fail against the stub.
- **Specialist:** nolte-engineering:unit-test-reviewer
- **Suggested decision:** adjust-impl: assert the expected finding or the successful outcome beside the absence.

### F75 — Reviewers lack T10, the request check and the T6 prose shape

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 14; 21; requirement: T6 prose shape is review-only
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/agents/{unit,component,integration,contract,e2e}-test-reviewer.md:75 list the categories to grade and stop at T9; T10 as a category occurs in no skill or agent. Same gap in python-code-reviewer.md:88. No implementer flags a state-changing test without a request. T6 is listed only in the E2E reviewer, although configuration guards are usually unit tests.
- **Expected state:** spec/project/test-falsifiability/en.md:75 (MUST answer the entry-point question), :67 (MUST be treated as suspect), :50 (guards over configuration, review-only).
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the requirement predates this quarter and the inlined category lists were not extended.

### F76 — T9 check covers only doubles at three tiers and in the adapter

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 12; 37; project/test-pyramid-foundation 13; project/test-pyramid-foundation 15
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/agents/unit-test-reviewer.md:75, component-test-reviewer.md:75 and integration-test-reviewer.md:75 ask the fidelity question "for each test that relies on a test double"; test-code-adapter.md:75 and :104 read only the doubles; the generators (unit:75, component:75, integration:75) bind only doubles, though the integration generator seeds per-test data (:63).
- **Expected state:** spec/project/test-falsifiability/en.md:74 and :109 and spec/project/test-pyramid-foundation/en.md:82: every test-controlled arrangement, including a seeding fixture, factory or pre-loaded row. The E2E and contract agents already follow this.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: carry the arrangement wording of the E2E and contract agents to the other tiers and the adapter.

### F77 — Negative-verification mechanics reach no skill or agent

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 24; 26; 27; 28
- **Result:** fail
- **Severity:** Warning
- **Observed state:** No file under skills/, agents/ or plugins/ bans git stash for a counter-proof, names the file-copy or scratch-checkout route, asks for `git show --stat HEAD`, or states the retrospective T9 rule; the orchestrator (plugins/nolte-engineering/skills/test-cycle-orchestrate/SKILL.md:44, :71) covers only the red run. plugins/nolte-engineering/agents/fullstack-developer.md:3 offers bug fixes with tests, but its test rules (:96, :98) and output contract ask for no red evidence.
- **Expected state:** spec/project/test-falsifiability/en.md:79, :81, :84 and :85.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: state the mechanics once in the orchestrator and adapter and add red evidence to the bug-fix path.

### F78 — test-pyramid-check reports five of six tiers and narrows E2E

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 7; 38
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/test-pyramid-check/SKILL.md:51 sends static analysis to the gate; the report table (:88-94) has no static row; :49 and :51 define E2E as journeys through the real UI and call it n/a without a UI. spec/project/test-tier-static-analysis/en.md:49 endorses the omission.
- **Expected state:** spec/project/test-pyramid-foundation/en.md:154 and :195: each of the six tiers present, missing or n/a with a reason; spec/project/test-pyramid-foundation/en.md:64: E2E also covers booting an OS image.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: add a static-analysis row that points at the gate and widen E2E; align the sentence in test-tier-static-analysis/en.md:49 in the same change.

### F79 — Foundation demands a TC-ID from tests the unit spec exempts

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 31; 32
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** spec/project/test-tier-unit/en.md:100 exempts units that trace to no requirement; the component, integration and contract specs require the TC-ID only for a test that verifies a derived case (component/en.md:107). No file under tests/ or evals/ contains a TC-ID.
- **Expected state:** spec/project/test-pyramid-foundation/en.md:138 and :188: every automated test names a TC-ID that leads to a requirement, without exemption.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: carry the tier exemption into the foundation criterion; otherwise the tier specs contradict it and this whole suite fails.

### F80 — Per-tier specs leave invariant-shape fields unfilled

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 11; 17
- **Result:** fail
- **Severity:** Warning
- **Observed state:** spec/project/e2e-test-automation/en.md:43-120 has no speed budget and no execution placement, and :104-106 heads its Selenium profile "normative" and "the binding realisation of the core for Python projects". Only test-tier-unit/en.md:72 states whether state or behaviour verification is expected; component, integration, contract and E2E specs do not. Of the reviewers only the unit one flags over-mocking.
- **Expected state:** spec/project/test-pyramid-foundation/en.md:73-74 and :77 (budget, placement, profile clearly demoted to reference), :95 (a tier spec states which verification it expects).
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: fill the missing fields; decide whether the E2E profile default stays binding.

### F81 — test-pyramid-check treats a missing coverage floor as a gap

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 25
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/test-pyramid-check/SKILL.md:55 wants a coverage gate that makes CI fail below the declared floor; :106 lists "ungated coverage" among the gaps; :27 of the same file calls coverage a guide, not a target.
- **Expected state:** spec/project/test-pyramid-foundation/en.md:124-125 and :182: coverage is a guide, a PR is not gated solely on a percentage, and a gap asks whether the risk is worth a test. quality-gate/en.md:31-32 only tolerates an existing threshold.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: report coverage as information and whether a gate exists, never its absence as a gap.

### F82 — Promised lowest-tier and shape checks are missing from test-pyramid-check

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 2; 4
- **Result:** fail
- **Severity:** Warning
- **Observed state:** plugins/nolte-engineering/skills/test-pyramid-check/SKILL.md:3 promises a check that tests are "written at the lowest tier that gives confidence", but operations 1-6 (:35-110) contain none and the report has no field for misplaced tests; docs/en/guides/test-automation.md:37 says the skill surfaces the ice-cream-cone anti-pattern, which the skill never mentions.
- **Expected state:** spec/project/test-pyramid-foundation/en.md:154, :159 and :161: audit against the lowest-tier rule, report misplaced higher-tier tests, treat the ice-cream cone as an anti-pattern.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: the spec and the skill description already agree on the check; only the procedure lacks it.

### F83 — Suite-shape record is required, open and unimplemented

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 3
- **Result:** fail
- **Severity:** Warning (recent)
- **Observed state:** spec/project/test-pyramid-foundation/en.md:225 still asks whether a per-project test strategy record is required or optional. No suite-shape record exists in project/, portfolio/ or docs/, and test-pyramid-check neither reads nor requests one.
- **Expected state:** spec/project/test-pyramid-foundation/en.md:54 (MUST record the choice) and :160 (each consuming project has a record of shape and evidence).
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: decide whether the record is mandatory and where it lives, then align the open question, the skill and this repo.

### F84 — Recorded credential gap waits on an issue closed in May

- **Spec:** `spec/project/workflow-health/en.md`, criteria 22; 23
- **Result:** fail
- **Severity:** Warning
- **Observed state:** README.md:164 says release-drafter and release-cd-refresh-master don't fire after automerge and publish, and .github/workflows/release-cd-refresh-master.yml:49-51 waits on nolte/gh-plumbing#330. #330 closed 2026-05-20; drafter push runs follow every merge and refresh release runs follow each publish. The refresh job still passes only GITHUB_TOKEN (line 53), no app-id.
- **Expected state:** spec/project/workflow-health/en.md:64 refresh push uses the App credential with workflows: write, or the gap is open and names the change it waits on; spec/project/workflow-health/en.md:154-155.
- **Specialist:** nolte-shared:cicd-pipeline-design
- **Suggested decision:** adjust-impl: pass app-id and drop the notes; first confirm that the App installation holds workflows: write.

### F85 — Triage skill omits Probot check and third-party checks

- **Spec:** `spec/project/workflow-health/en.md`, criteria 11; 20; 29
- **Result:** fail
- **Severity:** Warning
- **Observed state:** No file under skills/workflow-health-triage mentions Probot, third-party checks, or a check provider; the infra row (SKILL.md:77) covers only 5xx, rate limits, registries, GitHub incidents, and the input is an Actions run (SKILL.md:66).
- **Expected state:** spec/project/workflow-health/en.md:95-96 verify the Probot apps before blaming code; spec/project/workflow-health/en.md:123,125 apply the triage to third-party required checks, provider outage is infra.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: the spec rules have no implementer at all.

### F86 — List of dated records omits link-validation

- **Spec:** `spec/claude/review-plan/en.md`, criteria 2; 3
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** .audits/link-validation/2026-Q3.md and 2026-Q4.md have audit-type frontmatter and no Processing log; spec/claude/review-plan/en.md:120-132 does not list link-validation, although spec/project/link-validation/en.md:126 defines this dated record. api-documentation-audit, dockerfile-audit and similar dated paths are missing too
- **Expected state:** spec/claude/review-plan/en.md:140-141 exempt only records listed under Relationship to other specs
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: extend the list, or define a dated record by its owning spec instead of by enumeration.

### F87 — Every missing error handler reported as critical regardless of leak

- **Spec:** `spec/project/api-error-handling/en.md`, criteria 12
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** plugins/nolte-engineering/skills/api-error-check/SKILL.md:146 'report the absence as critical', in the same sentence that says the default renders 'a generic 500 in production'; :105 has no condition either. The report template (:128) does say 'leaking default'.
- **Expected state:** spec/project/api-error-handling/en.md:88 and :67: critical when the framework default the endpoint falls through to leaks internal detail
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: make critical conditional on a leaking default and name the level otherwise; the spec could name that level too.

### F88 — BDD example outline has one TC tag for three cases

- **Spec:** `spec/project/behavior-driven-development/en.md`, criteria 20
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** spec/project/behavior-driven-development/templates/features/plant_watering.feature:37-39 says 'One row per source test case' but tags the three-row outline only @TC-044, so two claimed cases have no tag.
- **Expected state:** spec/project/behavior-driven-development/en.md:93 and :95 (one row per case, each scenario tagged with its source TC-ID); criterion 20 (resolves both ways)
- **Specialist:** skill: nolte-engineering:bdd-scenario-generate
- **Suggested decision:** adjust-impl: tag every collapsed case or reword the comment; the template is non-normative.

### F89 — BDD generator report still words the superseded single-behavior rule

- **Spec:** `spec/project/behavior-driven-development/en.md`, criteria 17; requirement: TC-ID tag is a hard gate
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** plugins/nolte-engineering/skills/bdd-scenario-generate/SKILL.md:112 gives '<reason it is not a single observable behavior>' as the report-back reason, although steps 1, 3 and 10 (:74,:76,:87) were changed so that separable behaviors are split. :78 and :145 only 'flag' an untraceable scenario.
- **Expected state:** spec/project/behavior-driven-development/en.md:98 (report back only inseparable or unobservable cases) and :95 (untraceable MUST fail rather than merely be flagged)
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: leftover wording from the rule change in #945.

### F90 — Consumer-finding detector also counts the Renovate dashboard

- **Spec:** `spec/project/continuous-improvement/en.md`, criteria 23
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** Issue #393 (author renovate, open since 2026-07-14) named nolte/gh-plumbing in its body before and after 2026-09-19 (edit history 2026-07-14, 2026-11-16); agents/portfolio-inflight-collector.md:147 sets namesOtherPortfolioMember without a bot exclusion. The rule thus counts six on the 2026-09-19 corpus and two after the merges
- **Expected state:** spec/project/continuous-improvement/en.md:52 and :114 (counts five and one)
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: exclude bot-authored issues, as portfolio-inflight-management:69 already does for stalled issues; adapt the collector with it.

### F91 — Template author ignores record-the-reason SHOULD criteria

- **Spec:** `spec/project/cookiecutter-template-authoring/en.md`, criteria 4; 6; 14
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** agents/cookiecutter-template-author.md:87 compiles only MUSTs into the checklist. No mention of a render-twice test or a docs/ site above about 20 variables; the ~100-line rule (:154) asks for no recorded reason. Grep for idempoten/twice/identical in agent and skill: no hits on this.
- **Expected state:** spec/project/cookiecutter-template-authoring/en.md:96 (render twice or record why), :98 (line limit or record why), :106 (docs/ above about 20 variables or record why)
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add the three SHOULD items with a recorded-reason slot to the report contract.

### F92 — Template author body restates the hook contract

- **Spec:** `spec/project/cookiecutter-template-authoring/en.md`, criteria 15
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** agents/cookiecutter-template-author.md:147-154 repeats the permitted and forbidden operations of all three hooks and the test-coverage and 100-line rules almost verbatim.
- **Expected state:** spec/project/cookiecutter-template-authoring/en.md:107 the body cites the spec 'instead of restating the requirements'
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** open-question: a short restatement helps the audit step; either replace it by a reference or relax the criterion.

### F93 — Strict-skip guard carries no issue number

- **Spec:** `spec/project/defect-class-guards/en.md`, criteria 6
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** tests/conftest.py:57 (skip becomes failure under STRICT_SKIPS=1) and tests/test_strict_skips.py:1-5 name no issue; PR #769 introduced it as the guard for #766
- **Expected state:** spec/project/defect-class-guards/en.md:41 and :67
- **Specialist:** nolte-engineering:fullstack-developer
- **Suggested decision:** adjust-impl: one docstring line.

### F94 — Audit yields no result for several SHOULD requirements

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 9; 13; 14; 17; 22
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:127-147 has no check for explicit user and primary group, arbitrary-UID tolerance, .dockerignore contents (:133 presence only), minimal/trusted base, or cache ordering. plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:65 nevertheless lists cache-friendly ordering among the scored items.
- **Expected state:** spec/project/dockerfile-best-practices/en.md:71-72,85,90,98 and :125,129,130,133; :138 the skill can mark each requirement done or not done
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add static checks where possible and list the rest as not evaluated.

### F95 — Audit doesn't honour recorded reasons for advisory deviations

- **Spec:** `spec/project/dockerfile-best-practices/en.md`, criteria 16; 18
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:137-147 and plugins/nolte-engineering/skills/dockerfile-audit/SKILL.md:65 report every advisory deviation; neither looks for a recorded reason nor says where it would stand. plugins/nolte-engineering/agents/dockerfile-audit-scanner.md:141 also misdescribes DL3014 (missing -y) as 'no lone apt-get recommends'.
- **Expected state:** spec/project/dockerfile-best-practices/en.md:132 and :134: advisory 'unless its reason is recorded'; :96 pairs DL3014 with -y
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** open-question: the spec doesn't say where a reason is recorded; settle that, then teach the scanner.

### F96 — German skill-management page has an extra list item

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria 4
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** docs/de/guides/skill-management.md:15 adds a bullet with German trigger phrases; docs/en/guides/skill-management.md:15-16 has two bullets where the German page has three.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:55,90: same count and order of list items.
- **Specialist:** nolte-shared:audience-doc-author
- **Suggested decision:** adjust-impl: Merge the German phrases into an existing bullet or add the counterpart in English.

### F97 — Unglossed MUSS on German docs pages

- **Spec:** `spec/project/docs-multilingual-authoring/en.md`, criteria 6
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** docs/de/project/index.md:86 has a bold `**MUSS**` for the English `**MUST**`; docs/de/guides/glossary.md:34 renders `MUST` as plain `MUSS`. tests/test_spec_gloss_pairs.py covers spec/**/de.md only.
- **Expected state:** spec/project/docs-multilingual-authoring/en.md:53-54,92: keywords on a translated page carry their gloss, `MUSS [MUST]`; a bold modal without gloss is a named defect.
- **Specialist:** nolte-shared:audience-doc-author
- **Suggested decision:** adjust-impl: Two words to fix; extending the guard to docs/de would keep it fixed.

### F98 — E2E agents' fallback rules omit inventory and xfail finding pointer

- **Spec:** `spec/project/e2e-test-stability/en.md`, criteria 3; 19
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** plugins/nolte-engineering/agents/e2e-test-generator.md:29 and e2e-test-reviewer.md:29 mention serialization but no global-state inventory; the reviewer asks for 'reason + revisit condition' only. Neither body mentions the implicit-wait ban or neutral capture. Both use the body as baseline when a consumer install has no spec/ tree.
- **Expected state:** spec/project/e2e-test-stability/en.md:55 (inventory MUST be maintained), :115 (reason, finding pointer, revisit condition), :68; spec/project/e2e-test-automation/en.md:67
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: with the spec present the agents read it in full, so only the consumer fallback is incomplete.

### F99 — Worktrees and branches of merged PRs not retired

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 1; 17
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** git worktree list still has gh-plumbing-v3 (PR #928, merged 2026-12-22), release-v1-0-0 (#935) and license-check-v1-0-0 (#936). Their branches plus chore/gh-plumbing-v3 (#926), docs/unwrap-source-name-code-spans (#939), feat/nolte-linux-audit-fixtures (#753) and feat/nolte-linux-boot-scenarios (#752) remain locally.
- **Expected state:** spec/project/parallel-working-copies/en.md:63-64,119,135: remove the worktree and delete the local branch after merge.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: Local cleanup by the operator; check each worktree is clean first.

### F100 — Agents use cd plus git instead of git -C

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 25
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** Scan of 274 transcript files from the last 21 days: 766 `cd <worktree> … git` commands against 49 `git -C <worktree>` (entries counted as stored, some duplicated). No recorded reason found.
- **Expected state:** spec/project/parallel-working-copies/en.md:81,143: prefer `git -C <worktree>`, or record the reason for the compound form.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: Practice consistently ignores the SHOULD without a visible failure; decide whether it's still wanted.

### F101 — Worktrees run the gate with the primary checkout's environment

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 27
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** No worktree has a .venv. Transcript 2026-12-28T22:53 activates the primary checkout's .venv, then runs pytest in release-v1-0-0. The shared .git/hooks/pre-commit names the .venv of the removed worktree digest-pins, so commits fall back to ~/.local/bin/pre-commit.
- **Expected state:** spec/project/parallel-working-copies/en.md:100,145: each worktree carries its own .venv when the quality gate needs one.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: Run task setup per worktree; note that it rewrites the shared hook to that worktree's path, which breaks on removal.

### F102 — Local exclude file hides nested worktrees from git status

- **Spec:** `spec/project/parallel-working-copies/en.md`, criteria 33
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** The primary checkout's .git/info/exclude:12 contains `**/.claude/worktrees/`; `git check-ignore -v .claude/worktrees/x/y` confirms the match. The tracked .gitignore is clean. No skill checks this file for the worktree pattern (operations.md:108 looks at .gitignore only).
- **Expected state:** spec/project/parallel-working-copies/en.md:37,151: nested-worktree drift stays visible in git status; .git/info/exclude and core.excludesFile are named.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** open-question: The neighbouring entries look tool-generated, so a removed line may come back.

### F103 — project-structure-apply scaffolds locks without Renovate pip-compile wiring

- **Spec:** `spec/project/project-structure/en.md`, criteria 43
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** skills/project-structure-apply/references/operations.md:110 generates hashed locks and :82 scaffolds renovate.json5 with only `extends`; no skill or example mentions pip-compile managerFilePatterns or disabling pip_requirements (git grep).
- **Expected state:** spec/project/project-structure/en.md:185 and §Requirements file format SHOULD: enable pip-compile for the locks, disable pip_requirements; without both the lock isn't refreshed.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: Scaffolded locks would silently age; this repo's renovate.json5 is a ready pattern.

### F104 — Squash commit title doesn't default to the PR title

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 23
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** Live setting squash_merge_commit_title is COMMIT_OR_PR_TITLE, so a one-commit PR takes the commit's title; neither .github/settings.yml nor the gh-plumbing commons sets it or gives a reason.
- **Expected state:** spec/project/pull-request-workflow/en.md:145 SHOULD keep the PR title as default; spec/project/pull-request-workflow/en.md:205 or the reason is recorded.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: one setting closes it; no wrong title has landed in the last 10 merges.

### F105 — Spec changes with skill edits are typed docs(spec)

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 6
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** #945, #947, #952, #953 and #954 carry docs(spec) and also change 2 to 9 files under skills, agents, plugins, scripts or tests.
- **Expected state:** spec/project/pull-request-workflow/en.md:32 spec authoring is chore(spec); docs(<scope>) only when the change is exclusively prose documentation.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: the practice is consistent, so either the rule or the habit should change.

### F106 — Recent PR bodies miss predicate and mood rules

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 11; 16; 17
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** #955 Predicate is a sentence about sprint records, not a runnable check, although the guard tests/test_sprint_last_commit_guard.py exists; #938 describes the class and adds a grep that isn't the guard's selector. Changes in #945, #952 and #954 are statements.
- **Expected state:** spec/project/pull-request-workflow/en.md:113 Predicate MUST be runnable; spec/project/pull-request-workflow/en.md:118 SHOULD repeat the guard's selector; spec/project/pull-request-workflow/en.md:92 SHOULD use imperative mood.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: skills/pull-request-create/references/class-sweep.md:20 already states the rule; the runs didn't apply it.

### F107 — Merge-train script has no recorded demonstration

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria 40
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** skills/backlog-delivery-orchestrate/scripts/merge-train.sh has no test under tests/ (only the merge-order and watch scripts do) and no recorded run over the named states. Reading it found no wrong branch.
- **Expected state:** spec/project/pull-request-workflow/en.md:222 the train demonstrates BEHIND, bot, CLEAN, DIRTY, cancelled and failed handling against recorded PR states.
- **Specialist:** nolte-engineering:unit-test-generator
- **Suggested decision:** adjust-impl: replaying recorded states with a stubbed gh covers all cases.

### F108 — pull-request-merge says autolinks don't fire on develop

- **Spec:** `spec/project/pull-request-workflow/en.md`, criteria requirement: autolinks are unreliable, not absent
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** skills/pull-request-merge/SKILL.md:142 'fire only on default-branch merges ... leaves referenced tracking issues OPEN'; its own references/issue-closure.md:3 and gotchas.md:8 say the opposite. The step still checks the state.
- **Expected state:** spec/project/pull-request-workflow/en.md:153 develop is the default branch, so the autolink can fire; treat it as unreliable rather than absent.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: one stale paragraph contradicts the spec and the skill's own references.

### F109 — Curation may drop bundle changes, including five plugins

- **Spec:** `spec/project/release-skill-layer/en.md`, criteria 7
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** skills/release-notes-curate/SKILL.md:98 and references/project-bundles.md:5 let the audience trim listed sections; project-bundles.md:17-18 diffs only root skills/ and agents/, so changes under plugins/*/ are not collected.
- **Expected state:** spec/project/release-skill-layer/en.md:120: a change that falls under a bundle section is listed there; bundle at :49.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: trim only empty sections and add plugin paths; the bundle text at :49 names root paths only and may need the same extension.

### F110 — Several open drafts: gate and release-automation disagree

- **Spec:** `spec/project/release-skill-layer/en.md`, criteria 14
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** skills/release-publish-trigger/SKILL.md:62 proceeds with several matching drafts when --tag is given, as spec/project/release-automation/en.md:47 allows.
- **Expected state:** spec/project/release-skill-layer/en.md:78 and :127 require exactly one open draft.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: the skill follows release-automation; the gate should read "one draft, or an explicit tag".

### F111 — Heading level of Audiences served differs from the spec

- **Spec:** `spec/project/release-skill-layer/en.md`, criteria 27
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** skills/release-notes-curate/SKILL.md:123 and :137 use ### under ## Project context; the published v1.0.0 to v1.0.2 notes do the same.
- **Expected state:** spec/project/release-skill-layer/en.md:70 and :140 name `## Audiences served` (and :119 `## Open questions`) as subsections after a block heading.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: a subsection below the block heading is level 3; the skill output is structurally right.

### F112 — roadmap.md deviates in body length, outcomes, and feature IDs

- **Spec:** `spec/project/roadmap/en.md`, criteria 8; 10; 14; 19
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** project/roadmap.md:114 R-7 has three outcomes, no reason; coarse items R-10 (:173), R-11 (:187-191), and R-13 (:227) have long bodies; R-1 (:21), R-2 (:39), R-3 (:55), R-8 (:71-76) name existing features without IDs; R-3 went proposed to done in 5cc4dded, unrecorded.
- **Expected state:** spec/project/roadmap/en.md:124, :126, :130, :135.
- **Specialist:** skill: nolte-planning:roadmap-plan
- **Suggested decision:** adjust-impl: small data corrections, or recorded reasons for the delivered items.

### F113 — All 104 local vocabulary entries are covered upstream

- **Spec:** `spec/project/spec-drift-audit/en.md`, criteria partial auditor: vocab-drift-audit
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** .github/styles/config/vocabularies/claude-shared/accept.txt repeats 57 entries of nolte/vale-style v0.2.2 as the same string and 47 through an upstream pattern.
- **Expected state:** The vocab-drift-audit rule: an entry that upstream accepts is removed locally.
- **Specialist:** skill: nolte-shared:vocab-drift-audit
- **Suggested decision:** adjust-impl: remove the entries, then run Vale over the repository.

### F114 — Agent rates quarterly load-bearing questions Critical, spec does not

- **Spec:** `spec/project/spec-readiness/en.md`, criteria 17
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** agents/spec-readiness-reviewer.md:282: "In a quarterly audit of a long-standing draft, it is still Critical"
- **Expected state:** spec/project/spec-readiness/en.md:63 and :124 make it Critical only when the spec is being considered for promotion
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** open-question: the 2026-Q4 run used the agent rule; state it in the spec or drop it from the agent.

### F115 — No lint flags unknown sprint frontmatter keys

- **Spec:** `spec/project/sprint/en.md`, criteria 2
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** plugins/nolte-planning/skills/sprint-plan/SKILL.md:154 says lints reject unknown keys, but scripts/, tests/, .pre-commit-config.yaml, and .github/ contain no sprint schema check (only tests/test_sprint_last_commit_guard.py); the readiness reviewer (:127) checks missing keys and order only.
- **Expected state:** spec/project/sprint/en.md:51 and :112: lints flag unknown keys and reject `closed` as a field name.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add the check to sprint-readiness-reviewer or a small test; no current sprint file violates it.

### F116 — Sprint template writes feature links that do not link

- **Spec:** `spec/project/sprint/en.md`, criteria 14
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** plugins/nolte-planning/skills/sprint-plan/SKILL.md:126-127 puts backticks inside the link target; copied into project/sprints/0003 (:37), 0004 (:21), 0005 (:23-26), 0006 (:24-25), and 0007 (:21).
- **Expected state:** spec/project/sprint/en.md:57 and :124: each body entry links to its project/features/<slug>.md.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: remove the backticks in the template and the sprint files.

### F117 — Chain-decision rule is unscoped in the docs and one hard rule

- **Spec:** `spec/project/sprint/en.md`, criteria 18
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** plugins/nolte-planning/skills/sprint-review/SKILL.md:164 ("never close the sprint without recording") and docs/en/project/index.md:86, docs/de/project/index.md:86 require the decision for every sprint. The lead on SKILL.md:119 is refuted: :107 limits that step.
- **Expected state:** spec/project/sprint/en.md:89 and :128 limit it to projects publishing via release-publish.yml.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: add the condition in three places.

### F118 — No Python static or mutation checks and no recorded deviation

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 15; 16; 17; 20; project/test-pyramid-foundation 26
- **Result:** fail
- **Severity:** Suggestion (recent)
- **Observed state:** .pre-commit-config.yaml and Taskfile.yml run no Python linter, so neither unused locals nor assertion-free tests are reported; no mutation tool exists; no file records either omission. An ad hoc `ruff check --select F841` over tests and evals passes today.
- **Expected state:** spec/project/test-falsifiability/en.md:58-60 and :66 and spec/project/test-pyramid-foundation/en.md:126: SHOULD, with the criteria (:132-134, :137; spec/project/test-pyramid-foundation/en.md:183) asking for a recorded deviation otherwise.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** open-question: adopt ruff with F841 and an assertion check, or record the deviation; the obligation is a SHOULD.

### F119 — cicd-pipeline-design credits the no-cheating invariant to the wrong spec

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria requirement: no-cheating invariant is owned elsewhere
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** skills/cicd-pipeline-design/SKILL.md:136 names "the no-cheating invariant of `spec/project/test-falsifiability/`".
- **Expected state:** spec/project/test-falsifiability/en.md:29: the invariant is owned by spec/project/test-cycle-foundation/ (en.md:72-75) and test-cycle-code-adaptation.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Suggested decision:** adjust-impl: point the sentence at test-cycle-foundation.

### F120 — Generators omit two prevention rules

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 30; 36
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** None of the five generators (plugins/nolte-engineering/agents/*-test-generator.md, falsifiable-by-construction paragraph) asks a test to document an input that would break its assertion; only the E2E generator (:79) carries the unambiguous-locator rule, not the component generator (:81), which scaffolds UI queries.
- **Expected state:** spec/project/test-falsifiability/en.md:95 (SHOULD name a breaking input), :92 (MUST have unambiguous locators), :108 (generators apply the prevention rules).
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: two short additions to the shared paragraph.

### F121 — Tier reviewers allow deferral without a tracking pointer

- **Spec:** `spec/project/test-falsifiability/en.md`, criteria 33
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** plugins/nolte-engineering/agents/{unit,component,integration,contract,e2e}-test-reviewer.md:92 resolve a finding as "deferred with a written justification".
- **Expected state:** spec/project/test-falsifiability/en.md:102: deferred with a written justification and a tracking pointer per spec/claude/review-plan/.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add the pointer to rule 6 of the five agents.

### F122 — Tier reviewers skip TC-ID, AAA and naming checks

- **Spec:** `spec/project/test-pyramid-foundation/en.md`, criteria 33; project/test-tier-component 12
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** plugins/nolte-engineering/agents/unit-, component-, integration- and contract-test-reviewer.md contain no mention of TC-ID; the area lists of the component, integration and contract reviewers (:73) also lack Arrange-Act-Assert, one behaviour per test and intention-revealing names. Only their general "walk the spec" instruction could catch these.
- **Expected state:** spec/project/test-tier-component/en.md:107, test-tier-unit/en.md:100, spec/project/test-pyramid-foundation/en.md:138 and :144-145.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: add the areas to the reviewer checklists.

### F123 — Workflow-fix PRs name an issue class, not triage class

- **Spec:** `spec/project/workflow-health/en.md`, criteria 12
- **Result:** fail
- **Severity:** Suggestion
- **Observed state:** #938 (red Release Publish license-verdict job) notes 'classification bug'; #907 (red license-drift job) notes 'classification there: security'. Neither names defect, flake, infra, stale pin, secret drift or other.
- **Expected state:** spec/project/workflow-health/en.md:43 MUST record the triage classification in the fix PR's Risk / rollout notes; spec/project/workflow-health/en.md:144.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Suggested decision:** adjust-impl: issue-orchestrate writes only its own class when the issue comes from a red run.

### F124 — Three required contexts deviate from target names without reason

- **Spec:** `spec/project/quality-gate/en.md`, criteria 23
- **Result:** fail
- **Severity:** Info (recent)
- **Observed state:** .github/settings.yml:49-51 names links (target check:links), pr-lint and pr-body / PR Lint; the comments give the tier, not why the name differs.
- **Expected state:** spec/project/quality-gate/en.md:110 context named after the Taskfile target, or the reason for another name is recorded.
- **Specialist:** no matching specialist exists — generalist handled
- **Suggested decision:** adjust-impl: one comment per context is enough.

### F125 — Historic merges without spec anchor or listed as experiments

- **Spec:** `spec/project/spec-driven-development/en.md`, criteria 1; 4
- **Result:** fail
- **Severity:** Info
- **Observed state:** Non-bot PRs merged after acceptance (2026-06-06) without a Refs spec/ line, for example #427, #433, #479, #561, #571; exp merge #220 appears in the published v0.1.5 notes. Since the lint of 2026-09-14 no such PR; release-drafter v8 excludes `experimental`.
- **Expected state:** spec/project/spec-driven-development/en.md:56 and :59; the Open Questions name only seven earlier PRs.
- **Specialist:** skill: nolte-shared:spec
- **Suggested decision:** adjust-spec: both causes are fixed and merged history cannot change; record the period as accepted.

### F126 — Sprint 0009 is active although its only feature is done

- **Spec:** `spec/project/sprint/en.md`, criteria 8
- **Result:** fail
- **Severity:** Info (recent)
- **Observed state:** project/sprints/0009-*.md:3 status active, only feature F-26 is done, no reason in Review notes; the feature merged on 2026-12-30.
- **Expected state:** spec/project/sprint/en.md:118.
- **Specialist:** skill: nolte-planning:sprint-review
- **Suggested decision:** adjust-impl: move to review once a release exists, or record that the sprint waits for it.

## Decisions

### F15 — Labels inherited from the final FROM base reported missing

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; fixed in a separate pull request.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30 (#958)

### F37 — project-structure-reviewer demands roles/ in every Ansible repository

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; fixed in a separate pull request.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30 (#958)

### F43 — Live labels differ from settings.yml in both directions

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; fixed in a separate pull request.
- **Specialist:** skill: nolte-shared:project-structure-apply
- **Resolved:** 2026-12-30 (#957)

### F47 — pull-request-create offers merging develop into the branch

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; fixed in a separate pull request.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30 (#958)

### F49 — pull-request-merge sends a red required check to a separate PR

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; fixed in a separate pull request.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30 (#958)

### F62 — roadmap-coherence-reviewer reports correctly delivered items as drift

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; fixed in a separate pull request.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30 (#958)

### F17 — Scanner contradicts itself on which stages get secret checks

- **Decision:** adjust-impl
- **Action:** fixed together with F15 in the same capability.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30 (#958)

### F20 — Editorial capabilities edit one language tree, contradicting the atomic rule

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; a wording-only edit may touch one language version.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F31 — Plan and session gate skipped in all current worktrees

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; an orchestrating skill's checkpoint may stand in for the plan and the separate session.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F55 — Publishing needs a validated artefact that only publishing creates

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; the publish happens in `review`, before the artefact validation.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F57 — sprint-review example closes a sprint with an unpublished package

- **Decision:** adjust-impl
- **Action:** follows from F55; the example closes only after the publish and the validation.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F70 — No skill owns writing artifact_ref

- **Decision:** adjust-impl
- **Action:** needed by F55 and F72; `sprint-review` writes `artifact_ref` at the move to `review` and corrects it there.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F72 — sprint-review calls the review transition reversible

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; `review → active` is allowed when a source change can fix the failed check.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F13 — No-guard notes stand in the PR, not the issue

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; the `Guard` field of the pull request suffices as the note; it names the reason and what to watch for.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F30 — Test-cycle capabilities ignore the E2E stabilization exit rules

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; the test cycle and the result analysis take on the E2E exit rule and the skip and `xpass` counts, for runs with E2E cases only.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F65 — No drift audit, partial audit or coverage review during Q4 2026

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; a full-scope audit may be pulled forward with a recorded reason; the quarter after the covered one needs its own. The full audit of 2027-Q1 is due in January 2027.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F67 — Quarterly readiness run skips unchanged drafts

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; every draft spec stays in the quarterly run; the reminder now asks for it, and `.audits/spec-readiness/2026-Q4-remaining-drafts.md` covers the drafts left out this quarter.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F73 — sprint-review preconditions block its own cancellation path

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; `sprint-review` limits its closing preconditions to the closing path.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F83 — Suite-shape record is required, open and unimplemented

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; the test-strategy record is mandatory only on deviation, at `project/test-strategy.md`; this repository has one.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F92 — Template author body restates the hook contract

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; the agent refers to the spec's hook contract instead of restating it.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F95 — Audit doesn't honour recorded reasons for advisory deviations

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; a deviation is recorded as a comment with a reason above the instruction; mandatory pillars can't be waived.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F100 — Agents use cd plus git instead of git -C

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; both forms are allowed when the `cd` stands in the same command and stops the rest on failure.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F105 — Spec changes with skill edits are typed docs(spec)

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; a spec change is `docs(spec)`, a new skill capability `feat`, a repaired defect `fix`.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F114 — Agent rates quarterly load-bearing questions Critical, spec does not

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; a load-bearing open question is Critical only on promotion and a Warning in every other run.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F14 — cve-scan and license-drift guards cannot block a merge

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; both jobs are required checks; the path filter is gone and each job decides its relevance itself.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F35 — CI installs Python dependencies without a virtual environment

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; CI installs into a project-local `.venv`; the hint in `vectorize.py` uses a virtual environment too.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F42 — No Python linter or formatter in pre-commit

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; `ruff check` and `ruff format` run in pre-commit and CI from the hashed dev lock; the format run landed first as #961.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F44 — Runtime dependency PyYAML only in pyproject.toml

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; `PyYAML` stands in `requirements.txt` with a hashed lock and in `pyproject.toml`; the spec allows that for an installable package, and a test compares both.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F102 — Local exclude file hides nested worktrees from git status

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-30; a hook reports nested worktrees from `git worktree list`; a local exclude entry is allowed, a `.gitignore` entry isn't. The hook is a script of its own, because `guard-primary-checkout` ends early in linked worktrees.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F118 — No Python static or mutation checks and no recorded deviation

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-30; `F841` is on for tests, an advisory check lists tests without an assertion, and `project/test-strategy.md` records why there is no mutation testing.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-30, by the pull request that carries this entry

### F2 — api-error-check leakage procedure omits host, path, and secret classes

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F3 — TC-ID tags of BDD scenarios never reach the run protocol

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-engineering:fullstack-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F4 — BDD reviewer omits or downgrades mandatory rejection reasons

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F5 — Reach report omits probes changed since the previous run

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; every report lists the probe changes since the previous run from git history; an unreachable earlier revision is reported as not determined.
- **Specialist:** nolte-engineering:fullstack-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F6 — Triage skill lacks three recorded decisions

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F7 — Coverage review scans 50 PRs, not the quarter

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F9 — Template author treats Taskfile MUSTs as advisory SHOULD

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F10 — Template author makes tests and CI matrix optional

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F11 — Bound spec corpus omits workflow-health and github-issue-templates

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F16 — GHCR pushes through plain BuildKit escape the annotation check

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F18 — Digest pins without an automated updater aren't reported

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F19 — Dockerfile audit never checks the source label's value

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F21 — audience-doc-author picks the language by precedent, not canonical_language

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F22 — No capability rolls back a partial language write

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F23 — Freshness check reports one-tree language-neutral snippets as parity gaps

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer, with `nolte-shared:spec` for the clause
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F24 — needs-review marker is never reported by the freshness audit

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer, with `nolte-shared:spec` for the clause
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F25 — Reference conftest breaks the harness rules of its own spec

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-engineering:fullstack-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F26 — Reference protocol drops setup errors, skips and requirement counts

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-engineering:fullstack-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F27 — Reference page objects and example test violate stability rules

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-engineering:e2e-test-reviewer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F28 — E2E generator must stop when the harness it scaffolds is missing

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F29 — No E2E capability checks for tests that belong in lower tiers

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F32 — Troubleshooting page migrates an existing branch with a command that fails

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-shared:audience-doc-author
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F33 — working-copy-start doesn't record the creation fallback

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F34 — project-structure-apply reports valid project/ files as layout drift

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F36 — project-structure-reviewer can report clean with static criteria unchecked

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F38 — project-structure-apply adds the .env ignore entry only with .env.example

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F39 — project-structure-apply scaffolds a Taskfile without the check target

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F40 — Skill examples report a flat docs/index.md site as pass

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F41 — task docs has no dependency install; documented onboarding fails

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F45 — README has no pointer to the full documentation

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-shared:readme-structure-apply
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F46 — `task image:generate` calls a script that moved to nolte-media

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F48 — Multi-PR issue run opened a PR while Renovate's was open

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F50 — Re-run permission doesn't exclude known platform constraints

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the exclusion stands in every place that authorises the re-run, including two bullets of the spec.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F51 — Triage skill accepts only runs on develop or main

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F52 — No merge or train skill returns a red PR to Draft

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F53 — quality-gate skill and examples break the table contract

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F54 — Gate documentation is stale; docs runs only in CI

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the texts are corrected; `docs` stays outside `task check`.
- **Specialist:** nolte-shared:audience-doc-author
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F56 — sprint-review teaches artifact_ref shapes outside the taxonomy

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the shapes follow the taxonomy; the list in example 03 was already valid. The hybrid example in `release-artifact` now follows its own table (`dist==0.4.0`).
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F58 — release-publish-trigger description lacks explicit anti-triggers

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F59 — release-notes-curate has no audience versus project-type conflict step

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F60 — Publish-trigger examples evaluate required checks on the develop tip

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F61 — No skill clears target_sprint when a sprint closes

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F63 — Post-MVP stabilisation gate is missing when a feature starts

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F64 — Drift-audit examples and template teach a retired artifact shape

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F66 — Drift-audit skill never follows up earlier findings

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the skill has a carry-over step; F45 and F129 of the full audit aren't re-decided.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F68 — Partial readiness runs missing or not persisted with required fields

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the report has the three fields; whether a pull-request body is enough for a partial run stays open.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F69 — Readiness agent ignores section references in translations

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F71 — Planning-skill examples show invalid sprint and roadmap frontmatter

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F74 — Tests that assert only an absence stay green against a stub

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-engineering:unit-test-reviewer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F75 — Reviewers lack T10, the request check and the T6 prose shape

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F76 — T9 check covers only doubles at three tiers and in the adapter

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F77 — Negative-verification mechanics reach no skill or agent

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F78 — test-pyramid-check reports five of six tiers and narrows E2E

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the skill reports six tiers; the matching sentence in `test-tier-static-analysis` is aligned.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F81 — test-pyramid-check treats a missing coverage floor as a gap

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F82 — Promised lowest-tier and shape checks are missing from test-pyramid-check

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F85 — Triage skill omits Probot check and third-party checks

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F87 — Every missing error handler reported as critical regardless of leak

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F88 — BDD example outline has one TC tag for three cases

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-engineering:bdd-scenario-generate
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F89 — BDD generator report still words the superseded single-behavior rule

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F91 — Template author ignores record-the-reason SHOULD criteria

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F93 — Strict-skip guard carries no issue number

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-engineering:fullstack-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F94 — Audit yields no result for several SHOULD requirements

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F96 — German skill-management page has an extra list item

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-shared:audience-doc-author
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F97 — Unglossed MUSS on German docs pages

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-shared:audience-doc-author
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F98 — E2E agents' fallback rules omit inventory and xfail finding pointer

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F103 — project-structure-apply scaffolds locks without Renovate pip-compile wiring

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F107 — Merge-train script has no recorded demonstration

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; a test runs the script against a stubbed `gh`; the states are constructed from real payload shapes, not recorded runs.
- **Specialist:** nolte-engineering:unit-test-generator
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F108 — pull-request-merge says autolinks don't fire on develop

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F109 — Curation may drop bundle changes, including five plugins

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F113 — All 104 local vocabulary entries are covered upstream

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; all entries are removed; Vale reports the same before and after.
- **Specialist:** skill: nolte-shared:vocab-drift-audit
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F115 — No lint flags unknown sprint frontmatter keys

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F116 — Sprint template writes feature links that do not link

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F117 — Chain-decision rule is unscoped in the docs and one hard rule

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F119 — cicd-pipeline-design credits the no-cheating invariant to the wrong spec

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** skill: nolte-claude-dev:skill-management
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F120 — Generators omit two prevention rules

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F121 — Tier reviewers allow deferral without a tracking pointer

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F122 — Tier reviewers skip TC-ID, AAA and naming checks

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F123 — Workflow-fix PRs name an issue class, not triage class

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** nolte-claude-dev:claude-plugin-developer
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F124 — Three required contexts deviate from target names without reason

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; fixed as the finding suggests.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F126 — Sprint 0009 is active although its only feature is done

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the sprint's notes say that it waits for a release.
- **Specialist:** skill: nolte-planning:sprint-review
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F1 — Two finished review plans were never closed

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; one pull request may close several plans, with one closing line per plan in its body; both plans are deleted here, the six suggestions of the security plan with evidence first.
- **Specialist:** skill: nolte-claude-dev:agent-review
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F8 — Remediation PRs omit or misstate specialist and source

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; skills that open an issue collecting audit findings label it `audit`, as #893 now is, so the pull-request lint checks source and specialist; merged pull-request bodies stay as they are.
- **Specialist:** skill: nolte-shared:pull-request-create
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F12 — Portfolio template cookiecutter-gh-project misses mandatory render output and tests

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; handed to the template's own repository as nolte/cookiecutter-gh-project#211.
- **Specialist:** skill: nolte-shared:cookiecutter-template-manage
- **Resolved:** 2026-12-31 (nolte/cookiecutter-gh-project#211)

### F79 — Foundation demands a TC-ID from tests the unit spec exempts

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; the foundation takes over the exemption of the tier specs: only a test that verifies a derived test case names a TC-ID.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F80 — Per-tier specs leave invariant-shape fields unfilled

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; the missing fields are filled, and the Selenium profile is the default suggestion rather than binding.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F84 — Recorded credential gap waits on an issue closed in May

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; the refresh workflow passes the portfolio App's credential; the outdated notes are replaced. The App holds the `Workflows` permission since 2026-12-29 (nolte/gh-plumbing#671).
- **Specialist:** nolte-shared:cicd-pipeline-design
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F86 — List of dated records omits link-validation

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; a dated record is defined by its owning spec; the list names examples.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F90 — Consumer-finding detector also counts the Renovate dashboard

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; bot-authored issues don't count.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F99 — Worktrees and branches of merged PRs not retired

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; three worktrees and seven local branches removed after checking that each was merged and clean.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, on the operator's machine

### F101 — Worktrees run the gate with the primary checkout's environment

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; each worktree gets its own environment when it's created, and `task setup` installs the shared hook only from the primary checkout; the broken hook is repaired.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F104 — Squash commit title doesn't default to the PR title

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; `squash_merge_commit_title: PR_TITLE` for this repository.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F106 — Recent PR bodies miss predicate and mood rules

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; `pull-request-create` runs the predicate once before it opens a `fix` pull request; merged pull-request bodies stay as they are.
- **Specialist:** no matching specialist exists — generalist handled
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F110 — Several open drafts: gate and release-automation disagree

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; the gate reads one open draft, or an explicitly named tag.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F111 — Heading level of Audiences served differs from the spec

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; the subsections are level 3.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F112 — roadmap.md deviates in body length, outcomes, and feature IDs

- **Decision:** adjust-impl
- **Action:** approved by the operator on 2026-12-31; feature IDs, short coarse bodies with notes, and recorded reasons for R-3 and R-7.
- **Specialist:** skill: nolte-planning:roadmap-plan
- **Resolved:** 2026-12-31, by the pull request that carries this entry

### F125 — Historic merges without spec anchor or listed as experiments

- **Decision:** adjust-spec
- **Action:** approved by the operator on 2026-12-31; the period before the lint of 2026-09-14 and the experiment #220 are recorded as accepted.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

All 126 findings have a decision.

### Bundled remediation — operator decision beside the findings

- **Decision:** adjust-spec
- **Action:** decided by the operator on 2026-12-31. `spec/project/continuous-improvement/` §Traceability in remediation artifacts and `spec/project/pull-request-workflow/` §PR preconditions now allow one pull request to bundle audit findings of different classes when the operator approves the bundle before it opens. #966 fixed 80 findings that way without asking first; the operator accepted it afterwards as it is. The pull request that carries this entry was approved before it opened.
- **Specialist:** skill: nolte-shared:spec
- **Resolved:** 2026-12-31, by the pull request that carries this entry

## Processing log

- 2026-12-30 — artifact created, 126 findings, status: open
- 2026-12-30 — F15, F37, F43, F47, F49, F62 — adjust-impl — verified: each finding re-read against its sources before the decision
- 2026-12-30 — F15, F17, F37, F43, F47, F49, F62 — resolved — verified: merged pull requests #957 and #958 on develop
- 2026-12-30 — F20, F31, F55, F72 — adjust-spec — verified: operator decision, specs changed in both languages with acceptance criteria
- 2026-12-30 — F57, F70 — adjust-impl — verified: `sprint-review` and its examples re-read against the changed specs
- 2026-12-30 — F13, F65, F83, F95, F100, F105, F114 — adjust-spec — verified: operator decision, specs changed in both languages with acceptance criteria
- 2026-12-30 — F30, F67, F73, F92 — adjust-impl — verified: each finding re-read against its sources before the edit
- 2026-12-30 — F14, F35, F42, F44, F102, F118 — implemented — verified: tests, local gate runs, and an independent review
- 2026-12-31 — 80 findings (F2, F3, F4, F5, F6, F7, F9, F10, F11, F16, F18, F19, F21, F22, F23, F24, F25, F26, F27, F28, F29, F32, F33, F34, F36, F38, F39, F40, F41, F45, F46, F48, F50, F51, F52, F53, F54, F56, F58, F59, F60, F61, F63, F64, F66, F68, F69, F71, F74, F75, F76, F77, F78, F81, F82, F85, F87, F88, F89, F91, F93, F94, F96, F97, F98, F103, F107, F108, F109, F113, F115, F116, F117, F119, F120, F121, F122, F123, F124, F126) — resolved — verified: each finding re-read before the edit, tests, local gate runs, and an independent review
- 2026-12-31 — F1, F8, F12, F79, F80, F84, F86, F90, F99, F101, F104, F106, F110, F111, F112, F125 — resolved — verified: operator decision for each finding, both languages changed with acceptance criteria where a rule moved, tests, local gate runs, and an independent review
