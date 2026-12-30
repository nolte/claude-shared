"""Class guard: a parsed YAML/JSON value is shape-checked before it is used (#816).

Guard origin (spec/project/defect-class-guards/ G5): #816, whose class is
"parsed YAML/JSON used without a shape check", which ends in an
AttributeError/TypeError traceback or a silent default instead of a message
that names the file.

Selector (G6). The criterion is "a ``*.py`` file tracked by the repository",
derived from ``git -C ROOT ls-files -z -- '*.py'``: the shipped scripts
(``scripts/``), the plugin- and skill-bundled scripts
(``plugins/*/skills/*/scripts/``, ``skills/*/scripts/``), the eval harness
(``evals/``), the spec templates handed to consumers (``spec/**/templates/``)
and ``design/``. A new file joins by being committed, not by being named, and
anything the repository doesn't track (a gitignored ``.sbom-venv`` site-packages
from ``task license:check``, ``build/``, ``dist/``, ``.tox/``, an untracked
scratch file) is never selected. Excluded from the tracked set:

- ``tests/`` (top level): the test suite. Its fixtures parse synthetic input
  freely, and this guard's own self-tests write members on purpose.

Fallback: when git isn't available or ``ROOT`` isn't a git work tree, or when
a caller forces it (``use_git=False``: the synthetic self-tests below, whose
temporary directory may itself sit inside a work tree and would then list as
empty; they also assert a non-empty selection), the selector is
``ROOT.rglob("*.py")`` minus ``tests/`` and any path with a ``.git``, ``.venv``,
``venv``, ``node_modules``, ``site``, ``__pycache__``, ``build``, ``dist`` or
``.tox`` segment. That name list is an approximation of "tracked"; only the git
path is the honest criterion.

Predicate (G3). In each selected file, take each call to a loader:
``yaml.safe_load``, ``yaml.load``, ``yaml.full_load``, ``yaml.unsafe_load``,
``yaml.safe_load_all``, ``yaml.load_all``, ``json.load`` or ``json.loads``.
Module aliases (``import json as j``) and imported names (``from json import
loads``) resolve to the same loaders. The parsed value is the call itself, or
the smallest ``... or ...`` / ``... if ... else ...`` expression that can
evaluate to it (``yaml.safe_load(x) or {}``). The site is a class member when:

1. the parsed value is used directly, with an attribute or subscript applied to
   it (``json.loads(x)["key"]``, ``yaml.safe_load(x).get("k")``); or
2. it is assigned to a single name, and that name is never passed as the first
   argument of ``isinstance(...)`` in the same function (module level for
   top-level code) at or after the assignment line; or the name has an
   attribute or subscript applied at a line after the assignment and before
   the first such ``isinstance``. Same-line uses count as checked, so
   ``x.get(k) if isinstance(x, dict) else None`` passes. Order is lexical
   (line numbers), not control flow; or
3. it is assigned to anything other than a single name (``meta[key] = ...``),
   or it flows anywhere else unchecked (an argument, a ``return``, a ``for``).

A loader call whose result is discarded (an expression statement, used only to
see whether the text parses) isn't a member.

Every member must be covered by exactly one entry, keyed by (file, enclosing
function, assignment target or ``<expr>``) and carrying the exact number of
sites it covers (G4): a second matching site, or a site that disappears, fails
the guard, so an entry can't silently cover a new member or outlive its site.

- ALLOWLIST: members that are correct as written, each with the reason. A
  reason names functions rather than line numbers, so it stays checkable when
  the code around it moves. Repairing a listed site (adding the isinstance
  check) makes its entry stale, which fails until the entry is removed.

#816 measured 14 unchecked members and left them to #820, which repaired the
ones that ended in a traceback or a wrong result through each script's own
error path and allowlisted the rest below; no known-unrepaired list remains.

Not covered (a reader deciding whether a new case is caught should check these
by hand):

- ``isinstance`` with any type counts as the check: ``isinstance(x, str)``
  satisfies rule 2 even where the code then needs a mapping.
- uses other than attribute or subscript before the check (iterating the name,
  passing it as an argument, ``len(x)``) aren't seen as early uses.
- loads inside a lambda or nested function are judged only within their own
  scope; the flow from there into the enclosing function isn't followed (a
  ``return`` of the parsed value is itself a member, rule 3).
- loader aliases by assignment (``load = json.loads``), ``json.JSONDecoder().
  decode``, ``tomllib.load``/``loads`` (whose top level is always a table, but
  whose values aren't), and any other parser.
- reassignment of the name between the load and the check.
- the shape below the top level (``doc["components"][0]``).
"""

from __future__ import annotations

import ast
import subprocess
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXCLUDED_TOP = {"tests"}
# Fallback only (no git): segments that hold code this repository doesn't own.
EXCLUDED_PARTS = {".git", ".venv", "venv", "node_modules", "site", "__pycache__", "build", "dist", ".tox"}

LOADERS = {
    ("yaml", "safe_load"),
    ("yaml", "load"),
    ("yaml", "full_load"),
    ("yaml", "unsafe_load"),
    ("yaml", "safe_load_all"),
    ("yaml", "load_all"),
    ("json", "load"),
    ("json", "loads"),
}

Key = tuple[str, str, str]  # (path relative to ROOT, enclosing function, target or "<expr>")

# key -> (exact number of sites, reason it is safe)
ALLOWLIST: dict[Key, tuple[int, str]] = {
    ("scripts/validate_schemas.py", "main", "data"): (
        1,
        "a governed data file may have any JSON shape; it is passed only to "
        "Draft202012Validator.iter_errors, which validates it against the bound schema",
    ),
    ("scripts/docs/gen_catalog.py", "parse_frontmatter", "meta[key]"): (
        2,
        "value-level loads of one frontmatter key (flow list, block value); each key "
        "discover_skills/discover_agents consume is checked where it is read: name by "
        "equality with the folder name / file stem; description by isinstance(str); "
        "distribution by membership in ('plugin', 'project'); phase by _validate_phase; "
        "tags by _normalize_tags; summary and summary_<lang> (via _collect_summaries) by "
        "_validate_summary; use_when, dont_use_when, see_also and examples by their "
        "_validate_* functions. No other key is read",
    ),
    ("plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py", "load_yaml", "<expr>"): (
        1,
        "the shared loader returns any shape and every caller checks it: load_probes, "
        "load_manifest and load_retired validate it against PROBE_SCHEMA, "
        "NOT_CONSTRUCTIBLE_SCHEMA or RETIRED_SCHEMA (each `type: object`) before reading "
        "a key; _derived_from_of, _pinned_ref, _probe_doc, _declared_id and _records_at "
        "pass it to isinstance(dict) before any use",
    ),
    ("plugins/nolte-linux/skills/image-boot-verify/scripts/boot_verify.py", "run_validator", "payload"): (
        1,
        "the producer is the same plugin's validate_declaration.py, whose only stdout "
        "writer _emit writes a dict; stdout that isn't JSON falls back to a "
        "not-decidable dict",
    ),
    ("plugins/nolte-linux/skills/image-boot-verify/scripts/boot_verify.py", "read_declaration", "self.decl"): (
        1,
        "parsed only after run_validator accepted the same bytes (no hard violation, not "
        "not-decidable); a non-mapping fails there as schema_version.unknown or "
        "schema.type, since every image-declaration schema is `type: object`",
    ),
    ("plugins/nolte-linux/skills/linux-image-audit/scripts/validate_declaration.py", "_load_json", "<expr>"): (
        1,
        "returned to _validate, which hands it to _check; _check reads keys only behind "
        "isinstance(doc, dict) (schema_version lookup, conditional) and otherwise passes "
        "it to iter_errors, so an array is judged by the schema (`invalid`, rc 1, under "
        "the bundled object schemas), never a traceback",
    ),
    ("plugins/nolte-linux/skills/linux-image-audit/scripts/validate_declaration.py", "_validate", "doc"): (
        1,
        "the YAML twin of _load_json: passed to _check, which handles any shape "
        "(isinstance(doc, dict) before a key is read, otherwise iter_errors); a list or "
        "an empty file is judged by the schema (`invalid`, rc 1, under the bundled "
        "object schemas), never a traceback",
    ),
    ("plugins/nolte-linux/skills/linux-image-audit/scripts/validate_declaration.py", "_check", "schema"): (
        1,
        "Draft202012Validator.check_schema validates it inside `except Exception`, which "
        "turns any unusable schema into not-decidable, rc 2",
    ),
    ("plugins/nolte-media/skills/image-generate/scripts/image_generate.py", "_api_error_detail", "<expr>"): (
        1,
        "the chained .get(...) runs inside `except (ValueError, TypeError, "
        "AttributeError)`, which falls back to the raw error body for any other shape",
    ),
    ("skills/pull-request-merge-order/scripts/merge_order.py", "main", "snapshot"): (
        1,
        "passed only to order(), whose call is wrapped in `except (AttributeError, "
        "KeyError, TypeError)` that reports a malformed snapshot, exit 2",
    ),
    ("spec/project/e2e-test-automation/templates/conftest.py", "_load_checkpoint", "entry"): (
        1,
        "the producer is the template's own _write_checkpoint, which writes one json.dumps(dict) per line",
    ),
}


@dataclass(frozen=True)
class Member:
    path: str
    line: int
    scope: str
    target: str
    problem: str

    @property
    def key(self) -> Key:
        return (self.path, self.scope, self.target)

    def __str__(self) -> str:
        return f"{self.path}:{self.line} ({self.scope}, {self.target}): {self.problem}"


def python_files(root: Path, use_git: bool = True) -> list[Path]:
    """The selector: every tracked *.py below `root` outside tests/ (rglob without git).

    `use_git=False` forces the filesystem path; the synthetic self-tests use it, since
    a temporary directory inside some work tree would otherwise list as empty.
    """
    listed = None
    if use_git:
        try:
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--", "*.py"], capture_output=True, timeout=60
            )
        except (OSError, subprocess.TimeoutExpired):
            listed = None
    if listed is not None and listed.returncode == 0:
        candidates = [root / rel for rel in listed.stdout.decode("utf-8").split("\0") if rel]
        excluded: set[str] = set()
    else:
        candidates = list(root.rglob("*.py"))
        excluded = EXCLUDED_PARTS
    out = []
    for path in sorted(candidates):
        parts = path.relative_to(root).parts
        if parts[0] in EXCLUDED_TOP or excluded.intersection(parts) or not path.is_file():
            continue  # a tracked file deleted in the working tree has nothing to parse
        out.append(path)
    return out


def _loader_names(tree: ast.Module) -> tuple[dict[str, str], dict[str, tuple[str, str]]]:
    """Module aliases (`j` -> json) and imported loader names (`loads` -> (json, loads))."""
    modules: dict[str, str] = {}
    funcs: dict[str, tuple[str, str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in ("yaml", "json"):
                    modules[alias.asname or alias.name] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module in ("yaml", "json"):
            for alias in node.names:
                if (node.module, alias.name) in LOADERS:
                    funcs[alias.asname or alias.name] = (node.module, alias.name)
    return modules, funcs


def _is_loader(call: ast.Call, modules: dict[str, str], funcs: dict[str, tuple[str, str]]) -> bool:
    f = call.func
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        return (modules.get(f.value.id), f.attr) in LOADERS
    return isinstance(f, ast.Name) and f.id in funcs


def _scope_nodes(scope: ast.AST):
    """Every node lexically inside `scope`, not descending into nested scopes."""
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            stack.extend(ast.iter_child_nodes(node))


def _name_problem(scope: ast.AST, name: str, assign: ast.stmt) -> str | None:
    checks: list[int] = []
    uses: list[int] = []
    for node in _scope_nodes(scope):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "isinstance"
            and node.args
            and isinstance(node.args[0], ast.Name)
            and node.args[0].id == name
            and node.lineno >= assign.lineno
        ):
            checks.append(node.lineno)
        elif (
            isinstance(node, (ast.Attribute, ast.Subscript))
            and isinstance(node.value, ast.Name)
            and node.value.id == name
            and node.lineno > (assign.end_lineno or assign.lineno)
        ):
            uses.append(node.lineno)
    if not checks:
        return f"`{name}` is never passed to isinstance() after it is parsed"
    early = sorted(line for line in uses if line < min(checks))
    if early:
        return f"`{name}` is used at line {early[0]} before its isinstance() check at line {min(checks)}"
    return None


def find_members(root: Path, use_git: bool = True) -> list[Member]:
    members: list[Member] = []
    for path in python_files(root, use_git):
        rel = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        modules, funcs = _loader_names(tree)
        parents: dict[ast.AST, ast.AST] = {}
        scopes: dict[ast.AST, ast.AST] = {}

        def index(node: ast.AST, scope: ast.AST) -> None:
            for child in ast.iter_child_nodes(node):
                parents[child] = node
                scopes[child] = scope
                inner = child if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) else scope
                index(child, inner)

        index(tree, tree)
        for call in [n for n in parents if isinstance(n, ast.Call) and _is_loader(n, modules, funcs)]:
            node: ast.AST = call
            parent = parents[node]
            while isinstance(parent, ast.BoolOp) or (isinstance(parent, ast.IfExp) and node is not parent.test):
                node, parent = parent, parents[parent]
            scope = scopes[call]
            scope_name = getattr(scope, "name", "<module>")

            def member(target: str, problem: str) -> Member:
                return Member(rel, call.lineno, scope_name, target, problem)

            if isinstance(parent, ast.Expr):
                continue  # discarded: parsed only to see whether it parses
            if isinstance(parent, (ast.Attribute, ast.Subscript)) and parent.value is node:
                members.append(member("<expr>", f"`{ast.unparse(parent)[:60]}` uses the parsed value directly"))
            elif isinstance(parent, (ast.Assign, ast.AnnAssign)) and parent.value is node:
                targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
                if len(targets) == 1 and isinstance(targets[0], ast.Name):
                    problem = _name_problem(scope, targets[0].id, parent)
                    if problem:
                        members.append(member(targets[0].id, problem))
                else:
                    text = ", ".join(ast.unparse(t) for t in targets)
                    members.append(member(text, "the parsed value is bound to a non-name target, unchecked"))
            else:
                members.append(member("<expr>", f"the parsed value flows into a {type(parent).__name__} unchecked"))
    return members


def evaluate(members: list[Member], allowlist: dict[Key, tuple[int, str]]) -> list[str]:
    """Every problem: an uncovered member, or an entry whose site count is off."""
    counts = Counter(m.key for m in members)
    problems = [f"new member: {m}" for m in members if m.key not in allowlist]
    for key, (n, _) in sorted(allowlist.items()):
        if counts[key] != n:
            sites = [str(m) for m in members if m.key == key]
            problems.append(f"allowlist entry {key} expects {n} site(s), matches {counts[key]}: {sites}")
    return problems


def test_every_parsed_value_is_shape_checked_or_explicitly_listed():
    problems = evaluate(find_members(ROOT), ALLOWLIST)
    assert not problems, "parsed YAML/JSON used without a shape check:\n" + "\n".join(problems)


def test_allowlist_entries_carry_a_site_count_and_a_reason():
    assert all(isinstance(n, int) and n >= 1 for n, _ in ALLOWLIST.values())
    assert all(reason.strip() for _, reason in ALLOWLIST.values())


def test_selector_reaches_every_tree_that_holds_python():
    """G6: the selector is derived, so every authored tree is in it and tests/ is not."""
    tops = {p.relative_to(ROOT).parts[0] for p in python_files(ROOT)}
    assert {"scripts", "plugins", "skills", "evals", "spec"} <= tops
    assert "tests" not in tops


# --- the predicate and the count rule, on synthetic sources --------------------


def _synthetic_members(root: Path) -> list[Member]:
    """Members of a synthetic tree; an empty selection can never pass silently."""
    selected = python_files(root, use_git=False)
    assert selected, f"synthetic tree {root} selected no files"
    return find_members(root, use_git=False)


def _members_of(tmp_path: Path, source: str) -> list[Member]:
    (tmp_path / "mod.py").write_text(source, encoding="utf-8")
    return _synthetic_members(tmp_path)


def test_guard_flags_each_member_shape(tmp_path):
    source = (
        "import json\n"
        "import yaml as y\n"
        "from json import loads as jl\n"
        "def direct(t):\n    return json.loads(t)['k']\n"
        "def direct_or(t):\n    return (y.safe_load(t) or {}).get('k')\n"
        "def unchecked(t):\n    d = jl(t)\n    return d.get('k')\n"
        "def late(t):\n    d = y.safe_load(t) or {}\n    v = d['k']\n    if not isinstance(d, dict):\n"
        "        raise SystemExit(1)\n    return v\n"
        "def escapes(t):\n    return json.loads(t)\n"
        "def subscript_target(t, m):\n    m['k'] = y.safe_load(t)\n"
        "def each(t):\n    for doc in y.safe_load_all(t):\n        doc.get('k')\n"
    )
    found = {(m.scope, m.target) for m in _members_of(tmp_path, source)}
    assert found == {
        ("direct", "<expr>"),
        ("direct_or", "<expr>"),
        ("unchecked", "d"),
        ("late", "d"),
        ("escapes", "<expr>"),
        ("subscript_target", "m['k']"),
        ("each", "<expr>"),
    }


def test_guard_passes_checked_and_discarded_loads(tmp_path):
    source = (
        "import json, yaml\n"
        "def checked(t):\n    d = yaml.safe_load(t) or {}\n    if not isinstance(d, dict):\n"
        "        raise SystemExit(1)\n    return d.get('k')\n"
        "def same_line(t):\n    d = json.loads(t)\n    return d.get('k') if isinstance(d, dict) else None\n"
        "def ifexp(t):\n    d = json.loads(t) if t else {}\n    if not isinstance(d, dict):\n        d = {}\n"
        "    return d.get('k')\n"
        "def discarded(t):\n    yaml.safe_load(t)\n"
        "def other(t):\n    return t.loads()\n"
    )
    assert _members_of(tmp_path, source) == []


def test_a_second_site_under_an_allowlisted_key_fails(tmp_path):
    """G4: the validate_schemas.main entry covers one load; a second identical one fails."""
    key = ("scripts/validate_schemas.py", "main", "data")
    original = (ROOT / key[0]).read_text(encoding="utf-8")
    line = '            data = yaml.safe_load(data_file.read_text(encoding="utf-8"))\n'
    assert original.count(line) == 1
    copy = tmp_path / key[0]
    copy.parent.mkdir(parents=True)
    copy.write_text(original, encoding="utf-8")
    assert evaluate(_synthetic_members(tmp_path), {key: ALLOWLIST[key]}) == []
    copy.write_text(original.replace(line, line + line), encoding="utf-8")
    problems = evaluate(_synthetic_members(tmp_path), {key: ALLOWLIST[key]})
    assert len(problems) == 1 and "expects 1 site(s), matches 2" in problems[0]


def test_a_repaired_allowlisted_site_makes_its_entry_stale(tmp_path):
    allow = {("mod.py", "f", "d"): (1, "synthetic")}
    unchecked = "import json\ndef f(t):\n    d = json.loads(t)\n    return d.get('k')\n"
    assert evaluate(_members_of(tmp_path, unchecked), allow) == []
    fixed = unchecked.replace("    return", "    if not isinstance(d, dict):\n        return None\n    return")
    problems = evaluate(_members_of(tmp_path, fixed), allow)
    assert len(problems) == 1 and "allowlist entry" in problems[0] and "matches 0" in problems[0]


def test_a_new_member_beside_allowlisted_ones_fails(tmp_path):
    source = (
        "import json\ndef f(t):\n    d = json.loads(t)\n    return d.get('k')\n"
        "def g(t):\n    return json.loads(t)['k']\n"
    )
    problems = evaluate(_members_of(tmp_path, source), {("mod.py", "f", "d"): (1, "synthetic")})
    assert len(problems) == 1 and problems[0].startswith("new member: mod.py:6 (g, <expr>)")


def test_selector_skips_untracked_and_ignored_python(tmp_path):
    """N1: a gitignored tree (`.sbom-venv`, `build/`) or an untracked file isn't the repo's code."""
    member = "import json\ndef f(t):\n    return json.loads(t)['k']\n"
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, timeout=60)
    (tmp_path / ".gitignore").write_text(".sbom-venv/\nbuild/\n", encoding="utf-8")
    for rel in (".sbom-venv/lib/site-packages/pkg/mod.py", "build/lib/mod.py", "scratch.py"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(member, encoding="utf-8")
    (tmp_path / "tracked.py").write_text("import json\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", ".gitignore", "tracked.py"], check=True, timeout=60)
    assert [p.relative_to(tmp_path).as_posix() for p in python_files(tmp_path)] == ["tracked.py"]
    assert find_members(tmp_path) == []
