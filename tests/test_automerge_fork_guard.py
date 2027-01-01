"""Class guard: a check suite of a fork commit must not reach the merge job.

Guard origin (spec/project/defect-class-guards/ G5): the 2027-Q1 code-security
audit (#972). `check_suite` runs carry write secrets even for fork commits, and
the merge action falls back to a lookup by commit SHA when `head_branch` is
empty, which also finds fork pull requests.
"""

from __future__ import annotations

from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
CONDITION = "github.event_name != 'check_suite' || github.event.check_suite.head_branch"


def unguarded_jobs(text: str) -> list[str]:
    """Names of jobs a fork's check suite can start; empty without that trigger."""
    workflow = yaml.safe_load(text)
    triggers = workflow.get("on", workflow.get(True))  # YAML 1.1 reads `on` as True
    if "check_suite" not in triggers:
        return []
    return [name for name, job in workflow["jobs"].items() if job.get("if") != CONDITION]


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
