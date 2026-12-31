"""The Selenium + pytest reference templates run, and their protocol reports every test.

The templates under ``spec/project/e2e-test-automation/templates/`` are the scaffold
consumers copy and the baseline their suites are graded against. This copies them to a
temporary ``tests/e2e/``, adds probe tests, and runs them in a pytest subprocess with a
stub in place of Selenium (``tests/data/e2e_reference_harness/selenium_stub.py``).

Not covered here, because this repository's venv has neither: a real browser, and
pytest-bdd itself. A scenario tag is represented by what pytest-bdd makes of it, a
marker named after the tag.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "spec" / "project" / "e2e-test-automation" / "templates"
STUB_DIR = ROOT / "tests" / "data" / "e2e_reference_harness"
FEATURE = ROOT / "spec/project/behavior-driven-development/templates/features/plant_watering.feature"

OUTCOMES = '''"""Probes for REQ-002."""
import pytest


@pytest.fixture
def broken_seed():
    raise RuntimeError("seed exploded")


@pytest.fixture
def absent_seed():
    pytest.skip("seed absent")


@pytest.fixture
def broken_cleanup():
    yield
    raise RuntimeError("cleanup exploded")


def test_pass():
    """TC-002-001: passes."""


def test_setup_error(broken_seed):
    """TC-002-002: a fixture fails."""


def test_fixture_skip(absent_seed):
    """TC-002-003: a fixture skips."""


@pytest.mark.skip(reason="switched off")
def test_marker_skip():
    """TC-002-004: a marker skips."""


@pytest.mark.parametrize("value", ["a/b c"])
def test_fail(value):
    """TC-002-005: the assertion fails."""
    assert value == "x", f"TC-002-005 FAIL: got {value!r}"


def test_teardown_error(broken_cleanup):
    """TC-002-006: the cleanup fails."""


@getattr(pytest.mark, "REQ-012")
@getattr(pytest.mark, "TC-042")
@getattr(pytest.mark, "TC-041")
def test_scenario():
    """/abs/features/plant_watering.feature: A plant becomes due"""
'''


@pytest.fixture
def run_suite(tmp_path):
    """Run the copied templates plus *modules*; returns (completed process, protocol or "", stub log)."""
    suite = tmp_path / "tests" / "e2e"
    shutil.copytree(TEMPLATES, suite, ignore=shutil.ignore_patterns("__pycache__"))
    log = tmp_path / "stub.log"

    def _run(modules: dict[str, str], *args: str) -> tuple[subprocess.CompletedProcess, str, str]:
        for name, source in modules.items():
            (suite / name).write_text(source, encoding="utf-8")
        log.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("E2E_", "PYTEST_", "SELENIUM_"))}
        env |= {"PYTHONPATH": str(STUB_DIR), "PYTHONDONTWRITEBYTECODE": "1", "SELENIUM_STUB_LOG": str(log)}
        targets = [f"tests/e2e/{name}" for name in modules]
        command = [sys.executable, "-m", "pytest", "-p", "selenium_stub", "-p", "no:cacheprovider", "-q"]
        done = subprocess.run(
            [*command, "--rootdir", str(tmp_path), "--continue-on-collection-errors", *targets, *args],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        protocols = sorted((tmp_path / "test-reports" / "e2e").glob("*/protocol.md"))
        protocol = protocols[-1].read_text(encoding="utf-8") if protocols else ""
        return done, protocol, log.read_text(encoding="utf-8")

    return _run


def _summary(protocol: str) -> dict[str, int]:
    header, _, values = re.search(r"\| Total .*\n.*\n.*", protocol).group().splitlines()
    cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in (header, values)]
    return dict(zip(cells[0], map(int, cells[1]), strict=True))


def _row(protocol: str, test: str) -> list[str]:
    """TC-ID, result, and description of *test* in the detail table."""
    row = next(line for line in protocol.splitlines() if line.startswith(f"| `{test}` |"))
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    return [cells[1], cells[2], cells[4]]


def test_protocol_reports_every_outcome(run_suite):
    done, protocol, _ = run_suite(
        {"test_req002_outcomes.py": OUTCOMES, "test_req003_broken.py": "import no_such_module\n"},
        "--generate-protocol",
    )
    assert _summary(protocol) == {"Total": 8, "Passed": 2, "Failed": 1, "Errors": 3, "Skipped": 2}, done.stdout
    assert _row(protocol, "test_setup_error")[:2] == ["TC-002-002", "ERROR"]
    assert _row(protocol, "test_teardown_error")[:2] == ["TC-002-006", "ERROR"]
    for detail in ("seed exploded", "cleanup exploded", "No module named 'no_such_module'"):
        assert detail in protocol
    assert "- `test_fixture_skip`: seed absent" in protocol
    assert "- `test_marker_skip`: switched off" in protocol


def test_protocol_reads_ids_from_docstrings_and_tags(run_suite):
    done, protocol, _ = run_suite({"test_req002_outcomes.py": OUTCOMES}, "--generate-protocol")
    assert _row(protocol, "test_pass") == ["TC-002-001", "PASS", "passes."], done.stdout
    assert _row(protocol, "test_scenario") == ["TC-041, TC-042", "PASS", "A plant becomes due"]
    assert re.findall(r"^\| (\d{3}) \|.*\| (\d+) \|$", protocol, re.M) == [("002", "6"), ("012", "1")]


def test_failure_screenshots_begin_with_the_tc_id(run_suite, tmp_path):
    done, protocol, _ = run_suite({"test_req002_outcomes.py": OUTCOMES}, "--generate-protocol")
    shots = sorted(p.name for p in tmp_path.glob("test-reports/e2e/*/screenshots/*"))
    assert shots == [
        "TC-002-002_test_setup_error_state-at-setup-failure.png",
        "TC-002-005_test_fail-a-b-c_state-at-call-failure.png",
        "TC-002-006_test_teardown_error_state-at-teardown-failure.png",
    ], done.stdout
    assert all(f"(screenshots/{name})" in protocol for name in shots)


def test_a_resumed_run_keeps_one_result_per_test(run_suite, tmp_path):
    _, first, _ = run_suite({"test_req002_outcomes.py": OUTCOMES}, "--generate-protocol")
    run_dir = next(tmp_path.glob("test-reports/e2e/*"))
    fixed = OUTCOMES.replace('raise RuntimeError("seed exploded")', "return None")
    done, resumed, _ = run_suite({"test_req002_outcomes.py": fixed}, "--generate-protocol", "--resume", str(run_dir))
    assert _summary(first) == {"Total": 7, "Passed": 2, "Failed": 1, "Errors": 2, "Skipped": 2}
    assert _summary(resumed) == {"Total": 7, "Passed": 3, "Failed": 1, "Errors": 1, "Skipped": 2}, done.stdout


def test_no_protocol_without_the_flag(run_suite):
    done, protocol, _ = run_suite({"test_req002_outcomes.py": OUTCOMES})
    assert "3 passed" in done.stdout and protocol == ""


@pytest.mark.parametrize(
    ("browser", "motion"),
    [("chrome", "--force-prefers-reduced-motion"), ("firefox", "'ui.prefersReducedMotion': 1")],
)
def test_one_animation_free_browser_without_implicit_wait(run_suite, browser, motion):
    done, _, log = run_suite({"test_req002_outcomes.py": OUTCOMES}, "--browser", browser)
    events = log.splitlines()
    assert [e.split()[0] for e in events] == ["start", "implicitly_wait", "quit"], done.stdout
    assert motion in events[0] and events[1] == "implicitly_wait 0"


def test_screenshot_waits_for_the_layout_and_rejects_a_changed_viewport(run_suite):
    probe = '''"""REQ-004"""
import pytest


def test_neutral(browser, screenshot):
    """TC-004-001: a capture that leaves the page alone returns."""
    assert screenshot("TC-004-001_neutral").is_file()


def test_viewport_changed(browser, screenshot):
    """TC-004-002: a capture that resizes the viewport fails."""
    browser.layout_after_screenshot = [393, *browser.layout[1:]]
    with pytest.raises(RuntimeError, match="viewport changed"):
        screenshot("TC-004-002_resized")


def test_never_settles(browser, screenshot, monkeypatch):
    """TC-004-003: a layout that keeps moving fails."""
    ticks = iter(range(10**6))
    monkeypatch.setattr(browser, "execute_script", lambda js: [1, 1, 1, 0, next(ticks), 1, 1])
    with pytest.raises(Exception, match="layout still changing"):
        screenshot("TC-004-003_moving")
'''
    done, _, _ = run_suite({"test_req004_capture.py": probe})
    assert "3 passed" in done.stdout, done.stdout


def test_base_page_helpers_fail_loudly(run_suite):
    probe = '''"""REQ-005"""
import pytest
from selenium.common.exceptions import TimeoutException
from selenium_stub import Element

from .pages.base_page import BasePage

POPOVER = ("css selector", "[data-testid='unit-options']")
LINK, TOGGLE = "[data-testid='nav-/items']", "[data-testid='nav-toggle']"


@pytest.fixture
def page(browser):
    browser.elements, browser.visited, browser.current_url = {"body": Element()}, [], ""
    return BasePage(browser, "http://app")


def test_dropdown_ignores_other_options(page):
    page.driver.elements["li[role='option']"] = Element()
    page.close_dropdown(POPOVER)
    assert page.driver.elements["body"].keys == []


def test_dropdown_that_stays_open_raises(page):
    page.driver.elements[POPOVER[1]] = Element()
    with pytest.raises(TimeoutException, match="still open"):
        page.close_dropdown(POPOVER, timeout=1)
    assert page.driver.elements["body"].keys == ["<esc>"]


def test_sidebar_opens_when_collapsed(page):
    link = Element(displayed=False, on_click=lambda: setattr(page.driver, "current_url", "http://app/items"))
    page.driver.elements |= {LINK: link, TOGGLE: Element(on_click=lambda: setattr(link, "displayed", True))}
    page.navigate_via_sidebar("/items", timeout=1)
    assert page.driver.current_url == "http://app/items" and page.driver.visited == []


def test_sidebar_without_the_link_raises(page):
    with pytest.raises(TimeoutException, match="neither"):
        page.navigate_via_sidebar("/items", timeout=1)
    assert page.driver.visited == []
'''
    done, _, _ = run_suite({"test_req005_base_page.py": probe})
    assert "4 passed" in done.stdout, done.stdout


def test_the_shipped_example_module_is_collected_with_its_requirement_in_the_name(run_suite):
    examples = [p.name for p in TEMPLATES.glob("test_*.py")]
    assert examples and all(re.fullmatch(r"test_req\d+_\w+\.py", name) for name in examples), examples
    done, _, _ = run_suite({name: (TEMPLATES / name).read_text(encoding="utf-8") for name in examples}, "--co")
    assert "3 tests collected" in done.stdout, done.stdout


def test_the_example_outline_tags_every_collapsed_case():
    text = FEATURE.read_text(encoding="utf-8")
    outlines = re.findall(r"^ *(@[^\n]*)\n *Scenario Outline:.*?Examples:\n((?: *\|[^\n]*\n?)+)", text, re.M | re.S)
    assert outlines
    for tags, table in outlines:
        rows = len(table.strip().splitlines()) - 1
        assert len(set(re.findall(r"@TC-[\w-]+", tags))) == rows, f"{tags}: {rows} cases"
