"""The eval harness names what it couldn't decode instead of ending in a bare traceback (#827).

The `claude -p` runs go through a fake `claude` on PATH that prints bytes that
aren't UTF-8; the subprocess decode itself is real, nothing is mocked.
"""
from __future__ import annotations

import locale
import sys
from pathlib import Path

import pytest

from evals import optimize
from evals.harness import judge, runner
from evals.harness.scorecard import Scorecard

NOT_UTF8 = b"\xff\xfe not utf-8\n"

utf8_locale = pytest.mark.skipif(
    locale.getpreferredencoding(False).replace("-", "").lower() != "utf8",
    reason="text-mode decoding follows the locale; the bytes only fail under UTF-8",
)


@pytest.fixture
def fake_claude(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    script = bin_dir / "claude"
    script.write_text(f"#!{sys.executable}\nimport sys\nsys.stdout.buffer.write({NOT_UTF8!r})\n",
                      encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{Path(sys.executable).parent}")
    monkeypatch.setenv("RUN_EVALS", "1")
    return script


@utf8_locale
def test_run_headless_names_undecodable_claude_output(fake_claude, tmp_path):
    with pytest.raises(RuntimeError, match=r"run_headless: `claude -p` output can't be decoded"):
        runner.run_headless("hi", str(tmp_path))


@utf8_locale
def test_judge_score_names_undecodable_claude_output(fake_claude):
    with pytest.raises(RuntimeError, match=r"judge: `claude -p` output can't be decoded"):
        judge.judge_score("output", "rubric")


@utf8_locale
def test_optimize_claude_names_undecodable_output(fake_claude):
    with pytest.raises(RuntimeError, match=r"`claude -p` output can't be decoded"):
        optimize._claude("hi", allowed_tools=(), permission_mode="plan", model="m")


@utf8_locale
def test_optimize_read_text_names_the_file(tmp_path):
    target = tmp_path / "SKILL.md"
    target.write_bytes(NOT_UTF8)
    with pytest.raises(SystemExit, match=str(target)):
        optimize._read_text(target)


def test_scorecard_read_names_a_file_that_is_not_utf8(tmp_path):
    path = tmp_path / "scorecard.json"
    path.write_bytes(NOT_UTF8)
    with pytest.raises(ValueError, match=rf"scorecard {path} isn't valid UTF-8"):
        Scorecard.read(path)
