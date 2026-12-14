"""Class guard: a lock's pins agree with the constraint locks its header names (#904).

Guard origin (spec/project/defect-class-guards/ G5): #904.
``requirements-sbom.lock.txt`` is compiled with ``--constraint=`` pointing at the
three project locks and installed together with them in one ``--require-hashes``
call (the license-drift job in ``.github/workflows/audit-gates.yml`` and the
``license:sbom`` task in ``Taskfile.yml``). Renovate's ``pip-compile`` manager
uses ``--constraint=`` files only for ordering; it links locks for recompilation
solely through ``-r`` requirement files. A Renovate bump of a package shared by
both trees therefore recompiles the constraint lock but not the constrained one,
the package ends up with two different pins, and the combined hashed install
fails. The audit-gates jobs aren't required checks, so such a PR could merge;
the required ``test`` check runs this guard.

Selector (G6). Every ``*.lock.txt`` the repository tracks (the same
``git ls-files`` selector as ``test_lock_file_header_guard.py``) whose header
command carries ``--constraint=<file>`` (or uv's ``--constraints=<file>``)
options. Constraint paths resolve from the repository root, which that guard's
rule 4 makes the header's working directory.

Predicate (G3). A selected lock is a class member when a named constraint file
is missing or unreadable as a lock, or when a package (PEP 503-normalised name)
pinned in both the lock and a constraint lock differs in version or in its set
of ``--hash=sha256:`` values. The message names the package, both pins, and the
header command to re-run.

Not covered: ``-r`` requirement files and ``--override=`` files; environment
markers (a name pinned twice under different markers in one lock is reported as
an ambiguity, not resolved); whether the pins are what the command would
produce today.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

from tests.test_lock_file_header_guard import CONSTRAINT_LINE, ROOT, lock_files

CONSTRAINT_OPTIONS = ("--constraint", "--constraints")
REQUIREMENT = re.compile(
    r"^(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]*\])?==(?P<version>[^\s;\\]+)"
)
HASH = re.compile(r"--hash=sha256:(?P<digest>[0-9a-fA-F]+)")

Pins = dict[str, tuple[str, frozenset[str]]]


def normalise(name: str) -> str:
    """PEP 503: lowercase, runs of ``-``, ``_`` and ``.`` collapse to ``-``."""
    return re.sub(r"[-_.]+", "-", name).lower()


def parse_lock(text: str) -> tuple[Pins, list[str]]:
    """Map each pinned package to (version, hash set); second item lists ambiguities.

    A requirement line ``name==version \\`` opens an entry; ``--hash=sha256:`` tokens
    on it and on the following continuation lines belong to it, until the next
    requirement line. Comment lines (``# via ...``) and blank lines are skipped.
    """
    entries: list[tuple[str, str, set[str]]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = REQUIREMENT.match(line)
        if match:
            entries.append((normalise(match["name"]), match["version"], set()))
        if entries:
            entries[-1][2].update(m["digest"].lower() for m in HASH.finditer(line))
    pins: Pins = {}
    ambiguous: list[str] = []
    for name, version, hashes in entries:
        pin = (version, frozenset(hashes))
        if name in pins and pins[name] != pin:
            ambiguous.append(name)
        pins.setdefault(name, pin)
    return pins, ambiguous


def header_command(lock_text: str) -> str | None:
    """The header command line Renovate would re-run, or None without a header."""
    match = CONSTRAINT_LINE.match(lock_text)
    if match is None or not match["command"]:
        return None
    return match["command"] + (match["arguments"] or "")


def constraint_paths(command: str) -> list[str]:
    """Every ``--constraint=``/``--constraints=`` value in `command`, in order."""
    out = []
    for arg in shlex.split(command):
        name, has_value, value = arg.partition("=")
        if has_value and name in CONSTRAINT_OPTIONS:
            out.append(value)
    return out


def _show(pin: tuple[str, frozenset[str]]) -> str:
    version, hashes = pin
    shown = ", ".join(sorted(h[:12] for h in hashes)) or "no hashes"
    return f"=={version} [{shown}]"


def pin_divergences(
    lock_rel: str,
    lock_pins: Pins,
    constraint_rel: str,
    constraint_pins: Pins,
    command: str,
) -> list[str]:
    """One message per package both locks pin with a different version or hash set."""
    problems = []
    for name in sorted(lock_pins.keys() & constraint_pins.keys()):
        ours, theirs = lock_pins[name], constraint_pins[name]
        if ours != theirs:
            problems.append(
                f"{lock_rel}: {name}{_show(ours)} diverges from {constraint_rel}: "
                f"{name}{_show(theirs)}; re-run the lock's header command: {command}"
            )
    return problems


def constraint_problems(root: Path, use_git: bool = True) -> list[str]:
    """Every divergence between a selected lock and the constraint locks it names."""
    problems: list[str] = []
    for lock in lock_files(root, use_git):
        rel = lock.relative_to(root).as_posix()
        text = lock.read_text(encoding="utf-8")
        command = header_command(text)
        if command is None:
            continue  # test_lock_file_header_guard.py reports a missing header
        constraints = constraint_paths(command)
        if not constraints:
            continue
        lock_pins, ambiguous = parse_lock(text)
        problems += [
            f"{rel}: {name} is pinned twice with different values" for name in ambiguous
        ]
        for constraint_rel in constraints:
            constraint = root / constraint_rel
            if not constraint.is_file():
                problems.append(
                    f"{rel}: constraint file {constraint_rel} named in the header doesn't exist"
                )
                continue
            constraint_pins, constraint_ambiguous = parse_lock(
                constraint.read_text(encoding="utf-8")
            )
            # parse_lock keeps only the first of two differing pins; comparing
            # against it alone would pass a divergence on the second silently.
            problems += [
                f"{rel}: constraint file {constraint_rel} pins {name} twice with "
                "different values, so it can't be compared"
                for name in constraint_ambiguous
            ]
            if not constraint_pins:
                problems.append(
                    f"{rel}: constraint file {constraint_rel} pins no package"
                )
                continue
            problems += pin_divergences(
                rel, lock_pins, constraint_rel, constraint_pins, command
            )
    return problems


def test_every_lock_agrees_with_its_constraint_locks():
    problems = constraint_problems(ROOT)
    assert problems == [], (
        "lock files whose pins diverge from the constraint locks their header names "
        "(the combined --require-hashes install would fail):\n" + "\n".join(problems)
    )


def test_selector_reaches_a_lock_with_constraints():
    """G6 positive control: the repository's sbom lock is selected and names constraints."""
    text = (ROOT / "requirements-sbom.lock.txt").read_text(encoding="utf-8")
    command = header_command(text)
    assert command is not None
    assert "requirements-dev.lock.txt" in constraint_paths(command)
    pins, ambiguous = parse_lock(text)
    assert pins and not ambiguous
    assert all(hashes for _, hashes in pins.values())


# --- the predicate, on synthetic lock files ------------------------------------

H1, H2, H3 = "a" * 64, "b" * 64, "c" * 64


def _lock(header: str, body: str) -> str:
    return f"# This file was autogenerated by uv via the following command:\n#    {header}\n{body}"


def _entry(name: str, version: str, *hashes: str) -> str:
    lines = [f"{name}=={version} \\"]
    lines += [f"    --hash=sha256:{h} \\" for h in hashes[:-1]]
    lines.append(f"    --hash=sha256:{hashes[-1]}")
    return "\n".join(lines) + "\n    # via -r reqs.txt\n"


def _write_pair(tmp_path: Path, shared_in_constraint: str) -> list[str]:
    command = "uv pip compile tools.txt --output-file=tools.lock.txt --generate-hashes --constraint=base.lock.txt"
    (tmp_path / "base.lock.txt").write_text(
        _lock(
            "uv pip compile base.txt --output-file=base.lock.txt --generate-hashes",
            shared_in_constraint,
        ),
        encoding="utf-8",
    )
    (tmp_path / "tools.lock.txt").write_text(
        _lock(
            command,
            _entry("Json_Schema", "4.0", H1, H2) + _entry("only-here", "1.0", H3),
        ),
        encoding="utf-8",
    )
    return constraint_problems(tmp_path, use_git=False)


def test_guard_reports_a_divergent_version(tmp_path):
    problems = _write_pair(tmp_path, _entry("json.schema", "4.1", H1, H2))
    assert len(problems) == 1
    assert "json-schema==4.0" in problems[0] and "json-schema==4.1" in problems[0]
    assert "re-run the lock's header command: uv pip compile tools.txt" in problems[0]


def test_guard_reports_a_divergent_hash_set(tmp_path):
    problems = _write_pair(tmp_path, _entry("json-schema", "4.0", H1, H3))
    assert len(problems) == 1 and "json-schema" in problems[0]


def test_guard_passes_a_consistent_pair(tmp_path):
    assert (
        _write_pair(
            tmp_path, _entry("JSON-schema", "4.0", H2, H1) + _entry("other", "2.0", H3)
        )
        == []
    )


def test_guard_reports_a_constraint_lock_with_a_double_pin(tmp_path):
    """The first pin matches; the second, differing one must not pass silently."""
    problems = _write_pair(
        tmp_path,
        _entry("json-schema", "4.0", H1, H2) + _entry("json-schema", "4.1", H3),
    )
    assert problems == [
        "tools.lock.txt: constraint file base.lock.txt pins json-schema twice "
        "with different values, so it can't be compared"
    ]


def test_guard_reports_a_missing_constraint_file(tmp_path):
    _write_pair(tmp_path, _entry("json-schema", "4.0", H1, H2))
    (tmp_path / "base.lock.txt").unlink()
    problems = constraint_problems(tmp_path, use_git=False)
    assert problems == [
        "tools.lock.txt: constraint file base.lock.txt named in the header doesn't exist"
    ]


def test_pin_divergences_compares_directly():
    ours = {"pkg": ("1.0", frozenset({H1}))}
    assert (
        pin_divergences(
            "a.lock.txt", ours, "b.lock.txt", {"pkg": ("1.0", frozenset({H1}))}, "cmd"
        )
        == []
    )
    reported = pin_divergences(
        "a.lock.txt", ours, "b.lock.txt", {"pkg": ("2.0", frozenset({H1}))}, "cmd"
    )
    assert (
        len(reported) == 1 and "pkg==1.0" in reported[0] and "pkg==2.0" in reported[0]
    )


def test_parse_lock_normalises_names_and_collects_continuation_hashes():
    pins, ambiguous = parse_lock(_lock("x", _entry("Foo__Bar.baz", "1.2", H1, H2)))
    assert pins == {"foo-bar-baz": ("1.2", frozenset({H1, H2}))}
    assert ambiguous == []
