# Spec Readiness

Status: draft

## Context
Specifications under `spec/<topic>/<slug>/` are the source of truth for downstream work in the portfolio—implementation, review plans, tooling, documentation, audits. A spec that's internally contradictory, silent about its intended readers, or riddled with gaps forces every downstream step to guess. The cost compounds: contradictions surface as bug reports during implementation, audience mismatches surface as "this wasn't written for us," and completeness gaps surface as ad-hoc decisions that then contradict the spec they were supposed to follow. Today the portfolio has adjacent audits: `spec/project/spec-drift-audit/` reconciles spec against implementation, the `spec` skill deduplicates across translations, `audience-identify` builds audience artifacts for modules that don't yet have one, but none of them audits whether a spec is **ready to be consumed downstream**. This spec defines that readiness practice: what the audit checks, when it runs, how findings are classified, and how a spec graduates from draft to an implementable source of truth.

Readers: auditors running the readiness check before a spec graduates from draft, the `spec-readiness-reviewer` authors who operationalise it, and spec authors resolving the contradictions, audience gaps, and completeness findings it surfaces.

## Goals
- Every spec in scope is audited along three dimensions—contradictions, audience fit, domain completeness—before it's relied on for downstream work
- Findings are classified by a shared severity scale so the same issue gets the same response across the portfolio
- Readiness is a precondition for promoting a spec out of `Status: draft` into a stable-contract state (the portfolio's accepted-equivalent status)
- The audit is read-only and delegated to a specialised agent so the practice stays repeatable and free of ad-hoc prose judgement
- The audit is clearly distinct from the spec skill's dedup / drift / translation checks, from `spec-drift-audit`'s spec-versus-implementation reconciliation, and from `audience-identify`'s module-level audience generation

## Non-Goals
- Authoring, translating, or restructuring specs—those stay with the `spec` skill
- Validating implementation against a spec—that's `spec/project/spec-drift-audit/`
- Producing a fresh audience artifact for a module that has none—that's `audience-identify` + `audience-review`
- Prose correctness, vocabulary, style enforcement—those belong to `spec/project/prose-style/` and `prose-vale-curator`
- Declaring the operational details of the agent that implements the audit (`agents/spec-readiness-reviewer.md`)—those can evolve without a spec change
- Defining a universal "acceptance" status label beyond what this spec already declares; portfolio status machinery lives in the spec artifact format, not here

## Requirements

### Scope
- **MUST** apply to every spec at `spec/<topic>/<slug>/<canonical_language>.md` whose `## Requirements` or `## Acceptance Criteria` section is non-empty
- **MUST** include specs with `Status: draft`, since drafts are the primary readiness target, not an exemption
- **MUST** cover both intra-spec (inside one spec) and cross-spec (between two or more specs) concerns
- **MUST** apply the cross-reference resolvability check of §Dimension 3—Domain completeness to **every configured language file** of an in-scope spec, not only the canonical one. The remaining dimensions stay canonical-only: contradiction detection, audience fit, and Requirement-to-Acceptance-Criterion coverage all read content that a translation mirrors rather than restates, so auditing them per language would duplicate work without finding anything new. A section reference is different in kind, because it names a heading and headings are translated
- **MAY** narrow a run to a single spec or a single topic when the trigger is itself narrow (for example a PR that changes one spec)

### Dimension 1—Contradiction detection
- **MUST** flag as Critical any MUST / MUST NOT pair inside the same spec that covers the same subject but declares opposite requirements
- **MUST** flag as Critical any MUST in spec A that can't simultaneously hold with a MUST in spec B; pairs that depend on scope carve-outs are resolved by making the carve-out explicit, not by ignoring the contradiction
- **MUST** flag as Warning any MUST versus SHOULD pair inside the same spec that points in opposite directions; the MUST always wins, but the SHOULD is misleading to readers and is a finding
- **MUST** flag as Warning any Goal that directly contradicts a Non-Goal inside the same spec (for example a goal implying outputs that the non-goals explicitly disclaim)
- **SHOULD** flag as Info chains of softening (a MAY that effectively reverses a SHOULD which was already conditional) when they make the rule-set opaque to a reader
- **MAY** propose a resolution direction per finding—strengthen one rule, weaken the other, split the scope—without prescribing the final choice
- **MUST** report a cross-spec contradiction symmetrically (both specs named, neither preferred); any preferred resolution direction is the advisory MAY above, never an automatic verdict that picks a winner by spec age, stability, or topic—choosing the winner is the human reviewer's call (see §Delimitation)
- **MUST NOT** declare a contradiction based on prose alone when no RFC-2119 verb is in play; plain prose inconsistencies are prose-lint concerns, not readiness concerns
- Cross-spec contradiction detection is **emergent** from the in-scope spec set; the audit derives candidate pairs dynamically and a maintained "contradiction corpus" is explicitly out of scope until accumulated `Recurring` findings prove the dynamic check misses recurring tension pairs (Info)

### Dimension 2—Audience fit
- **MUST** derive each spec's implicit readers from its prose (typical sets: implementers, reviewers, tooling authors, release managers, product owners, operators); the derivation is observation, not a blank-sheet audience analysis
- **MUST** check that for every derived audience there is content the audience can act on—Requirements for implementers, Acceptance Criteria for reviewers, interface-level MUSTs for tooling authors, Open Questions surfaced for product owners
- **MUST** flag as Warning a spec whose audience can't be derived ("who is this written for?") or whose Requirements don't address the derived audience's decisions
- **SHOULD** cross-reference an existing `audience-identify` artifact when the spec's module has one; if the spec addresses an audience the artifact names but the spec's Requirements don't meet it, the finding is a Warning, not Critical. Severity here is decided by substance, not by the bare reference: an artifact-named audience the spec doesn't serve is a Warning, whereas merely not citing an artifact while still serving the derived audience is at most an Info hint (see the §Dimension 2 Info rule below)
- **SHOULD** flag as Info a spec whose audience is implicit but derivable only with effort; the fix is usually a one-line "readers:" hint, not a restructure
- **MAY** point at `audience-identify` as the follow-up tool when a spec's module has no audience artifact and the readiness audit can't derive audiences confidently
- **MUST NOT** create or author audience artifacts as part of this audit; that's out of scope (see §Delimitation)

### Dimension 3—Domain completeness
- **MUST** verify that every requirement bullet stating a `MUST`, `MUST NOT`, `SHOULD`, or `SHOULD NOT` has at least one Acceptance Criterion whose text makes the bullet's behaviour testable (measurable outcome, observable state, or enforceable gate)—a bullet without one is a Warning unless it carries a valid coverage exception. The bullet is the unit, not the lettered section it sits in. It needs no criterion of its own: one criterion covers several bullets when its text tests each of them, so splitting a criterion into trivial ones gains nothing. A sub-bullet that states its own keyword is its own unit; one that doesn't belongs to its parent
- **MUST NOT** report a coverage gap for a bullet that states none of these four keywords of its own, only `MAY` or no keyword at all; a permission carries no obligation to test. A keyword the bullet merely quotes or cites from another rule doesn't count, and in a bullet that states both an obligation and a `MAY`, only the obligation needs a criterion
- **MUST** count a roll-up reference in an Acceptance Criterion, such as `(rolls up §C)`, as covering a bullet of that section only when the criterion's text tests the bullet; the section reference on its own covers nothing
- **MUST** recognise exactly one form of coverage exception: the bullet's own text, before any sub-bullets, ends with `(coverage exception: <reason>)`, the label untranslated in every language file. The reason states why no measurable outcome, observable state, or enforceable gate can test the bullet. An author uses the form only when even a sharpened wording can't make the bullet testable without changing its meaning
- **MUST** report a bullet that states one of these four keywords and carries a valid coverage exception as Info with its reason, even when a criterion also tests it; the report then names the exception as obsolete. A missing reason, or one that only postpones the criterion, makes the exception void, and the bullet is judged as if it carried none
- **MUST NOT** treat a coverage exception as a waiver or the reverse: the exception is part of the spec and holds for every later audit, while the waiver under §Severity scale is recorded in one audit's artifact, disputes that audit's classification, and leaves the spec unchanged
- **MUST** verify that every Acceptance Criterion traces back to a Requirement or a Goal—an orphan AC (can't be tied to any Requirement or Goal) is a Warning
- **MUST** verify that every Acceptance Criterion tracing to a Requirement doesn't state a *different* rule than that Requirement—an AC that contradicts it, widens it, or carries an exception the Requirement doesn't is a Warning, the **stale-restatement** finding. A **narrower** AC is explicitly not a finding: an AC is by construction a concrete, testable instance of a general rule, so narrowing is what an AC does, and the coverage rule above asks for a criterion that tests the bullet, not for one that repeats it in full. An AC tracing to a **Goal** is outside this check, because a Goal carries no RFC-2119 rule to compare against. This finding differs from the orphan case above: the AC does trace to a Requirement, it simply says something the Requirement doesn't. It's what an author produces by editing a Requirement without walking what restates it, and it matters because a consumer that treats Acceptance Criteria as the gate implements the abandoned version. Unlike §Dimension 1's contradiction checks it needs no RFC-2119 verb on the AC side, because the verb sits on the Requirement side of the compared pair
- **MUST** classify every Open Question as either **load-bearing** (implementation or downstream work can't responsibly proceed without an answer) or **parking-lot** (nice-to-have refinement, downstream can proceed with a reasonable default); a load-bearing OQ in a spec that's being considered for promotion is a Critical finding
- **MUST** flag as Critical any reference from spec A to spec B where spec B doesn't exist, or exists but doesn't contain the section the reference implies
- **MUST** resolve every section reference **against the language file that carries it**: a reference written in `de.md` resolves against the target spec's `de.md` headings, not against the canonical headings. A reference that resolves canonically but names a heading no translation carries is the same Critical, because the reader of that translation reaches nothing. This is why §Scope extends this one check across languages
- **MUST NOT** treat a translated section reference as conformant on the grounds that its canonical counterpart resolves; the two are separate strings pointing at separate heading sets, and structural parity between a translation and its canonical (owned by the `spec` skill per §Delimitation) doesn't establish that either string resolves
- **MUST** enforce the exactly decidable part of this check mechanically wherever a repository ships a deterministic resolver, so it fails that repository's gate instead of waiting for the next audit. That part covers three cases: a reference that resolves in another language file of its target but not in its own, a skill or agent path in backticks that still points at the repository root after the artifact moved under `plugins/<plugin>/`, and an acceptance-criteria heading that doesn't use its language's contract form. This repository's resolver is `scripts/check_section_refs.py`, run as a pre-commit hook and so in the `lint` lane. A reference that resolves in **no** language stays this audit's Critical, and the resolver only reports it, because a correctly reading unquoted shortening and a ghost reference look the same to a resolver
- **SHOULD** flag as Warning every Goal without at least one matching Requirement—a Goal the spec then never operationalises is a misleading promise
- **SHOULD** flag as Info when the scope of a spec is ambiguous and no Non-Goals section carves it; the fix is usually adding three to five explicit non-goals
- **MAY** flag as Info Acceptance Criteria that are testable in principle but require infrastructure the portfolio doesn't yet have; these aren't Critical-class, but they warn consumers

### Severity scale
- **MUST** use the canonical four-level severity scale defined in `spec/claude/review-plan/<canonical_language>.md` §Severity scale: `Critical` / `Warning` / `Suggestion` / `Info`, in Title Case
- **MUST** map readiness findings to the scale per the patterns documented in §Dimension 1, 2, and 3 above:
  - **Critical**: direct MUST / MUST NOT contradiction inside or across specs; load-bearing Open Question in a spec being considered for promotion; reference to a non-existent spec section; cross-spec contradiction between two accepted specs
  - **Warning**: MUST vs SHOULD contradiction; unidentifiable audience; derived audience whose needs aren't addressed; Goal without a matching Requirement; `MUST`, `MUST NOT`, `SHOULD`, or `SHOULD NOT` bullet that no Acceptance Criterion tests and that carries no valid coverage exception; orphan Acceptance Criterion; stale restatement (an Acceptance Criterion stating a different rule than the Requirement it traces to)
  - **Info**: softening-chain opacity; implicit but derivable audience; ambiguous scope with no Non-Goals; AC that requires not-yet-portfolio infrastructure; bullet carrying a valid coverage exception
- **MAY** populate the `Suggestion` bucket from the canonical scale when a finding identifies a one-line fix or stylistic improvement that doesn't fit the three readiness patterns above; readiness audits typically produce only `Critical` / `Warning` / `Info`, but the bucket exists in the canonical scale and remains available
- **MUST NOT** invent additional severity levels beyond the canonical four; consistency across audit-producing specs is the single reason this scale lives in `review-plan` rather than being redefined per spec
- **MUST NOT** downgrade a severity on local judgement alone; disagreement with the classification is a documented waiver recorded in the audit artifact, not a silent reclassification

### Triggers
- **MUST** run before promoting any spec out of `Status: draft`; a spec with unresolved Critical readiness findings **MUST NOT** be promoted until those findings are resolved or explicitly waived. This promotion gate is enforced by the operator at promotion time, NOT by CI; spec-readiness stays an advisory periodic audit (parallel to `spec/project/spec-drift-audit/` §Delimitation, which is the periodic deep dive while `spec/project/workflow-health/` owns the continuous-CI lane). CI enforcement is revisited only once at least four completed quarterly audits under `.audits/spec-readiness/` show a measured false-Critical rate below 10% AND a single-spec promotion run has produced a stable `review-plan`-format artifact (per the Acceptance Criterion on single-spec promotion runs)
- **MUST** run at least once per calendar quarter for every spec whose status is still `draft`; drafts that age without reassessment drift
- **SHOULD** run as a same-merge or follow-up partial audit when a PR modifies a spec (new MUST, modified AC, new scope); the partial audit scope matches the PR's touched specs
- **MAY** run across the entire portfolio on the same cadence as `spec-drift-audit`; the two are complementary quarterly passes and can share the audit ritual without sharing scope

### Read-only discipline
- **MUST** be read-only: the audit reports findings; fixes (rewording, strengthening, adding missing ACs, resolving OQs) are a separate, opt-in step the caller takes with the `spec` skill or by hand
- **MUST NOT** modify, create, or delete any spec file during the audit—even when the fix seems obvious
- **MUST NOT** hit the network; all information needed for the audit lives in the working tree (specs, audience artifacts, git history)

### Audit artifact
- **MUST** persist the result of every audit as a commit, issue, or file in the repository; the artifact location **SHOULD** be consistent per repository (for example `.audits/spec-readiness/YYYY-Q<n>.md` or a GitHub issue with label `spec-readiness`)
- **MUST** include in the artifact: date, trigger (quarterly, pre-promotion, PR-change), scope (which specs were audited, which were narrowed out), the Git revision audited, per-spec severity counts, and the full finding list sorted by severity
- **SHOULD** link to the prior audit artifact so the portfolio's readiness trajectory is traceable across quarters
- **SHOULD** follow the `review-plan` artifact format when the audit targets a single spec ahead of a promotion decision, so the output slots into the same audit machinery as skill-review and agent-review
- **SHOULD** consult `spec/project/parallel-working-copies/` §Audit artefacts in multiple worktrees when the audit is run inside a worktree rather than the primary checkout, since the artifact's per-repository uniqueness is only observable inside one working tree at a time and the worktree-local commit, transfer, and cleanup rules live there

### Delimitation
- **MUST** stay separate from the `spec` skill: that skill creates, translates, indexes, deduplicates translations, and checks translation drift; this audit checks readiness of the **content**
- **MUST** stay separate from `spec/project/spec-drift-audit/`: that audit reconciles spec vs **implementation** (code and config); this one reconciles a spec against **itself** and against **other specs**
- **MUST** stay separate from `spec/project/audience-identification/`: that skill produces an audience artifact for a module; this audit checks whether an existing spec **serves** its derivable audience
- **MUST** stay separate from `spec/project/prose-style/`: Vale owns prose correctness and vocabulary; this audit is indifferent to prose style unless it directly causes a contradiction or an unparseable RFC verb
- **MUST NOT** replace peer review—this audit surfaces the mechanical findings, and a human reviewer still owns the judgement calls the audit surfaces (which direction to resolve a contradiction, whether a Non-Goal is missing)

## Acceptance Criteria
- [ ] Every spec in the portfolio with a non-empty `## Requirements` or `## Acceptance Criteria` section has at least one readiness-audit entry in the repository's audit history since this spec was introduced, or a documented exception
- [ ] No spec with unresolved Critical readiness findings has been promoted out of `Status: draft` since this spec was introduced—either the finding is resolved, or the promotion is blocked, or a waiver is recorded in the audit artifact
- [ ] The audit artifact for any readiness run records the scope (spec slugs audited), the Git revision audited, the per-spec severity counts, and the full finding list
- [ ] No cross-spec contradiction between two specs that are both promoted out of draft remains in the most recent audit without a documented resolution—either the contradiction is resolved in the source specs or a waiver is recorded in the audit artifact's `## Processing log` per `spec/claude/review-plan/` §Severity scale
- [ ] The agent `agents/spec-readiness-reviewer.md` produces findings that map 1-to-1 onto the three dimensions and the canonical severity scale this spec cites (defined in `spec/claude/review-plan/` §Severity scale), so audit artifacts can be generated mechanically
- [ ] No audit run in any repository modified any spec file; the read-only discipline holds in practice, not just in this spec
- [ ] Readiness-audit artifacts for single-spec promotion runs conform to the `review-plan` artifact format, so they're consumable by the same review-closure machinery as skill- and agent-review
- [ ] Every section reference in every configured language file of an in-scope spec resolves against the headings of the target spec's file **in that same language**; a reference resolving only in the canonical language is reported as Critical
- [ ] In a repository that ships a deterministic resolver, a section reference resolving only in another language, a skill or agent path left at the root after a move under `plugins/`, and a non-contract acceptance-criteria heading each fail the gate; in this repository `scripts/check_section_refs.py` exits zero on `develop`
- [ ] No Acceptance Criterion tracing to a Requirement contradicts it, widens it, or carries an exception it doesn't; where one does, the audit recorded it as a stale-restatement Warning instead of passing the spec
- [ ] A readiness run reports a coverage Warning for every `MUST`, `MUST NOT`, `SHOULD`, or `SHOULD NOT` bullet that no Acceptance Criterion tests and that carries no valid coverage exception, and reports none for a bullet that states only `MAY` or no keyword of its own, or for a bullet that shares a criterion testing it with other bullets
- [ ] A readiness run reports a coverage Warning for a bullet that criteria name only through a roll-up reference such as `(rolls up §C)`, when no criterion's text tests it and it carries no valid coverage exception
- [ ] A readiness run reports a `MUST`, `MUST NOT`, `SHOULD`, or `SHOULD NOT` bullet whose own text ends in `(coverage exception: <reason>)` as Info with its reason and not as a coverage Warning; when the reason is missing or only postpones the criterion, the exception is void and the run reports the Warning unless a criterion tests the bullet
- [ ] No waiver recorded in an audit artifact is counted as a coverage exception in a later audit, and no audit artifact lists a coverage exception found in a spec as a waiver

## Open Questions

_All previously deferred open questions were settled on 2026-06-06: each provisional default is now the standing rule. The per-item decisions and rationale are preserved in git history (decision log, 2026-06-06)._

- The per-language cross-reference rule added to §Scope and §Dimension 3 is enforced for its decidable part since 2026-09-13. Two remediation passes closed the classes a resolver decides exactly: 43 references in 30 translated files in the first, and 113 references in 30 translated files in the second, together with 22 moved artifact paths and 29 acceptance-criteria headings off the contract form. The second pass also landed the resolver, so those classes can't return unnoticed. The earlier regex passes failed because they guessed where a section name ends; the resolver reads the target's headings instead and accepts a reference when a heading is a prefix of the cited text, or the quoted text a prefix of a heading. What stays open is the residue that resolves in no language, 389 references on 2026-09-13, listed by `scripts/check_section_refs.py --report`. It mixes genuine ghost references with unquoted shortenings that read correctly, compound forms in translated prose, and citations of external style guides, and only a human pass can tell them apart.
