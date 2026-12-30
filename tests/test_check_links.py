"""Tests for the external-probe classification in scripts/check_links.py.

`_one_request` is replaced with a scripted sequence so each test controls the
responses a URL returns across attempts; no network is used.
"""

from __future__ import annotations

import importlib.util
import socket
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_links", ROOT / "scripts" / "check_links.py")
check_links = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = check_links  # dataclasses resolve the defining module by name
assert _spec.loader is not None
_spec.loader.exec_module(check_links)


@pytest.fixture
def scripted(monkeypatch):
    """Feed a list of responses (status int or exception) to consecutive requests."""
    monkeypatch.setattr(check_links.time, "sleep", lambda s: None)

    def install(responses):
        queue = list(responses)
        calls = []

        def fake(url, method, timeout):
            calls.append(method)
            item = queue.pop(0) if len(queue) > 1 else queue[0]
            if isinstance(item, BaseException):
                raise item
            return item, None

        monkeypatch.setattr(check_links, "_one_request", fake)
        return calls

    return install


def probe(retries=2):
    cfg = check_links.Config()
    cfg.retries = retries
    return check_links.probe("https://example.org/page", cfg)


# #591 / F89: a single 404 or DNS failure used to be classified dead at once.
def test_404_that_recovers_on_retry_is_not_dead(scripted):
    scripted([404, 200])
    assert probe()[1] == "healthy"


def test_404_reproducing_on_every_attempt_is_dead(scripted):
    calls = scripted([404])
    severity, classification, reason = probe(retries=2)
    assert (severity, classification) == ("Critical", "dead")
    assert "3 attempts" in reason and len(calls) == 3


def test_dns_failure_that_recovers_is_not_dead(scripted):
    scripted([urllib.error.URLError(socket.gaierror("temporary failure")), 200])
    assert probe()[1] == "healthy"


def test_dns_failure_reproducing_on_every_attempt_is_dead(scripted):
    scripted([urllib.error.URLError(socket.gaierror("no such host"))])
    assert probe()[:2] == ("Critical", "dead")


def test_dead_mixed_with_server_errors_stays_transient(scripted):
    scripted([404, 503, 404])
    assert probe()[1] == "transient"


def test_server_errors_on_every_attempt_are_transient(scripted):
    scripted([503])
    assert probe()[:2] == ("Warning", "transient")


# --- #819: a mkdocs.yml that isn't UTF-8 is named, exit 2, never a traceback ---


def test_mkdocs_yml_that_is_not_utf8_is_an_internal_error_naming_it(tmp_path, capsys):
    (tmp_path / "mkdocs.yml").write_bytes(b"site_name: caf\xe9\ndocs_dir: docs\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text("# Index\n", encoding="utf-8")
    assert check_links.main(["--repo", str(tmp_path), "--offline"]) == 2
    err = capsys.readouterr().err
    assert f"Critical: {tmp_path / 'mkdocs.yml'} is not valid UTF-8" in err


# --- #820: every .linkcheck.toml value is type-checked, exit 2 naming the key ---


def _config(tmp_path: Path, toml: str) -> Path:
    (tmp_path / ".linkcheck.toml").write_text(toml, encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    "toml, key",
    [
        ('ignore = "https://flaky.example/*"\n', "ignore"),
        ("ignore = [1]\n", "ignore"),
        ('soft_403 = "x.com"\n', "soft_403"),
        ('hand_maintained_trees = "handbook"\n', "hand_maintained_trees"),
        ('hand_maintained_trees = [["spec"]]\n', "hand_maintained_trees"),
        ("timeout = []\n", "timeout"),
        ('timeout = "10"\n', "timeout"),
        ("timeout = true\n", "timeout"),
        ("retries = 2.5\n", "retries"),
        ("retries = false\n", "retries"),
        ('concurrency = "8"\n', "concurrency"),
        ("max_redirects = {}\n", "max_redirects"),
        ("per_host_delay = true\n", "per_host_delay"),
        ('cache_ttl = "1d"\n', "cache_ttl"),
        ("fail_on = 1\n", "fail_on"),
        ('fail_on = "warnings"\n', "fail_on"),
    ],
)
def test_load_config_rejects_a_wrong_type_naming_the_file_and_key(tmp_path, toml, key):
    with pytest.raises(ValueError) as exc:
        check_links.load_config(_config(tmp_path, toml))
    assert ".linkcheck.toml" in str(exc.value)
    assert f"`{key}`" in str(exc.value)


@pytest.mark.parametrize(
    "toml, key",
    [
        ("concurrency = 0\n", "concurrency"),
        ("retries = -1\n", "retries"),
        ("max_redirects = -1\n", "max_redirects"),
        ("timeout = -5\n", "timeout"),
        ("timeout = 0\n", "timeout"),
        ("timeout = nan\n", "timeout"),
        ("per_host_delay = -0.1\n", "per_host_delay"),
        ("cache_ttl = inf\n", "cache_ttl"),
    ],
)
def test_load_config_rejects_a_number_out_of_range_naming_the_file_and_key(tmp_path, toml, key):
    with pytest.raises(ValueError) as exc:
        check_links.load_config(_config(tmp_path, toml))
    assert ".linkcheck.toml" in str(exc.value)
    assert f"`{key}`" in str(exc.value)


def test_load_config_accepts_the_lower_bounds(tmp_path):
    cfg = check_links.load_config(
        _config(
            tmp_path,
            ("concurrency = 1\nretries = 0\nmax_redirects = 0\ntimeout = 0.1\nper_host_delay = 0\ncache_ttl = 0\n"),
        )
    )
    assert (cfg.concurrency, cfg.retries, cfg.max_redirects) == (1, 0, 0)


def test_load_config_accepts_every_documented_value_unchanged(tmp_path):
    cfg = check_links.load_config(
        _config(
            tmp_path,
            (
                'ignore = ["https://flaky.example/*"]\n'
                'soft_403 = ["dash.example"]\n'
                'hand_maintained_trees = ["spec", "handbook"]\n'
                "timeout = 4\nretries = 1\nconcurrency = 3\nmax_redirects = 2\n"
                "per_host_delay = 0.5\ncache_ttl = 60\n"
                'fail_on = "Warning"\n'
            ),
        )
    )
    assert cfg.ignore == ["https://flaky.example/*"]
    assert "dash.example" in cfg.soft_403 and "linkedin.com" in cfg.soft_403
    assert cfg.hand_maintained_trees == ("spec", "handbook")
    assert (cfg.timeout, cfg.retries, cfg.concurrency, cfg.max_redirects) == (4.0, 1, 3, 2)
    assert isinstance(cfg.timeout, float) and isinstance(cfg.retries, int)
    assert (cfg.per_host_delay, cfg.cache_ttl, cfg.fail_on) == (0.5, 60.0, "warning")


def test_load_config_without_a_file_keeps_the_defaults(tmp_path):
    assert check_links.load_config(tmp_path) == check_links.Config()


def test_a_wrongly_typed_config_value_is_exit_2_not_a_finding(tmp_path, capsys):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "index.md").write_text("# Index\n", encoding="utf-8")
    _config(tmp_path, "timeout = []\n")
    assert check_links.main(["--repo", str(tmp_path), "--offline"]) == 2
    err = capsys.readouterr().err
    assert "Critical: config error" in err and ".linkcheck.toml" in err and "`timeout`" in err
