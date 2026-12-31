"""Example page object for a list/CRUD page.

A worked example of the page-object pattern the spec requires: locators grouped
and data-testid-first, an ``open()`` that waits for page content, page state and
interactions exposed as named methods. Copy this shape for your real pages and
replace the ``/items`` route and the test hooks with your app's. Rows are
addressed by business key (here the item's unique name), never by position, and
each hook sits on the element that receives the interaction
(spec/frontend/testability-identifiers/).
"""

from __future__ import annotations

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from .base_page import DEFAULT_TIMEOUT, BasePage


class ExampleListPage(BasePage):
    """Interact with a list page (``/items``)."""

    PATH = "/items"

    # ── Page markers ──
    PAGE = (By.CSS_SELECTOR, "[data-testid='items-page']")
    # ── Locators (grouped by function) ──
    ROW_PREFIX = "item-row-"  # followed by the item's business key
    CREATE_BUTTON = (By.CSS_SELECTOR, "[data-testid='item-create-button']")
    NAME_INPUT = (By.CSS_SELECTOR, "[data-testid='form-field-name']")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "[data-testid='item-form-submit']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def open(self) -> "ExampleListPage":
        """Navigate to the page and wait for its content to load."""
        self.navigate(self.PATH)
        self.wait_for_element(self.PAGE)
        self.wait_for_loading_complete()
        return self

    # ── Page state ──
    def has_item(self, name: str, timeout: int = DEFAULT_TIMEOUT) -> bool:
        """Whether the row of item *name* is visible, waiting up to *timeout* for it."""
        try:
            self.wait_for_element_visible((By.CSS_SELECTOR, f"[data-testid='{self.ROW_PREFIX}{name}']"), timeout)
        except TimeoutException:
            return False
        return True

    def get_item_names(self) -> list[str]:
        """The names of all listed items, for a failure message."""
        rows = self.driver.find_elements(By.CSS_SELECTOR, f"[data-testid^='{self.ROW_PREFIX}']")
        return [row.get_attribute("data-testid").removeprefix(self.ROW_PREFIX) for row in rows]

    # ── Interactions ──
    def click_create(self) -> None:
        """Open the create form and wait until it's shown."""
        self.scroll_and_click(self.wait_for_element_clickable(self.CREATE_BUTTON))
        self.wait_for_element_visible(self.NAME_INPUT)

    def fill_name(self, value: str) -> None:
        self.clear_and_fill(self.wait_for_element_visible(self.NAME_INPUT), value)

    def submit(self) -> None:
        """Submit the form and wait until it closes, which the app does once the save succeeded."""
        self.scroll_and_click(self.wait_for_element_clickable(self.SUBMIT_BUTTON))
        self.wait_for_element_hidden(self.NAME_INPUT)
        self.wait_for_loading_complete()
