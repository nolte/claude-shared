"""Every worktree gets its own environment; the shared commit hook doesn't come from one.

- scripts/worktree_add.sh runs `task install` in the worktree it creates, and a
  failing install neither removes nor hides that worktree.
- scripts/install_commit_hooks.sh, the last step of `task setup`, installs the
  pre-commit hook in the primary checkout only: the hook lives in the shared
  .git/hooks and names the environment it was installed from.

`task` and `pre-commit` are stubs that record their call; nothing here uses the
network or builds a real environment.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKTREE_ADD = ROOT / "scripts" / "worktree_add.sh"
INSTALL_HOOKS = ROOT / "scripts" / "install_commit_hooks.sh"

TASK_STUB = """#!/usr/bin/env bash
printf '%s\\n' "remote=${TASK_X_REMOTE_TASKFILES:-}" "$@" > "$TASK_LOG"
[ -z "${TASK_FAILS:-}" ] || { echo "stub: install broke" >&2; exit 201; }
"""


def _git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    done = subprocess.run(
        ["git", "-C", str(repo), *identity, *args], check=True, capture_output=True, text=True, timeout=60
    )
    return done.stdout


def _stub(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)


@pytest.fixture(autouse=True)
def _no_inherited_git_dir(monkeypatch: pytest.MonkeyPatch) -> None:
    """Drop what would falsify a test: git redirects, and the flag the script has to set itself.

    A git hook exports GIT_DIR and friends; CI exports the Taskfile experiment for the whole job.
    """
    for name in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_COMMON_DIR",
        "GIT_PREFIX",
        "TASK_X_REMOTE_TASKFILES",
    ):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def primary(tmp_path: Path) -> Path:
    """A primary checkout on `develop` with a local bare repository `demo.git` as origin."""
    origin = tmp_path / "demo.git"
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True, timeout=60)
    repo = tmp_path / "primary"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "develop")
    (repo / "Taskfile.yml").write_text("version: '3'\n", encoding="utf-8")
    _git(repo, "add", "Taskfile.yml")
    _git(repo, "commit", "-qm", "base")
    _git(repo, "remote", "add", "origin", str(origin))
    _git(repo, "push", "-q", "origin", "develop")
    return repo


def _add(primary: Path, tmp_path: Path, **extra: str) -> tuple[subprocess.CompletedProcess, Path, Path]:
    _stub(tmp_path / "bin" / "task", TASK_STUB)
    log = tmp_path / "task.log"
    env = {
        **os.environ,
        "PATH": f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}",
        "NOLTE_WORKTREE_ROOT": str(tmp_path / "my trees"),
        "TASK_LOG": str(log),
        **extra,
    }
    done = subprocess.run(
        [str(WORKTREE_ADD), "feat/x"], cwd=primary, env=env, capture_output=True, text=True, timeout=60
    )
    return done, tmp_path / "my trees" / "demo" / "x", log


def test_a_new_worktree_gets_its_own_environment(primary: Path, tmp_path: Path) -> None:
    done, dest, log = _add(primary, tmp_path)
    assert done.returncode == 0, done.stderr
    # The worktree's own Taskfile, not the primary checkout's; --yes and the
    # experiment flag, because a fresh worktree has no trusted remote include.
    assert log.read_text(encoding="utf-8").splitlines() == [
        "remote=1",
        "--yes",
        "--taskfile",
        str(dest / "Taskfile.yml"),
        "install",
    ]
    assert f'source "{dest}/.venv/bin/activate"' in done.stdout
    assert "failed" not in done.stderr


def test_a_failed_install_keeps_the_worktree_and_names_the_retry(primary: Path, tmp_path: Path) -> None:
    done, dest, _ = _add(primary, tmp_path, TASK_FAILS="1")
    assert done.returncode == 0, "the worktree exists, so the creation didn't fail"
    assert f"worktree {dest}\n" in _git(primary, "worktree", "list", "--porcelain")
    assert _git(dest, "branch", "--show-current").strip() == "feat/x"
    assert (dest / ".resume" / "x" / "plan.md").is_file()
    assert f"Worktree created: {dest}" in done.stdout
    assert "Environment ready" not in done.stdout
    assert "'task install' failed" in done.stderr
    retry = f'TASK_X_REMOTE_TASKFILES=1 task --yes --taskfile "{dest}/Taskfile.yml" install'
    assert done.stderr.rstrip().endswith(retry)


def _install_hooks(checkout: Path, tmp_path: Path) -> tuple[subprocess.CompletedProcess, list[str]]:
    log = tmp_path / "pre-commit.log"
    log.unlink(missing_ok=True)
    _stub(checkout / ".venv" / "bin" / "pre-commit", '#!/usr/bin/env bash\necho "$PWD $*" > "$PRE_COMMIT_LOG"\n')
    done = subprocess.run(
        [str(INSTALL_HOOKS)],
        cwd=checkout,
        env={**os.environ, "PRE_COMMIT_LOG": str(log)},
        capture_output=True,
        text=True,
        timeout=60,
    )
    return done, log.read_text(encoding="utf-8").splitlines() if log.exists() else []


def test_setup_installs_the_hook_from_the_primary_checkout(primary: Path, tmp_path: Path) -> None:
    done, calls = _install_hooks(primary, tmp_path)
    assert done.returncode == 0, done.stderr
    assert calls == [f"{primary.resolve()} install"]


def test_setup_skips_the_shared_hook_in_a_linked_worktree(primary: Path, tmp_path: Path) -> None:
    linked = tmp_path / "linked"
    _git(primary, "worktree", "add", "-q", "-b", "feat/y", str(linked))
    done, calls = _install_hooks(linked, tmp_path)
    assert (done.returncode, calls) == (0, []), done.stderr
    assert "skipped the pre-commit hook" in done.stdout
    assert str(primary.resolve()) in done.stdout, "the message names where to run it instead"


def test_setup_fails_outside_a_repository(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    done, calls = _install_hooks(outside, tmp_path)
    assert done.returncode != 0 and calls == []


def test_the_setup_task_installs_hooks_only_through_the_script() -> None:
    tasks = yaml.safe_load((ROOT / "Taskfile.yml").read_text(encoding="utf-8"))["tasks"]
    assert tasks["setup"]["cmds"] == [{"task": "install"}, "./scripts/install_commit_hooks.sh"]
