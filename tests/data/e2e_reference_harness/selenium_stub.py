"""Stand-in for Selenium, loaded with ``pytest -p selenium_stub`` (see test_e2e_reference_harness.py).

The repository's venv has no Selenium and CI no browser, so this registers just the
names the E2E reference templates import. The waits and conditions follow Selenium's
documented contract: ``until`` polls until a truthy value and raises
``TimeoutException`` otherwise; an invisible or absent element counts as invisible.
A driver shows the elements a test puts into ``driver.elements`` (CSS selector ->
``Element``) and logs what the harness does to ``$SELENIUM_STUB_LOG``.
"""

import os
import sys
import time
from pathlib import Path
from types import ModuleType


def _log(event: str) -> None:
    with open(os.environ["SELENIUM_STUB_LOG"], "a", encoding="utf-8") as log:
        log.write(event + "\n")


class TimeoutException(Exception):
    pass


class _Options:
    def __init__(self):
        self.arguments, self.preferences = [], {}

    def add_argument(self, argument):
        self.arguments.append(argument)

    def set_preference(self, name, value):
        self.preferences[name] = value


class Element:
    def __init__(self, displayed=True, on_click=None):
        self.displayed, self.on_click, self.keys = displayed, on_click, []

    def is_displayed(self):
        return self.displayed

    def is_enabled(self):
        return True

    def click(self):
        if self.on_click:
            self.on_click()

    def send_keys(self, keys):
        self.keys.append(keys)


class Driver:
    def __init__(self, service=None, options=None):
        self.elements, self.visited, self.current_url = {}, [], ""
        # innerWidth, innerHeight, devicePixelRatio, scrollX, scrollY, scrollWidth, scrollHeight
        self.layout, self.layout_after_screenshot = [1920, 1080, 1, 0, 0, 1920, 1080], None
        _log(f"start {' '.join(options.arguments)} {options.preferences}")

    def implicitly_wait(self, seconds):
        _log(f"implicitly_wait {seconds}")

    def execute_script(self, script, *args):
        return list(self.layout) if "innerWidth" in script else None

    def save_screenshot(self, path):
        Path(path).write_bytes(b"png")
        self.layout = self.layout_after_screenshot or self.layout
        return True

    def get(self, url):
        self.visited.append(url)
        self.current_url = url

    def find_elements(self, by, selector):
        return [self.elements[selector]] if selector in self.elements else []

    def find_element(self, by, selector):
        return self.elements[selector]

    def quit(self):
        _log("quit")


class WebDriverWait:
    def __init__(self, driver, timeout, poll_frequency=0.01, ignored_exceptions=()):
        self.driver, self.timeout, self.poll, self.ignored = driver, timeout, poll_frequency, tuple(ignored_exceptions)

    def until(self, method, message=""):
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                value = method(self.driver)
            except self.ignored:
                value = False
            if value:
                return value
            if time.monotonic() >= deadline:
                raise TimeoutException(message)
            time.sleep(self.poll)


def _visible(locator):
    return lambda driver: next((e for e in driver.find_elements(*locator)[:1] if e.is_displayed()), False)


def _module(name, **names):
    module = sys.modules[name] = ModuleType(name)
    module.__path__ = []
    vars(module).update(names)
    parent, _, child = name.rpartition(".")
    if parent:
        setattr(sys.modules[parent], child, module)


_module("selenium")
_module(
    "selenium.webdriver",
    Chrome=Driver,
    Firefox=Driver,
    Remote=Driver,
    ChromeOptions=_Options,
    FirefoxOptions=_Options,
)
for _name in ("chrome", "firefox", "common", "remote", "support"):
    _module(f"selenium.webdriver.{_name}")
for _name in ("chrome", "firefox"):
    _module(f"selenium.webdriver.{_name}.service", Service=lambda *args: None)
_module("selenium.webdriver.common.by", By=type("By", (), {"CSS_SELECTOR": "css selector", "TAG_NAME": "tag name"}))
_module("selenium.webdriver.common.keys", Keys=type("Keys", (), {"ESCAPE": "<esc>", "CONTROL": "<ctrl>"}))
_module("selenium.webdriver.remote.webdriver", WebDriver=Driver)
_module("selenium.webdriver.remote.webelement", WebElement=Element)
_module("selenium.webdriver.support.ui", WebDriverWait=WebDriverWait)
_module(
    "selenium.webdriver.support.expected_conditions",
    presence_of_element_located=lambda locator: lambda driver: (driver.find_elements(*locator) or [False])[0],
    visibility_of_element_located=_visible,
    element_to_be_clickable=_visible,
    invisibility_of_element_located=lambda locator: lambda driver: not _visible(locator)(driver),
    url_contains=lambda fragment: lambda driver: fragment in driver.current_url,
    any_of=lambda *conditions: lambda driver: any(condition(driver) for condition in conditions),
)
_module("selenium.common")
_module(
    "selenium.common.exceptions",
    TimeoutException=TimeoutException,
    **{
        name: type(name, (Exception,), {})
        for name in (
            "ElementClickInterceptedException",
            "ElementNotInteractableException",
            "StaleElementReferenceException",
        )
    },
)
