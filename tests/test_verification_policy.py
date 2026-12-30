"""Tests for skills/pull-request-create/scripts/verification_policy.py (F-21, #777).

Refs spec/portfolio/verification-policy/: the mode read with its `local`
default, the schema's rejection of other values, and the workflow scan that
decides whether a heavy tier is covered remotely.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "pull-request-create" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import verification_policy as vp  # noqa: E402


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


PR_CI = """
on:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: task --yes test
      - run: |
          echo build
          task docs
"""

DISPATCH_ONLY = """
on: workflow_dispatch
jobs:
  boot:
    runs-on: ubuntu-latest
    steps:
      - run: task vm:boot
"""


@pytest.mark.parametrize(
    "manifest, expected",
    [
        (None, "local"),
        ("capabilities: []\n", "local"),
        ("", "local"),
        ("verification: local\n", "local"),
        ("verification: remote\ncapabilities: []\n", "remote"),
    ],
)
def test_mode_defaults_to_local_and_reads_the_key(tmp_path, capsys, manifest, expected):
    if manifest is not None:
        write(tmp_path, "project/portfolio.yml", manifest)
    assert vp.main(["mode", "--root", str(tmp_path)]) == 0
    assert capsys.readouterr().out == f"{expected}\n"


@pytest.mark.parametrize("body", ["verification: remotely\n", "verification: true\n", "- a\n", "verification: [\n"])
def test_mode_fails_closed_on_another_value_or_shape(tmp_path, capsys, body):
    write(tmp_path, "project/portfolio.yml", body)
    assert vp.main(["mode", "--root", str(tmp_path)]) == 2
    err = capsys.readouterr().err
    assert "project/portfolio.yml" in err


def test_mode_reports_a_non_utf8_manifest(tmp_path, capsys):
    path = tmp_path / "project" / "portfolio.yml"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"verification: \xff\n")
    assert vp.main(["mode", "--root", str(tmp_path)]) == 2
    assert "not UTF-8" in capsys.readouterr().err


def test_coverage_classifies_pull_request_dispatch_and_uncovered(tmp_path, capsys):
    write(tmp_path, ".github/workflows/ci.yml", PR_CI)
    write(tmp_path, ".github/workflows/boot.yaml", DISPATCH_ONLY)
    rc = vp.main(["coverage", "--root", str(tmp_path), "task test", "task docs", "task vm:boot", "task e2e"])
    lines = capsys.readouterr().out.splitlines()
    assert lines == [
        "task test\tpull-request\tci.yml",
        "task docs\tpull-request\tci.yml",
        "task vm:boot\tdispatch\tboot.yaml",
        "task e2e\tuncovered\t-",
    ]
    assert rc == 3


def test_coverage_exits_zero_when_everything_is_covered(tmp_path, capsys):
    write(tmp_path, ".github/workflows/ci.yml", PR_CI)
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == 0


def test_task_target_does_not_match_a_longer_target(tmp_path, capsys):
    write(tmp_path, ".github/workflows/ci.yml", PR_CI.replace("task --yes test", "task test:e2e"))
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == 3
    assert "task test\tuncovered" in capsys.readouterr().out


def test_raw_command_matches_as_substring(tmp_path, capsys):
    write(tmp_path, ".github/workflows/ci.yml", PR_CI.replace("task --yes test", "python -m pytest -q"))
    assert vp.main(["coverage", "--root", str(tmp_path), "python -m pytest"]) == 0


def test_no_workflows_means_uncovered(tmp_path, capsys):
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == 3


def test_unreadable_workflow_exits_two_naming_it(tmp_path, capsys):
    write(tmp_path, ".github/workflows/bad.yml", "on: [\n")
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == 2
    assert "bad.yml" in capsys.readouterr().err


def test_this_repository_is_remote_and_covers_its_heavy_tiers(capsys):
    assert vp.main(["mode", "--root", str(ROOT)]) == 0
    assert capsys.readouterr().out == "remote\n"
    assert vp.main(["coverage", "--root", str(ROOT), "task test", "task docs"]) == 0


@pytest.mark.parametrize(
    "manifest, valid",
    [
        ({"verification": "local", "capabilities": []}, True),
        ({"verification": "remote", "capabilities": []}, True),
        ({"capabilities": []}, True),
        ({"verification": "remotely"}, False),
        ({"verification": None}, False),
    ],
)
def test_manifest_schema_accepts_only_local_and_remote(manifest, valid):
    import jsonschema
    import yaml

    schema = yaml.safe_load(
        (ROOT / "portfolio/schemas/portfolio-manifest-v1.0.schema.yaml").read_text(encoding="utf-8")
    )
    errors = list(jsonschema.Draft202012Validator(schema).iter_errors(manifest))
    assert (not errors) is valid


def test_a_commented_out_command_is_not_coverage(tmp_path, capsys):
    write(tmp_path, ".github/workflows/ci.yml", PR_CI.replace("task docs", "# task docs later"))
    assert vp.main(["coverage", "--root", str(tmp_path), "task docs"]) == 3
    assert "task docs\tuncovered" in capsys.readouterr().out


def test_a_job_skipped_on_drafts_is_not_draft_coverage(tmp_path, capsys):
    text = PR_CI.replace(
        "    runs-on: ubuntu-latest\n",
        "    if: github.event.pull_request.draft == false\n    runs-on: ubuntu-latest\n",
        1,
    )
    write(tmp_path, ".github/workflows/ci.yml", text)
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == 3


@pytest.mark.parametrize(
    "types, covered", [("[ready_for_review]", False), ("[opened, synchronize]", True), ("[synchronize]", True)]
)
def test_pull_request_types_decide_draft_coverage(tmp_path, capsys, types, covered):
    write(
        tmp_path,
        ".github/workflows/ci.yml",
        PR_CI.replace("  pull_request:\n", f"  pull_request:\n    types: {types}\n"),
    )
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == (0 if covered else 3)


def test_ready_only_workflow_falls_back_to_dispatch(tmp_path, capsys):
    text = PR_CI.replace("  pull_request:\n", "  pull_request:\n    types: [ready_for_review]\n  workflow_dispatch:\n")
    write(tmp_path, ".github/workflows/ci.yml", text)
    assert vp.main(["coverage", "--root", str(tmp_path), "task test"]) == 0
    assert "task test\tdispatch\tci.yml" in capsys.readouterr().out
