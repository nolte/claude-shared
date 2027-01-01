"""E2E test configuration — browser fixtures, screenshots, CLI options, protocol.

Reference profile: Selenium + pytest. Realises the binding requirements in
`spec/project/e2e-test-automation/` for the deterministic browser fixture,
screenshot checkpoints, the machine-generated protocol, marker registration,
and crash-resilient checkpointing.

Adapt the marked spots to your application:
  * `--base-url` default — the host of your running app under test
  * `seed_data` — replace the placeholder with your app's idempotent seeding
  * login — the commented block in the `browser` fixture: wire your app's auth
    flow there, or delete it if the app needs no login
Everything else (options, device profiles, browser/screenshot fixtures, the
report hook, JSONL checkpointing) is domain-agnostic and works as-is.
"""

from __future__ import annotations

import importlib.util as _ilu
import os
import re
import shutil
import sys as _sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.support.ui import WebDriverWait

try:
    from webdriver_manager.chrome import ChromeDriverManager
    from webdriver_manager.firefox import GeckoDriverManager
except ImportError:  # webdriver-manager is optional when drivers are on PATH
    ChromeDriverManager = None  # type: ignore[assignment,misc]
    GeckoDriverManager = None  # type: ignore[assignment,misc]


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register custom CLI options for E2E tests."""
    parser.addoption(
        "--browser",
        default="chrome",
        choices=["chrome", "firefox"],
        help="Browser to run E2E tests (default: chrome)",
    )
    parser.addoption(
        "--base-url",
        default=os.environ.get("E2E_BASE_URL", "http://localhost:8080"),
        help="Base URL of the running application (default: http://localhost:8080)",
    )
    parser.addoption(
        "--generate-protocol",
        action="store_true",
        default=False,
        help="Generate a Markdown test protocol under test-reports/e2e/<ts>/",
    )
    parser.addoption(
        "--resume",
        default=None,
        help="Resume an interrupted run: pass its test-reports/e2e/<ts>/ dir.",
    )
    parser.addoption(
        "--device",
        default=os.environ.get("E2E_DEVICE", "desktop"),
        choices=["desktop", "mobile", "tablet"],
        help="Device profile for viewport/user-agent emulation (default: desktop)",
    )


# ── Load the protocol plugin (works in-repo and in a flat container layout) ──
_pp_path = Path(__file__).parent / "protocol_plugin.py"
_pp_spec = _ilu.spec_from_file_location("protocol_plugin", _pp_path)
_pp_mod = _ilu.module_from_spec(_pp_spec)  # type: ignore[arg-type]
_sys.modules["protocol_plugin"] = _pp_mod
_pp_spec.loader.exec_module(_pp_mod)  # type: ignore[union-attr]
ProtocolGenerator = _pp_mod.ProtocolGenerator
ScreenshotEntry = _pp_mod.ScreenshotEntry
TestResult = _pp_mod.TestResult

_protocol_generator: ProtocolGenerator | None = None  # type: ignore[assignment]
_protocol_output_dir: Path | None = None
_pending_results: dict[str, TestResult] = {}  # nodeid -> result until its teardown is reported
_resumed_passed: set[str] = set()  # nodeids a --resume checkpoint already lists as passed
_driver: webdriver.Remote | None = None  # the session's browser, for the failure screenshot


def pytest_configure(config: pytest.Config) -> None:
    """Register the standard markers (spec: test markers and suites)."""
    config.addinivalue_line("markers", "smoke: core smoke suite — page loads, no crash")
    config.addinivalue_line("markers", "core_crud: core create/read/update/delete behaviour")
    config.addinivalue_line("markers", "requires_auth: needs an authenticated session")
    config.addinivalue_line("markers", "requires_desktop: needs the desktop viewport")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Auto-skip tests based on device profile and resume state."""
    if config.getoption("--device") != "desktop":
        device = config.getoption("--device")
        skip_mobile = pytest.mark.skip(reason=f"requires desktop viewport (running on {device})")
        for item in items:
            if "requires_desktop" in item.keywords:
                item.add_marker(skip_mobile)

    resume_dir = config.getoption("--resume", default=None)
    if resume_dir:
        checkpoint = Path(resume_dir) / "checkpoint.jsonl"
        if checkpoint.exists():
            passed = {r.nodeid for r in _load_checkpoint(checkpoint) if r.outcome == "passed"}
            if passed:
                skip_resume = pytest.mark.skip(reason="already passed (--resume)")
                for item in items:
                    if item.nodeid in passed:
                        item.add_marker(skip_resume)


# ── Device profiles for responsive testing ────────────────────────────────
DEVICE_PROFILES: dict[str, dict] = {
    "desktop": {
        "width": 1920,
        "height": 1080,
        "deviceScaleFactor": 1,
        "mobile": False,
        "userAgent": "",
    },
    "mobile": {
        "width": 393,
        "height": 852,
        "deviceScaleFactor": 3,
        "mobile": True,
        "userAgent": (
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
            "Mobile/15E148 Safari/604.1"
        ),
    },
    "tablet": {
        "width": 820,
        "height": 1180,
        "deviceScaleFactor": 2,
        "mobile": True,
        "userAgent": (
            "Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
            "Mobile/15E148 Safari/604.1"
        ),
    },
}


@pytest.fixture(scope="session")
def device_profile(request: pytest.FixtureRequest) -> dict:
    """Return the active device profile dict (viewport, UA, scale, touch)."""
    name = request.config.getoption("--device")
    return {**DEVICE_PROFILES[name], "name": name}


@pytest.fixture(scope="session")
def base_url(request: pytest.FixtureRequest) -> str:
    """Return the base URL for the application under test.

    ``E2E_BASE_URL`` env var takes precedence over the ``--base-url`` option.
    """
    return os.environ.get("E2E_BASE_URL") or request.config.getoption("--base-url")


# ── Seed data (ADAPT) ─────────────────────────────────────────────────────
@pytest.fixture(scope="session", autouse=True)
def seed_data(base_url: str) -> dict:
    """Idempotent, session-scoped test data seeding — REPLACE THIS BODY.

    The spec requires seeds to be idempotent (check-before-create) and to use
    distinguishable, realistic values. Seed via your app's API or a fixture
    endpoint here and return a dict the browser fixture / tests can read. The
    placeholder returns an empty dict so the suite runs against pre-existing
    data; per-test data should use a unique suffix (see the example test).
    """
    return {}


# ── Browser (one per session) ─────────────────────────────────────────────
def _browser_options(browser_name: str, dev: dict) -> webdriver.ChromeOptions | webdriver.FirefoxOptions:
    """Headless options for *browser_name*, with UI animations off.

    The forced reduced-motion preference is the suite-wide animation switch
    spec/project/e2e-test-stability/ §G requires. ADAPT: if your component
    library ignores the preference, also switch its animations off in the app.
    """
    if browser_name == "firefox":
        options = webdriver.FirefoxOptions()
        options.add_argument("--headless")
        options.add_argument(f"--width={dev['width']}")
        options.add_argument(f"--height={dev['height']}")
        options.set_preference("ui.prefersReducedMotion", 1)
        return options
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--force-prefers-reduced-motion")
    options.add_argument(f"--window-size={dev['width']},{dev['height']}")
    return options


@pytest.fixture(scope="session")
def browser(request: pytest.FixtureRequest, seed_data: dict, device_profile: dict) -> webdriver.Remote:
    """Start one headless browser for the whole session (one per xdist worker).

    Tests share its cookies and storage, so a test that changes them (a logout,
    a stored preference) restores them itself. The conditions for a per-test
    browser instead are in the spec's reference profile. When
    ``SELENIUM_REMOTE_URL`` is set, connects to a Selenium Grid; otherwise
    starts a local browser. ``--device`` controls viewport and CDP emulation.
    """
    global _driver
    browser_name = request.config.getoption("--browser")
    remote_url = os.environ.get("SELENIUM_REMOTE_URL")
    dev = device_profile
    options = _browser_options(browser_name, dev)

    if remote_url:
        driver = webdriver.Remote(command_executor=remote_url, options=options)
        from selenium.webdriver.remote.file_detector import LocalFileDetector

        driver.file_detector = LocalFileDetector()
    elif browser_name == "firefox":
        gecko = shutil.which("geckodriver")
        if gecko:
            service = FirefoxService(gecko)
        elif GeckoDriverManager is not None:
            service = FirefoxService(GeckoDriverManager().install())
        else:
            service = FirefoxService()
        driver = webdriver.Firefox(service=service, options=options)
    else:
        options.add_argument("--remote-debugging-port=0")
        chromium = shutil.which("chromium-browser") or shutil.which("chromium")
        if chromium and not shutil.which("google-chrome"):
            options.binary_location = chromium
        chromedriver = shutil.which("chromedriver") or shutil.which("chromium.chromedriver")
        if chromedriver:
            service = ChromeService(chromedriver)
        elif ChromeDriverManager is not None:
            service = ChromeService(ChromeDriverManager().install())
        else:
            service = ChromeService()
        driver = webdriver.Chrome(service=service, options=options)

    # Device emulation via CDP (Chrome only; Firefox falls back to window size).
    if dev["name"] != "desktop":
        try:
            driver.execute_cdp_cmd(
                "Emulation.setDeviceMetricsOverride",
                {
                    "width": dev["width"],
                    "height": dev["height"],
                    "deviceScaleFactor": dev["deviceScaleFactor"],
                    "mobile": dev["mobile"],
                },
            )
            if dev["userAgent"]:
                driver.execute_cdp_cmd("Emulation.setUserAgentOverride", {"userAgent": dev["userAgent"]})
            driver.execute_cdp_cmd("Emulation.setTouchEmulationEnabled", {"enabled": True})
        except Exception:
            pass

    # Every wait is an explicit condition; a global implicit wait would make each
    # intentionally negative lookup block for its full timeout.
    driver.implicitly_wait(0)

    # ADAPT: if your app needs a logged-in session for most tests, navigate to
    # the origin and call your login helper here, once for the session:
    #   driver.get(base_url)  # add the base_url fixture to the parameters
    #   _login(driver, base_url)

    _driver = driver
    yield driver
    _driver = None
    driver.quit()


def _screenshot_dir(config: pytest.Config) -> Path:
    """The run's screenshot directory, created on first use and then reused."""
    path: Path | None = getattr(config, "_screenshot_dir", None)
    if path is None:
        run_dir: Path | None = getattr(config, "_protocol_output_dir", None)
        if run_dir is None:
            run_dir = Path("test-reports") / "e2e" / datetime.now(tz=timezone.utc).strftime("%Y%m%d_%H%M%S")
        path = run_dir / "screenshots"
        path.mkdir(parents=True, exist_ok=True)
        config._screenshot_dir = path  # type: ignore[attr-defined]
    return path


@pytest.fixture(scope="session")
def screenshot_dir(request: pytest.FixtureRequest) -> Path:
    """Return the screenshot directory, shared with the protocol plugin.

    Under ``--generate-protocol`` screenshots live next to the report in the
    same timestamped folder; otherwise a standalone directory is created.
    """
    return _screenshot_dir(request.config)


# Viewport first (width, height, scale), then scroll position and document size.
_LAYOUT_JS = (
    "const e = document.documentElement;"
    "return [window.innerWidth, window.innerHeight, window.devicePixelRatio,"
    " window.scrollX, window.scrollY, e.scrollWidth, e.scrollHeight];"
)


def _save_screenshot(driver: webdriver.Remote, filepath: Path) -> None:
    if not driver.save_screenshot(str(filepath)):
        raise RuntimeError(f"screenshot could not be written: {filepath}")


def _capture_viewport(driver: webdriver.Remote, filepath: Path, timeout: float = 5) -> None:
    """Save a screenshot and return only once the page is in its prior viewport and settled.

    Observation-neutral per spec/project/e2e-test-stability/ §C: it captures the
    current viewport, never the full page, because a ``captureBeyondViewport``
    capture stretches the layout viewport under the running test. For content
    below the fold, scroll to it in the page object and take another checkpoint.
    """
    before = driver.execute_script(_LAYOUT_JS)
    _save_screenshot(driver, filepath)
    last = before

    def settled(current_driver: webdriver.Remote) -> bool:
        nonlocal last
        previous, last = last, current_driver.execute_script(_LAYOUT_JS)
        return last == previous

    WebDriverWait(driver, timeout, poll_frequency=0.1).until(
        settled, f"layout still changing {timeout}s after the screenshot {filepath.name}"
    )
    if last[:3] != before[:3]:
        raise RuntimeError(f"viewport changed from {before[:3]} to {last[:3]} during the screenshot {filepath.name}")


def _take_screenshot(item: pytest.Item, name: str, description: str, is_failure: bool = False) -> Path:
    """Capture *name*.png in the current browser and record it on the test item.

    A failure screenshot skips the settle wait: no test step follows that the
    capture could disturb, and a page that never settles is worth seeing.
    """
    filepath = _screenshot_dir(item.config) / f"{name}.png"
    if is_failure:
        _save_screenshot(_driver, filepath)
    else:
        _capture_viewport(_driver, filepath)
    shots = getattr(item, "_protocol_screenshots", [])
    shots.append(
        ScreenshotEntry(
            filename=filepath.name,
            description=description or name.replace("_", " "),
            test_nodeid=item.nodeid,
            is_failure=is_failure,
        )
    )
    item._protocol_screenshots = shots  # type: ignore[attr-defined]
    return filepath


@pytest.fixture(autouse=True)
def screenshot(request: pytest.FixtureRequest, browser: webdriver.Remote):
    """Provide a callable ``screenshot(name, description)`` for checkpoints.

    Autouse so the browser runs before a test's own fixtures: a failure in one
    of them then gets its failure screenshot too. Usage::

        def test_loads(self, page, screenshot):
            page.open()
            screenshot("TC-001-001_page-loaded", "Page after initial load")
    """

    def _capture(name: str, description: str = "") -> Path:
        return _take_screenshot(request.node, name, description)

    return _capture


def _docstrings(item: pytest.Item) -> list[str]:
    """The docstrings of the test, its class, and its module, nearest first."""
    owners = (getattr(item, name, None) for name in ("obj", "cls", "module"))
    return [owner.__doc__ for owner in owners if owner is not None and owner.__doc__]


def _failure_screenshot(item: pytest.Item, report: pytest.TestReport, tc_ids: list[str]) -> None:
    """Capture the browser at the moment a phase failed; never masks the failure."""
    if _driver is None:  # the browser itself, or a fixture before it, failed
        return
    test_name = re.sub(r"[^\w.-]+", "-", item.name, flags=re.ASCII).strip("-")[:120]
    name = f"{'+'.join(tc_ids) or 'NO-TC-ID'}_{test_name}_state-at-{report.when}-failure"
    try:
        _take_screenshot(item, name, f"State when the {report.when} of {item.name} failed", is_failure=True)
    except Exception as exc:
        report.sections.append(("e2e failure screenshot", f"not captured: {exc}"))


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item) -> None:
    """Take the failure screenshot and attach the audit metadata to every phase report.

    The metadata is plain data on the report, so it also reaches the controller
    of a pytest-xdist run, where the protocol is written.
    """
    outcome = yield
    report = outcome.get_result()
    markers = [marker.name for marker in item.iter_markers()]
    test_doc = (getattr(getattr(item, "obj", None), "__doc__", None) or "").strip()
    tc_ids = _pp_mod.extract_tc_ids(markers, test_doc)
    if report.failed:
        _failure_screenshot(item, report, tc_ids)
    report.e2e = {
        # pytest-bdd's docstring is "<absolute feature path>: <scenario title>"; keep the title.
        "docstring": re.sub(r"^.*\.feature: ", "", test_doc.split("\n")[0]),
        "tc_ids": tc_ids,
        "requirements": _pp_mod.extract_requirements(markers, item.nodeid, _docstrings(item)),
        "screenshots": [asdict(s) for s in getattr(item, "_protocol_screenshots", [])],
    }


def _report_message(report: pytest.TestReport | pytest.CollectReport) -> str:
    """The skip reason, the xfail reason, or the error with its location; "" for a plain pass."""
    if hasattr(report, "wasxfail"):
        kind = "unexpectedly passed" if report.passed else "expected failure"
        return f"{kind}: {report.wasxfail or 'no reason given'}"
    if report.passed:
        return ""
    if report.skipped and isinstance(report.longrepr, (tuple, list)):
        return str(report.longrepr[2]).removeprefix("Skipped: ")
    crash = getattr(report.longrepr, "reprcrash", None)
    if crash is not None:
        return f"{crash.path}:{crash.lineno}: {crash.message}"
    return (report.longreprtext.strip().splitlines() or [""])[-1]  # an import error ends with its cause


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    """Record one result per test from all of its phases.

    A setup error and a skip by marker or fixture never reach the ``call``
    phase, and a teardown error follows it, so ``call`` alone isn't the result.
    """
    if _protocol_generator is None:
        return
    in_phase = report.when in ("setup", "call", "teardown")
    meta = getattr(report, "e2e", None)
    if meta is None and in_phase:  # a test outside this suite
        return
    result = _pending_results.setdefault(report.nodeid, TestResult(nodeid=report.nodeid, outcome="passed"))
    if meta is not None:
        result.docstring = meta["docstring"]
        result.tc_ids = meta["tc_ids"]
        result.requirements = meta["requirements"]
        result.screenshots = [ScreenshotEntry(**s) for s in meta["screenshots"]]
    if report.when != "teardown":
        result.duration = report.duration
    if report.failed:
        result.escalate("error" if report.when in ("setup", "teardown") else "failed")
    elif report.skipped:
        result.escalate("skipped")
    result.message = "\n".join(m for m in (result.message, _report_message(report)) if m)
    if report.when in ("setup", "call"):
        return
    # The teardown ends a test; a report of no phase is xdist's for a crashed worker.
    del _pending_results[report.nodeid]
    if result.outcome == "skipped" and result.nodeid in _resumed_passed:
        return  # skipped only because the resumed run already holds its pass
    _protocol_generator.add_result(result)
    _write_checkpoint(result)


def pytest_collectreport(report: pytest.CollectReport) -> None:
    """Record a module that failed to import or skipped itself, so it can't go missing."""
    if _protocol_generator is None or report.passed:
        return
    outcome = "error" if report.failed else "skipped"
    _protocol_generator.add_result(
        TestResult(
            nodeid=report.nodeid,
            outcome=outcome,
            message=_report_message(report),
            requirements=_pp_mod.extract_requirements([], report.nodeid, []),
        )
    )


def _write_checkpoint(result: TestResult) -> None:
    """Append one result to the JSONL checkpoint so partial runs survive interrupts."""
    import json

    if _protocol_output_dir is None:
        return
    checkpoint = _protocol_output_dir / "checkpoint.jsonl"
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "nodeid": result.nodeid,
        "outcome": result.outcome,
        "duration": result.duration,
        "message": result.message[:500] if result.message else "",
        "docstring": result.docstring,
        "tc_ids": result.tc_ids,
        "requirements": result.requirements,
        "screenshots": [asdict(s) for s in result.screenshots],
    }
    with checkpoint.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _load_checkpoint(checkpoint_path: Path) -> list[TestResult]:
    """Load results from a JSONL checkpoint file."""
    import json

    results: list[TestResult] = []
    if not checkpoint_path.exists():
        return results
    for line in checkpoint_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        entry = json.loads(line)
        results.append(
            TestResult(
                nodeid=entry["nodeid"],
                outcome=entry["outcome"],
                duration=entry.get("duration", 0.0),
                message=entry.get("message", ""),
                docstring=entry.get("docstring", ""),
                tc_ids=entry.get("tc_ids", []),
                requirements=entry.get("requirements", []),
                screenshots=[
                    ScreenshotEntry(
                        filename=s["filename"],
                        description=s["description"],
                        test_nodeid=entry["nodeid"],
                        is_failure=s.get("is_failure", False),
                    )
                    for s in entry.get("screenshots", [])
                ],
            )
        )
    return results


def _generate_protocol_safe() -> None:
    """Generate the protocol from whatever results exist — safe on interrupt."""
    if _protocol_generator is not None and _protocol_output_dir is not None:
        try:
            path = _protocol_generator.generate(_protocol_output_dir)
            print(f"\nTest protocol written: {path}")
        except Exception as exc:
            print(f"\nWarning: protocol generation failed: {exc}")


def pytest_sessionstart(session: pytest.Session) -> None:
    """Initialise the protocol generator when --generate-protocol is active."""
    import atexit

    global _protocol_generator, _protocol_output_dir
    if not session.config.getoption("--generate-protocol", default=False):
        return
    workerinput = getattr(session.config, "workerinput", None)
    if workerinput is not None:
        # pytest-xdist worker: take screenshots into the controller's run directory
        # and leave recording to the controller, which receives every report.
        session.config._protocol_output_dir = Path(workerinput["e2e_output_dir"])  # type: ignore[attr-defined]
        return
    os.environ["E2E_BROWSER"] = session.config.getoption("--browser")
    os.environ["E2E_DEVICE"] = session.config.getoption("--device")

    resume_dir = session.config.getoption("--resume", default=None)
    if resume_dir:
        resume_path = Path(resume_dir)
        _protocol_output_dir = resume_path
        _protocol_generator = ProtocolGenerator()
        checkpoint = resume_path / "checkpoint.jsonl"
        if checkpoint.exists():
            loaded = _load_checkpoint(checkpoint)
            for result in loaded:
                _protocol_generator.add_result(result)
            _resumed_passed.update(r.nodeid for r in loaded if r.outcome == "passed")
            _protocol_generator.start_time = datetime.now(tz=timezone.utc)
            print(f"\nResumed with {len(loaded)} results from {checkpoint}")
    else:
        timestamp = datetime.now(tz=timezone.utc).strftime("%Y%m%d_%H%M%S")
        _protocol_output_dir = Path("test-reports") / "e2e" / timestamp
        _protocol_generator = ProtocolGenerator()
        _protocol_generator.start_time = datetime.now(tz=timezone.utc)

    session.config._protocol_output_dir = _protocol_output_dir  # type: ignore[attr-defined]
    atexit.register(_generate_protocol_safe)  # safety net on unclean exit


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node) -> None:
    """pytest-xdist: tell each worker the controller's run directory."""
    if _protocol_output_dir is not None:
        node.workerinput["e2e_output_dir"] = str(_protocol_output_dir.resolve())


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Write the test protocol at the end of the session."""
    _generate_protocol_safe()
