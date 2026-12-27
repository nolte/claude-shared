# GitHub Actions Best Practices

Status: draft
Portfolio-Scope: portfolio

## Context

`spec/project/continuous-integration/` and `spec/project/continuous-delivery/` define this portfolio's pipeline discipline without naming a platform. Both are deliberately tool-independent, and both would be untestable if nothing bound them to the one platform every repository here actually runs on. This spec is that binding, and the only one: GitHub Actions is the single concrete platform this portfolio specifies. Other CI platforms are a non-goal, not an omission.

The binding has to do two things the abstract specs can't. First, it says how a platform-independent invariant is realized in GitHub Actions concretely enough to check: "pin every external input" becomes a rule about action references and reusable-workflow references; "reproducibility" becomes rules about caches, concurrency, and runner assumptions. Second, it covers the hazards that only exist because of how this platform works—token permissions that default wider than a job needs, expression interpolation that turns a pull-request title into shell code, and triggers that hand a fork's code the repository's secrets.

Those hazards aren't hypothetical. In March 2025 the widely-used `tj-actions/changed-files` action was compromised and its **existing version tags were moved to point at malicious code**, causing affected repositories to leak secrets into their run logs; repositories that referenced the action by commit digest rather than by tag were unaffected [R4], [R5]. The rule that follows from that incident is in §A, and it's a MUST.

This spec also writes against a structure the portfolio already has. `spec/project/branching-model/` §Required GitHub workflows declares that every repository wires its release workflows to reusable workflows published by `nolte/gh-plumbing`, and `spec/project/pull-request-workflow/` recommends implementing the pull-request linter there too, "so every repository inherits one implementation rather than forking local copies that drift." That existing reuse model is the shape this spec generalizes, not a parallel one it introduces.

**Readers:** contributors and AI agents writing or reviewing workflow files in this portfolio, and the authors of the `cicd-pipeline-design` skill and `cicd-pipeline-reviewer` agent that operationalize this spec.

## Goals

- Every workflow input resolves to content that can't change under the repository's feet
- A workflow job holds only the privileges it needs, so a compromised step has the smallest reachable blast radius
- Input from an outside contributor can't become executable code or reach a privileged context
- Credentials are short-lived and scoped where the platform supports it, rather than long-lived secrets copied into the repository
- Workflow logic shared across repositories is inherited from one implementation, and a fix to it reaches every consumer
- The platform mechanics that affect reproducibility—caching, concurrency, runner state—are used in ways that can't change a run's verdict

## Non-Goals

- The pipeline design these rules bind: stage sequence, feedback ordering, delivery guarantees, rollback—owned by `spec/project/continuous-integration/` and `spec/project/continuous-delivery/`
- Which workflows a repository must contain and how a published release propagates—owned by `spec/project/branching-model/`
- Where workflow files live and how the repository is scaffolded—owned by `spec/project/project-structure/`
- Required status checks, branch protection, and merge mechanics—owned by `spec/project/pull-request-workflow/`
- Triaging a red run, classifying a flake, and the `GITHUB_TOKEN` event-cascade constraint—owned by `spec/project/workflow-health/`
- The draft-to-published release transition—owned by `spec/project/release-automation/`
- Any other CI platform. This spec is the portfolio's only concrete platform binding, and a second platform would need its own spec rather than an extension of this one
- The internals of the `nolte/gh-plumbing` reusable workflows themselves; this spec governs how a consumer repository consumes them

## Requirements

### A. Pinning external references

- **MUST** reference every third-party action by a full-length commit digest rather than by tag or branch. GitHub states that pinning to a full-length commit digest "is currently the only way to use an action as an immutable release" [R1], and the March 2025 `tj-actions/changed-files` compromise moved existing tags to malicious code while digest-pinned consumers stayed unaffected [R4], [R5]
- **MUST** accompany a digest-pinned reference with a comment naming the human-readable version it corresponds to, so the pin stays reviewable and upgradable rather than opaque
- **MUST** verify that a chosen digest belongs to the action's own repository rather than to a fork before pinning to it [R1]
- **MUST** reference every reusable workflow outside the repository, and every action published by this portfolio's own organization, by a full-length commit digest with a trailing comment naming the release tag, rather than by a bare tag or a moving branch; `spec/project/branching-model/` requires the same pin for `nolte/gh-plumbing` references and governs the bump cadence through `spec/project/workflow-health/`
- **MUST NOT** treat a tag as immutable on the grounds that the publisher is trusted: the tj-actions incident compromised a trusted publisher's tags, so trust in the publisher isn't the property that pinning protects [R4]
- **SHOULD** let the repository's update automation propose pin bumps as reviewable pull requests, so a digest pin ages visibly rather than silently

### B. Least-privilege permissions

- **MUST** declare an explicit `permissions` block rather than relying on the repository or organization default, so a job's privileges are readable in the workflow instead of in a settings page
- **MUST** set the workflow-level `permissions` to the minimum the workflow needs, and grant additional write scopes at the job level only where a job genuinely needs them. GitHub advises setting the default token permission "to read access only" [R1], and OpenSSF Scorecard checks exactly this shape: read-only at the top level, required write permissions declared at the job level [R2]
- **MUST NOT** grant a blanket write-all permission set to work around an unclear failure; the correct response is to identify the scope the failing step needs and grant that scope
- **MUST** scope the `id-token` write permission to the job that requests a short-lived credential (§D), never workflow-wide
- **SHOULD** re-derive a job's permissions when its steps change, because a permission granted for a step that has since been removed is a privilege nothing needs

### C. Handling untrusted input and dangerous triggers

- **MUST NOT** interpolate an untrusted context value directly into a `run` script. GitHub's stated mitigation is to bind the value to an intermediate environment variable and reference that variable from the script instead [R1]; OpenSSF Scorecard classes direct interpolation of untrusted context as a dangerous workflow [R2]
- **MUST** treat every field an outside contributor controls as untrusted, including pull-request titles, bodies, branch names, and commit messages
- **MUST NOT** check out and execute code from an untrusted pull request in a workflow that holds repository secrets or elevated token permissions. GitHub warns that such workflows are privileged and expose the repository to compromise, and recommends separating the privileged step from the untrusted code [R1], [R2]
- **MUST** justify any use of a trigger that runs in the base repository's privileged context while carrying a fork's code, and **MUST** keep the untrusted code out of that context when the trigger is genuinely needed
- **SHOULD** prefer a trigger that runs untrusted code without secrets, and hand results to a separate privileged workflow, over granting the untrusted run the privileges it would need to act directly [R1]

### D. Credentials

- **MUST** obtain cloud credentials through the platform's short-lived-token exchange rather than storing long-lived provider credentials as repository secrets, wherever the provider supports it. The platform issues a short-lived access token valid for a single job only, which then expires automatically, removing the need to duplicate cloud credentials as long-lived secrets [R3]
- **MUST** constrain the trust relationship on the provider side to the specific repository, and where applicable the specific environment, that legitimately needs it, rather than to the organization as a whole [R3], [R16], [R17]
- **MUST NOT** store a structured blob as a single secret when its parts are used separately; GitHub advises registering individual secrets so that each value stays redacted on its own [R1]
- **MUST** treat a secret that has appeared in a log as compromised and rotate it, rather than deleting the log and considering the matter closed [R1], [R18]
- **MUST NOT** pass secrets into a called reusable workflow more broadly than that workflow needs. Secrets reach only the directly-called workflow, so a chain forwards them explicitly at each step—this is a boundary to use deliberately, not to defeat with a blanket inherit [R6]
- **SHOULD** register any sensitive value the workflow derives at run time with the platform's masking mechanism, so a transformation of a secret stays redacted [R1]

### E. Reusable workflows and composite actions

- **MUST** implement logic that's identical across repositories as a reusable workflow in `nolte/gh-plumbing` and consume it by pinned reference, rather than copying it into each repository. This generalizes the rule `spec/project/pull-request-workflow/` already applies to the pull-request linter and `spec/project/branching-model/` applies to the release workflows
- **MUST NOT** fix a defect in shared workflow logic by patching a consumer-local copy. This is the same rule `spec/project/workflow-health/` states for the `GITHUB_TOKEN` event-cascade constraint: the remedy belongs upstream so every consumer receives it, and a per-repository workaround creates the drifting fork the reuse model exists to prevent
- **MUST**, when a consumer repository genuinely needs an interim local workaround, record it as an interim measure naming the upstream change it waits for, so the workaround is visibly temporary
- **SHOULD** choose a **reusable workflow** when the shared unit is one or more whole jobs with their own runner and permissions, and a **composite action** when the shared unit is a sequence of steps that runs inside a caller's job
- **SHOULD** keep the call chain shallow. The platform enforces a documented maximum nesting depth [R6]; a chain that approaches it becomes hard to reason about long before the platform rejects it
- **MUST** account for the fact that a reusable workflow doesn't inherit the caller's environment, and **MUST** pass what it needs through declared inputs rather than assuming ambient values are present [R6]

### F. Concurrency

- **MUST** declare a concurrency group for any workflow where two runs on the same branch would interfere, so a superseded run can't race the run that replaced it
- **MUST** derive the concurrency group from the workflow identity and the branch or pull-request identity, so runs on different branches don't cancel each other [R7], [R26]. Where the contended resource is repository-global (a release draft, a Pages deployment target, a single tracking issue), the group **MUST** instead name that resource with a literal that every workflow contending for it shares, and such a group **MUST NOT** cancel runs in progress
- **MUST NOT** apply cancel-on-new-run behaviour to a delivery or release workflow, where cancelling a run in flight can leave a partially-published artifact; the pattern belongs to pre-merge feedback, where superseding a stale run is the desired outcome
- **SHOULD** enable cancel-on-new-run for pre-merge workflows, so pushing a follow-up commit doesn't leave a stale run consuming capacity and reporting an obsolete verdict [R7], [R26]. This recommendation presupposes that the job's runtime fits the cadence of its triggering event: a lane whose runtime exceeds the push cadence ends mostly `cancelled` under cancel-in-progress and never delivers a verdict—observation and remediation (trigger re-placement, not `cancel-in-progress: false`) are owned by `spec/project/workflow-health/` §Cancellation rates

### G. Caching

- **MUST** treat the cache rules of `spec/project/continuous-integration/` §D as binding here, and **MUST NOT** use platform cache features in a way that lets a cache change a run's verdict
- **MUST** build a cache key from the content that determines the cached data, because a cache entry can't be updated in place: when a key matches an existing entry, no new entry is written, so a key that fails to change when the content changes pins the pipeline to stale data indefinitely [R8], [R19], [R20], [R21]
- **MUST NOT** rely on a prefix-match fallback to recover from a stale entry; the fallback restores an older entry rather than correcting the key, so the staleness persists unless the consuming step detects and repairs it [R8], [R19], [R20], [R21]
- **MUST NOT** cache credentials or any other secret material [R19], [R20]
- **SHOULD** account for the platform's branch-scoped cache visibility when reasoning about why a run on a feature branch behaves differently from one on the default branch [R8], [R19], [R20], [R21]

### H. Provenance

- **MUST** generate the provenance record required by `spec/project/continuous-delivery/` §C through the platform's own attestation mechanism rather than through a step in the build being attested, because the platform generates and signs the record independently of the build [R9], [R10]
- **MUST** grant the attestation-related permissions at the job that produces the attestation, per §B, and **MUST NOT** widen them to the workflow
- **MUST NOT** present an attestation as evidence that an artifact is safe. GitHub states plainly that artifact attestations aren't a guarantee that an artifact is secure, and that they instead link an artifact to the source and build instructions that produced it [R9]
- **SHOULD** consume shared reusable workflows for the build step where the organization uses them, which is also the path the platform documents toward a stronger provenance level [R9]

### I. Runners

- **MUST NOT** run workflows from public repositories on self-hosted runners. GitHub states that self-hosted runners should almost never be used for public repositories, because anyone can open a pull request and persistently compromise the runner environment [R1]
- **MUST** treat a runner as disposable: a job **MUST NOT** depend on state a previous job or run left behind, which is the platform-level form of the stage-isolation rule in `spec/project/continuous-integration/` §C
- **SHOULD**, where a self-hosted runner is genuinely required for a private repository, use an ephemeral runner that starts from a clean environment for each job [R1]

### J. Delimitation

- **MUST NOT** restate a rule owned by `continuous-integration`, `continuous-delivery`, `branching-model`, `project-structure`, `pull-request-workflow`, `workflow-health`, or `release-automation`; where this spec binds one of those rules to the platform, it references the owning spec and adds only the platform-specific mechanics
- **MUST** route the `GITHUB_TOKEN` event-cascade constraint to `spec/project/workflow-health/`, which owns it, rather than re-deriving it here
- **MUST** route a red run to `spec/project/workflow-health/` for triage
- **MUST** route the decision of whether to run a merge queue at all to `spec/project/pull-request-workflow/` §"Merge queue" as the owner of the merge path; §K binds only the platform mechanics that follow from that decision

- **MUST** route the run-time observation of runner-slot starvation (queue time, cancellation caused by churn) to `spec/project/workflow-health/` §"Cancellation rates"; §L binds only the design-time rule that a job has a slot cost

### K. Merge-queue event wiring

This section binds the merge-queue mechanics to the platform. Whether a repository should run a merge queue at all is owned by `spec/project/pull-request-workflow/` §"Merge queue" and isn't decided here; these rules apply once one is enabled.

- **MUST** add `merge_group` (activity type `checks_requested`) as a trigger to every workflow whose job is a required status check for the queued branch. A merge queue waits for the required checks to be reported against the merge group, and a workflow that only triggers on `pull_request` reports nothing there, so the entry waits for a status that never arrives [R11], [R12], [R22], [R23]
- **MUST NOT** leave a required check that can only run in pull-request context—a title or body linter, a check reading `pull_request` payload fields—registered as required for a queued branch. In a merge group there's no pull request to inspect, and a workflow that doesn't start reports no status at all rather than a skip that counts as success. Such a check is either removed from the required set or restructured so its job still runs and reports success in the merge-group context while its pull-request-only steps are skipped [R12], [R24], [R25]
- **MUST** configure a third-party CI provider to run on pushes to branches with the `gh-readonly-queue/{base_branch}` prefix, the temporary branches the queue creates; these carry a different SHA from the pull request head [R12], [R22], [R23]
- **MUST NOT** protect a queued branch through a branch-protection rule whose name pattern uses a wildcard: a merge queue can't be enabled on such a rule [R12]
- **MUST** derive the concurrency group of a merge-group run (§F) from a key that's populated in that context; a group keyed on a pull-request-only expression collapses every merge-group run into one group, so a newly queued entry cancels the run the queue is still waiting on [R26], [R27]
- **SHOULD** account for the doubled execution before enabling a queue: the same pipeline now runs once per pull request and again per merge group [R22], and a removed entry rebuilds the entries behind it [R12]. Where that cost matters, the stage-scoping rules of `spec/project/continuous-integration/` §A and §E decide what runs in which context—this spec doesn't re-derive them

### L. Runner-slot economy

GitHub-hosted runners run jobs from one concurrent-job allotment per GitHub plan (Free 20, Pro 40, Team 60, Enterprise 500 standard jobs at the time of writing [R13]–[R15]), and that allotment is drawn on by every repository of the account at once [R14]–[R15]: a job queued in one repository waits for a slot a job in another repository holds. Measured in this portfolio on 2026-09-19, `needs:`-free jobs of 16–68 seconds waited 10–24 minutes for a runner in this repository while it ran nothing else, the consuming project's dependency-free first jobs waited a median 20–26 minutes, and two thirds of all jobs finished under a minute while carrying 7 % of the work (`nolte/claude-shared#644`). On this platform a job, not a second of runtime, is the unit of the scarce resource, and `continuous-integration` §B's remedy "run it concurrently" isn't free.

- **MUST** treat the account-wide concurrent-job allotment as a finite resource shared across every repository of the account, and account for a job's *slot* cost, not only its runtime, when designing a workflow. This is the platform binding of `spec/project/continuous-integration/` §B's "make the stage cheaper"; per §J it references that rule rather than restating it
- **MUST**, when judging a pipeline as slow, measure the wait for a runner slot separately from the job runtime, because the two have opposite remedies: a runtime problem is fixed inside the job, a wait problem is fixed by asking for fewer jobs. The run-time observation duty and the reading rule live in `spec/project/workflow-health/` §"Cancellation rates"; the measurement recipe ships with the `cicd-pipeline-design` skill
- **SHOULD** keep work that finishes in well under a minute inside an existing job rather than spending a separate one on it, unless it needs a different runner image, different `permissions`, matrix parallelism, or has to report under its own name as a required status check—the four reasons that genuinely require a separate job
- **SHOULD** keep a sub-minute gate job out of `needs:` ahead of the expensive jobs: under a saturated pool each dependency hop costs a full slot wait, so a 14-second linter can add 20 minutes to everything behind it
- **MAY** merge advisory checks into one job provided each merged step still reports its own verdict (`if: always()` on the following steps, one step summary per check), so consolidation doesn't buy throughput at the price of a verdict nobody can attribute
- The one-open-pull-request rule for orchestrated runs is owned by `spec/project/pull-request-workflow/` §"Serial pull-request flow" and isn't restated here; its platform binding: with `strict: true` every merge invalidates the CI of each other open pull request, so the pull-request count multiplies the runs a single `develop` advance queues. The waiting work stays local and isn't pushed, and the merge train cancels the `pull_request` runs of waiting and dependency-bot branches while the head runs

### M. Steps after a release is published

A repository may attach its delivery artifact in a packaging workflow that runs on `release: [published]` (`spec/project/project-structure/`, `spec/project/branching-model/` §Required GitHub workflows). By then the release carries the notes, the name, and the flags that were settled on the draft. A step runs after publish, in this section's sense, when its workflow is triggered by the release's publication or when it targets a release that's already published, a manual recovery run included. In `nolte/vale-style` such a step ran `ncipollo/release-action` v1.20.0 with `allowUpdates: true` and no other update option. Each of the releases v0.1.12 to v0.1.17, for which the step ran with that version, is left with an empty body, among them the v0.1.14 to v0.1.17 that `nolte/gh-plumbing#446` reports; v0.1.11, for which no run of the step is recorded, kept its notes (release and run data of `nolte/vale-style`, read on 2026-12-27).

- **MUST NOT** change the body, the name, the draft flag, or the prerelease flag of a published release from a step that runs after publish, whether through `gh release edit`, a `PATCH` on the release through the REST API, or an action that updates the release. `spec/project/release-automation/` §Operational contract already keeps the body out of the publish workflow's hands; this rule extends that protection to every later step and to the name and the flags, and per §J it references that rule rather than restating it
- **MUST NOT** replace or remove an asset that's already attached to a published release. This is the platform binding of `spec/project/continuous-delivery/` §B: an attached asset is content under a version reference, and replacing it puts different bytes under that reference
- **MUST** attach an asset to a published release with a primitive that only adds one. `gh release upload` without `--clobber` is such a primitive: it takes no title, notes, or flag argument, and it fails rather than replace an asset of the same name, while `--clobber` deletes the existing asset before it uploads [R29]
- **MUST**, where a step that runs after publish uses `ncipollo/release-action` on the published release (`allowUpdates: true`), set `omitBodyDuringUpdate`, `omitNameDuringUpdate`, `omitDraftDuringUpdate`, and `omitPrereleaseDuringUpdate` to `true`, `replacesArtifacts` to `false`, and `artifactErrorsFailBuild` to `true`, and leave `removeArtifacts` at `false`. Left at their defaults, an update that passes no body, no body file, and no name sends an empty body, sets the name to the tag, sets the draft and prerelease flags to false, and replaces an asset of the same name; and with `replacesArtifacts: false` alone, an upload that fails because the asset exists only logs a warning while the step stays green [R28]
- **SHOULD** prefer `gh release upload` over a release-managing action for a step whose only job is to attach an asset, because a primitive that can't write metadata needs no options to stay harmless

## Acceptance Criteria

- [ ] Every third-party action reference in `.github/workflows/` is a full-length commit digest with a comment naming the corresponding version
- [ ] Every reference to a reusable workflow outside the repository, and every reference to an action published by this portfolio's own organization, is a full-length commit digest with a trailing comment naming the release tag, never a bare tag or a branch
- [ ] Each pinned digest was verified to belong to the action's own repository rather than to a fork, and that verification is recorded in the pinning change
- [ ] Every workflow declares an explicit `permissions` block, with write scopes granted at job level rather than workflow level
- [ ] In a repository that runs a merge queue, every workflow backing a required status check triggers on `merge_group` as well, no required check depends on pull-request-only context, and third-party CI runs on the `gh-readonly-queue/` prefix
- [ ] No workflow grants a blanket write-all permission set
- [ ] No `run` script interpolates an untrusted context value directly; such values reach the script through an intermediate environment variable
- [ ] No workflow checks out untrusted pull-request code in a context that holds secrets or elevated permissions
- [ ] Where a cloud provider supports short-lived token exchange, the repository uses it rather than a stored long-lived credential, and the provider-side trust condition names the specific repository
- [ ] No secret holds a structured blob whose parts are consumed separately, and every secret that has appeared in a log has been rotated rather than only having the log deleted
- [ ] No called reusable workflow receives secrets beyond the ones it needs
- [ ] Logic identical across repositories is consumed from `nolte/gh-plumbing` by pinned reference, with no consumer-local copy present and any interim workaround recorded as such
- [ ] Every workflow whose concurrent runs would interfere declares a concurrency group derived from workflow and branch identity, or naming the contended resource where that resource is repository-global, without cancelling runs in progress, per §F
- [ ] No delivery or release workflow cancels in-flight runs
- [ ] Every cache key includes the content that determines the cached data, and no cache stores secret material
- [ ] Artifact provenance is produced by the platform's attestation mechanism, with its permissions scoped to the producing job
- [ ] No public repository in the portfolio targets a self-hosted runner
- [ ] No job depends on state a previous job or run left on the runner
- [ ] Reviewing this spec against `continuous-integration`, `continuous-delivery`, `workflow-health`, and `branching-model` surfaces no restated rule, only platform bindings
- [ ] No workflow spends a separate job on sub-minute work without one of the four stated reasons, and no sub-minute gate job sits in `needs:` ahead of the expensive jobs; both are checkable from the workflow file alone, without running anything
- [ ] §L references `continuous-integration` §B and `workflow-health` §"Cancellation rates" rather than restating either, and its scarcity claim carries a dated source in §References, because the concurrency numbers are plan-dependent and will age
- [ ] No step that runs after a release is published changes the release's body, name, draft flag, or prerelease flag, or replaces an attached asset: `gh release upload` appears without `--clobber`, and no such step calls `gh release edit` or patches the release through the REST API, and a `ncipollo/release-action` step with `allowUpdates: true` sets the four `omit*DuringUpdate` options and `artifactErrorsFailBuild` to `true`, `replacesArtifacts` to `false`, and doesn't set `removeArtifacts` to `true`
- [ ] §M references `release-automation` §Operational contract and `continuous-delivery` §B rather than restating either

## References

Source classes are labelled per `spec/claude/research-triangulate/`. The load-bearing rules of §A, §B, §C, §D, §F, §G, §H, and §K each rest on at least three independent sources (the author-time tier), with these exceptions. *Unverified per `spec/claude/research-triangulate/`: the §K wildcard branch-protection rule (one origin, R12), the §K merge-group concurrency-key rule (two origins, R26 and R27), the rebuild part of the §K doubled-execution rule (one origin, R12), the §D rule that secrets reach only the directly-called workflow (one origin, R6), and the §G rule against caching secret material (two origins, R19 and R20); a search for a third independent origin on 2026-12-12 found none.* *Also unverified: the §M rules on what a step after publish may change (one origin each: R28 for the `ncipollo/release-action` rule, R29 for the `gh release upload` rule, beside this portfolio's own observation in `nolte/vale-style`); a search for a third independent origin on 2026-12-27 found none.*

- [R1] *Secure use reference* (GitHub Docs, **Primary**): commit-digest pinning as the only immutable action reference, read-only default token permissions with job-level write grants, the intermediate-environment-variable mitigation for untrusted input, secret hygiene and masking, the privileged-trigger warning, and the self-hosted-runner guidance: <https://docs.github.com/en/actions/reference/security/secure-use>
- [R2] *OpenSSF Scorecard checks* (**Primary**, independent of GitHub): `Pinned-Dependencies` (a pinned dependency is set to a specific hash rather than a mutable version), `Token-Permissions` (read-only at the top level, required write permissions at run level), and `Dangerous-Workflow` (untrusted code checkouts and script injection with untrusted context variables): <https://github.com/ossf/scorecard/blob/main/docs/checks.md>
- [R3] *OpenID Connect in GitHub Actions* (GitHub Docs, **Primary**): short-lived tokens valid for a single job, removal of duplicated long-lived cloud credentials, and subject-claim-based trust conditions: <https://docs.github.com/en/actions/concepts/security/openid-connect>
- [R4] *GitHub Action tj-actions/changed-files supply chain attack* (Wiz, **Secondary**, dated March 2025): the attacker moved existing version tags to malicious code, and hash-pinned consumers were unaffected unless they adopted a compromised digest during the window: <https://www.wiz.io/blog/github-action-tj-actions-changed-files-supply-chain-attack-cve-2025-30066>
- [R5] *Supply Chain Compromise of Third-Party tj-actions/changed-files (CVE-2025-30066)* (CISA, **Secondary**, independent of R4, dated 2025-03-18): the government advisory for the same incident: <https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction>
- [R6] *Reuse workflows* (GitHub Docs, **Primary**): the `workflow_call` mechanism, the documented maximum nesting depth, the rule that environments aren't inherited, and the rule that secrets reach only the directly-called workflow: <https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows>
- [R7] *Control the concurrency of workflows and jobs* (GitHub Docs, **Primary**): concurrency groups, cancel-in-progress semantics, and the workflow-plus-ref group expression pattern: <https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency>
- [R8] *actions/cache* (**Primary**, the action's own repository): a matching key writes no new entry, so cache entries can't be updated in place; `restore-keys` performs prefix matching against older entries; cache visibility is scoped by key, version, and branch: <https://github.com/actions/cache>
- [R9] *Artifact attestations* (GitHub Docs, **Primary**): platform-generated build provenance, the shared-reusable-workflow path to a stronger provenance level, and the explicit statement that attestations aren't a guarantee that an artifact is secure: <https://docs.github.com/en/actions/concepts/security/artifact-attestations>
- [R10] *SLSA v1.0 build levels* (**Primary**, independent of GitHub): the requirement that the build platform generates and signs provenance rather than the build process itself: <https://slsa.dev/spec/v1.0/levels>
- [R11] *Events that trigger workflows* (GitHub Docs, **Primary**): the `merge_group` event with its single activity type `checks_requested`, and the statement that a repository using Actions for required pull-request checks must add the event or the merge fails because the status is never reported, `https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows`
- [R12] *Managing a merge queue* (GitHub Docs, **Primary**): the CI-configuration requirement to trigger and report on merge-group events, the `gh-readonly-queue/{base_branch}` temporary-branch prefix carrying a different SHA, the wildcard branch-protection limitation, and the worked scenarios where a removed entry causes the temporary branches behind it to be recreated, `https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue`
- [R13] *Actions limits* (GitHub Docs, **Primary**, read 2026-09-19): the concurrent-job table per plan (Free 20, Pro 40, Team 60, Enterprise 500 standard jobs; a shared macOS sub-limit). The page states the numbers, not the account-wide scope in words; that scope is established by observation in this portfolio, where jobs of one repository queued behind jobs of another while the first repository was idle (`nolte/claude-shared#644`, re-measured 2026-09-19 in the group that followed `nolte/claude-shared#648`)
- [R14] *Limitations for Concurrent Workers per repo or per organization?* (GitHub Community discussion #26343, **Secondary**, accepted answer 2020-12-03, read 2026-09-19): the concurrent-job total is granted per billing entity (user or organization), so repositories on a Free plan share the 20 workers rather than getting 20 each
- [R15] *Concurrency Limit* (WarpBuild glossary, **Tertiary**, independent runner vendor, read 2026-09-19): the ceiling follows the plan attached to the account, the count is account wide so a large fan-out in one repository delays workflows in every other repository under the same account, and jobs above the ceiling queue until a slot frees; the Earthly article *Making the Most of Concurrency in GitHub Actions* (2023-10-17) states the same per-plan figures
- [R16] *Avoiding mistakes with AWS OIDC integration conditions* (`wiz.io`, **Secondary**, independent of GitHub, dated 2025-01-01, read 2026-12-12): the `sub` condition restricts role assumption to GitHub Actions from a specific repository and branch, and a `StringLike` match on it can admit any repository of the organization: <https://www.wiz.io/blog/avoiding-mistakes-with-aws-oidc-integration-conditions>
- [R17] *Enabling keyless authentication from GitHub Actions* (Google Cloud, **Secondary**, dated 2021-12-07, read 2026-12-12): Workload Identity Federation removes the exported long-lived key, issues short-lived credentials, and can restrict authentication to specific repositories and branches: <https://cloud.google.com/blog/products/identity-security/enabling-keyless-authentication-from-github-actions>
- [R18] *Which Tools Scan CI/CD Build Logs for Secrets?* (`trufflesecurity.com`, **Secondary**, read 2026-12-12): deleting a log doesn't make a printed secret safe, and masking misses secrets that are reshaped, encoded, or embedded in a JSON blob: <https://trufflesecurity.com/blog/which-tools-scan-ci-cd-build-logs-for-secrets>
- [R19] *Dependency caching reference* (GitHub Docs, **Primary**, read 2026-12-12): existing cache contents can't be changed, `restore-keys` prefix matching, current/default/base-branch restore scope, and "Don't store sensitive information in a cache": <https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching>
- [R20] *Caching dependencies in GitHub Actions* (`runs-on.com`, **Secondary**, independent runner vendor, read 2026-12-12): an existing key is never overwritten, the branch read scope, and never caching tokens or credentials: <https://runs-on.com/github-actions/caching-dependencies/>
- [R21] *The Monsters in Your Build Cache* (`adnanthekhan.com`, **Secondary**, dated 2024-05-06, read 2026-12-12): cache entries are immutable, sibling branches can't read each other's caches, and restore keys take the most recent prefix match: <https://adnanthekhan.com/2024/05/06/the-monsters-in-your-build-cache-github-actions-cache-poisoning/>
- [R22] *How to Enable GitHub Merge Queue with GitHub Actions* (`mergify.com`, **Secondary**, dated 2026-04-26, read 2026-12-12): without `merge_group` the queue waits for required checks that never start; temporary branches follow `gh-readonly-queue/<base>/pr-<n>-<sha>`: <https://mergify.com/blog/enable-github-merge-queue-actions-setup>
- [R23] *What is Github Merge Queue?* (`trunk.io`, **Secondary**, dated 2024-08-29, read 2026-12-12): the `merge_group` event is required for Actions, and third-party CI must recognize `gh-readonly-queue/{base_branch}` branches: <https://trunk.io/learn/what-is-github-merge-queue-a-quick-overview>
- [R24] *No runs in GitHub merge queues* (`semgrep.dev` knowledge base, **Secondary**, read 2026-12-12): a pull-request-scoped required check never passes in a merge queue; the remedy is a `merge_group` placeholder reporting success under the same check name: <https://docs.semgrep.dev/kb/semgrep-appsec-platform/no-runs-in-github-merge-queues>
- [R25] *Troubleshooting required status checks* (GitHub Docs, **Primary**, same origin as R11/R12, read 2026-12-12): a job skipped by a conditional reports success, while a workflow skipped by path or branch filtering leaves the check pending and blocks merging: <https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks>
- [R26] *GitHub Actions concurrency* (`runs-on.com`, **Secondary**, read 2026-12-12): workflow-plus-ref groups, `head_ref` only set for `pull_request`/`pull_request_target`, a `run_id` fallback, and no cancel-in-progress on deploy or release jobs: <https://runs-on.com/github-actions/concurrency/>
- [R27] *Concurrency groups in Github Actions workflows* (`cardano-node` project wiki, **Secondary**, hosted on github.com, read 2026-12-12): merge-queue jobs cancel each other under concurrency, with a `gh-readonly-queue`-keyed `run_id` group as the fix: <https://github.com/input-output-hk/cardano-node-wiki/wiki/Concurrency-groups-in-Github-Actions-workflows>
- [R28] *ncipollo/release-action* (**Primary**, the action's own repository, read 2026-12-27 at tag `v1.20.0`, commit `b7eabc95ff50cbeeedec83973935c8f306dfcd0b`): `README.md` documents `allowUpdates` and the four `omit*DuringUpdate` inputs, each of which preserves the existing value during an update; `action.yml` defaults them to `false` and `replacesArtifacts` to `true`; `action.yml` also leaves `artifactErrorsFailBuild` empty and `removeArtifacts` at `false`; `src/Inputs.ts` returns an empty string as the update body and the tag as the update name when neither input is set, and false for the draft and prerelease flags; `src/ArtifactUploader.ts` deletes an asset of the same name when `replacesArtifacts` is set, and turns an upload error into a warning unless `artifactErrorsFailBuild` is set: <https://github.com/ncipollo/release-action/tree/v1.20.0>
- [R29] *gh release upload* (GitHub CLI manual, **Primary**, read 2026-12-27): the command uploads asset files to a release and takes no title, notes, or flag argument; with `--clobber`, existing assets are deleted before new assets are uploaded. That the command fails when an asset of the same name exists is read from its source, `pkg/cmd/release/upload/upload.go` in `cli/cli` at commit `ffb187b26397b9e947a2afe93539df33e44490a9`: <https://cli.github.com/manual/gh_release_upload>
- `spec/project/continuous-integration/`, `spec/project/continuous-delivery/`: the tool-independent specs this spec binds to the platform
- `spec/project/branching-model/`, `spec/project/pull-request-workflow/`, `spec/project/project-structure/`, `spec/project/workflow-health/`, `spec/project/release-automation/`: the neighbouring specs whose rules this spec references rather than restates

## Open Questions

- §E states when to choose a reusable workflow over a composite action but doesn't settle what the `nolte/gh-plumbing` catalog should contain beyond what `branching-model` and `pull-request-workflow` already mandate. The extraction candidates named in `continuous-integration` §H haven't been inventoried.
- §D's short-lived-credential rule is conditioned on provider support. Which credentials this portfolio holds as long-lived secrets today, and which of them could migrate, hasn't been surveyed.
- The acceptance criteria are written to be checkable by inspection. Pinning is enforced by `zizmor` (`unpinned-uses`) in the shared `actionlint` reusable workflow of `nolte/gh-plumbing`, from the release that ships the check and in every repository that calls it: an action or reusable-workflow reference outside the repository fails unless it's a full-length commit digest. The check reads neither the trailing comment nor the digest's origin, and no linter enforces the other criteria. Whether to adopt a workflow-scanning tool for them or to rely on the `cicd-pipeline-reviewer` agent alone is unresolved.
- Upstream platform limits (nesting depth, cache retention, cache size) are referenced rather than quoted, deliberately, so this spec doesn't carry numbers that go stale. A reviewer who needs the current value reads the cited source.
