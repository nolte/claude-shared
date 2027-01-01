"""Class guard: a check suite of a fork commit must not reach the merge job.

Guard origin (spec/project/defect-class-guards/ G5): the 2027-Q1 code-security
audit (#972). `check_suite` runs carry write secrets even for fork commits, and
the merge action falls back to a lookup by commit SHA when `head_branch` is
empty, which also finds fork pull requests. `check_run`, `workflow_run` and
further triggers can reach fork pull requests too, so a merge job may use only
the four reviewed triggers. Limit: a merge job is one that uses an action in
`MERGE_ACTORS`; a `gh pr merge` in a `run:` step is not recognised.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
CONDITION = "github.event_name != 'check_suite' || github.event.check_suite.head_branch"

MERGE_TRIGGERS = {"pull_request", "pull_request_review", "check_suite", "status"}
MERGE_ACTORS = ("reusable-automerge.yaml", "pascalgn/automerge-action")


def unguarded_jobs(text: str) -> list[str]:
    """Names of jobs a fork's check suite can start; empty without that trigger."""
    workflow = yaml.safe_load(text)
    triggers = workflow.get("on", workflow.get(True))  # YAML 1.1 reads `on` as True
    if "check_suite" not in triggers:
        return []
    return [name for name, job in workflow["jobs"].items() if job.get("if") != CONDITION]


def unreviewed_merge_triggers(text: str) -> set[str]:
    """Triggers outside the reviewed four, on a workflow that calls the merge actor."""
    workflow = yaml.safe_load(text)
    triggers = workflow.get("on", workflow.get(True))
    names = {triggers} if isinstance(triggers, str) else set(triggers)
    uses = [job.get("uses", "") for job in workflow["jobs"].values()]
    uses += [step.get("uses", "") for job in workflow["jobs"].values() for step in job.get("steps", [])]
    merges = any(actor in use.lower() for use in uses for actor in MERGE_ACTORS)
    return names - MERGE_TRIGGERS if merges else set()


def test_no_job_runs_for_a_fork_check_suite() -> None:
    files = sorted(p for p in WORKFLOWS.iterdir() if p.suffix in {".yml", ".yaml"})
    assert "automerge.yaml" in {p.name for p in files}
    found = {p.name: jobs for p in files if (jobs := unguarded_jobs(p.read_text("utf-8")))}
    assert found == {}


def test_guard_sees_the_trigger_and_a_missing_condition() -> None:
    text = (WORKFLOWS / "automerge.yaml").read_text("utf-8")
    assert unguarded_jobs(text) == []
    broken = text.replace(f"    if: {CONDITION}\n", "")
    assert broken != text
    assert unguarded_jobs(broken) == ["automerge"]


def test_the_merge_actor_uses_only_reviewed_triggers() -> None:
    files = [p for p in WORKFLOWS.iterdir() if p.suffix in {".yml", ".yaml"}]
    assert {p.name: t for p in files if (t := unreviewed_merge_triggers(p.read_text("utf-8")))} == {}


@pytest.mark.parametrize("trigger", ["check_run", "workflow_run", "pull_request_target", "issue_comment"])
def test_an_unreviewed_trigger_is_flagged(trigger: str) -> None:
    text = (WORKFLOWS / "automerge.yaml").read_text("utf-8")
    broken = text.replace("  status: {}\n", f"  status: {{}}\n  {trigger}: {{}}\n")
    assert unreviewed_merge_triggers(broken) == {trigger}
