#!/usr/bin/env python3
"""Advisory: list test functions that can never fail because they check nothing.

This is the "no assertion present" shape of T8 in spec/project/test-falsifiability/
§"Mechanical detection", the check that spec asks a repository to adopt first.

A test counts as checking something when it, or a function of the same file that
it calls, contains an `assert` or calls a checker: `pytest.raises`,
`pytest.warns`, `pytest.fail`, or a name that starts with `assert`. A smoke test
that only has to finish says "smoke test" in its docstring.

Not covered: an assertion that never runs (after an early return, in an empty
loop), an assertion that can't fail, and a checking helper from another module
whose name doesn't start with `assert`.

The check reports and exits 0. The spec keeps it advisory until its precision on
this repository is measured; `--strict` exits 1 on a finding.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKERS = {"raises", "warns", "fail", "deprecated_call"}
FunctionNode = (ast.FunctionDef, ast.AsyncFunctionDef)


def _called_names(node: ast.AST) -> set[str]:
    """Bare names of every call below `node`: `f()` and `x.f()` both give `f`."""
    names = set()
    for call in ast.walk(node):
        if isinstance(call, ast.Call):
            if isinstance(call.func, ast.Name):
                names.add(call.func.id)
            elif isinstance(call.func, ast.Attribute):
                names.add(call.func.attr)
    return names


def _checks_directly(node: ast.AST) -> bool:
    if any(isinstance(n, ast.Assert) for n in ast.walk(node)):
        return True
    return any(name in CHECKERS or name.lstrip("_").startswith("assert") for name in _called_names(node))


def assertion_free_tests(source: str | bytes) -> list[tuple[int, str]]:
    """(line, name) of each test function in `source` that checks nothing."""
    functions = [n for n in ast.walk(ast.parse(source)) if isinstance(n, FunctionNode)]
    checking = {f.name for f in functions if _checks_directly(f)}
    # A helper that calls a checking helper checks too: repeat until nothing is added.
    while added := {f.name for f in functions if f.name not in checking and _called_names(f) & checking}:
        checking |= added
    return sorted(
        (f.lineno, f.name)
        for f in functions
        if f.name.startswith("test")
        and f.name not in checking
        and "smoke test" not in (ast.get_docstring(f) or "").lower()
    )


def main(argv: list[str]) -> int:
    files = sorted((ROOT / "tests").rglob("test_*.py"))
    if not files:
        print("no test files found under tests/", file=sys.stderr)
        return 1
    findings = [
        f"{path.relative_to(ROOT)}:{line}: {name} checks nothing"
        for path in files
        for line, name in assertion_free_tests(path.read_bytes())
    ]
    for finding in findings:
        print(finding)
    print(f"assertion-free tests: {len(findings)} in {len(files)} files (advisory)")
    return 1 if findings and "--strict" in argv else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
