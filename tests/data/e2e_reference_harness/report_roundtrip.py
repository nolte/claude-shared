"""Send every test report through serialisation, as pytest-xdist does (``-p report_roundtrip``).

pytest-xdist isn't installed here. This uses the pytest hooks it uses, with JSON in
place of execnet, so only plain data attached to a report reaches the harness.
"""

import json

import pytest

_config = None


def pytest_configure(config):
    global _config
    _config = config


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_logreport(report):
    data = _config.hook.pytest_report_to_serializable(config=_config, report=report)
    received = _config.hook.pytest_report_from_serializable(config=_config, data=json.loads(json.dumps(data)))
    vars(report).clear()
    vars(report).update(vars(received))
