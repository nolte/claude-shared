"""scripts/report_nested_worktrees.sh names a nested worktree no ignore rule can hide."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "report_nested_worktrees.sh"


def _git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    done = subprocess.run(["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True)
    return done.stdout


def _report(cwd: Path) -> str:
    done = subprocess.run([str(SCRIPT)], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


@pytest.fixture
def primary(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "develop")
    _git(repo, "commit", "-qm", "base", "--allow-empty")
    return repo


def test_a_nested_worktree_is_reported_although_git_status_hides_it(primary: Path) -> None:
    nested = primary / ".claude" / "worktrees" / "my slug"
    (primary / ".git" / "info").mkdir(exist_ok=True)
    (primary / ".git" / "info" / "exclude").write_text(".claude/worktrees/\n", encoding="utf-8")
    _git(primary, "worktree", "add", "-q", "-b", "topic", str(nested))
    assert _git(primary, "status", "--porcelain") == ""
    assert str(nested) in _report(primary)
    assert str(nested) in _report(nested), "a linked worktree has to report it too"


def test_a_sibling_with_the_same_prefix_is_not_nested(primary: Path) -> None:
    _git(primary, "worktree", "add", "-q", "-b", "topic", str(primary.parent / "repo-topic"))
    assert _report(primary) == ""
