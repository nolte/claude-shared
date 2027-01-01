"""scripts/check_assertion_free_tests.py finds the test that checks nothing."""

from __future__ import annotations

import pytest

from scripts.check_assertion_free_tests import assertion_free_tests


@pytest.mark.parametrize(
    "body",
    [
        "def test_x():\n    run()\n",
        "async def test_x():\n    await run()\n",
        "class TestY:\n    def test_x(self):\n        self.run()\n",
        "def test_x():\n    def boom():\n        raise ValueError\n    run(boom)\n",
        "def helper():\n    run()\ndef test_x():\n    helper()\n",
    ],
)
def test_a_test_without_a_check_is_reported(body: str) -> None:
    assert [name for _, name in assertion_free_tests(body)] == ["test_x"]


@pytest.mark.parametrize(
    "body",
    [
        "def test_x():\n    assert run()\n",
        "def test_x():\n    with pytest.raises(ValueError):\n        run()\n",
        "def test_x():\n    mock.assert_called_once()\n",
        "def test_x():\n    _assert_same(1, 2)\n",
        "def inner():\n    assert run()\ndef outer():\n    inner()\ndef test_x():\n    outer()\n",
        'def test_x():\n    """Smoke test: it only has to finish."""\n    run()\n',
        "def helper():\n    run()\n",
    ],
)
def test_a_check_a_declared_smoke_test_and_a_helper_are_not(body: str) -> None:
    assert assertion_free_tests(body) == []
