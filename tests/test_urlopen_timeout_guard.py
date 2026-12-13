"""Class guard: every shipped ``urlopen`` call passes an explicit ``timeout=`` (#883, SEC-004).

Guard origin: the 2026-Q4 code-security audit found ``image_generate._request``
calling ``urllib.request.urlopen(req)`` without a timeout, so a black-holed or
stalled provider connection hung the tool forever. The class is "a shipped script
opens a URL with urllib's unbounded default socket timeout".

Selector. Every tracked ``*.py`` under ``plugins/``, ``skills/`` and ``scripts/``,
derived from ``git -C ROOT ls-files -z -- <PATHSPECS>`` (a pathspec's ``*`` also
matches ``/``), so a new file joins by being committed, not by being named.

Predicate. A *site* is a call whose callee is the bare name ``urlopen`` or any
attribute ``<x>.urlopen`` (``urllib.request.urlopen``, an aliased module, a
``from urllib.request import urlopen`` binding). A site is *bounded* only when it
passes ``timeout=`` as a keyword. A positional timeout (``urlopen(url, None, 30)``)
and a ``**kwargs`` splat are not accepted: neither is visible at the call site, and
the keyword form costs nothing.

Boundary. The class is ``urlopen`` only: an ``OpenerDirector.open(...)`` call on a
``build_opener`` result (``scripts/check_links.py``) or an ``http.client`` connection
is not a site, and the guard checks that a timeout is passed, not its value.
"""
from __future__ import annotations

import ast
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATHSPECS = ("plugins/*.py", "skills/*.py", "scripts/*.py")
# The known site that motivated the guard; it must be seen, or the scan is vacuous.
KNOWN_SITE = "plugins/nolte-media/skills/image-generate/scripts/image_generate.py"


def tracked_python_files() -> list[str]:
    listed = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", *PATHSPECS],
        capture_output=True,
        check=True,
        timeout=60,
    )
    return sorted(p for p in listed.stdout.decode("utf-8").split("\0") if p)


def _is_urlopen(func: ast.expr) -> bool:
    if isinstance(func, ast.Name):
        return func.id == "urlopen"
    return isinstance(func, ast.Attribute) and func.attr == "urlopen"


def urlopen_sites(source: str, filename: str = "<snippet>") -> list[tuple[int, bool]]:
    """Return ``(line, has_timeout_keyword)`` for every ``urlopen`` call in ``source``."""
    tree = ast.parse(source, filename=filename)
    return [
        (node.lineno, any(k.arg == "timeout" for k in node.keywords))
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and _is_urlopen(node.func)
    ]


def unbounded_sites(source: str, filename: str = "<snippet>") -> list[int]:
    return [line for line, bounded in urlopen_sites(source, filename) if not bounded]


def test_every_shipped_urlopen_call_passes_a_timeout_keyword():
    files = tracked_python_files()
    assert len(files) > 0
    assert KNOWN_SITE in files

    offenders: list[str] = []
    sites_seen = 0
    for rel in files:
        source = (ROOT / rel).read_bytes().decode("utf-8")
        sites = urlopen_sites(source, rel)
        sites_seen += len(sites)
        offenders += [f"{rel}:{line}" for line, bounded in sites if not bounded]

    assert sites_seen >= 1, "the scan found no urlopen call at all; the selector is broken"
    assert offenders == [], (
        "urlopen called without an explicit timeout= keyword (unbounded socket wait):\n  "
        + "\n  ".join(offenders)
    )


def test_known_site_is_detected_and_bounded():
    source = (ROOT / KNOWN_SITE).read_text(encoding="utf-8")
    sites = urlopen_sites(source, KNOWN_SITE)
    assert sites, "the guard no longer sees the urlopen call in image_generate.py"
    assert all(bounded for _, bounded in sites)


# --------------------------------------------------------------------------- #
# Positive controls: the predicate flags what it must and passes what it must
# --------------------------------------------------------------------------- #
def test_planted_attribute_call_without_timeout_is_flagged():
    assert unbounded_sites("import urllib.request\nurllib.request.urlopen(req)\n") == [2]


def test_planted_bare_name_call_without_timeout_is_flagged():
    assert unbounded_sites("from urllib.request import urlopen\nwith urlopen(req) as r:\n    pass\n") == [2]


def test_positional_timeout_and_kwargs_splat_are_flagged():
    assert unbounded_sites("urlopen(url, None, 30)\nu.urlopen(url, **kw)\n") == [1, 2]


def test_planted_call_with_timeout_is_not_flagged():
    snippet = (
        "import urllib.request as ur\n"
        "ur.urlopen(req, timeout=30)\n"
        "urlopen(req, timeout=TIMEOUT)\n"
    )
    assert urlopen_sites(snippet) == [(2, True), (3, True)]
    assert unbounded_sites(snippet) == []
