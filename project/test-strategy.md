# Test strategy

The deviations of this repository from the default pyramid, as `spec/project/test-pyramid-foundation/` asks for. Tiers that aren't listed under "Omitted tiers" exist.

## Shape

The suite has the default pyramid shape: static analysis at the base (`task lint`), and above it unit tests under `tests/` that run the scripts, the validators, and the repository-wide guards (`task test`). A smaller set of tests in the same folder runs a script against one real collaborator, such as Git in a temporary repository. The repository ships Markdown, configuration, and Python scripts, so nearly every rule can be tested at the lowest tiers. That architecture is the only evidence behind the shape: the repository collects no change-failure or flake rate.

## Omitted tiers

| Tier | Reason |
| --- | --- |
| Component | There is no deployable service and no user-interface component. |
| Contract | The repository neither exposes nor consumes a service boundary. |
| End-to-end | There is no running system with a user interface. The scenarios under `tests/e2e/` evaluate skills and agents with a live model; `task test` checks the fixtures of `linux_image_audit`, and the model runs only with `RUN_EVALS=1`, outside the required checks, because its results vary and each run costs money. |

## Deviations in suite quality

- **No mutation testing.** The code under test is validators and guards, and those already prove that they can fail: a guard ships with planted defects it has to report, as `spec/project/defect-class-guards/` asks. A mutation run would repeat the suite once per mutant for little more evidence.
- **Tests without an assertion are reported, not blocked.** `scripts/check_assertion_free_tests.py` runs as an advisory hook. Its first run on 2026-12-30 found none. Make it blocking with `--strict` once it has run for a while without a false finding.

## When to revisit

Update this file when the repository gains a service, a user interface, or a boundary to another service, or when a tier above stops being true.
