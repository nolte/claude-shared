"""scripts/audit_gates_relevant.sh decides whether the required audit gates scan.

A wrong `false` lets a dependency change merge unscanned, so every kind of
audited input has to be recognised and an error must never read as "no".
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit_gates_relevant.sh"
GATES = ("cve-scan", "license-drift")


def _git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    done = subprocess.run(["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True)
    return done.stdout.strip()


def _commit(repo: Path, path: str, text: str) -> None:
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    _git(repo, "add", "--force", "-A")
    _git(repo, "commit", "-qm", path, "--no-verify")


def _run(repo: Path, gate: str = "cve-scan") -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(SCRIPT), gate], cwd=repo, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q", "-b", "develop")
    _commit(tmp_path, "README.md", "base")
    return tmp_path


@pytest.mark.parametrize(
    "path",
    [
        "requirements.txt",
        "requirements-dev.txt",
        "requirements.lock.txt",
        "docs/requirements.txt",
        "docs/requirements.lock.txt",
        "evals/requirements-eval.txt",
        "pyproject.toml",
        "scripts/audit_gates_relevant.sh",
        ".github/workflows/audit-gates.yml",
    ],
)
@pytest.mark.parametrize("gate", GATES)
def test_a_dependency_input_is_relevant_to_both_gates(repo: Path, path: str, gate: str) -> None:
    _commit(repo, path, "changed")
    assert _run(repo, gate).stdout == "relevant=true\n"


@pytest.mark.parametrize(
    "path",
    [
        "LICENSE",
        "design/brand/logo/logo.svg",
        ".audits/license-check/license-baseline.json",
        "scripts/check_licenses.py",
    ],
)
def test_a_license_input_is_relevant_to_the_license_gate_only(repo: Path, path: str) -> None:
    _commit(repo, path, "changed")
    assert _run(repo, "license-drift").stdout == "relevant=true\n"
    assert _run(repo, "cve-scan").stdout == "relevant=false\n"


def test_an_unknown_gate_fails(repo: Path) -> None:
    _commit(repo, "requirements.txt", "x==1")
    result = _run(repo, "cve-scn")
    assert result.returncode != 0
    assert "relevant=" not in result.stdout


def test_a_deleted_input_is_relevant(repo: Path) -> None:
    _commit(repo, "requirements.txt", "x==1")
    _git(repo, "rm", "-q", "requirements.txt")
    _git(repo, "commit", "-qm", "rm")
    assert _run(repo).stdout == "relevant=true\n"


def test_other_files_are_not_relevant(repo: Path) -> None:
    _commit(repo, "docs/en/page.md", "text")
    assert _run(repo).stdout == "relevant=false\n"


def test_a_merge_commit_is_compared_with_the_base_branch(repo: Path) -> None:
    _git(repo, "switch", "-qc", "topic")
    _commit(repo, "requirements.txt", "x==1")
    _commit(repo, "docs/en/page.md", "text")
    _git(repo, "switch", "-q", "develop")
    _commit(repo, "other.md", "base moved")
    _git(repo, "merge", "-q", "--no-ff", "-m", "merge", "topic")
    assert _run(repo).stdout == "relevant=true\n"


def test_a_missing_parent_fails_instead_of_skipping(repo: Path) -> None:
    result = _run(repo)
    assert result.returncode != 0
    assert "relevant=" not in result.stdout


def test_the_workflow_reports_on_every_pull_request_and_scans_on_relevance() -> None:
    """A path filter would leave the required check unreported; a wrong `if` would skip the scan silently."""
    workflow = yaml.safe_load((ROOT / ".github/workflows/audit-gates.yml").read_text(encoding="utf-8"))
    # YAML 1.1 reads the key `on` as true.
    assert workflow[True] == {"pull_request": None}
    assert set(workflow["jobs"]) == set(GATES)
    for gate, job in workflow["jobs"].items():
        assert "if" not in job and "needs" not in job and "name" not in job
        checkout, relevance, *scan = job["steps"]
        assert checkout["with"]["fetch-depth"] == 2
        assert relevance["id"] == "relevance" and "if" not in relevance
        assert relevance["run"] == f'scripts/audit_gates_relevant.sh {gate} >> "$GITHUB_OUTPUT"'
        assert scan
        assert {step.get("if") for step in scan} == {"steps.relevance.outputs.relevant == 'true'"}


def test_both_gates_are_required_on_develop() -> None:
    settings = yaml.safe_load((ROOT / ".github/settings.yml").read_text(encoding="utf-8"))
    (develop,) = [b for b in settings["branches"] if b["name"] == "develop"]
    assert set(GATES) <= set(develop["protection"]["required_status_checks"]["contexts"])
