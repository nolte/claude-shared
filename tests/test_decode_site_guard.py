"""Class guard: a text decode in scripts/ is enclosed in a UnicodeDecodeError handler (#819).

Guard origin (spec/project/defect-class-guards/ G5): #819, the class-sweep
remainder of #814, whose class is "a repo script decodes input as text without
catching UnicodeDecodeError", which ends in a bare traceback that names neither
the file nor the command instead of a finding through the script's exit code.

Selector (G6). The criterion is "a ``*.py`` file tracked under ``scripts/``",
derived from ``git -C ROOT ls-files -z -- 'scripts/*.py' 'scripts/**/*.py'``.
A new script joins by being committed, not by being named. Plugin- and
skill-bundled scripts, ``evals/`` and ``spec/**/templates/`` are outside #819's
scope and outside this selector. When git isn't available (or a caller forces
``use_git=False``), the selector is ``ROOT/scripts`` ``rglob("*.py")`` minus any
``__pycache__`` segment.

Predicate (G3). In each selected file, a *decode site* is a call that turns
bytes into ``str``:

- ``<x>.read_text(...)``;
- a text-mode open that reads: builtin ``open(...)`` (mode is the second
  positional or ``mode=``) or ``<x>.open(...)`` (``Path.open``: mode is the
  first positional or ``mode=``), where the mode is absent or a string constant
  without ``b`` that contains ``r`` or ``+``. A pure write/append/create mode
  (``"w"``, ``"a"``, ``"x"``) encodes and never decodes, so it isn't a site.
  An ``<x>.open(<non-constant>, ...)`` (``urllib`` ``OpenerDirector.open(req)``)
  isn't a file open and isn't a site;
- any call with ``text=True`` or ``universal_newlines=True`` (``subprocess.run``
  and an injected runner alike), and ``subprocess.run`` / ``check_output`` /
  ``Popen`` / ``call`` / ``check_call`` with ``encoding=``;
- ``<x>.decode(...)``;
- ``sys.stdin.read()`` / ``readline()`` / ``readlines()``, and any call that
  receives ``sys.stdin`` as an argument (``json.load(sys.stdin)``).

A site is *guarded* when it lies lexically in the body of a ``try`` statement,
within the same function, one of whose ``except`` clauses names
``UnicodeDecodeError`` (alone or inside a tuple). ``ValueError`` (its base),
``Exception``, ``BaseException`` and a bare ``except:`` deliberately do NOT
count: #814 and #819 catch ``UnicodeDecodeError`` specifically at the read site,
because a wider handler also swallows unrelated errors, and a site that relies
on one is a deliberate decision that belongs in the allowlist with its reason.
A ``try`` outside a nested ``def`` / ``lambda`` doesn't guard the nested body,
which runs later. A site passing ``errors=`` (a lossy decode) is a member even
when guarded: lossy-by-design must be allowlisted, never auto-passed.

Every unguarded or lossy site must be covered by exactly one ALLOWLIST entry,
keyed by (file, enclosing function qualname, site kind, with ``[errors=]``
appended for a lossy site so a lossy entry can't cover a strict one) and carrying the exact
number of sites it covers (G4): a second matching site, or a site that
disappears (a stale entry), fails the guard.

Not covered (check these by hand when deciding whether a new case is caught):

- a decode that happens away from the call: iterating or ``.read()``-ing a
  text handle outside the ``try`` that encloses its ``open(...)``; ``for line
  in sys.stdin``; ``json.load(fh)`` on a text handle (the site is its open);
- a non-constant mode (``open(p, mode)``) is treated as text-read;
- ``codecs``, ``io.TextIOWrapper``, ``str(b, "utf-8")``, ``bytes.decode`` via
  an alias (``dec = raw.decode``), ``locale``-dependent ``os.popen``;
- whether a handler actually reports the path: catching and passing counts as
  guarded; review the handler body;
- a caller-side handler: a helper without its own ``try`` is a member even when
  every caller catches ``UnicodeDecodeError``.
"""
from __future__ import annotations

import ast
import subprocess
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PATHSPECS = ("scripts/*.py", "scripts/**/*.py")
SUBPROCESS_FUNCS = {"run", "check_output", "Popen", "call", "check_call"}
STDIN_READS = {"read", "readline", "readlines"}

Key = tuple[str, str, str]  # (path relative to ROOT, enclosing qualname, site kind)

# key -> (exact number of sites, reason the unguarded or lossy decode is correct)
ALLOWLIST: dict[Key, tuple[int, str]] = {
    ("scripts/check_links.py", "extract", "read_text[errors=]"): (
        1,
        "lossy by design (errors='replace'): link and heading extraction only needs the "
        "ASCII link syntax, so a stray non-UTF-8 byte in prose becomes U+FFFD instead of "
        "hiding the file's links; named as deliberately lenient in #819",
    ),
    ("scripts/check_links.py", "slugify_material", "decode"): (
        1,
        "decodes the result of `.encode('ascii', 'ignore')` on the line above, which is "
        "ASCII by construction; it can't raise and reads no input",
    ),
    ("scripts/guard_feature_branch_hook.py", "_git", "subprocess"): (
        1,
        "session hook, fails open by design: `_git` has no handler of its own, and its only "
        "callers (main) wrap both calls in `except Exception: return 0` so a hook never "
        "blocks the session; named in #819",
    ),
    ("scripts/guard_feature_branch_hook.py", "main", "stdin"): (
        1,
        "session hook, fails open by design: `json.load(sys.stdin)` sits in "
        "`except Exception: return 0`, so an undecodable payload allows the command "
        "instead of blocking the session",
    ),
    ("scripts/validate_edited_artifact.py", "main", "subprocess"): (
        1,
        "session hook, fails open by design: the validator run sits in "
        "`except Exception: return 0` so a hook never blocks the session; named in #819",
    ),
    ("scripts/validate_edited_artifact.py", "main", "stdin"): (
        1,
        "session hook, fails open by design: `json.load(sys.stdin)` sits in "
        "`except Exception: return 0`, so an undecodable payload is a no-op",
    ),
    ("scripts/wip_journal.py", "_git_branch", "subprocess"): (
        1,
        "session hook, fails open by design: `except Exception` yields '(unknown)' as the "
        "branch so the journal never blocks the session; named in #819",
    ),
    ("scripts/wip_journal.py", "main", "stdin"): (
        1,
        "session hook, fails open by design: `except Exception` treats an undecodable "
        "payload as an empty one so the journal never blocks the session",
    ),
    ("scripts/validate_mission.py", "_committed_version", "subprocess"): (
        1,
        "caller-side handler (#817): the docstring makes UnicodeDecodeError the helper's "
        "contract, and its only caller, check_mission, catches it and reports "
        "`<ref>:<path>` as a finding; a handler inside would have to invent a return value",
    ),
    ("scripts/resume_sessions.py", "first_user_prompt", "open"): (
        1,
        "best-effort recognition aid for `task resume`: `except Exception` returns "
        "'(no readable prompt)' for an unreadable transcript, and listing the remaining "
        "sessions matters more than naming one Claude Code-owned file",
    ),
}


@dataclass(frozen=True)
class Site:
    path: str
    line: int
    scope: str
    kind: str
    guarded: bool
    lossy: bool

    @property
    def key(self) -> Key:
        # A lossy site keys apart, so dropping `errors=` (or adding it) can't keep an entry matched.
        return (self.path, self.scope, f"{self.kind}[errors=]" if self.lossy else self.kind)

    @property
    def member(self) -> bool:
        return self.lossy or not self.guarded

    def __str__(self) -> str:
        state = "lossy (errors=)" if self.lossy else ("guarded" if self.guarded else "unguarded")
        return f"{self.path}:{self.line} ({self.scope}, {self.kind}): {state}"


def python_files(root: Path, use_git: bool = True) -> list[Path]:
    """The selector: every tracked *.py under scripts/ (rglob without git)."""
    listed = None
    if use_git:
        try:
            listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *PATHSPECS],
                                    capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            listed = None
    if listed is not None and listed.returncode == 0:
        candidates = {root / rel for rel in listed.stdout.decode("utf-8").split("\0") if rel}
    else:
        candidates = {p for p in (root / "scripts").rglob("*.py") if "__pycache__" not in p.parts}
    return sorted(p for p in candidates if p.is_file())


def _const_str(node: ast.AST | None) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _kw(call: ast.Call, name: str) -> ast.keyword | None:
    return next((k for k in call.keywords if k.arg == name), None)


def _is_true(kw: ast.keyword | None) -> bool:
    return kw is not None and isinstance(kw.value, ast.Constant) and kw.value.value is True


def _is_sys_stdin(node: ast.AST) -> bool:
    return (isinstance(node, ast.Attribute) and node.attr == "stdin"
            and isinstance(node.value, ast.Name) and node.value.id == "sys")


def _reads_text(mode: ast.AST | None) -> bool:
    if mode is None:
        return True
    text = _const_str(mode)
    if text is None:
        return True  # non-constant mode: assume the worst (see "Not covered")
    return "b" not in text and ("r" in text or "+" in text)


def site_kind(call: ast.Call) -> str | None:
    """The decode-site kind of `call`, or None when it decodes nothing."""
    f = call.func
    if _is_true(_kw(call, "text")) or _is_true(_kw(call, "universal_newlines")):
        return "subprocess"
    if isinstance(f, ast.Attribute):
        if f.attr in SUBPROCESS_FUNCS and isinstance(f.value, ast.Name) and f.value.id == "subprocess" \
                and _kw(call, "encoding") is not None:
            return "subprocess"
        if f.attr == "read_text":
            return "read_text"
        if f.attr == "decode":
            return "decode"
        if f.attr in STDIN_READS and _is_sys_stdin(f.value):
            return "stdin"
        if f.attr == "open":
            first = call.args[0] if call.args else None
            if first is not None and _const_str(first) is None:
                return None  # OpenerDirector.open(req) and the like: not a file open
            mode_kw = _kw(call, "mode")
            if _reads_text(mode_kw.value if mode_kw else first):
                return "open"
            return None
    if isinstance(f, ast.Name) and f.id == "open":
        mode_kw = _kw(call, "mode")
        mode = mode_kw.value if mode_kw else (call.args[1] if len(call.args) > 1 else None)
        return "open" if _reads_text(mode) else None
    if any(_is_sys_stdin(a) for a in call.args):
        return "stdin"
    return None


def _catches_decode_error(handler: ast.ExceptHandler) -> bool:
    if handler.type is None:
        return False
    names = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
    for n in names:
        if isinstance(n, ast.Name) and n.id == "UnicodeDecodeError":
            return True
        if isinstance(n, ast.Attribute) and n.attr == "UnicodeDecodeError":
            return True
    return False


_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def find_sites(rel: str, source: str) -> list[Site]:
    """Every decode site in one source file, with its guard state."""
    tree = ast.parse(source, filename=rel)
    sites: list[Site] = []

    def walk(node: ast.AST, qual: str, guarded: bool) -> None:
        for child in ast.iter_child_nodes(node):
            child_qual, child_guarded = qual, guarded
            if isinstance(child, _SCOPES):
                name = getattr(child, "name", "<lambda>")
                child_qual = name if qual == "<module>" else f"{qual}.{name}"
                child_guarded = False  # an enclosing try doesn't guard a body that runs later
            if isinstance(child, ast.Call):
                kind = site_kind(child)
                if kind is not None:
                    sites.append(Site(rel, child.lineno, qual, kind, guarded,
                                      _kw(child, "errors") is not None))
            if isinstance(child, (ast.Try, getattr(ast, "TryStar", ast.Try))):
                body_guarded = child_guarded or any(_catches_decode_error(h) for h in child.handlers)
                for stmt in child.body:
                    walk_stmt(stmt, child_qual, body_guarded)
                for part in (*child.handlers, *child.orelse, *child.finalbody):
                    walk_stmt(part, child_qual, child_guarded)
                continue
            walk(child, child_qual, child_guarded)

    def walk_stmt(stmt: ast.AST, qual: str, guarded: bool) -> None:
        # Visit `stmt` itself as a child of a synthetic parent so the same rules apply.
        holder = ast.Module(body=[stmt], type_ignores=[])
        walk(holder, qual, guarded)

    walk(tree, "<module>", False)
    return sites


def find_all_sites(root: Path, use_git: bool = True) -> list[Site]:
    out: list[Site] = []
    for path in python_files(root, use_git):
        out.extend(find_sites(path.relative_to(root).as_posix(), path.read_text(encoding="utf-8")))
    return out


def evaluate(sites: list[Site], allowlist: dict[Key, tuple[int, str]]) -> list[str]:
    """Every problem: an uncovered member, or an entry whose site count is off (stale)."""
    members = [s for s in sites if s.member]
    counts = Counter(s.key for s in members)
    problems = [f"new member: {s}" for s in members if s.key not in allowlist]
    for key, (n, _) in sorted(allowlist.items()):
        if counts[key] != n:
            found = [str(s) for s in members if s.key == key]
            problems.append(f"allowlist entry {key} expects {n} site(s), matches {counts[key]}: {found}")
    return problems


def test_every_decode_site_in_scripts_is_guarded_or_explicitly_listed():
    problems = evaluate(find_all_sites(ROOT), ALLOWLIST)
    assert not problems, (
        "text decode in scripts/ without a UnicodeDecodeError handler (#819):\n" + "\n".join(problems)
    )


def test_entries_carry_a_reason():
    assert all(n >= 1 and reason.strip() for n, reason in ALLOWLIST.values())


def test_selector_is_derived_and_not_empty():
    selected = python_files(ROOT)
    assert selected and all(p.relative_to(ROOT).parts[0] == "scripts" for p in selected)
    assert ROOT / "scripts" / "docs" / "gen_portfolio.py" in selected  # subdirectories too


# --- the predicate and the count rule, on synthetic sources --------------------

def _kinds(source: str) -> list[tuple[str, str, bool, bool]]:
    return [(s.scope, s.kind, s.guarded, s.lossy) for s in find_sites("mod.py", source)]


def test_unguarded_read_is_flagged_and_guarded_one_is_not():
    source = (
        "def bare(p):\n    return p.read_text(encoding='utf-8')\n"
        "def guarded(p):\n    try:\n        return p.read_text(encoding='utf-8')\n"
        "    except UnicodeDecodeError:\n        return None\n"
        "def in_tuple(p):\n    try:\n        return p.read_text(encoding='utf-8')\n"
        "    except (OSError, UnicodeDecodeError):\n        return None\n"
    )
    assert _kinds(source) == [("bare", "read_text", False, False),
                              ("guarded", "read_text", True, False),
                              ("in_tuple", "read_text", True, False)]


def test_wider_handlers_do_not_count_as_a_guard():
    source = "".join(
        f"def f{i}(p):\n    try:\n        return p.read_text()\n    except {exc}:\n        return None\n"
        for i, exc in enumerate(("ValueError", "Exception", "BaseException", "OSError"))
    ) + "def f9(p):\n    try:\n        return p.read_text()\n    except:\n        return None\n"
    sites = find_sites("mod.py", source)
    assert len(sites) == 5 and not any(s.guarded for s in sites)


def test_handler_must_enclose_the_site_in_its_body():
    source = (
        "def in_handler(p):\n    try:\n        pass\n    except UnicodeDecodeError:\n"
        "        p.read_text()\n"
        "def in_else(p):\n    try:\n        pass\n    except UnicodeDecodeError:\n        pass\n"
        "    else:\n        p.read_text()\n"
        "def nested_def(p):\n    try:\n        def inner():\n            return p.read_text()\n"
        "    except UnicodeDecodeError:\n        pass\n"
        "def nested_try(p):\n    try:\n        try:\n            p.read_text()\n"
        "        except OSError:\n            pass\n    except UnicodeDecodeError:\n        pass\n"
    )
    assert _kinds(source) == [("in_handler", "read_text", False, False),
                              ("in_else", "read_text", False, False),
                              ("nested_def.inner", "read_text", False, False),
                              ("nested_try", "read_text", True, False)]


def test_each_site_kind_is_recognised_and_non_sites_are_not():
    source = (
        "import subprocess, sys, json\n"
        "def kinds(p, raw, runner, opener, req):\n"
        "    open(p)\n    open(p, 'r', encoding='utf-8')\n    p.open()\n    p.open('r+')\n"
        "    subprocess.run(['git'], text=True)\n    runner(['vale'], text=True)\n"
        "    subprocess.check_output(['git'], encoding='utf-8')\n"
        "    subprocess.run(['git'], universal_newlines=True)\n"
        "    raw.decode('utf-8')\n    sys.stdin.read()\n    json.load(sys.stdin)\n"
        "def not_sites(p, opener, req):\n"
        "    open(p, 'rb')\n    p.open('wb')\n    p.open('a', encoding='utf-8')\n    open(p, 'w')\n"
        "    opener.open(req, timeout=5)\n    subprocess.run(['git'], capture_output=True)\n"
        "    p.write_text('x', encoding='utf-8')\n    p.read_bytes()\n"
    )
    kinds = [k for scope, k, _, _ in _kinds(source)]
    assert kinds == ["open"] * 4 + ["subprocess"] * 4 + ["decode", "stdin", "stdin"]


def test_lossy_decode_is_a_member_even_when_guarded():
    source = ("def f(p):\n    try:\n        return p.read_text(encoding='utf-8', errors='replace')\n"
              "    except UnicodeDecodeError:\n        return None\n")
    (site,) = find_sites("mod.py", source)
    assert site.guarded and site.lossy and site.member
    assert evaluate([site], {}) == [f"new member: {site}"]
    assert site.key == ("mod.py", "f", "read_text[errors=]")
    strict = find_sites("mod.py", "def f(p):\n    return p.read_text(encoding='utf-8')\n")
    problems = evaluate(strict, {site.key: (1, "lossy by design")})
    assert len(problems) == 2 and "matches 0" in problems[1]  # new strict member + stale lossy entry


def test_count_rule_and_stale_entry_fail():
    """G4: one entry covers exactly its count; an extra site or a vanished site fails."""
    key = ("mod.py", "f", "read_text")
    one = find_sites("mod.py", "def f(p):\n    return p.read_text()\n")
    two = find_sites("mod.py", "def f(p):\n    p.read_text()\n    return p.read_text()\n")
    fixed = find_sites("mod.py", "def f(p):\n    try:\n        return p.read_text()\n"
                                 "    except UnicodeDecodeError:\n        return None\n")
    entry = {key: (1, "reason")}
    assert evaluate(one, entry) == []
    assert "expects 1 site(s), matches 2" in evaluate(two, entry)[0]
    stale = evaluate(fixed, entry)
    assert len(stale) == 1 and "matches 0" in stale[0]


def test_removing_a_repaired_handler_turns_the_guard_red(tmp_path):
    """Mutation in-suite: strip readability_lix's UnicodeDecodeError handler, the guard fails."""
    rel = "scripts/readability_lix.py"
    original = (ROOT / rel).read_text(encoding="utf-8")
    assert evaluate([s for s in find_all_sites(ROOT) if s.path == rel], {}) == []
    mutated = original.replace("UnicodeDecodeError", "KeyError")
    assert mutated != original
    problems = evaluate(find_sites(rel, mutated), {})
    assert problems and all(p.startswith(f"new member: {rel}:") for p in problems)
