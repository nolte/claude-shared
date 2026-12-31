"""E2E tests for REQ-001 — Example item list and creation.

Spec-TC mapping (test TC -> spec/cases/<...>):
  TC-001-001  ->  TC-001-001  Item list page loads
  TC-001-002  ->  TC-001-002  Item list shows an existing item
  TC-001-003  ->  TC-001-003  Creating an item adds it to the list

A worked example demonstrating the spec's disciplines: every interaction goes
through a page object, every wait is condition-based, every test carries a
marker and a TC-ID docstring, screenshots are captured at checkpoints, each test
looks only for the uniquely named item it created itself, and assertions carry
the TC-ID and the observed value. Replace REQ-001 (here and in the file name),
the routes, and the hooks with your real feature.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Callable
from urllib.request import Request, urlopen

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from .pages import ExampleListPage


@pytest.fixture
def items(browser: WebDriver, base_url: str) -> ExampleListPage:
    return ExampleListPage(browser, base_url)


@pytest.fixture
def existing_item(base_url: str) -> str:
    """Create an item through the app's API and return its unique name — ADAPT.

    A precondition comes from the API, not from a click-through of the UI. An
    HTTP error propagates, so a failed creation is a loud setup error.
    """
    name = f"example-{uuid.uuid4().hex}"
    request = Request(
        f"{base_url}/api/items",
        data=json.dumps({"name": name}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=10):
        return name


class TestExampleList:
    """Example item list display and creation (Spec: TC-001-001..003)."""

    @pytest.mark.smoke
    def test_list_loads(self, items: ExampleListPage, screenshot: Callable[..., Path]) -> None:
        """TC-001-001: Item list page loads and shows its title.

        Spec: TC-001-001 -- Open the item list as an authenticated user.
        """
        items.open()
        screenshot("TC-001-001_items-loaded", "Item list page after initial load")

        title = items.get_page_title()
        assert title.strip(), f"TC-001-001 FAIL: Expected a non-empty page title, got {title!r}"

    @pytest.mark.smoke
    @pytest.mark.core_crud
    def test_list_shows_existing_item(
        self, items: ExampleListPage, existing_item: str, screenshot: Callable[..., Path]
    ) -> None:
        """TC-001-002: The item list shows an existing item.

        Spec: TC-001-002 -- Existing items are listed.
        """
        items.open()
        listed = items.has_item(existing_item)
        screenshot("TC-001-002_items-listed", f"Item list with the item {existing_item}")

        assert listed, f"TC-001-002 FAIL: Expected a row for {existing_item!r}, got rows {items.get_item_names()}"

    @pytest.mark.core_crud
    def test_create_adds_item(self, items: ExampleListPage, screenshot: Callable[..., Path]) -> None:
        """TC-001-003: Creating an item adds it to the list.

        Spec: TC-001-003 -- Create an item and see it in the list.
        """
        name = f"example-{uuid.uuid4().hex}"
        items.open()
        screenshot("TC-001-003_items-loaded", "Item list before the create")
        items.click_create()
        items.fill_name(name)
        screenshot("TC-001-003_form-filled", f"Create form filled with the name {name}")
        items.submit()

        items.open()  # full reload: only a persisted item is listed again
        listed = items.has_item(name)
        screenshot("TC-001-003_item-created", f"Item list after creating {name}")
        assert listed, f"TC-001-003 FAIL: Expected a row for {name!r}, got rows {items.get_item_names()}"
