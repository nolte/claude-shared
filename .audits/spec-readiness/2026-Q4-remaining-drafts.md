---
audit-type: spec-readiness
repo-revision: 878e955a8bf52cf1303fff5873c5f31bda73f02a
created: 2026-12-30
scope: 62 draft specs that 2026-Q4.md doesn't cover
status: in-progress
---

# Spec Readiness Audit — 2026-Q4, the remaining draft specs

## Contents

- [Scope](#scope)
- [Summary](#summary)
- [Findings](#findings)
- [Processing log](#processing-log)

## Scope

**Trigger:** quarterly. `spec/project/spec-readiness/` asks for a run over every spec that's still `draft`, changed or not. `.audits/spec-readiness/2026-Q4.md` covered 57 specs, because the quarterly reminder asked only for new or changed ones; this supplement covers the other 62. Some of them did change between that run's comparison point and this one.

**Method:** eight read-only `spec-readiness-reviewer` runs, each over a disjoint group of specs, all three dimensions. The main session then checked every Critical finding against the files, except the seven about missing sources, of which it checked a sample. Warnings, Suggestions, and Info findings are the reviewers' own words and weren't re-checked one by one. The run judged a load-bearing Open Question in a draft as `Warning`, the reading the spec has carried since this same change.

**Audited:** `spec/claude/skill-agent-catalog`, `spec/claude/skill-agent-frontmatter`, `spec/project/api-documentation`, `spec/project/branching-model`, `spec/project/continuous-integration`, `spec/project/mermaid-diagrams`, `spec/project/test-tier-static-analysis`, `spec/project/test-tier-unit`, `spec/design/graphic-prompt-authoring`, `spec/project/bdd-page-object-integration`, `spec/project/portfolio-inherited-spec-layer`, `spec/project/readme-structure`, `spec/project/release-artifact`, `spec/project/release-automation`, `spec/project/rest-api-design`, `spec/project/artifact-signing`, `spec/project/dependency-audit`, `spec/project/docs-freshness`, `spec/project/e2e-failure-diagnosis`, `spec/project/license-check`, `spec/project/test-cycle-foundation`, `spec/project/yaml-json-schema`, `spec/claude/resumable-work`, `spec/claude/trusted-author-injection-guard`, `spec/design/png-to-transparent-svg`, `spec/project/backstage-catalog-generation`, `spec/project/continuous-delivery`, `spec/project/diagram-opportunity`, `spec/project/lektorat-auto-revise`, `spec/project/test-cycle-case-determination`, `spec/claude/permission-allowlist`, `spec/claude/skill-agent-naming`, `spec/frontend/testability-identifiers`, `spec/project/blog-author-trigger`, `spec/project/link-validation`, `spec/project/readability-lix`, `spec/project/source-code-review`, `spec/project/test-tier-component`, `spec/ansible/role-development`, `spec/claude/dispatch-brief`, `spec/project/code-security-audit`, `spec/project/kubernetes-deployment-best-practices`, `spec/project/monitoring-observability`, `spec/project/post-audience-communication`, `spec/project/prose-style`, `spec/project/test-tier-integration`, `spec/claude/review-plan`, `spec/project/bjw-s-common-chart-deployment`, `spec/project/mkdocs-structure`, `spec/project/release-regression-scope`, `spec/project/requirements-elicitation`, `spec/project/taskfile`, `spec/project/test-case-derivation`, `spec/project/test-cycle-result-analysis`, `spec/ansible/playbook-development`, `spec/claude/claim-provenance`, `spec/claude/mcp-tool-preference`, `spec/claude/research-plan-implement`, `spec/design/corporate-design-colors`, `spec/project/i18n-completeness`, `spec/project/spec-readiness`, `spec/project/test-cycle-code-adaptation`.

**Narrowed out:** the 57 specs of `.audits/spec-readiness/2026-Q4.md`, and five accepted specs, for which the quarterly rule doesn't apply: `portfolio/tech-stack-discovery`, `project/audience-identification`, `project/blog-author`, `project/lektorat`, and `project/release-notes-audience-analysis`.

**Prior audit:** `.audits/spec-readiness/2026-Q3.md` and its supplement `.audits/spec-readiness/2026-Q3-unaudited-specs.md`.

## Summary

| Spec | Critical | Warning | Suggestion | Info |
| --- | --- | --- | --- | --- |
| claude/skill-agent-catalog | 1 | 4 | 3 | 1 |
| claude/skill-agent-frontmatter | 0 | 3 | 1 | 1 |
| project/api-documentation | 0 | 2 | 1 | 0 |
| project/branching-model | 1 | 2 | 1 | 0 |
| project/continuous-integration | 0 | 1 | 1 | 1 |
| project/mermaid-diagrams | 1 | 3 | 3 | 0 |
| project/test-tier-static-analysis | 0 | 2 | 0 | 2 |
| project/test-tier-unit | 1 | 2 | 0 | 1 |
| design/graphic-prompt-authoring | 1 | 3 | 2 | 0 |
| project/bdd-page-object-integration | 0 | 4 | 0 | 0 |
| project/portfolio-inherited-spec-layer | 0 | 2 | 2 | 0 |
| project/readme-structure | 0 | 2 | 2 | 0 |
| project/release-artifact | 2 | 5 | 2 | 0 |
| project/release-automation | 3 | 4 | 1 | 1 |
| project/rest-api-design | 0 | 3 | 1 | 0 |
| project/artifact-signing | 3 | 3 | 2 | 2 |
| project/dependency-audit | 0 | 6 | 1 | 0 |
| project/docs-freshness | 2 | 4 | 2 | 1 |
| project/e2e-failure-diagnosis | 2 | 3 | 1 | 1 |
| project/license-check | 0 | 2 | 1 | 1 |
| project/test-cycle-foundation | 0 | 0 | 0 | 1 |
| project/yaml-json-schema | 0 | 3 | 2 | 0 |
| claude/resumable-work | 1 | 2 | 0 | 1 |
| claude/trusted-author-injection-guard | 0 | 1 | 0 | 2 |
| design/png-to-transparent-svg | 0 | 1 | 2 | 0 |
| project/backstage-catalog-generation | 0 | 1 | 2 | 2 |
| project/continuous-delivery | 0 | 1 | 1 | 0 |
| project/diagram-opportunity | 0 | 2 | 1 | 1 |
| project/lektorat-auto-revise | 2 | 2 | 2 | 0 |
| project/test-cycle-case-determination | 0 | 1 | 0 | 1 |
| claude/permission-allowlist | 0 | 3 | 1 | 0 |
| claude/skill-agent-naming | 0 | 2 | 2 | 0 |
| frontend/testability-identifiers | 0 | 3 | 0 | 0 |
| project/blog-author-trigger | 1 | 4 | 1 | 0 |
| project/link-validation | 0 | 4 | 1 | 0 |
| project/readability-lix | 0 | 3 | 1 | 1 |
| project/source-code-review | 0 | 1 | 1 | 2 |
| project/test-tier-component | 0 | 3 | 0 | 1 |
| ansible/role-development | 2 | 2 | 1 | 0 |
| claude/dispatch-brief | 0 | 1 | 0 | 0 |
| project/code-security-audit | 0 | 2 | 1 | 0 |
| project/kubernetes-deployment-best-practices | 1 | 2 | 1 | 1 |
| project/monitoring-observability | 1 | 2 | 2 | 0 |
| project/post-audience-communication | 1 | 5 | 0 | 0 |
| project/prose-style | 0 | 5 | 0 | 0 |
| project/test-tier-integration | 0 | 2 | 0 | 0 |
| claude/review-plan | 0 | 2 | 1 | 0 |
| project/bjw-s-common-chart-deployment | 0 | 3 | 2 | 1 |
| project/mkdocs-structure | 1 | 4 | 1 | 0 |
| project/release-regression-scope | 0 | 1 | 0 | 0 |
| project/requirements-elicitation | 0 | 2 | 1 | 0 |
| project/taskfile | 0 | 3 | 0 | 0 |
| project/test-case-derivation | 0 | 2 | 0 | 0 |
| project/test-cycle-result-analysis | 0 | 1 | 0 | 0 |
| ansible/playbook-development | 1 | 3 | 1 | 2 |
| claude/claim-provenance | 0 | 1 | 0 | 0 |
| claude/mcp-tool-preference | 0 | 1 | 1 | 1 |
| claude/research-plan-implement | 0 | 3 | 1 | 0 |
| design/corporate-design-colors | 0 | 6 | 0 | 3 |
| project/i18n-completeness | 0 | 2 | 0 | 0 |
| project/spec-readiness | 0 | 0 | 2 | 1 |
| project/test-cycle-code-adaptation | 0 | 3 | 0 | 1 |
| **Total** | **28** | **155** | **59** | **34** |

**Verdict:** 17 of the 28 Critical findings are simple corrections and are resolved in the change that adds this file. Four are contradictions between two rules; the operator decided each on 2026-12-30, and all four are resolved. Seven are external statements with too few recorded sources; they were researched and resolved on 2026-12-31. None of the 62 specs is up for promotion, so nothing is blocked; a spec with an open Critical finding can't be promoted.

Most Warnings are the same kind: a requirement that no acceptance criterion tests. They belong to the coverage work of issue 893.

## Findings

### Critical

#### References to a section that doesn't exist or doesn't hold the content

- [x] **`claude/resumable-work`:** `de.md:93` cites §Offene Fragen, which is §Open Questions there, and that section no longer holds a trigger. Fix: the pointer is removed in both languages.
- [x] **`project/lektorat-auto-revise`:** `de.md:38` cites `lektorat` §Outputs instead of §Ausgaben. Fix: heading corrected.
- [x] **`project/lektorat-auto-revise`:** `de.md:99` cites §Bedeutungserhaltungs-Garantien, the heading is §Semantik-Erhaltung. Fix: heading corrected.
- [x] **`project/release-automation`:** `de.md:178` cites §Berechtigungen und Schutz, the heading is §Berechtigungen und Protection. Fix: heading corrected, also in `workflow-health/de.md:168`.
- [x] **`project/release-automation`:** `de.md:178` cites `workflow-health` §Bekannte Plattform-Constraints instead of §Bekannte Plattform-Einschränkungen. Fix: heading corrected.
- [x] **`project/release-artifact`:** `de.md:57` cites `sprint` §Lebenszyklus instead of §Lifecycle. Fix: heading corrected.
- [x] **`project/artifact-signing`:** `en.md:120` and `de.md:120` cite `continuous-delivery` §F for the matrix that stands in §D. Fix: section corrected.
- [x] **`project/artifact-signing`:** `de.md:52` cites §Nicht-Ziele instead of §Non-Goals. Fix: heading corrected.
- [x] **`project/docs-freshness`:** `de.md:34` cites `link-validation` §Severity instead of §Schweregrad-Klassifikation. Fix: heading corrected, also the reverse reference in `link-validation:103`.
- [x] **`project/e2e-failure-diagnosis`:** `de.md:183` cites §Autor-zeitliche Behauptungen instead of §"Author-Time-Aussagen". Fix: heading corrected.
- [x] **`project/e2e-failure-diagnosis`:** `en.md:179` and `de.md:179` cite `e2e-test-stability` §C for a statement in its §Open Questions. Fix: section corrected.
- [x] **`ansible/playbook-development`:** `de.md:9` cites `project-structure` §Source-Layout instead of §Quellcode-Layout. Fix: heading corrected.
- [x] **`ansible/role-development`:** `de.md:9` cites `project-structure` §Source-Layout instead of §Quellcode-Layout. Fix: heading corrected.

#### Statements that aren't true

- [x] **`project/release-automation`:** lines 27, 126, and 158 name `commons-release-drafter.yml`, which `nolte/gh-plumbing` no longer has. Fix: now `commons-release-drafter-v8.yml`, also in `branching-model`, `release-skill-layer`, `docs/release-audiences.md`, and a workflow comment.
- [x] **`project/release-artifact`:** line 40 names the command `claude --plugin nolte-shared@1.7.0`, but the CLI has no such option. Fix: example removed.
- [x] **`project/mkdocs-structure`:** line 77 says `docs-freshness` skips a page with `last_updated: generated`, but that spec had no such rule. Fix: `docs-freshness` and its agent now carry the rule, with a criterion.
- [x] **`project/post-audience-communication`:** line 159 says an omitted audience field fails the build, but the schema fills in defaults. Fix: statement corrected.

#### Contradictions between two rules

- [x] **`project/test-tier-unit`:** line 91 requires unit tests in pre-commit, `portfolio/verification-policy` lines 36 and 41 forbid heavy tiers locally under `verification: remote`. Decision (operator, 2026-12-30): pre-commit only under `verification: local`; CI stays mandatory everywhere. Fixed, also in `quality-gate` and `test-tier-component`.
- [x] **`project/branching-model`:** line 36 lets only the release workflow with `GITHUB_TOKEN` update `main`, `workflow-health` lines 57 to 63 require another credential for workflow changes. Decision (operator, 2026-12-30): only the release workflow updates `main`, with `GITHUB_TOKEN` or the shared `gh-plumbing` credential. Fixed. `workflow-health` line 56 and `release-publish-trigger` described a manual fast-forward of `main`; the operator allowed it on 2026-12-30 as a narrow maintainer exception in `branching-model` §Release flow.
- [x] **`project/blog-author-trigger`:** line 80 derives the post slug from the feature slug, `blog-author` line 67 from the English title. Decision (operator, 2026-12-30): the feature slug wins where the post has a feature; `blog-author` and `post-writing-style` aligned; an update keeps its slug. Fixed.
- [x] **`project/docs-freshness`:** line 72 requires the full finding list, line 73 caps each category at 15 entries. Decision (operator, 2026-12-30): the artifact lists every finding, the cap holds for the conversation listing only. Fixed, also in `link-validation`, which carried the same pair of rules.

#### External statements with fewer than three recorded sources

Measured against `spec/claude/research-triangulate/` §Author-time assertions; the severity list of `spec-readiness` doesn't name this pattern. Decision (operator, 2026-12-31): research the sources and record them. Fixed: every statement carries sources, wrong and outdated ones are corrected, and the operator confirmed the statements that have fewer than three independent sources. Rules changed with it: in `ansible/role-development` the Molecule driver and the `ansible-lint` rules, with a new recommendation for a drift check in CI; in `project/artifact-signing` `ServerSideApply` is optional, and the compare options have an acceptance criterion.

- [x] **`design/graphic-prompt-authoring`:** line 46.
- [x] **`project/artifact-signing`:** lines 47, 53, 71, 83, 84, and 96.
- [x] **`claude/skill-agent-catalog`:** lines 120 and 127.
- [x] **`project/mermaid-diagrams`:** lines 31 to 43 and 58.
- [x] **`ansible/role-development`:** lines 73 and 80.
- [x] **`project/kubernetes-deployment-best-practices`:** lines 85, 121, and 123.
- [x] **`project/monitoring-observability`:** lines 40, 41, 103, and 129 to 139.

### Warning

The groups are the eight reviewer runs. Line numbers refer to the audited revision.

#### Group 1

- **skill-agent-catalog, `:191` against `:120`**: the AC says generated catalog markdown "isn't committed under `docs/`" unconditionally, while the fallback requires committing it (AC `:192`). Fix: prefix the AC with "Under deploy-time generation".
- **skill-agent-catalog, `:198` against `:151`**: the AC requires that a tag index page exists, but the Requirement lets it be omitted when no artifact declares a tag. Fix: add that exception to the AC.
- **skill-agent-catalog, `:207` against `:143`**: a SHOULD ("Referenced by" section) becomes unconditional in the AC. Fix: add "or records why it is left out".
- **skill-agent-catalog, coverage gaps**: no AC tests lines 52, 64, 69, 72, 88, 90, 107, 108, 109, 113, 120, 128, 150, 158, 163, 164, 167. Fix: add or extend criteria, or mark coverage exceptions.
- **skill-agent-frontmatter, `:160`**: orphan AC (files exist, `Status: draft`, `Portfolio-Scope: local`, in sync) that traces to no Requirement or Goal and would fail on promotion. Fix: drop it or add a Requirement without the status clause.
- **skill-agent-frontmatter, `:169`**: orphan AC (`task test` passes, Vale-clean). Fix: remove it, since it is a delivery gate.
- **skill-agent-frontmatter, coverage gaps**: lines 43, 52, 67. Fix: add criteria.
- **api-documentation, `:91`**: orphan AC (skill and agent cite this spec), stated only in Context (`:9`). Fix: add a Requirement for it or remove the AC.
- **api-documentation, coverage gaps**: lines 36, 38, 43, 44, 45, 49, 50, 53, 58, 59, 60, 65, 66, 70, 72. Fix: add criteria, above all for the credential ban (`:66`) and `info` completeness (`:43`).
- **branching-model, `:85` against `:32`**: the AC makes the SHOULD about excluding `exp` from release notes mandatory. Fix: add "or records why not".
- **branching-model, coverage gaps**: lines 30, 31, 37, 38, 41, 42, 43, 49, 50, 51. Fix: add criteria, above all for the hotfix flow (`:49-51`).
- **continuous-integration, coverage gaps**: lines 54, 55, 62, 63, 64, 70, 71, 72, 73, 83, 88, 90, 92, 93, 100, 102, 104, 109, 110, 118, 119, 124, 125. Fix: add grouped criteria per section.
- **mermaid-diagrams, `:103` against `:42`**: the AC demands `docs/requirements.txt` and drops "or the equivalent docs install set". Fix: restore that alternative.
- **mermaid-diagrams, `:112` against `:97`**: the AC allows a tracked follow-up where the Requirement demands the update in the same pull request. Fix: remove the alternative or add it to the Requirement.
- **mermaid-diagrams, coverage gaps**: lines 45, 67, 82, 87, 88, 98. Fix: add criteria, above all for the single theme configuration (`:45`).
- **test-tier-static-analysis, `:116`**: orphan AC that traces only to an Open Question (`:154`). Fix: add the matching Requirement or remove the AC.
- **test-tier-static-analysis, coverage gaps**: lines 83, 85, 107. Fix: add criteria.
- **test-tier-unit, `:91` and `:18` against `project/quality-gate/en.md:57`**: quality-gate lets pre-commit run the `fast` scope with "tests skipped" and leaves that choice to the repository, while unit requires unit tests in pre-commit and says the fast gate runs them. This is separate from the Critical because it also applies under `local`. Fix: align the two on whether pre-commit must run unit tests.
- **test-tier-unit, coverage gap**: line 53. Fix: add a criterion for preferring sociable tests.

#### Group 2

**release-artifact**

- **Coverage gap** `en.md:34,35,47,58,59,70,77,79,83,84`: these MUST/SHOULD bullets have no criterion testing them (for `:47`, the `artifact_kinds` declaration). Fix: add criteria or coverage exceptions.
- **MAY against a neighbour's MUST** `en.md:40`: a manual `marketplace.json` edit "followed by a commit on `develop`" MAY satisfy the requirement. `release-automation/en.md:94,103` MUSTs a `chore(release)` PR and MUSTs rejecting any other pre-aligned state, and `:63` lists that file as version-bearing. Fix: restrict the fallback to the `chore(release): <tag>` PR path.
- **HACS detection** `en.md:33` against AC `:89`: the AC requires recognising HACS "via the same signals", but `:33` lists no HACS signal, and I found none in `github-issue-templates`. Fix: add the `custom_components/<name>/manifest.json` signal to `:33`.
- **AC adds a rule and the spec fails it** AC `:101`: it says lower specs "MUST NOT carry an outbound link" and expects cross-links at "the validation rules table". No Requirement states the first, and the table `:39-46` has no such link. Fix: reduce the AC to the links at `:63-69`.
- **Orphan AC** `en.md:102`: "The sibling `sprint` spec cross-links to this spec" traces to no Requirement or Goal here. Fix: remove it or add the Requirement.

**release-automation**

- **AC contradicts a Requirement** AC `:153` against `:119,121`: the AC expects a `release-cd-refresh-master.yml` run within 5 minutes of publishing. `:121` says a `release: published` event under `GITHUB_TOKEN` "doesn't cascade", and `:119` MUSTs `GITHUB_TOKEN` on the fallback path, which `:92` calls the current default. Fix: scope the AC to the App-token path, or name the manual refresh step for the fallback.
- **Coverage gap** `en.md:36,41,46,47,48,49,50,52,71,87,88,95,96,103,104,118,119,120,127,132,133,134,139,140`: untested MUST/SHOULD bullets (recurring since Q3). Fix: add criteria or coverage exceptions.
- **Dropped exception** AC `:147`: "no broader scope", while `:117` allows broader scopes when "explicitly justified in the workflow comments". Fix: add the exception to the AC, or remove it from `:117`.
- **SHOULD gated as mandatory** AC `:151`: "A `dry_run: true` dispatch input is present", while `:51` is SHOULD. Fix: append "or the deviation and its reason are recorded".

**bdd-page-object-integration**

- **Coverage gap** `en.md:46,47,48,52,53,54,55,59,60,61,62,66,67,68,72,73,74,80,85,89`: ACs `:109-116` check that the spec text states the rules ("is stated", "is specified"), not that a project follows them. This is a judgement call: if such document checks count as coverage, the list is much shorter. Fix: rewrite the ACs as observable checks on a consuming project.
- **Goal against Non-Goal** `en.md:28` against `:35`: the Goal is to specify "where assertions sit", while the Non-Goal disclaims "where assertions live" as owned by `e2e-test-automation`. `:53,61` then regulate it. Fix: narrow the Non-Goal to assertion placement outside the BDD seam.
- **Load-bearing Open Question** `en.md:133` (hard gate or strong SHOULD for dual use): the answer decides the strength of `:54` (SHOULD exercise) against `:84` (MUST drive both). Fix: decide it and align both bullets.
- **Load-bearing Open Question** `en.md:134` (projects without non-BDD tests): one answer relaxes the MUST at `:84`. Fix: state the dedicated reuse example or the design-review fallback in `:84`.

**graphic-prompt-authoring**

- **Coverage gap** `en.md:43,45,47,49,55,58,61`: untested bullets (`:58` is only partly tested, because asset type, variants, dimensions and format are unchecked). Fix: add criteria.
- **SHOULD gated as mandatory** AC `:76,77` against `:48,60`. Fix: record the deviation option in both ACs, or raise the bullets to MUST.
- **AC widens the Requirements** AC `:79`: "no execution or network tools" and "cites this spec" go beyond `:67`, which only forbids requiring network access. Fix: add a tool-surface Requirement or trim the AC.

**portfolio-inherited-spec-layer**

- **Coverage gap** `en.md:76,91,102,110,164`: untested bullets. AC `:184` reaches `:91` only by a section roll-up. Fix: add criteria.
- **SHOULD gated as mandatory** AC `:185,186,187` against `:141,117,123`. `spec-drift-audit:29` MUSTs the first, but a criterion elsewhere does not change this spec's strength. Fix: raise the three bullets to MUST, or add the recorded-deviation clause.

**readme-structure**

- **Coverage gap** `en.md:41,56,58,69,70,74`: untested bullets (for `:56` and `:58`, the obligation inside the MAY). Fix: add criteria.
- **ACs stricter than or different from the Requirements** `en.md:80,83,86,93`: `:80,83` gate the SHOULDs at `:42,49`; `:86` requires `## Status` unconditionally against SHOULD `:52`; `:93` adds "excluding code blocks", which `:73` lacks. Fix: align the four ACs with their bullets.

**rest-api-design**

- **MUST against SHOULD** `en.md:91` against `:133`: "wrong content type" MUST be `400`, while the SHOULD validates `Content-Type` and answers `405` / `415`. Fix: remove "wrong content type" from the `400` definition.
- **Coverage gap** `en.md:42,48,49,51,59,60,64,65,66,67,93,98,101,102,108,113,114,115,116,117,132,133,137,138`: untested bullets, including MUST paginate (`:113`) and MUST authenticate (`:132`). Fix: add criteria.
- **SHOULD gated as mandatory** AC `:151`: the headers and `410 Gone` come from SHOULDs `:106,109`. Fix: add the recorded-deviation clause.

#### Group 3

Paths are `spec/project/<spec>/en.md` unless marked `de`.

**artifact-signing**

- **Warning, coverage (counted once).** No criterion tests :38, :39, :40, :45, :46, :53, :54, :55, :56, :57, :62, :63, :70, :71, :72, :76, :79, :83, :85, :87, :88, :93, :96, :101, :102, :103. Fix: add criteria, grouped by section, or sharpen the existing roll-ups.
- **Warning, :146, load-bearing Open Question.** It asks whether Kyverno can verify GitHub attestations from GHCR fallback tags, while :86 requires that in production. Fix: run the staging proof of concept, or state a fallback in §G.
- **Warning, :104 against :36, :84 and AC :108.** :104 allows a break-glass hardware key signer, but :36 requires keyless signing, :84 rejects any other identity fail-closed, and :108 requires every signature to verify against the GitHub OIDC issuer. Fix: write the break-glass carve-out into §A, §G and the criterion.

**dependency-audit**

- **Warning, coverage (counted once).** No criterion tests :26, :28, :29, :34, :38, :44, :47, :51, :55, :56, :58, :61, :63, :68, :69, :70, :73, :74, :76, :77, :80, :81, :82. Fix: add criteria, starting with response windows other than critical, ignore expiry and skipped-subroot blocking.
- **Warning, AC :85 against :32.** The criterion allows "a documented exception" for a skipped quarter; the MUST has none. Fix: add the exception to :32 or remove it from :85.
- **Warning, AC :89 against :55 and :56.** The criterion requires a Taskfile target, but :56 expressly allows a repository to have none. Fix: make :89 conditional, or require the target in Requirements.
- **Warning, AC :91 against :33.** The criterion requires the artifact "for any release tag" to reference the audit state, but no requirement says so and :33 only covers releases with a dependency change. Fix: add the rule under §Audit artifact or narrow the criterion.
- **Warning, :29 against `license-check` :75–77.** :29 says license findings without an allowlist are "`review`, not … failure"; license-check says deny-tier components "fail automatically" with no further declaration needed. The :29 wording sits inside a MAY bullet, hence not Critical. Fix: limit the :29 sentence to repositories that have not adopted `license-check`.
- **Warning, Goal :15 against `license-check` :122.** The goal says license compliance "reports through the same artifact"; license-check says the two "never merge their findings" and uses `.audits/license-check/` (:118). Fix: decide on one artifact or two and reword the loser.

**docs-freshness**

- **Warning, coverage (counted once).** No criterion tests :26, :28, :40, :54, :60, :67, :71 (location outside `docs_dir`), :72, :73, :74, :77, :78, :79, :80, :81. Fix: add criteria.
- **Warning, AC :84 against :58.** Same added quarter exception as dependency-audit. Fix: align the two.
- **Warning, AC :86 against :54.** The criterion lets release notes carry waivers; :54 puts waivers in the audit artifact. Fix: point :86 at the artifact.
- **Warning, :32 against `mkdocs-structure` :120.** That spec says an unknown audience ID "is a `docs-freshness` finding", but no category here covers it, and every finding must fall into exactly one. Fix: add the category and its severity.

**e2e-failure-diagnosis**

- **Warning, coverage (counted once).** The criteria mostly check the document itself. None tests :34, :35, :36, :40, :42, :43, :48, :59, :60, :61, :62, :63, :71, :72, :73, :74, :75, :81, :82, :83, :84, :94, :95, :96, :97, :98, :99, :103, :104, :105, :106, :111, :122, :145. Fix: add behavioural criteria per section.
- **Warning, AC :150, orphan.** "Every rule is testable" traces to no Requirement or Goal. Fix: add a Goal or drop it.
- **Warning, AC :151, orphan.** Discharge of research mandates traces to no Requirement or Goal. Fix: drop it or move it to §Sources.

**license-check**

- **Warning, coverage (counted once).** No criterion tests :32, :33, :34, :39, :40, :47, :48, :59, :60, :77, :78, :81, :82, :89, :90, :94, :100, :101, :109, :115, :118, :119, :122, :123, :124, :125. Fix: add criteria.
- **Warning, :104 and AC :138, undefined window.** Both rely on a "bounded window aligned with" dependency-audit, whose windows are keyed to CVE severity, which license findings do not have. Fix: state the window per license tier.

**yaml-json-schema**

- **Warning, coverage (counted once).** No criterion tests :47, :52, :58, :59, :60, :61, :79, :93, :94, :102, :109, :110, :114, :117, :121, :122, :123. Fix: add criteria.
- **Warning, AC :136 against :72, :75 and :78.** The criterion requires all ten top-level keys and rejects any extra one, but `required` and `$defs` are conditional and :78 permits `vendorExtensions`. Fix: restate :136 with the conditional keys and that exception.
- **Warning, :71 and :73 against :65 and :78.** :71 and :73 call for top-level `oneOf`/`anyOf`, `allOf` and `unevaluatedProperties`, none of which are among the "exactly" ten keys. `scripts/validate_schemas.py` appears to treat some of them as sharing a slot. Fix: name the substitute keys in the skeleton.

#### Group 4

Coverage line numbers are in `en.md`. Bullets that a criterion tests only in part were not counted.

- **resumable-work, coverage:** 26 bullets have no criterion (`en.md:37,45,51,60,66,67,72,73,74,75,77,79,85,86,88,89,92,93,94,98,101,102,103,104,109,116`). The "Notes on coverage" paragraph (`:134`) is not the `(coverage exception: <reason>)` form, so it excuses none; this class also appeared in Q3. Fix: add criteria, or add exceptions where no rewording can make a bullet testable.
- **resumable-work, `en.md:97` and `de.md:93`:** both cite "the measurable trigger in §Open Questions", but that section (`en.md:136-138`) only says all questions are settled and contains no trigger. Fix: state the trigger inline or drop the parenthesis.
- **trusted-author-injection-guard, coverage:** `en.md:44,50,70` are untested (bots not trusted by default, resolver tool names in the allowlist, `tools:` grants). Fix: add one criterion for each.
- **png-to-transparent-svg, coverage:** `en.md:29,30,36,37` are untested (vtracer on the cleaned PNG, thresholds owned by the agent, input shapes, input never overwritten). Fix: add criteria for these four.
- **backstage-catalog-generation, coverage:** `en.md:174,191,192,204,226,236,237` are untested (date conversion, entity-provider path, frontend invariance, no guessed `system`/`dependsOn`/`domain`, flagging unresolvable owners, self-validation, reference existence unverified). Fix: add generator criteria for these.
- **continuous-delivery, coverage:** `en.md:50,57,58,65,66,80,87,88,95,102,103,107,117,118` are untested. Fix: add criteria, grouped by section A-C and E-I where one text can test several bullets.
- **diagram-opportunity, coverage:** `en.md:32,47,51,53,61,70,76,77,82,85` are untested. Fix: add criteria, above all for anti-pattern demotion, the confidence definitions and cap overrides.
- **diagram-opportunity, `en.md:77` vs `:58`:** `:77` says the top report is "prioritised by `suggestion` first per §Volume control", so `info` findings cost it nothing, but `:58` orders only by confidence, heading level and path. An `info` suppression finding can therefore take a capped slot. Fix: add severity as the first sort key in `:58`, or exclude `info` from `findings`.
- **lektorat-auto-revise, coverage:** `en.md:40,56,67,96,99,122,124,125` are untested (default severity floor, no routing widening, briefing format, run completion, LIX convergence, spec references). Fix: add criteria for these.
- **lektorat-auto-revise, `en.md:49` with `:80`:** GitHub Release, Issue and PR bodies are routed to `audience-doc-author`, which must edit "in place". `agents/audience-doc-author.md` writes files only, and its Bash use is limited to prose lint, so it cannot update a GitHub body. Fix: remove those bodies from the route, or say who fetches and writes them back.
- **test-cycle-case-determination, `en.md:11`:** the spec says it fills the foundation's meta-contract including anti-patterns, and `test-cycle-foundation/en.md:80` makes "canonical anti-patterns" a MUST, but the spec has no anti-pattern content beyond that sentence. Its siblings need the same check; I did not audit them. Fix: add an anti-patterns subsection.

#### Group 5

Line numbers refer to `spec/<spec>/en.md`.

**claude/permission-allowlist**

- **Lines 27, 31, 35, 36, 38, 39, 42, 43, 44, 47, 48, 49, 54, 57, 58: no AC tests these bullets (recurring from Q3).** AC line 62 checks only the classes from §Scope and location, so the prefix-form ban (36) and the write-capable MCP ban (39) are untested. Fix: add ACs for these, starting with 36, 39 and 54.
- **Line 63 (against line 26): stale restatement.** Line 26 says the local file "isn't committed", while the AC accepts "either not committed or is explicitly listed in `.gitignore`", so a committed and ignored file passes. Fix: require that the file is not tracked.
- **Line 64 (against line 44): stale restatement.** The MUST puts the removal reason in the commit message, while the AC checks the PR body and also demands a justification for new candidates. Fix: check commit messages, or move the requirement to the PR body.

**claude/skill-agent-naming**

- **Lines 34, 41, 47, 49, 53: no AC tests these bullets (recurring from Q3).** At lines 37 and 43 only the exception-list half is tested (AC line 70), not "every new ... MUST follow". Fix: add ACs for name form, per-plugin consistency, inheriting-plugin exception lists and the rename procedure.
- **Line 71: orphan AC.** "`spec/README.md` indexes this spec; en/de stay structurally in sync" traces to no Requirement or Goal. Fix: drop it or add the matching requirement.

**frontend/testability-identifiers**

- **Lines 37, 43, 44, 79: no AC tests these bullets.** They cover declaring the mechanism, erring towards test-relevant, naming the hook first, and surviving cosmetic changes. Fix: add ACs for them.
- **Line 107 (against lines 36 and 83): stale restatement that the spec itself fails.** Line 36 limits the no-concrete-attribute rule to "this section", the AC extends it to every binding requirement outside the profile, and line 83 (outside the profile) names `role` and `aria-label`. Fix: except accessibility attributes in the AC, or move them into the profile.
- **Line 115: orphan AC.** The component-tier delimitation traces only to a Non-Goal (line 27). Fix: add a requirement for the delimitation or drop the AC.

**project/blog-author-trigger**

- **Lines 40, 44, 52, 55, 62, 70, 82, 92, 94, 109, 115, 116: no AC tests these bullets.** Fix: add ACs for the role declarations, payload fields, in-session and sequential choice, and the repository-boundary rules.
- **Line 61 against lines 62 and 67: the event fires before its payload exists.** The event is "observed at the moment the feature record is written to disk", yet MUST carry the SHA of the "transition commit", which need not exist then. Fix: fire the event after the transition is committed.
- **Line 92 against line 107: the implicit deferral cannot satisfy the artefact schema.** A session ending without a choice counts as Choice 3, but the YAML MUST carry an operator-supplied `deferral_reason` and no step is left to write it. Fix: write the entry when the trigger fires, with a default reason.
- **Lines 15, 30, 69, 168: pointers to content that does not exist.** All four say the question is tracked under §Open questions, but that section (line 154) says everything was settled and names no wiring or other-transition question. Line 168 also has a bracketed reference with no target. Fix: remove the pointers or restore the entries.

**project/link-validation**

- **Lines 33 ff.: no AC tests lines 34, 37, 43, 47, 57, 63, 89, 91, 92, 96, 97, 99, 100, 107, 113, 130, 134, 135, 136.** Fix: add ACs, starting with anchor resolution (57), link extraction (37, 43) and probe discipline (96, 97, 100).
- **Lines 60 and 61 against line 105: conflicting severity for a 403.** Line 60 classes it "**unverifiable** (info)" and line 61 "rate-limited (warning)", while the MUST scale lists soft-list `unverifiable` as warning. Fix: state one severity and one class per case.
- **Lines 68 and 146 against lines 73 and 105: conflicting severity for local hosts.** Line 68 says MUST "emit `info`-severity findings" for quality and AC 146 lists "local host" at info, while line 73 and the MUST scale say `warning`. Fix: take local host out of the info lists.
- **Line 142 (against line 111): stale restatement.** The requirement lets a repository add a path filter, while the AC demands the offline job "on every PR" without that exception. Fix: add the carve-out to the AC.

**project/readability-lix**

- **Lines 68, 69, 74, 84, 85, 94, 112, 118, 129, 143, 149, 150: no AC tests these bullets.** Fix: add ACs, starting with structural sentence boundaries (68) and the rule that supplementary metrics never gate the loop (149).
- **Line 100 against line 156: "convergence target" is defined twice.** Line 100 calls `aim` "the convergence target", while line 156 defines it as at or below `warn`. Fix: call `aim` the writing target.
- **Lines 92 and 93 against ACs 172 and 173: the decompounding alternative cannot be conformant.** Line 93 allows decompounding "instead" of the offset and forbids combining them, but the only corridor table has the offset built in and both ACs require it unconditionally. Fix: define the corridors for decompounding mode and scope the ACs to offset mode, or drop the option.

**project/source-code-review**

- **Lines 35, 36, 37, 43, 44, 50, 72, 97, 101, 106, 107: no AC tests these bullets.** Fix: add ACs, starting with profile completeness (72), scope discovery (43, 44) and the report lead (97).

**project/test-tier-component**

- **Lines 58, 76, 83, 103: no AC tests these bullets (the anti-pattern gap, line 103, recurs from Q3).** Fix: add ACs, starting with rejection of the anti-patterns.
- **Whole spec, against `project/test-pyramid-foundation` line 92: no verification style is declared.** The foundation's MUST says "a tier spec states which it expects" (state or behaviour verification), and a grep for `verification`, `over-mock` and behaviour/state verification finds nothing here. Fix: add one requirement and AC stating the expected style.
- **Line 89 against foundation line 85: the fidelity rule is restated.** The foundation says a tier spec "**MUST NOT** restate the rule or its exemption". Line 89 announces it will not, then restates the declaration condition ("Where the divergence can't be closed, it **MUST** be named in the double itself"). I rate this Warning, not Critical, because the two do not demand opposite behaviour. Fix: replace the restatement with the reference alone.

#### Group 6

**ansible/role-development**
- **Coverage, `en.md:39,43,50,51,54,55,57,61,62,66,67,68,74,76,80,81,82,87,88,92`:** no AC at `:99-111` tests these bullets (for `:39` the `tests/` part, for `:74` the verify step). Fix: add criteria or coverage exceptions.
- **Stale restatement, `:108` vs `:74`:** the AC requires the `docker` or `podman` driver, while the Requirement only says SHOULD. Fix: raise the Requirement to MUST or soften the AC.

**claude/dispatch-brief**
- **Coverage, `en.md:32,33,34,36,37,39,40`:** ACs `:48-53` check that the spec states each rule, not that a brief or specialist follows it. Only `:36` ("MUST NOT invent bounds") is mentioned by no AC. Fix: reword the ACs to check an actual brief and refutation, and add one for `:36`.

**project/code-security-audit**
- **Coverage, `en.md:35,41,47,49,58`:** report return and persistence, declared-posture audit, input validation and rate limiting, frontend checks, and citing this spec have no AC. Fix: add criteria.
- **Stale restatement, `:65,66` vs `:46,50`:** the ACs require Critical severity for a missing tenant filter and for a hard-coded secret, which neither Requirement states. Fix: put the severity floor into the Requirements.

**project/kubernetes-deployment-best-practices**
- **Coverage, `en.md:34-39,43-48,52-54,58-61,65-67,71-74,78-80,84-87,91-93`:** ACs `:98-104` check that the spec states the rules, not that a deployment meets them; the catch-all at `:104` covers nothing by itself. Not mentioned by any AC: `:46,61,85,87`. Fix: write deployment-level criteria.
- **Cross-spec, `:71` vs `bjw-s-common-chart-deployment/en.md:61`:** this spec requires a readiness probe without exception, while bjw-s allows disabling a probe with a recorded rationale. Fix: limit the bjw-s exception to liveness and startup, or state the carve-out here.

**project/monitoring-observability**
- **Coverage, `en.md:40-42,46-48,52-55,59-61,65-67,72-74,78-79,83-84,88-89,104`:** ACs `:109-114` check that the spec states the rules, not that an application meets them. Not mentioned by any AC: `:55,61,84,104`. Fix: write application-level criteria.
- **Stale restatement, `:113` vs `:89`:** the AC calls the fail-closed allow-list mandatory and `[locked]`, while the Requirement says SHOULD. Fix: drop the allow-list from the mandatory wording, or raise `:89` to MUST.

**project/post-audience-communication**
- **Coverage, `en.md:59,60,74,75,84,85,99,100,107,110,111,112,151,152`:** none of a-1 to a-13 tests these. Fix: add criteria or coverage exceptions.
- **Stale restatement, `:169` (a-9) vs `:60`:** "No post in the recent five-post window targets ... `A` exclusively" reads as banning the audience that should get about 50%, and it turns a SHOULD into a hard gate. Fix: reword a-9 to the intended distribution check.
- **Stale restatement, `:165` (a-5) vs `:120`:** the AC makes the escape hatch mandatory, while the Requirement says SHOULD. Fix: align the two strengths.
- **Stale restatement, `:172-173` (a-11) vs `:76,77,88,89`:** the AC requires the "out of scope" section, expertise signal, portfolio link and date signal, all of which are SHOULD. Fix: mark them as recommended in a-11, or raise the Requirements.
- **Dangling pointer, `:136` (also `de.md:132`):** it points to §Open questions for a "deferred lint-friendly variant", and `:196` contains no such item. Fix: remove the pointer or restate the variant.

**project/prose-style**
- **Coverage, `en.md:25,27,28,40,57,70,75,76,86,98,99,100,105,112,116,117`:** no AC at `:120-136` tests these. Fix: add criteria or coverage exceptions.
- **MUST vs SHOULD, `:51` vs `:99`:** one says MUST use contractions where Microsoft expects them, the other SHOULD use them "sparingly". Fix: remove "sparingly".
- **Stale restatement, `:134` vs `:103,108`:** the Requirements say `nolte/vale-style` carries the bias-free substitutions, while the AC says the Microsoft package does, "without a repository vocabulary". Fix: name one source in all three places.
- **Dangling pointer, `:108`:** "The countable revisit trigger is recorded in §Open Questions", but `:140` only says everything was settled. Fix: restate the trigger or delete the sentence.
- **Cross-spec, unverified reading, `:85` vs `pull-request-workflow/en.md:126`:** prose-style says MUST NOT lint a bot PR's title; the other says to skip "only the body checks" and the "title check MUST still run". The latter may mean only the Conventional Commits check. Fix: say in both specs which title check bots skip.

**project/test-tier-integration**
- **Coverage, `en.md:55-57,61-63,67-69,73-74,78-79,83-84,92`:** ACs `:101-109` check what the spec requires, not what a test does. Only `:68` is mentioned by no AC. Fix: write test-level criteria.
- **Load-bearing Open Question, `:130`:** it asks whether to permit a documented in-memory fake, which `:62` already forbids and `:102` gates on. Warning only, since this is not a promotion run. Fix: record it as settled by `:62`, or reopen the MUST NOT explicitly.

#### Group 7

**claude/review-plan**

- **Lines 33, 36, 39, 51, 52, 58, 63, 64, 65, 77, 78, 101, 103, 109, 110, 111, 112, 114, 115, 120, 133, 134, 135: coverage gap.** No AC in lines 139-146 tests these bullets. Fix: add ACs, grouped by subsection.
- **Lines 112 and 113, with 104: deferred Critical (unverified).**
  - Line 112 says "**MUST NOT** delete the plan file while any `- [ ]` `Critical` remains open".
  - Line 113 says "**MUST** delete the plan file when every item is either `- [x]` or carries a `→ deferred: <url>` annotation".
  - An unchecked Critical marked deferred meets both, unless "open" excludes deferred items (line 104 says they "count as closed").
  - Fix: say in line 112 whether a Critical may be deferred.

**project/bjw-s-common-chart-deployment**

- **Lines 36, 45, 47, 52, 53, 54, 58, 59, 60, 61, 62, 63, 64, 68, 69, 70, 74, 75, 76, 77, 78, 82, 83, 88, 89, 95, 101, 102, 103: coverage gap.** ACs 108-111 only check that the spec states the rules. Fix: rewrite them as checks on a generated chart.
- **Line 107: orphan AC.** "en.md and de.md exist and the spec is listed in `spec/README.md`" traces to no Goal or Requirement. #899 removed the same kind of AC from test-cycle-result-analysis. Fix: delete it.
- **Sources section, lines 36 and 45: version pin sourcing (unverified).** All three sources for `common` 5.0.1 and the `kubeVersion` floor come from the `bjw-s-labs` project, and `research-triangulate` counts sources of one provenance as one. The values keys in lines 68-76 cite no source in Sources. Q3 raised this, and the Sources section was the fix, so it may be accepted. Fix: add independent sources or record the single-provenance exception.

**project/mkdocs-structure**

- **Lines 42, 55, 56, 66, 78, 80, 86, 88, 90, 91, 108, 109, 113, 119, 122, 131, 136, 140, 146, 147, 150, 156: coverage gap.** No AC in lines 166-188 tests these bullets. Fix: add ACs.
- **Line 177 against line 90: stale restatement.** The AC bans any verbatim paragraph over about 3 lines "on two or more pages". Line 90 says the DRY rule **MUST NOT** apply across content modes. Fix: add "of the same content mode" to the AC.
- **Lines 46-53 against lines 130 and 133: section order conflict.**
  - Line 46 says **MUST** expose the sections "in this order", with extension sections seventh, after ADRs and Project.
  - Line 133 gives the catalog's Skills and Agents "after **References**", and `spec/claude/skill-agent-catalog/en.md` line 45 says "immediately after", which puts them before ADRs and Project.
  - Line 130 lets an extension choose its position, and no relaxation is declared as line 140 requires.
  - Fix: either allow declared insertion positions in line 46 or move the catalog sections to position seven.
- **Lines 61, 86, 148 and Sources 198-205: external tool behaviour without sources (unverified).** Sources covers only documentation-style claims, not `mkdocs-static-i18n` or include-markdown behaviour, such as the missing-`site_url` fallback to `/`. Fix: cite three independent sources.

**project/release-regression-scope**

- **Lines 48 (R8) and 49 (R9): coverage gap.** R9 has no AC. AC line 67 says the scope "demonstrably satisfies `zeitnah`" without any time measure. Line 49 was already reported in Q3. Fix: define a runtime budget for `zeitnah` and add an AC for R9.

**project/requirements-elicitation**

- **Lines 49, 50, 51, 52, 56, 57, 58, 59, 60, 64, 66, 67, 68, 82, 89, 95, 97, 98, 99, 105, 106, 113, 114, 120: coverage gap.** This includes the teach-back MUST (line 66) and the trigger-word screening (line 64). Fix: add ACs.
- **Line 136 against line 118: stale restatement.** The requirement says `roadmap-plan`, `feature-decompose` and `issue-orchestrate` "each MUST check"; the AC passes if "at least one downstream consumer" gates. Fix: require all three.

**project/taskfile**

- **Lines 28, 33, 34, 35, 38, 41, 44, 48, 50, 66: coverage gap.** ACs 70, 71, 73 and 74 mostly check that the spec records the rules. Fix: add repository-observable ACs.
- **Line 69: orphan AC.** The file-existence and `spec/README.md` listing check traces to no Goal or Requirement. Fix: delete it.
- **Line 46: trust prompt claim without a source (unverified).** The remote-include trust prompt and the need for `task --yes` in CI are not covered by any Sources bullet. Fix: cite three independent sources there.

**project/test-case-derivation**

- **Lines 37, 40, 44, 48, 55: coverage gap.** Untested: reporting processed documents, determining the interface type, decomposition, naming the technique, and self-contained cases. Fix: add ACs.
- **Line 71: orphan AC.** "The agent cites this spec" and delimits itself in its `description` traces to no Requirement or Goal. Fix: add a matching requirement or delete the AC.

**project/test-cycle-result-analysis**

- **Line 66: coverage gap.** No AC tests that E2E clusters run the `e2e-failure-diagnosis` discipline. Fix: add one.

#### Group 8

Line numbers refer to `en.md` unless stated otherwise.

- **ansible, coverage (counted as one): lines 37, 38, 47, 60, 62, 69, 73, 74, 75, 76, 81, 84, 87, 91, 92, 96, 97.** No criterion tests these; 73 and 74 are tested only for the presence of `name:`, and 84 only for the existence of `requirements.yml`. Fix: add criteria or coverage exceptions.
- **ansible, line 107 vs 49: stale restatement.** The Taskfile and CI shared install path is a SHOULD, but the criterion requires it unconditionally. Fix: qualify the criterion or raise line 49 to MUST.
- **ansible, line 115 vs 76 and 38: stale restatement.** The criterion requires a tagged slice documented in `README.md`; line 76 only asks for tags, and line 38 only for playbooks, environments and entry commands. Fix: add the documentation obligation to line 38 or remove it from the criterion.
- **claim-provenance, coverage: line 54.** "MUST NOT treat unestablished as weaker" has no criterion. Fix: add one or a coverage exception.
- **mcp-tool-preference, coverage: line 38.** "Detect availability and fall back silently; no prompt, error or abandoned run" is not tested; lines 60-61 cover only optionality and `gh`-only completion. Fix: extend the criterion at line 61.
- **research-plan-implement, coverage: lines 43, 59, 60, 67, 68, 72, 74, 76, 81, 82, 86, 87, 88.** Untested items include the approval gate, the Tier 3 rules and the re-planning rules; line 106 only checks that `dispatch-brief` is cross-referenced, not that line 76 is followed. Fix: add criteria for re-planning, gates and verification.
- **research-plan-implement, line 109: orphan criterion.** "Every external claim in §Context resolves to §References" traces to no Requirement or Goal. Fix: add the requirement or drop the criterion.
- **research-plan-implement, line 42: wrong attribution.** It says `.resume/<slug>/` is assigned by `spec/claude/resumable-work/`, but that spec has no `<slug>` or `plan.md` and uses `.resume/<skill-or-agent-name>/<run-id>.yml` (line 42 there). The `.resume/<slug>/plan.md` path comes from `spec/project/parallel-working-copies/en.md:57`. Fix: cite that spec.
- **corporate-design-colors, coverage: lines 33, 34, 35, 36, 40, 41, 42, 43, 53, 78, 83, 85, 99, 105, 107, 108, 111, 112, 119, 121, 122, 124, 125, 126, 127, 133, 134, 139, 142.** Line 124 is uncovered for `--sv` only; line 134 is mentioned only in the non-criterion preamble at line 146. Fix: add criteria or coverage exceptions, starting with `--sv`, prompt order and token layering.
- **corporate, line 152 vs 77: criterion does not test the rule.** It accepts Step 9 "within 2 chroma units of the gamut boundary", while the document's OKLCH chroma values are about 0.01-0.29, so any in-gamut colour passes. Fix: state the tolerance in OKLCH chroma (for example 0.02) and name the gamut.
- **corporate, line 158 vs 94: stale restatement.** The requirement sets APCA Lc thresholds for body text, microcopy and headlines, but the criterion records Lc for "interactive-state pairs", which drops the text pairs. Fix: say "text-on-background pairs".
- **corporate, line 164 vs 123: stale restatement.** The requirement pairs each phrase with an OKLCH triplet; the criterion pairs it with a "semantic or primitive token", which a repo without a bundle (lines 134, 146) does not have. Fix: require the triplet, with the token optional.
- **corporate, line 150 vs 52: stale restatement.** Tertiary is a MAY, but the criterion requires written reasoning when it is omitted. Fix: drop "with reasoning" or add that obligation to line 52.
- **corporate, lines 77 vs 83: possible MUST conflict (unverified as Critical).** Line 77 requires Step 9 of *each* chromatic ramp at peak gamut chroma; line 83 derives dark-mode Step 9 from light Steps 4-6 with "lower chroma". The two can be reconciled only if "peak" means peak at the new lightness, which the text does not say. Fix: scope line 77 to light mode or define the peak per lightness.
- **i18n-completeness, coverage: lines 37, 41, 42, 46, 53, 54, 57.** Line 42 is tested in one direction only (line 62), and line 46 is missing placeholder parity. Fix: add criteria for source attribution, per-tree isolation, the reverse diff, output caps and the parity caveat.
- **i18n-completeness, line 70: orphan criterion.** "The agent cites this spec" traces to no Requirement or Goal here. Fix: add the requirement or drop the criterion.
- **test-cycle-code-adaptation, coverage: lines 51, 73, 88.** Untested are "say which routing rule applied", the general-branch case for a domain carve-out, and the review SHOULD. Fix: extend the criteria at lines 98, 101 and 105.
- **test-cycle-code-adaptation, line 97 vs 46: stale restatement.** The requirement routes back only over-permissive *doubles*, while the criterion says *arrangement*. `T9` in `spec/project/test-falsifiability/en.md:53` covers doubles, fixtures, factories and provider states, so the requirement looks like the stale side. Fix: widen line 46 (and line 51) to T9's "test-controlled arrangement".
- **test-cycle-code-adaptation, lines 44 and 50 vs `test-cycle-result-analysis/en.md:81`: inconsistent routing.** This spec takes `missing-case` as input from phase 3; result-analysis MUST route `missing-case` to phase 1. `test-cycle-foundation/en.md:61` also says phase 4 consumes "red or missing". Not Critical, because the "or" lets the MUSTs hold together with a branch that never fires. Fix: decide the routing once and align all three specs.

### Suggestion and Info

#### Group 1

**Suggestion**

- skill-agent-catalog `de.md:43,49`: `§Erweiterungs-Hooks → Section extension` / `Plugin extension` name bullets that the German target calls `Sektions-Erweiterung` / `Plugin-Erweiterung`; the heading part resolves.
- skill-agent-catalog `:69`: speaks of one `plugin.json`, but the repo has six plugins.
- skill-agent-catalog `:35`: the Non-Goal places the catalog in the `claude-shared` site, against consumer mode (`:16`).
- skill-agent-frontmatter `:103`: the digest drops the `Bash` exception for read-only agents (`agent-management:94`).
- api-documentation `:57`: requiring a response schema on every success response also catches bodyless 204.
- branching-model `:51`: "mid-sprint hot-fixes are tracked the same way in the repository's sprint records" is unclear next to `release-artifact:78`.
- continuous-integration `:108`: point to the exception in `:112` so the two MUSTs do not read as opposed.
- mermaid-diagrams `:78`: mentions release branches that `branching-model` does not define.
- mermaid-diagrams `:108`: the AC omits "level 3 or deeper" from `:83`.
- mermaid-diagrams `:44`: `mkdocs-structure/en.md:67` allows `mkdocs-mermaid2-plugin` under conditions this spec does not contain.

**Info**

- skill-agent-catalog `:108`: hard-codes a dated reference count (148 of 300).
- skill-agent-frontmatter `:88-121`: Claude Code field limits rest only on the vendor's own docs.
- continuous-integration `:158-160`: all three Open Questions are parking-lot.
- test-tier-static-analysis `:152-154`: all three Open Questions are parking-lot.
- test-tier-static-analysis `:115-128`: the ACs check what the document says, not what an adopting repository does.
- test-tier-unit `:139-141`: all three Open Questions are parking-lot.

The other five specs have no Open Questions, so no spec has a load-bearing one.

#### Group 2

**Suggestion**

- graphic-prompt-authoring `:57`: it sends the type-vocabulary question to §Open Questions, which `:93` calls settled.
- graphic-prompt-authoring `:43`: the "canonical style paragraph" option conflicts with the reference image fixed by `corporate-design-colors` and `:93`.
- portfolio-inherited-spec-layer `:96,101`: the spec shows no way to add a stricter local MUST beside a `[locked]` rule in the same section.
- portfolio-inherited-spec-layer `:199`: sources retrieved 2026-07-24 are past the 90-day advisory TTL.
- readme-structure `:46` against `:50-52`: the list-wide MUST blurs the per-section SHOULDs.
- readme-structure `:59`: "`## Notes` or `## Caveats` subsection" uses a top-level heading marker for a subsection.
- release-artifact `:18` against `:47`: the Goal promises no extra per-repo configuration, but mixed artifact kinds require it.
- release-artifact `:47`: the `artifact_kinds` key is not declared in `release-skill-layer`, the owner of that file (noted in Q4).
- release-automation `:133`: "line 164" is stale, since `project-structure` Open Questions starts at line 195 (recurring from Q3).
- rest-api-design `:31`: "only requires that credentials travel in headers" understates `:132`, and `:131` also allows the body.

**Info**

- release-automation: no "Readers:" line near the Context.

#### Group 3

**artifact-signing**
- Suggestion: :83 should say "except as in the :89 MAY" (Sigstore policy controller).
- Suggestion: :144 is a settled decision still listed under Open Questions.
- Info: AC :115 needs a transparency-log monitor and drill infrastructure; I did not check whether either exists.
- Info: Open Questions :145 and :147 are parking-lot.

**dependency-audit**
- Suggestion: the ":76 when no explicit policy exists" condition can never hold, given :73.

**docs-freshness**
- Suggestion: no severity is assigned to an invalid ADR status outside a supersedes chain, or to stale markers in non-accepted ADRs.
- Suggestion: :66 ("MUST NOT create any file") should exempt persisting the artifact required by :71.
- Info: there is no "Readers:" line.

**e2e-failure-diagnosis**
- Suggestion: :77 has a garbled phrase, "which expectation failed in which expectation failed".
- Info: all six Open Questions are parking-lot.

**license-check**
- Suggestion: AC :136 and :138 largely duplicate each other.
- Info: the similarity figure (:87) and the Syft option (:100) have fewer than three sources; they do not direct writes outside the repo, so the gate does not apply. Open Question :144 is parking-lot.

**test-cycle-foundation**
- Info: Open Questions :111–113 are parking-lot.

**yaml-json-schema**
- Suggestion: AC :133 and :137 should say how a `$ref`-only property satisfies `description` and `type`.
- Suggestion: AC :135 asks the README listing for `$id`, title and consuming spec, more than :103 requires.

#### Group 4

**Suggestion**

- **png-to-transparent-svg:** `en.md:43` "a threshold below 5 %" should say "a removal ratio below 5 %".
- **png-to-transparent-svg:** `en.md:9` "Until this spec lands" is outdated wording.
- **backstage-catalog-generation:** AC `en.md:245` requires the `$text:` placeholder that `:203` only calls preferable.
- **backstage-catalog-generation:** the CI half of the Goal at `en.md:24` has no requirement.
- **continuous-delivery:** OQ `en.md:152` is partly answered for images and charts by `artifact-signing`; link it.
- **diagram-opportunity:** `en.md:59` "MUST persist" reads as the agent's duty although `:86` forbids that; name the caller as the subject.
- **lektorat-auto-revise:** `en.md:80,88,98` do not say to restore the original after a failed or regressed in-place pass.
- **lektorat-auto-revise:** `en.md:107` requires diffs for converged or escalated files and omits `regressed`.

**Info**

- **resumable-work:** `skill-management/en.md:180` requires `resumable` for more than one named phase without the "intermediate artefact" qualifier of `en.md:33`; both can hold, but they differ.
- **trusted-author-injection-guard:** several criteria (`en.md:74-82`) test what the spec says rather than what a consumer does; a strict reading would widen the coverage gap.
- **trusted-author-injection-guard:** the GitHub MCP tool names and `gh api` collaborator endpoint (`en.md:48-49`) carry no external citation; I did not treat this as triangulation-gate Critical.
- **backstage-catalog-generation:** the spec still calls the generator a "later skill", but `skills/backstage-catalog-generate/` exists and the 19 OQs remain open.
- **backstage-catalog-generation:** external details such as `@v0.3.11` (`en.md:182`) rely on the grouped Sources list, with no per-claim citation; not verified externally.
- **diagram-opportunity:** there is no `Readers:` line.
- **test-cycle-case-determination:** `en.md:77` says "the foundation's determinism rule", but the rule lives in `test-pyramid-foundation`.

#### Group 5

**Suggestions**
- permission-allowlist line 21 (en and de): `§Cross-repository copy-paste smell` is a bullet (`portfolio-management` line 77), not a heading; cite §Cross-repository duplicate detection.
- skill-agent-naming line 34: "verb-noun form" reads opposite to `<object-noun>-<action>`.
- skill-agent-naming line 53: the cited `skill-vs-agent` §Portfolio-wide consistency states "new artifact plus deprecation note" for skill/agent reclassification, not for renames.
- blog-author-trigger line 80: "the prefix removed" does not say which prefixes count, although line 74 calls the derivation deterministic.
- link-validation line 53 (en and de): `§Healthy links` / `§Gesunde Links` shortens the actual heading.
- readability-lix line 67: the German ordinal rule (lower-case continuation) misses cases such as "1. Januar".
- source-code-review lines 95 and 98: `§Work packages` looks like a spec section reference but names a section of the report.

**Info**
- readability-lix line 175: the AC asserts a LIX to Flesch–Kincaid correlation that no portfolio data yet shows.
- source-code-review lines 96 and 112: "D1–D11" does not mention the F IDs that line 70 lets an extension add.
- source-code-review line 97: the report must name the commit, which a Read/Grep/Glob-only reviewer must get from the calling skill.
- test-tier-component line 150: the Open Question is already partly answered by the SHOULD on line 83.

#### Group 6

- Suggestion, role-development `:99`: "subdirectories with content as needed" can be read as making the MUST at `:36` optional.
- Suggestion, code-security `:78`: the OWASP Top 10 reference is the 2021 edition; a 2025 edition likely supersedes it (unverified).
- Suggestion, kubernetes `:10`: "current for Kubernetes 1.28–1.31" is probably past end of life (unverified).
- Suggestion, monitoring `:122`: "third-party floor (R8)" points to the wrong label, since R8 is the SLO alerting reference.
- Suggestion, monitoring `:29,121-125`: these still call the `observability-audit` skill follow-up work, but it exists under `plugins/nolte-engineering/`.
- Info, kubernetes: there is no `Readers:` line.

#### Group 7

- Suggestion, review-plan line 135 (EN and DE): "§Audit artefacts" shortens the heading "Audit artefacts in multiple worktrees"; write it in full.
- Suggestion, bjw-s lines 119 and 122: these Open Questions look already answered by the `app-template` Non-Goal and line 103; close them.
- Suggestion, bjw-s Context: "a future engineering agent" is outdated, since `plugins/nolte-engineering/agents/bjw-common-deployment-generator.md` exists.
- Suggestion, mkdocs-structure line 168: the AC bans floating versions "in the lockfile", while line 65 is about the dependency manifest; align the wording.
- Suggestion, requirements-elicitation line 139 against line 160 (and in DE): one says adversarial verification "didn't complete", the other that it "confirmed the load-bearing methods"; correct one. This is prose only, so not a contradiction finding.
- Info, bjw-s line 114: the worked example depends on a chart for the external `kamerplanter` repository; I did not check whether it exists.

#### Group 8

**Suggestion**

- ansible, line 55: `check_mode: false` makes a task really execute during `--check`, which works against line 22 (general Ansible knowledge, not checked from the repo).
- mcp-tool-preference, lines 60-66: most criteria check the spec's own wording rather than an adopting artefact.
- research-plan-implement, line 125: "the revisit trigger above" points at nothing, and the entry is a recorded decision rather than an open question.
- spec-readiness, line 75 vs 36: the severity list names cross-spec contradictions only "between two accepted specs", while line 36 makes every one Critical.
- spec-readiness, line 136: the entry is a status note, not a question, and its count of 389 unresolved references is dated; the resolver reports 353 today.

**Info**

- ansible, line 61: the tool-behaviour claim has no inline citation; not raised to Critical because line 4 says no skill or agent operationalises the guidance.
- ansible, line 61 vs `project-structure/en.md:101`: the latter's "optional `group_vars/` and `host_vars/` ... at the repository root" wording can be misread as allowing root-level directories.
- mcp-tool-preference, line 43: run logs are an MCP-preferred read, but the read set in `permission-allowlist` line 38 names no Actions or job-log tool.
- corporate, line 106: the Mermaid theme variable names are uncited; I found no skill or agent that writes them.
- corporate, lines 159-162 and 166: these criteria need a bundle-producer repository that is not selected yet.
- corporate, line 146 vs 109: badge criteria are checked only in the producer repository, while the badge rule applies to every repository.
- spec-readiness, lines 74-77 and 117: the reviewer agent's author-time triangulation Critical is not a pattern documented in this spec's three dimensions.
- test-cycle-code-adaptation, line 127: the open question is parking-lot and largely answered by line 72 ("not a blanket Triangulation mandate").

### Reviewer notes outside the counts

#### Group 1

- **Section references:** `python3 scripts/check_section_refs.py --report` exits 0. Its five unresolved hits in these specs (frontmatter `:71`, branching-model `:51` and `:71`, in the languages listed by the tool) are unquoted shortenings that resolve when read. I found no ghost reference.
- **Coverage lists:** whether an AC "tests" a bullet is a judgement call. I counted loosely matching ACs as covering in several places, so treat the line lists as a starting point.

#### Group 2

- **Parking-lot Open Questions:** bdd `:132`; portfolio-inherited `:193,194` (`:195` is already settled); rest-api `:170,171,172`. graphic, readme-structure, release-artifact and release-automation have none open.
- **Outside the audited set, same defects:** `branching-model/en.md:18,32` and `release-skill-layer/en.md:26` also name the removed `commons-release-drafter.yml`. `workflow-health/de.md:168` cites the same non-existent "§Berechtigungen und Schutz".
- **Method limits:** I checked section references in DE and EN with the repo resolver plus manual heading comparison for the hits. Coverage lists are my judgement per bullet, and borderline cases could go either way.
- **Brief:** I found nothing in the evidence that contradicts it. My default rule for load-bearing Open Questions was overridden to Warning as you asked.

#### Group 3

- `e2e-failure-diagnosis` AC :154 expects `test-result-analyzer`, `e2e-test-reviewer` and `e2e-result-reviewer` to reference the spec; a grep of their bodies under `the primary checkout/plugins/nolte-engineering/agents/` found no mention.
- `link-validation` :103 cites "docs-freshness §Severity" in English and German, the same kind of unresolved heading as the docs-freshness Critical. I did not audit that spec.

No finding is marked recurring: the 2026-Q4 full audit did not cover these seven specs, and I saw no repeat of a Q3 finding in my keyword search of the Q3 records.

#### Group 4

- **Open Questions:** none is load-bearing, so the promotion rule in your brief never applied. The spec only defines such a question as Critical at promotion; it does not itself name Warning for other runs.
- **Open parking-lot questions:** backstage 19, continuous-delivery 4, trusted-author 3, lektorat-auto-revise 3, test-cycle 2, the other three specs none.
- **References:** the path check over these specs' references found no missing targets. Apart from the three Criticals, I found no section reference that fails to resolve.
- **Contradictions:** I found no MUST / MUST NOT conflict. The cross-spec check covered only neighbouring specs, not the whole corpus.
- **Prior audits:** `.audits/spec-readiness/2026-Q3.md` and `2026-Q3-unaudited-specs.md`; the 2026-Q4 record (57 changed specs) has no entry I could find for these eight. Q3 gives no per-spec finding list, so I did not mark findings new or recurring beyond the note on resumable-work.

#### Group 5

- **Open Questions:** none is load-bearing. All open ones are parking-lot: testability 1 (line 130 is struck through as resolved), link-validation 3, readability-lix 5, source-code-review 2, test-tier-component 4.
- **Section references:** `scripts/check_section_refs.py` exits 0. Its advisory "resolves in no language" hits for these specs are prose overruns, references to report sections, or the shortenings listed above. I found no ghost reference in `en.md` or `de.md` that meets the Critical bar. The missing paths a grep reports are an external-repo path, a glob and an example link.
- **Coverage judgement:** most ACs in these specs check that the spec text states a rule, not that an implementation follows it. I counted such an AC as coverage when it names the behaviour; a strict reading would raise the uncovered lists considerably.
- **Source citations:** I raised no author-time triangulation finding, since the third-party claims I noticed do not appear to direct writes outside the working copy.
- **Prior audits:** none of the eight specs has its own row in the 2026-Q4 full audit (`.audits/spec-readiness/2026-Q4.md`, which covered only specs changed since Q3). "Recurring" above is based on the condensed Q3 report, so other findings may also be older. The Q3 `link-validation` against `docs-freshness` MUST/SHOULD conflict is resolved.
- **Scope of checking:** cross-spec comparison covered the neighbouring specs these eight cite, not every pair in the corpus.

#### Group 6

- **Open Questions:** `test-tier-integration:130` is the only load-bearing one. `test-tier-integration:131-132`, kubernetes `:108-112` and monitoring `:121-125` are parking-lot. The other specs have none open.
- **Section resolver:** `scripts/check_section_refs.py` exits 0. Its advisory hits on prose-style that I sampled name external style-guide sections, not specs.
- **Verification limits:** no network was used, so the truth of external claims is unverified except the `blog` schema, which I read from the local checkout.
- **Prior audits:** I did not mark findings as new or recurring. A name search of the later part of `.audits/spec-readiness/2026-Q4.md` showed none of these eight specs.

#### Group 7

**Open Questions**

None is load-bearing, so no promotion-gate items. These are all parking-lot:
- bjw-s lines 118-122
- release-regression-scope A1-A4
- requirements-elicitation lines 159-165 (several are stated limitations, not questions)
- taskfile line 80
- test-cycle-result-analysis lines 118-119 (line 117 is settled)

review-plan, mkdocs-structure and test-case-derivation have none open.

**Section references in `de.md`**

`python3 scripts/check_section_refs.py --report` exited 0, so it found no blocking cases. It listed 7 unresolved lines for these specs, and none is a ghost:
- **review-plan:** the shortened heading above, in both languages.
- **mkdocs-structure external guides:** "arc42 §12" and the GitLab "Topic types" citation.
- **mkdocs-structure `de.md` line 136:** the "Generierungs-Mechanismus" heading exists in `skill-agent-catalog/de.md` line 116.

All `spec/<topic>/<slug>/` paths named in the 16 files exist.

Audience fit produced no findings.

#### Group 8

- **Open Questions:** none is load-bearing. Parking-lot: claim-provenance 3, mcp-tool-preference 3, research-plan-implement 3, spec-readiness 1, test-cycle-code-adaptation 1 open (2 struck through). The other three specs have none.
- **Audience fit:** no findings. No `spec/target-audiences/` directory exists, and I consulted no audience artifact.
- **Section references:** apart from the Critical above, the resolver's residue for these specs reads as valid shortenings.
- **Brief:** I found no evidence against it. Its rule on load-bearing Open Questions matches spec-readiness line 63.
- **Depth:** coverage lists are my judgement of whether a criterion's text tests each bullet, so borderline lines are open to dispute. I did not classify findings as new or recurring one by one.

## Processing log

- 2026-12-30 — audit run at `878e955a`, 62 specs, no file modified by the reviewers
- 2026-12-30 — 13 reference findings and 4 false statements resolved — verified: each one read against its target before the edit
- 2026-12-30 — 4 contradictions and 7 source findings recorded as open; the Warnings go to issue 893
- 2026-12-30 — 4 contradictions decided by the operator and resolved in specs, skill, and agent
- 2026-12-31 — 7 source findings resolved: sources recorded, wrong and outdated statements corrected, operator decisions applied
