---
artifact-type: issue-orchestration-analysis
repo: "nolte/claude-shared"
issue: "820"
classification: "bug"
secondary-classes: []
route: "direct"
status: draft
created: "2026-12-06"
---

# Issue Orchestration — Pre-analysis

## Issue metadata

- Issue: <https://github.com/nolte/claude-shared/issues/820>, "fix(scripts): shape-check the parsed configs the #816 guard lists as known-unrepaired", author `nolte` (trusted, admin), label `bug`, 0 comments, no linked PR.
- Lane: handed on by `issue-backlog-partition` run 2026-12-06; predecessor #819 merged as #836 (2b3d9fe1).
- Worktree: `/home/nolte/repos/.worktrees/claude-shared/820-parsed-config-shape`, branch `fix/820-parsed-config-shape`, off `origin/develop` 80e2e523.
- Requirements gate: no `project/requirements/` artifact; operator override 2026-12-06 ("ja"): the issue carries explicit acceptance criteria.

## Classification

`bug`: scripts end in a traceback, or in a silently wrong result, when a parsed value has the wrong shape. Operator confirmed 2026-12-06.

## Scope

In scope:

- The 14 `KNOWN_UNREPAIRED` entries in `tests/test_parsed_config_shape_guard.py:125-141`: each repaired (fail closed through the script's existing error path, red-first test) or moved to `ALLOWLIST` with a reason that holds at the cited code.
- Remove `KNOWN_UNREPAIRED` and `FOLLOW_UP_ISSUE` (`:101`) once empty.
- `scripts/check_links.py` `load_config` (`:163-184`): type-check `.linkcheck.toml` values; a wrong type becomes a `ValueError` naming the file, which `main()` turns into exit 2 (`:814-816`).

Out of scope (reported, not changed): nested shapes the guard doesn't model (`image_generate.py:687` `{"candidates":[5]}`; `merge_order.py` `{}` / `{"prs":"abc"}` → rc 0 "no orderable PR"); a truncated line in `conftest.py` checkpoints (JSON decode, a different class).

The spec template `spec/project/e2e-test-automation/templates/conftest.py` is **not** changed: its site is allowlisted (below), so the spec workflow isn't needed.

## Route

Direct: one outcome (the guard's follow-up list settled), one PR strand, no roadmap item.

## Work packages

Per-site evidence comes from a read-only triage on 80e2e523 (reproductions under the session scratchpad); four claims were re-read by the orchestrator (`boot_verify.py:600-612`, `merge_order.py:410-424`, `image_generate.py:184-190`, `runner.py:92-106`).

### P1 — Repair six sites (red-first)

| Site | Today (measured) | Repair through |
|---|---|---|
| `evals/harness/runner.py:94` `parse_json_result` | `null`/`"result"` → `TypeError` at :96/:98 | `ValueError` (existing, :96-97) |
| `evals/harness/runner.py:104` `parse_cost` | `[1]`/`null` → `AttributeError` at :104 | `return None` (existing, :105-106) |
| `evals/harness/scorecard.py:149` `read` | `[1]` → `AttributeError` in `from_dict` :121 | `ValueError` naming the path (existing class, :122-126) |
| `plugins/nolte-linux/.../boot_verify.py:605` `qmp` | `null`/`5` → uncaught `TypeError`; `"return"` (a string) → **True** | `return False` (existing, :609/:612) |
| `plugins/nolte-media/.../image_generate.py:342` `_post_json` | `[1]` → `AttributeError` at :686 (Gemini path) | `GenerationError` (existing, :343-344) |
| `scripts/check_links.py:163-184` `load_config` | `timeout = []` → `TypeError` rc 1 (indistinguishable from findings, :850); `ignore = "abc"` → `['a','b','c']` silently | `ValueError` naming `.linkcheck.toml` → exit 2 (:814-816) |

- Acceptance: each site has a test that fails on 80e2e523 and passes after; the five guard-tracked sites drop out of `find_members`; tests live in the existing files (`tests/harness/test_runner.py`, `tests/harness/test_scorecard.py`, `tests/test_boot_verify_runner.py`, `tests/test_image_generate.py`, `tests/test_check_links.py`).
- Specialist: resolved at dispatch (implementation of production code plus tests).

### P2 — Settle the guard's lists

Move eight sites to `ALLOWLIST` (format `Key -> (count, reason)`, `:105-123`), each reason anchored:

| Key | Reason (anchor) |
|---|---|
| `reach_audit.py` `load_yaml` | all 8 callers check the shape: jsonschema `type: object` (:1319, :1370, :3748) or `isinstance` (:1604, :2064, :2091, :3628, :3788) |
| `boot_verify.py` `run_validator` `payload` | producer is the same plugin's `validate_declaration.py`, whose only stdout writer `_emit` (:110-113) writes a dict |
| `boot_verify.py` `read_declaration` `self.decl` | reached only after the validator accepted the same bytes (:842-861); every declaration schema requires `type: object` |
| `validate_declaration.py` `_load_json`, `_validate` `doc` | `_check` handles any shape (`isinstance` :316, :323; otherwise `iter_errors`); an array/list gives `invalid`, rc 1, no traceback |
| `validate_declaration.py` `_check` `schema` | `check_schema` (:339) inside `except Exception` → not-decidable rc 2 (:340-344) |
| `image_generate.py` `_api_error_detail` | `except (ValueError, TypeError, AttributeError)` (:188) falls back to the raw body |
| `merge_order.py` `main` `snapshot` | `order()` wrapped in `except (AttributeError, KeyError, TypeError)` → "malformed snapshot", exit 2 (:420-423) |
| `conftest.py` `_load_checkpoint` `entry` | producer is the template's own `_write_checkpoint` (:369-389), one `json.dumps(dict)` per line |

Then remove `KNOWN_UNREPAIRED`, `FOLLOW_UP_ISSUE`, and the test assertion on it (`:308-311`), and update the docstring.

- Acceptance: `tests/test_parsed_config_shape_guard.py` passes with no known-unrepaired list; deleting any one allowlist entry makes it fail.
- Depends on P1 (a repaired site's stale entry fails the guard, `:297-308`).

## Existing installations / upgrade / rollback

Valid input behaves as before. A `.linkcheck.toml` with a wrong type, which previously either crashed with rc 1 or was silently misread, now exits 2. Rollback: revert the PR.

## Dependency ordering

P1 → P2.

## Risks

- `check_links` becomes stricter: a consumer `.linkcheck.toml` that relied on a string for a list (`ignore = "pattern"`) now fails. Unmeasured whether any consumer does; this repo's own `.linkcheck.toml` is checked by the existing link-gate run.
- The class guard doesn't cover `tomllib` by design (guard docstring), so the `check_links` repair has a test but no class guard; recorded in the class sweep.

## Open questions

None.

## Findings

| # | Finding | Severity | Triage | Reviewed SHA |
|---|---|---|---|---|

## Dispatch log

| Package | Specialist | Result |
|---|---|---|
