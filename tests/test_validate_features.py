"""Tests for scripts/validate_features.py: input that isn't UTF-8 (#819), non-ASCII renames (#828).

A feature file, or git output the slug-rename gate reads, that isn't valid UTF-8
is a `feature.unreadable` Critical finding naming the file or the git command,
never a traceback; the other features and renames are still checked.

A staged rename of a feature whose old path is non-ASCII is still gated: git
must not C-quote the path (default `core.quotePath=true`), or the old content
resolves to nothing and the gate passes silently (#828).
"""

from __future__ import annotations

import importlib.util
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("validate_features", ROOT / "scripts" / "validate_features.py")
vf = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = vf  # dataclasses resolve the defining module by name
assert _spec.loader is not None
_spec.loader.exec_module(vf)

FEATURE = """\
---
id: F-{n}
title: Example {n}
status: ready
---

## Description

Feature {n}{marker}.
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(vf, "REPO", tmp_path)
    monkeypatch.setattr(vf, "FEATURES_DIR", tmp_path / "project" / "features")
    (tmp_path / "project" / "features").mkdir(parents=True)
    return tmp_path


def feature(n: int, marker: str = "") -> bytes:
    return FEATURE.format(n=n, marker=marker).encode("utf-8")


def git(repo: pathlib.Path, *args: str) -> None:
    subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        check=True,
        capture_output=True,
    )


def test_a_feature_file_that_is_not_utf8_is_named_and_the_others_still_checked(repo, monkeypatch, capsys):
    features = repo / "project" / "features"
    (features / "broken.md").write_bytes(feature(1).replace(b"Feature 1", b"Caf\xe9 1"))
    (features / "other.md").write_text("no frontmatter here\n", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["validate_features.py"])
    assert vf.main() == 1
    out = capsys.readouterr().out
    assert "project/features/broken.md  [feature.unreadable] project/features/broken.md is not valid UTF-8" in out
    assert "project/features/other.md  [feature.frontmatter-missing]" in out


def test_renamed_feature_whose_committed_content_is_not_utf8_names_the_git_command(repo):
    git(repo, "init", "-q")
    features = repo / "project" / "features"
    (features / "old-a.md").write_bytes(feature(1).replace(b"Feature 1", b"Feature 1 \xff"))
    (features / "old-b.md").write_bytes(feature(2, marker=" with a longer, distinct body"))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "seed")
    git(repo, "mv", "project/features/old-a.md", "project/features/new-a.md")
    git(repo, "mv", "project/features/old-b.md", "project/features/new-b.md")

    findings = vf.check_slug_rename_gate()

    by_rule = {f.rule: f for f in findings}
    assert sorted(by_rule) == ["feature.slug-rename-gate", "feature.unreadable"]
    assert by_rule["feature.unreadable"].target == "project/features/new-a.md"
    assert by_rule["feature.unreadable"].message.startswith(
        "`git show HEAD:project/features/old-a.md` output is not valid UTF-8"
    )
    assert by_rule["feature.slug-rename-gate"].target == "project/features/new-b.md"


def test_staged_rename_list_that_is_not_utf8_names_the_git_command(repo):
    git(repo, "init", "-q")
    git(repo, "config", "core.quotePath", "false")  # git prints the raw path bytes
    features = repo / "project" / "features"
    old = features / os.fsdecode(b"old-\xff.md")
    old.write_bytes(feature(1))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "seed")
    git(repo, "mv", f"project/features/{old.name}", "project/features/new.md")

    findings = vf.check_slug_rename_gate()

    assert [(f.target, f.rule) for f in findings] == [("project/features/", "feature.unreadable")]
    assert findings[0].message.startswith(
        "`git diff -z --cached --name-status -M -- project/features/` output is not valid UTF-8"
    )


def _rename_non_ascii_feature(repo: pathlib.Path, status: str) -> list:
    """Commit `fäature.md` with `status`, stage `git mv` to an ASCII slug, run the gate.

    The repo pins git's default `core.quotePath=true` (so a global `false`
    can't hide the defect), under which a line-oriented `--name-status` read
    gets the path back C-quoted.
    """
    git(repo, "init", "-q")
    git(repo, "config", "core.quotePath", "true")
    features = repo / "project" / "features"
    (features / "fäature.md").write_bytes(feature(1).replace(b"status: ready", f"status: {status}".encode()))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "seed")
    git(repo, "mv", "project/features/fäature.md", "project/features/renamed.md")
    return vf.check_slug_rename_gate()


def test_post_draft_rename_of_a_non_ascii_slug_is_gated(repo):
    findings = _rename_non_ascii_feature(repo, "ready")

    assert [(f.target, f.rule) for f in findings] == [("project/features/renamed.md", "feature.slug-rename-gate")]
    assert "renamed from `fäature` to `renamed` while status is `ready`" in findings[0].message


def test_draft_rename_of_a_non_ascii_slug_is_not_gated(repo):
    assert _rename_non_ascii_feature(repo, "draft") == []


@pytest.mark.parametrize("eol", [b"\r\n", b"\r"])
@pytest.mark.parametrize("status, rules", [("ready", ["feature.slug-rename-gate"]), ("draft", [])])
def test_rename_of_a_slug_holding_a_carriage_return_is_gated_by_status(repo, status, rules, eol):
    """#849: decoded with text=True, the `-z` name `f\\ra.md` came back as `f\\na.md`, `git show` found
    nothing and the gate passed a post-draft rename. CRLF and CR-only content check that the
    untranslated `show` read is normalised: CR-only lines hide `status:` from `_scalar()`."""
    git(repo, "init", "-q")
    features = repo / "project" / "features"
    content = feature(1).replace(b"status: ready", f"status: {status}".encode()).replace(b"\n", eol)
    (features / "f\ra.md").write_bytes(content)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", "seed")
    git(repo, "mv", "project/features/f\ra.md", "project/features/renamed.md")
    assert [f.rule for f in vf.check_slug_rename_gate()] == rules


@pytest.mark.parametrize(
    "out, records",
    [
        ("", []),
        ("M\0a.md\0", [("M", ["a.md"])]),
        ("R100\0old.md\0new.md\0M\0c.md\0", [("R100", ["old.md", "new.md"]), ("M", ["c.md"])]),
        ("C050\0x.md\0y.md\0", [("C050", ["x.md", "y.md"])]),
        ("R100\0old.md\0", []),  # truncated rename: no record with a missing destination
        ("R100\0old.md", []),
    ],
)
def test_name_status_records_split_nul_output(out, records):
    assert vf._name_status_records(out) == records
