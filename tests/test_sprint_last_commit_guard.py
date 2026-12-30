"""Class guard: a sprint's ``last_commit`` is a commit that a release can contain.

Guard origin (spec/project/defect-class-guards/ G5): #893. ``sprint-execute``
wrote the feature branch's ``HEAD`` into ``last_commit``. The squash merge drops
that commit, so no release ever contains it, and two closed sprints named a
commit newer than their release while the release check still read the ancestry
the wrong way round.

Selector (G6): every ``project/sprints/*.md`` file that is ``closed`` or whose
frontmatter carries a non-null ``last_commit``.

Predicate (G3), per ``spec/project/sprint/`` and ``spec/project/release-artifact/``:

1. ``last_commit`` is a full commit SHA reachable from ``origin/develop``. The guard compares with
   the remote branch, not ``HEAD``: inside the pull request that introduces it, a
   feature-branch commit is an ancestor of ``HEAD`` and would pass.
2. For a closed sprint, the release tag named by ``artifact_ref``
   (``<plugin>@X.Y.Z`` is tag ``vX.Y.Z``, since all plugins share one version) contains ``last_commit``.

Not covered: whether ``last_commit`` is the *last* change of the sprint's
features. That needs the pull requests, and ``sprint-review`` checks it at closure.

A clone without ``origin/develop`` or without the tags fails here rather than
skipping, so a shallow checkout can't turn the guard into a no-op.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SHA = re.compile(r"[0-9a-f]{40}")
ARTIFACT = re.compile(r"nolte-[a-z-]+@(\d+\.\d+\.\d+)")
NULL = ("", "null", "~")


def _is_ancestor(repo: Path, commit: str, ref: str) -> bool:
    result = subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", commit, ref],
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def _problems(repo: Path, sprint: dict) -> list[str]:
    commit = sprint["last_commit"]
    if not SHA.fullmatch(commit):
        return [f"last_commit {commit!r} isn't a full commit SHA"]
    if not _is_ancestor(repo, commit, "origin/develop"):
        return [f"last_commit {commit} isn't on origin/develop"]
    if sprint["status"] != "closed":
        return []
    ref = sprint["artifact_ref"]
    match = ARTIFACT.fullmatch(ref) if isinstance(ref, str) else None
    if match is None:
        return [f"artifact_ref {ref!r} isn't of the form <plugin>@X.Y.Z"]
    tag = f"refs/tags/v{match[1]}"
    if not _is_ancestor(repo, commit, tag):
        return [f"{tag} doesn't exist or doesn't contain last_commit {commit}"]
    return []


def _sprints() -> dict[str, dict]:
    found = {}
    for path in sorted((ROOT / "project" / "sprints").glob("*.md")):
        # BaseLoader keeps every scalar a string, so an all-digit SHA stays one.
        data = yaml.load(path.read_text(encoding="utf-8").split("---\n")[1], Loader=yaml.BaseLoader)
        if data["status"] == "closed" or data["last_commit"] not in NULL:
            found[path.name] = data
    return found


def test_the_selector_finds_the_closed_sprints():
    closed = [name for name, data in _sprints().items() if data["status"] == "closed"]
    assert len(closed) >= 7


@pytest.mark.parametrize("name", _sprints())
def test_last_commit_can_be_contained_in_a_release(name):
    assert _problems(ROOT, _sprints()[name]) == []


@pytest.fixture
def repo(tmp_path):
    def git(*args: str) -> str:
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
        return subprocess.run(
            ["git", "-C", str(tmp_path), *identity, *args], capture_output=True, text=True, check=True
        ).stdout.strip()

    git("init", "-q")
    shas = {}
    for name in ("released", "unreleased", "branch"):
        git("commit", "-q", "--allow-empty", "--no-verify", "-m", name)
        shas[name] = git("rev-parse", "HEAD")
    git("tag", "--no-sign", "v1.0.0", shas["released"])
    git("update-ref", "refs/remotes/origin/develop", shas["unreleased"])
    return tmp_path, shas


@pytest.mark.parametrize(
    ("commit", "status", "ref", "refused"),
    [
        ("released", "closed", "nolte-shared@1.0.0", False),
        ("unreleased", "active", "null", False),
        ("unreleased", "closed", "nolte-shared@1.0.0", True),
        ("branch", "active", "null", True),
        ("released", "closed", "nolte-shared@9.9.9", True),
        ("released", "closed", "1.0.0", True),
        ("released", "closed", "nolte-planning@1.0.0", False),
        ("null", "closed", "nolte-shared@1.0.0", True),
        ("v1.0.0", "closed", "nolte-shared@1.0.0", True),
    ],
)
def test_the_predicate_refuses_the_class(repo, commit, status, ref, refused):
    path, shas = repo
    sprint = {"last_commit": shas.get(commit, commit), "status": status, "artifact_ref": ref}
    assert bool(_problems(path, sprint)) is refused
