"""Class guard: a shipped script's text decode is enclosed in a UnicodeDecodeError handler (#819, #827).

Guard origin (spec/project/defect-class-guards/ G5): #819, the class-sweep
remainder of #814, whose class is "a repo script decodes input as text without
catching UnicodeDecodeError", which ends in a bare traceback that names neither
the file nor the command instead of a finding through the script's exit code.
#827 widened the selector beyond ``scripts/`` and closed four scope-walk gaps.

Selector (G6). The criterion is "a ``*.py`` file the repository ships as a
script or hands to consumers": every tracked ``*.py`` under ``scripts/`` (#819),
under a ``scripts/`` directory of a plugin or a skill (``plugins/**/scripts/``,
``skills/**/scripts/``, run through ``${CLAUDE_PLUGIN_ROOT}``), under ``evals/``
(the eval harness) and under a ``templates/`` directory of a spec
(``spec/**/templates/``, the reference code consumers copy) (#827). It is
derived from ``git -C ROOT ls-files -z -- <PATHSPECS>``, where a pathspec's
``*`` also matches ``/``, so a new file joins by being committed, not by being
named. ``tests/`` and ``design/`` are outside it. When git isn't available (or a
caller forces ``use_git=False``), the selector is ``ROOT.rglob("*.py")``
filtered by the same patterns (``fnmatch``, whose ``*`` matches ``/`` too) minus
any ``__pycache__`` segment.

Predicate (G3). In each selected file, a *decode site* is a call that turns
bytes into ``str``:

- ``<x>.read_text(...)``;
- a text-mode open that reads: builtin ``open(...)`` and ``io.open(...)``
  (mode is the second positional or ``mode=``) or any other ``<x>.open(...)``
  (``Path.open``: mode is the first positional or ``mode=``), where the mode is
  absent or a string constant without ``b`` that contains ``r`` or ``+``. A pure
  write/append/create mode (``"w"``, ``"a"``, ``"x"``) encodes and never
  decodes, so it isn't a site. ``gzip.open`` / ``bz2.open`` / ``lzma.open``
  default to binary and are a site only with a text mode (``t`` plus ``r`` or
  ``+``). A non-constant first argument to ``<x>.open`` is read as a mode and
  assumed text-read, so a non-file opener such as ``urllib``'s
  ``OpenerDirector.open(req)`` is a site too and stays out only through an
  explicit ALLOWLIST entry; ``os.open`` / ``tarfile.open`` / ``webbrowser.open``
  never decode and aren't sites;
- any call with ``text=True`` or ``universal_newlines=True`` (``subprocess.run``
  and an injected runner alike); ``subprocess.run`` / ``check_output`` /
  ``Popen`` / ``call`` / ``check_call`` with ``encoding=`` or ``errors=``; and
  ``subprocess.getoutput`` / ``getstatusoutput``, which always decode;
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
when guarded: lossy-by-design must be allowlisted, never auto-passed. A
``.decode(...)`` or ``.read_text(...)`` with a second positional argument
(``raw.decode("utf-8", "replace")``) passes ``errors`` positionally and is
lossy too.

Callees are resolved through the file's own imports (``import subprocess as
sp``, ``from subprocess import run``, ``from gzip import open as gopen``), so a
bare imported name counts like its qualified form. An import binds only in the
scope that holds it (a function-local ``from gzip import open`` doesn't rebind
``open`` in another function; a class body's imports don't reach its methods),
and a bare name bound to a module opener the guard doesn't know
(``from codecs import open``) is read like builtin ``open``. Within one scope
the lexically later import of a name wins (``from gzip import open`` followed
by ``from io import open`` leaves ``io.open``; a plain ``import gzip`` rebinds
``gzip`` to the module). The parts of a ``def`` / ``class`` / ``lambda`` that
run when it is defined (decorators, default values, annotations, base classes)
belong to the enclosing scope: its qualname, its imports, and its ``try``. A
comprehension runs in place, so an enclosing ``try`` guards it, but it is a
scope of its own: in a class body it doesn't see the class's imports, except
in its first iterable, which the class body evaluates.

Every unguarded or lossy site must be covered by exactly one ALLOWLIST entry,
keyed by (file, enclosing function qualname, site kind, with ``[errors=]``
appended for a lossy site so a lossy entry can't cover a strict one) and carrying the exact
number of sites it covers (G4): a second matching site, or a site that
disappears (a stale entry), fails the guard.

Not covered (check these by hand when deciding whether a new case is caught):

- a generator expression consumed after the ``try`` that encloses it ends is
  still read as guarded by that ``try``;
- ``errors`` passed positionally to ``open`` / ``Path.open`` keys the site as
  strict (it is still a member, only under the non-lossy kind);
- the order of imports is lexical, not control flow (``try: from a import
  open`` / ``except ImportError: from b import open`` resolves to ``b``), and
  a scope's imports apply to its whole body, so a call before a later
  ``from gzip import open`` resolves through it too;
- a relative import (``from .compat import subprocess``) unbinds the alias:
  the bare name then stands for itself, which errs toward a site;
- a decode that happens away from the call: iterating or ``.read()``-ing a
  text handle outside the ``try`` that encloses its ``open(...)``; ``for line
  in sys.stdin``; ``json.load(fh)`` on a text handle (the site is its open);
- a non-constant mode (``open(p, mode)``) is treated as text-read;
- ``encoding=`` / ``errors=`` without ``text=True`` on a callee that doesn't
  resolve to a ``subprocess`` function through the file's imports (an injected
  ``runner(..., encoding=...)``, a re-bound alias ``r = subprocess.run``);
- a module opener reached through an attribute chain or a re-bound name
  (``import gzip as g; opener = g.open``);
- ``codecs``, ``io.TextIOWrapper``, ``str(b, "utf-8")``, ``bytes.decode`` via
  an alias (``dec = raw.decode``), ``locale``-dependent ``os.popen``;
- whether a handler actually reports the path: catching and passing counts as
  guarded; review the handler body;
- a caller-side handler: a helper without its own ``try`` is a member even when
  every caller catches ``UnicodeDecodeError``.
"""

from __future__ import annotations

import ast
import os
import subprocess
from collections import Counter
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# git pathspecs; their `*` matches `/`, so each covers every subdirectory of its root.
PATHSPECS = (
    "scripts/*.py",
    "plugins/*/scripts/*.py",
    "skills/*/scripts/*.py",
    "evals/*.py",
    "spec/*/templates/*.py",
)
SUBPROCESS_FUNCS = {"run", "check_output", "Popen", "call", "check_call"}
SUBPROCESS_TEXT_KWARGS = ("encoding", "errors")  # either one switches subprocess to text mode
SUBPROCESS_ALWAYS_TEXT = {"subprocess.getoutput", "subprocess.getstatusoutput"}
BUILTIN_LIKE_OPENERS = {"open", "io.open"}  # mode: second positional, default text
COMPRESSED_OPENERS = {"gzip.open", "bz2.open", "lzma.open"}  # mode: second positional, default binary
NON_TEXT_OPENERS = {"os.open", "tarfile.open", "webbrowser.open"}  # never decode
STDIN_READS = {"read", "readline", "readlines"}

Key = tuple[str, str, str]  # (path relative to ROOT, enclosing qualname, site kind)

_REACH_AUDIT = "plugins/nolte-engineering/skills/capability-reach-audit/scripts/reach_audit.py"
_BOOT_VERIFY = "plugins/nolte-linux/skills/image-boot-verify/scripts/boot_verify.py"
_PROTOCOL_FRESHNESS = "plugins/nolte-linux/skills/linux-image-audit/scripts/protocol_freshness.py"
_VALIDATE_DECLARATION = "plugins/nolte-linux/skills/linux-image-audit/scripts/validate_declaration.py"
_IMAGE_GENERATE = "plugins/nolte-media/skills/image-generate/scripts/image_generate.py"
_BDD_PO = "spec/project/bdd-page-object-integration/templates"
_E2E = "spec/project/e2e-test-automation/templates"

# key -> (exact number of sites, reason the unguarded or lossy decode is correct)
ALLOWLIST: dict[Key, tuple[int, str]] = {
    ("scripts/check_links.py", "extract", "read_text[errors=]"): (
        1,
        "lossy by design (errors='replace'): link and heading extraction only needs the "
        "ASCII link syntax, so a stray non-UTF-8 byte in prose becomes U+FFFD instead of "
        "hiding the file's links; named as deliberately lenient in #819",
    ),
    ("scripts/check_links.py", "_one_request", "open"): (
        1,
        "not a file open: `_OPENER.open(req, timeout=...)` is urllib's OpenerDirector.open "
        "on a Request and decodes nothing; listed because the guard reads a non-constant "
        "first argument to `<x>.open` as a text mode",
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
    # --- #827: plugin- and skill-bundled scripts ---------------------------------
    (_REACH_AUDIT, "_output_tail", "decode[errors=]"): (
        2,
        "lossy by design (errors='replace'): the tail of a probe command's stderr/stdout is "
        "only quoted into a reason string, so a stray byte becomes U+FFFD instead of hiding it",
    ),
    (_REACH_AUDIT, "Git.run", "decode[errors=]"): (
        2,
        "lossy by design (errors='replace'), decoded from bytes on purpose (#849: text=True "
        "translates a \\r inside a -z name); git output that isn't UTF-8 stays visible as "
        "U+FFFD in the finding instead of ending the audit",
    ),
    (_REACH_AUDIT, "Git.checkout_bytes", "decode[errors=]"): (
        1,
        "lossy by design (errors='replace'): decodes only git's stderr into the AuditError "
        "message; the blob itself is returned as bytes",
    ),
    (_REACH_AUDIT, "Git.iter_blobs", "decode[errors=]"): (
        1,
        "lossy by design ('ascii', 'replace'): `cat-file --batch-check` lines are object ids, "
        "types and sizes; a mangled line fails the three-field check and its blob is "
        "reported missing (AuditError)",
    ),
    (_REACH_AUDIT, "Git._read_batch", "decode[errors=]"): (
        1,
        "lossy by design ('ascii', 'replace'): the decoded record header is compared with the "
        "requested object id, so a mangled header raises AuditError instead of matching",
    ),
    (_REACH_AUDIT, "Git._batch", "decode[errors=]"): (
        1,
        "lossy by design (errors='replace'): decodes only git's stderr into the AuditError message",
    ),
    (_REACH_AUDIT, "_markdown_structure", "decode[errors=]"): (
        1,
        "lossy by design (errors='replace'): heading and table-row locators need only ASCII "
        "markup, so a stray byte in prose must not stop an anchor from resolving",
    ),
    (_REACH_AUDIT, "read_inside", "read_text"): (
        1,
        "caller-side handler: read_inside only adds the symlink/outside-repo refusal, and every "
        "caller (the probe, config and probe-file loaders) catches UnicodeDecodeError next to "
        "UnsafePathError and reports the file",
    ),
    (_BOOT_VERIFY, "SerialReader._feed", "decode[errors=]"): (
        1,
        "lossy by design (errors='replace'): a guest's serial console carries arbitrary bytes; "
        "only the ASCII health-report line is parsed, so a bad byte must not end the boot run",
    ),
    (_BOOT_VERIFY, "Run.read_declaration", "decode"): (
        1,
        "unreachable failure: it decodes the same bytes the bundled validator has just read "
        "strictly as UTF-8; an undecodable declaration fails validation first "
        "(`<kind>.unreadable`, a hard violation) and never gets here",
    ),
    (_PROTOCOL_FRESHNESS, "_git", "decode[errors=]"): (
        2,
        "lossy by design (errors='replace'), decoded from bytes on purpose (#849: text=True "
        "translates a \\r inside a -z name); a path that isn't UTF-8 can't equal a declared "
        "path anyway",
    ),
    (_VALIDATE_DECLARATION, "_check", "read_text"): (
        1,
        "the schema read sits in `except Exception`, which names the schema path and returns "
        "not-decidable (exit 2), so a schema that isn't UTF-8 is already reported with its file",
    ),
    (_IMAGE_GENERATE, "_api_error_detail", "decode[errors=]"): (
        1,
        "lossy by design (errors='replace'): a provider error body is only sanitized and quoted to the operator",
    ),
    ("skills/pull-request-merge-order/scripts/merge_order.py", "_gh", "subprocess[errors=]"): (
        1,
        "lossy by design (errors='replace'): gh prints UTF-8 JSON; the comment on _gh names "
        "a stray byte or a non-UTF-8 locale as the reason not to crash collect",
    ),
    # --- #827: spec templates handed to consumers ---------------------------------
    (f"{_BDD_PO}/steps/test_watering_bdd.py", "open_dashboard", "open"): (
        1,
        "not a file open: `dashboard.open()` is WateringDashboardPage.open, the page object's "
        "navigation method; listed because a no-argument `<x>.open()` reads like Path.open",
    ),
    (f"{_BDD_PO}/test_watering_plain.py", "test_due_plant_is_flagged", "open"): (
        1,
        "not a file open: `dashboard.open()` is WateringDashboardPage.open, a navigation method",
    ),
    (f"{_BDD_PO}/test_watering_plain.py", "test_watering_resets_the_reminder", "open"): (
        1,
        "not a file open: `dashboard.open()` is WateringDashboardPage.open, a navigation method",
    ),
    (
        "spec/project/behavior-driven-development/templates/steps/test_plant_watering_steps.py",
        "open_dashboard",
        "open",
    ): (
        1,
        "not a file open: `dashboard_page.open()` is the dashboard page object's navigation method",
    ),
    (f"{_E2E}/test_req001_item_list.py", "TestExampleList.test_list_loads", "open"): (
        1,
        "not a file open: `items.open()` is ExampleListPage.open, a navigation method",
    ),
    (f"{_E2E}/test_req001_item_list.py", "TestExampleList.test_list_shows_existing_item", "open"): (
        1,
        "not a file open: `items.open()` is ExampleListPage.open, a navigation method",
    ),
    (f"{_E2E}/test_req001_item_list.py", "TestExampleList.test_create_adds_item", "open"): (
        2,
        "not a file open: `items.open()` is ExampleListPage.open, a navigation method, called "
        "a second time to reload the list",
    ),
    (f"{_E2E}/conftest.py", "_load_checkpoint", "read_text"): (
        1,
        "the producer is the template's own _write_checkpoint, which writes one UTF-8 "
        "json.dumps line per result; the parsed-config shape guard lists it for the same reason",
    ),
    (f"{_E2E}/protocol_plugin.py", "_find_tc_spec", "read_text"): (
        1,
        "best-effort title lookup: `except Exception` falls back to the file stem, so a spec "
        "that isn't UTF-8 still links by path in the protocol",
    ),
    (f"{_E2E}/protocol_plugin.py", "_git", "subprocess"): (
        1,
        "best-effort protocol metadata: `except Exception` records 'n/a' for the commit and "
        "branch instead of failing the test session",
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
    """The selector: every tracked *.py matching PATHSPECS (rglob + fnmatch without git)."""
    listed = None
    if use_git:
        try:
            # Without the caller's GIT_* (a hook's GIT_DIR / GIT_INDEX_FILE, GIT_LITERAL_PATHSPECS,
            # GIT_GLOB_PATHSPECS): each would silently shrink or redirect the selection.
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--", *PATHSPECS], capture_output=True, timeout=60, env=env
            )
        except (OSError, subprocess.TimeoutExpired):
            listed = None
    if listed is not None and listed.returncode == 0:
        candidates = {root / rel for rel in listed.stdout.decode("utf-8").split("\0") if rel}
    else:
        candidates = {
            p
            for p in root.rglob("*.py")
            if "__pycache__" not in p.parts
            and any(fnmatchcase(p.relative_to(root).as_posix(), spec) for spec in PATHSPECS)
        }
    return sorted(p for p in candidates if p.is_file())


def _const_str(node: ast.AST | None) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def _kw(call: ast.Call, name: str) -> ast.keyword | None:
    return next((k for k in call.keywords if k.arg == name), None)


def _is_true(kw: ast.keyword | None) -> bool:
    return kw is not None and isinstance(kw.value, ast.Constant) and kw.value.value is True


def _is_sys_stdin(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "stdin"
        and isinstance(node.value, ast.Name)
        and node.value.id == "sys"
    )


def _reads_text(mode: ast.AST | None) -> bool:
    if mode is None:
        return True
    text = _const_str(mode)
    if text is None:
        return True  # non-constant mode: assume the worst (see "Not covered")
    return "b" not in text and ("r" in text or "+" in text)


_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)


def import_aliases(scope: ast.AST) -> dict[str, str]:
    """Local name -> qualified name for every import bound in `scope` itself.

    Imports inside a nested def / lambda / class bind names in that scope only,
    so they're left to the walk that enters it (see `find_sites`). Imports are
    applied in source order, so the later binding of a name wins.
    """
    found: list[ast.Import | ast.ImportFrom] = []
    pending = list(ast.iter_child_nodes(scope))
    while pending:
        node = pending.pop()
        if isinstance(node, _SCOPES):
            continue
        pending.extend(ast.iter_child_nodes(node))
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            found.append(node)
    aliases: dict[str, str] = {}
    for node in sorted(found, key=lambda n: (n.lineno, n.col_offset)):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.asname:
                    aliases[a.asname] = a.name
                else:  # `import gzip` / `import os.path` bind the top-level module name
                    top = a.name.split(".")[0]
                    aliases[top] = top
        elif node.level == 0 and node.module:
            for a in node.names:
                aliases[a.asname or a.name] = f"{node.module}.{a.name}"
        else:  # a relative import binds something the guard can't resolve: the bare name stands for itself
            for a in node.names:
                aliases.pop(a.asname or a.name, None)
    return aliases


def _callee(f: ast.AST, aliases: dict[str, str]) -> str | None:
    """`name` or `module.attr`, resolved through the file's imports; None for longer chains."""
    if isinstance(f, ast.Name):
        return aliases.get(f.id, f.id)
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        return f"{aliases.get(f.value.id, f.value.id)}.{f.attr}"
    return None


def _mode_arg(call: ast.Call, position: int) -> ast.AST | None:
    mode_kw = _kw(call, "mode")
    if mode_kw is not None:
        return mode_kw.value
    return call.args[position] if len(call.args) > position else None


def _reads_compressed_text(mode: ast.AST | None) -> bool:
    if mode is None:
        return False  # gzip/bz2/lzma default to "rb"
    text = _const_str(mode)
    if text is None:
        return True  # non-constant mode: assume the worst
    return "t" in text and ("r" in text or "+" in text)


def site_kind(call: ast.Call, aliases: dict[str, str] | None = None) -> str | None:
    """The decode-site kind of `call`, or None when it decodes nothing."""
    aliases = aliases or {}
    f = call.func
    if _is_true(_kw(call, "text")) or _is_true(_kw(call, "universal_newlines")):
        return "subprocess"
    callee = _callee(f, aliases)
    if callee in SUBPROCESS_ALWAYS_TEXT:
        return "subprocess"
    if (
        callee is not None
        and callee.startswith("subprocess.")
        and callee.removeprefix("subprocess.") in SUBPROCESS_FUNCS
    ):
        return "subprocess" if any(_kw(call, k) is not None for k in SUBPROCESS_TEXT_KWARGS) else None
    if callee in BUILTIN_LIKE_OPENERS:
        return "open" if _reads_text(_mode_arg(call, 1)) else None
    if callee in COMPRESSED_OPENERS:
        return "open" if _reads_compressed_text(_mode_arg(call, 1)) else None
    if callee in NON_TEXT_OPENERS:
        return None
    if isinstance(f, ast.Name) and callee != f.id and callee is not None and callee.endswith(".open"):
        # A bare name bound to a module opener the guard doesn't know
        # (`from codecs import open`): read it like builtin open.
        return "open" if _reads_text(_mode_arg(call, 1)) else None
    if isinstance(f, ast.Attribute):
        if f.attr == "read_text":
            return "read_text"
        if f.attr == "decode":
            return "decode"
        if f.attr in STDIN_READS and _is_sys_stdin(f.value):
            return "stdin"
        if f.attr == "open":
            # Path.open: mode is the first positional. A non-constant first argument
            # (a mode variable, or a urllib Request) is assumed text-read; a known
            # non-file opener needs an explicit ALLOWLIST entry.
            return "open" if _reads_text(_mode_arg(call, 0)) else None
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


_COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _base_name(node: ast.AST) -> str | None:
    while isinstance(node, ast.Attribute):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


def _is_lossy(call: ast.Call, kind: str, aliases: dict[str, str]) -> bool:
    """`errors=` by keyword, or the second positional of a `<value>.decode` / `<value>.read_text`
    method (which is `errors`). On a module function or an unbound method (`codecs.decode(b,
    "utf-8")`, `bytes.decode(b, "utf-8")`, `importlib.resources.read_text(pkg, name)`) the
    second positional is something else, so the site stays strict."""
    if _kw(call, "errors") is not None:
        return True
    if kind not in ("decode", "read_text") or len(call.args) < 2 or not isinstance(call.func, ast.Attribute):
        return False
    base = _base_name(call.func.value)  # None: an expression receiver (`f(x).decode`), never a module
    return base is None or (base not in aliases and base not in {"bytes", "bytearray", "str"})


def _nodes(value: object) -> list[ast.AST]:
    items = value if isinstance(value, list) else [value]
    return [n for n in items if isinstance(n, ast.AST)]


def find_sites(rel: str, source: str) -> list[Site]:
    """Every decode site in one source file, with its guard state."""
    tree = ast.parse(source, filename=rel)
    sites: list[Site] = []

    # `aliases` resolve calls in the current scope; `outer` is what a nested
    # def / lambda / comprehension inherits (a class body's own imports reach
    # neither its methods nor its comprehensions).
    def walk(node: ast.AST, qual: str, guarded: bool, aliases: dict[str, str], outer: dict[str, str]) -> None:
        for child in ast.iter_child_nodes(node):
            visit(child, qual, guarded, aliases, outer)

    def visit(node: ast.AST, qual: str, guarded: bool, aliases: dict[str, str], outer: dict[str, str]) -> None:
        if isinstance(node, ast.Call):
            kind = site_kind(node, aliases)
            if kind is not None:
                sites.append(Site(rel, node.lineno, qual, kind, guarded, _is_lossy(node, kind, aliases)))
        if isinstance(node, _SCOPES):
            name = getattr(node, "name", "<lambda>")
            inner_qual = name if qual == "<module>" else f"{qual}.{name}"
            inner_aliases = {**outer, **import_aliases(node)}
            inner_outer = outer if isinstance(node, ast.ClassDef) else inner_aliases
            for field, value in ast.iter_fields(node):
                for part in _nodes(value):
                    # A def / lambda body runs later; a class body runs at once but is still
                    # treated as unguarded (conservative: a false positive, never a miss).
                    if field == "body":
                        visit(part, inner_qual, False, inner_aliases, inner_outer)
                    else:  # decorators, defaults, annotations, bases: run at definition, in this scope
                        visit(part, qual, guarded, aliases, outer)
            return
        if isinstance(node, _COMPREHENSIONS):
            first, *rest = node.generators
            visit(first.iter, qual, guarded, aliases, outer)  # evaluated in the enclosing scope
            for part in (
                first.target,
                *first.ifs,
                *rest,
                *_nodes([getattr(node, f, None) for f in ("elt", "key", "value")]),
            ):
                visit(part, qual, guarded, outer, outer)
            return
        if isinstance(node, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            body_guarded = guarded or any(_catches_decode_error(h) for h in node.handlers)
            for stmt in node.body:
                visit(stmt, qual, body_guarded, aliases, outer)
            for part in (*node.handlers, *node.orelse, *node.finalbody):
                visit(part, qual, guarded, aliases, outer)
            return
        walk(node, qual, guarded, aliases, outer)

    module_aliases = import_aliases(tree)
    walk(tree, "<module>", False, module_aliases, module_aliases)
    return sorted(sites, key=lambda s: s.line)  # a def's body is visited before its decorators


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


def test_every_decode_site_in_shipped_scripts_is_guarded_or_explicitly_listed():
    problems = evaluate(find_all_sites(ROOT), ALLOWLIST)
    assert not problems, (
        "text decode in a shipped script without a UnicodeDecodeError handler (#819, #827):\n" + "\n".join(problems)
    )


def test_entries_carry_a_reason():
    assert all(n >= 1 and reason.strip() for n, reason in ALLOWLIST.values())


def test_selector_is_derived_and_not_empty():
    selected = [p.relative_to(ROOT).as_posix() for p in python_files(ROOT)]
    assert all(any(fnmatchcase(rel, spec) for spec in PATHSPECS) for rel in selected)
    for spec in PATHSPECS:  # every root holds tracked Python today, so none can silently fall empty
        assert any(fnmatchcase(rel, spec) for rel in selected), spec
    assert "scripts/docs/gen_portfolio.py" in selected  # subdirectories too
    assert not any(rel.startswith(("tests/", "design/")) for rel in selected)


_PLANT = "def plant(p):\n    return p.read_text()\n"
_PLANTED_INSIDE = (
    "scripts/planted.py",
    "plugins/nolte-x/skills/s/scripts/planted.py",
    "skills/s/scripts/sub/planted.py",
    "evals/harness/planted.py",
    "spec/project/t/templates/pages/planted.py",
)
_PLANTED_OUTSIDE = (
    "tests/planted.py",
    "design/planted.py",
    "plugins/nolte-x/skills/s/planted.py",
    "spec/project/t/planted.py",
)


@pytest.mark.parametrize("use_git", [True, False])
def test_a_planted_unguarded_read_in_each_root_turns_the_guard_red(tmp_path, use_git):
    """#827 acceptance: one unguarded read_text() per root is a new member; outside the roots it isn't."""
    for rel in (*_PLANTED_INSIDE, *_PLANTED_OUTSIDE):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(_PLANT, encoding="utf-8")
    if use_git:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, env=env)
        subprocess.run(
            ["git", "-C", str(tmp_path), "-c", "core.excludesFile=", "add", "-A", "--force"], check=True, env=env
        )
    selected = {p.relative_to(tmp_path).as_posix() for p in python_files(tmp_path, use_git)}
    assert selected == set(_PLANTED_INSIDE)
    problems = evaluate(find_all_sites(tmp_path, use_git), {})
    assert sorted(problems) == sorted(f"new member: {rel}:2 (plant, read_text): unguarded" for rel in _PLANTED_INSIDE)


@pytest.mark.parametrize(
    "rel",
    [
        _BOOT_VERIFY,
        _IMAGE_GENERATE,
        "evals/harness/judge.py",
        "evals/harness/runner.py",
        "evals/harness/scorecard.py",
        "evals/optimize.py",
    ],
)
def test_removing_a_827_repair_turns_the_guard_red(rel):
    """Mutation in-suite: each file repaired for #827 is clean, and red once its handlers are renamed."""
    entries = {k: v for k, v in ALLOWLIST.items() if k[0] == rel}
    original = (ROOT / rel).read_text(encoding="utf-8")
    assert evaluate(find_sites(rel, original), entries) == []
    mutated = original.replace("UnicodeDecodeError", "KeyError")
    assert mutated != original
    problems = evaluate(find_sites(rel, mutated), entries)
    assert problems and all(p.startswith(f"new member: {rel}:") for p in problems)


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
    assert _kinds(source) == [
        ("bare", "read_text", False, False),
        ("guarded", "read_text", True, False),
        ("in_tuple", "read_text", True, False),
    ]


def test_wider_handlers_do_not_count_as_a_guard():
    source = (
        "".join(
            f"def f{i}(p):\n    try:\n        return p.read_text()\n    except {exc}:\n        return None\n"
            for i, exc in enumerate(("ValueError", "Exception", "BaseException", "OSError"))
        )
        + "def f9(p):\n    try:\n        return p.read_text()\n    except:\n        return None\n"
    )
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
    assert _kinds(source) == [
        ("in_handler", "read_text", False, False),
        ("in_else", "read_text", False, False),
        ("nested_def.inner", "read_text", False, False),
        ("nested_try", "read_text", True, False),
    ]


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
        "    subprocess.run(['git'], capture_output=True)\n"
        "    p.write_text('x', encoding='utf-8')\n    p.read_bytes()\n"
    )
    kinds = [k for scope, k, _, _ in _kinds(source)]
    assert kinds == ["open"] * 4 + ["subprocess"] * 4 + ["decode", "stdin", "stdin"]


def test_module_openers_and_non_constant_open_are_sites():
    """Positive controls: the `<x>.open` forms that used to slip through the exemption."""
    source = (
        "import io, gzip, bz2, lzma\n"
        "from gzip import open as gopen\n"
        "from io import open as io_open\n"
        "def sites(p, mode, opener, req):\n"
        "    io.open(p)\n    io.open(p, 'r', encoding='utf-8')\n    io_open(p)\n"
        "    gzip.open(p, 'rt')\n    bz2.open(p, mode='rt')\n    lzma.open(p, 'r+t')\n"
        "    gopen(p, 'rt')\n    gzip.open(p, mode)\n"
        "    p.open(mode)\n    opener.open(req, timeout=5)\n"
        "def not_sites(p, fd_flags):\n"
        "    io.open(p, 'rb')\n    gzip.open(p)\n    gzip.open(p, 'rb')\n    bz2.open(p, 'wt')\n"
        "    gopen(p)\n    lzma.open(p, mode='ab')\n"
        "    import os\n    os.open(p, fd_flags)\n"
    )
    assert [(scope, k) for scope, k, _, _ in _kinds(source)] == [("sites", "open")] * 10


def test_a_bare_open_bound_to_an_unknown_module_opener_is_a_site():
    """Positive control: `from codecs import open` must not drop bare `open(...)` out of the predicate."""
    source = (
        "from codecs import open\n"
        "def sites(p):\n    open(p)\n    open(p, 'r', encoding='utf-8')\n"
        "def not_sites(p):\n    open(p, 'rb')\n    open(p, 'w', encoding='utf-8')\n"
    )
    assert [(scope, k) for scope, k, _, _ in _kinds(source)] == [("sites", "open")] * 2


def test_a_function_local_import_does_not_rebind_open_in_other_functions():
    """Positive control: a local `from gzip import open` stays inside its own function."""
    source = (
        "def compressed(p):\n    from gzip import open\n    open(p)\n    open(p, 'rt')\n"
        "def plain(p):\n    open(p)\n"
        "def nested(p):\n    from gzip import open\n"
        "    def inner():\n        return open(p)\n"
        "class Holder:\n    from gzip import open\n"
        "    def method(self, p):\n        return open(p)\n"
    )
    assert [(scope, k) for scope, k, _, _ in _kinds(source)] == [
        ("compressed", "open"),
        ("plain", "open"),
        ("Holder.method", "open"),
    ]


def test_subprocess_text_mode_is_a_site_however_the_callee_is_named():
    """Positive controls: `encoding=` / `errors=` on a subprocess function reached by any import form."""
    source = (
        "import subprocess\n"
        "import subprocess as sp\n"
        "from subprocess import run, check_output as co, getoutput\n"
        "def sites():\n"
        "    run(['git'], encoding='utf-8')\n    co(['git'], encoding='utf-8')\n"
        "    sp.Popen(['git'], encoding='utf-8')\n    subprocess.call(['git'], encoding='utf-8')\n"
        "    subprocess.getoutput('git')\n    subprocess.getstatusoutput('git')\n    getoutput('git')\n"
        "    subprocess.run(['git'], errors='replace')\n"
        "def not_sites(runner):\n"
        "    run(['git'], capture_output=True)\n    sp.check_output(['git'])\n"
        "    runner(['vale'], encoding='utf-8')\n"
    )
    kinds = _kinds(source)
    assert [(scope, k) for scope, k, _, _ in kinds] == [("sites", "subprocess")] * 8
    assert [lossy for *_, lossy in kinds] == [False] * 7 + [True]


def test_the_non_file_opener_in_check_links_needs_its_explicit_entry():
    """The urllib opener is no longer exempt by shape: only its allowlist entry keeps it out."""
    rel = "scripts/check_links.py"
    key = (rel, "_one_request", "open")
    assert key in ALLOWLIST
    sites = [s for s in find_all_sites(ROOT) if s.path == rel]
    without = {k: v for k, v in ALLOWLIST.items() if k != key}
    problems = [p for p in evaluate(sites, without) if p.startswith("new member:")]
    assert len(problems) == 1 and f"{rel}:" in problems[0] and "_one_request, open" in problems[0]


def test_lossy_decode_is_a_member_even_when_guarded():
    source = (
        "def f(p):\n    try:\n        return p.read_text(encoding='utf-8', errors='replace')\n"
        "    except UnicodeDecodeError:\n        return None\n"
    )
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
    fixed = find_sites(
        "mod.py",
        "def f(p):\n    try:\n        return p.read_text()\n    except UnicodeDecodeError:\n        return None\n",
    )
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


# --- #827: the scope walk ------------------------------------------------------


def test_decorators_and_defaults_run_in_the_enclosing_scope():
    """Positive: a default / decorator / class keyword belongs to the enclosing scope, its imports and its try.
    Negative: the body stays in the inner scope, with the inner imports and no enclosing guard."""
    source = (
        "def f(p=open('cfg')):\n"  # builtin open, evaluated at module level
        "    from gzip import open\n"
        "    return open(p)\n"  # gzip.open, binary: not a site
        "def outer(p):\n"
        "    try:\n"
        "        @cache(p.read_text())\n"
        "        def inner(x=p.read_text()):\n"
        "            return x.read_text()\n"
        "    except UnicodeDecodeError:\n"
        "        pass\n"
        "class C(Base, meta=load(p.read_text())):\n"
        "    pass\n"
        "g = lambda p, d=open('cfg'): p\n"
    )
    assert _kinds(source) == [
        ("<module>", "open", False, False),
        ("outer", "read_text", True, False),
        ("outer", "read_text", True, False),
        ("outer.inner", "read_text", False, False),
        ("<module>", "read_text", False, False),
        ("<module>", "open", False, False),
    ]


def test_a_comprehension_in_a_class_body_does_not_see_the_class_imports():
    """Positive: `open` inside the comprehension is builtin open. Negative: the class body itself
    and the comprehension's first iterable (evaluated in the class body) see gzip.open."""
    source = (
        "class Holder:\n"
        "    from gzip import open\n"
        "    first = open(paths[0])\n"  # gzip.open: not a site
        "    lines = [x for x in open(cfg)]\n"  # first iterable, class scope: not a site
        "    blobs = [open(p) for p in paths]\n"  # comprehension scope: builtin open
        "    table = {k: open(k) for k in paths}\n"
        "def f(paths):\n"
        "    from gzip import open\n"
        "    return [open(p) for p in paths]\n"  # a function's comprehension sees its imports
    )
    assert [
        (scope, k, line) for (scope, k, *_), line in zip(_kinds(source), [s.line for s in find_sites("mod.py", source)])
    ] == [("Holder", "open", 5), ("Holder", "open", 6)]


def test_the_later_of_two_import_bindings_wins():
    """Positive: io.open bound last makes `open(p)` a site. Negative: gzip.open bound last doesn't;
    a plain `import gzip` rebinds an earlier alias of the same name."""
    later_io = "from gzip import open\nfrom io import open\ndef f(p):\n    return open(p)\n"
    later_gzip = "from io import open\nfrom gzip import open\ndef f(p):\n    return open(p)\n"
    rebound = "from shutil import gzip\nimport gzip\ndef f(p):\n    return gzip.open(p)\n"
    assert _kinds(later_io) == [("f", "open", False, False)]
    assert _kinds(later_gzip) == []
    assert _kinds(rebound) == []  # gzip.open, binary by default


def test_async_def_lambda_and_comprehensions_are_walked():
    """Positive controls: sites inside each are found; negative controls: their guard state is right."""
    source = (
        "async def a(p):\n    return p.read_text()\n"
        "async def ag(p):\n    try:\n        return p.read_text()\n"
        "    except UnicodeDecodeError:\n        return None\n"
        "f = lambda p: p.read_text()\n"
        "def comps(ps):\n    try:\n"
        "        return ([p.read_text() for p in ps], {p: p.read_text() for p in ps},\n"
        "                {p.read_text() for p in ps}, list(p.read_text() for p in ps))\n"
        "    except UnicodeDecodeError:\n        return None\n"
        "def bare(ps):\n    return [p.read_text() for p in ps]\n"
        "def later(p):\n    try:\n        return lambda: p.read_text()\n"
        "    except UnicodeDecodeError:\n        return None\n"
    )
    assert _kinds(source) == [
        ("a", "read_text", False, False),
        ("ag", "read_text", True, False),
        ("<lambda>", "read_text", False, False),
        ("comps", "read_text", True, False),
        ("comps", "read_text", True, False),
        ("comps", "read_text", True, False),
        ("comps", "read_text", True, False),
        ("bare", "read_text", False, False),
        ("later.<lambda>", "read_text", False, False),
    ]


def test_positional_errors_marks_decode_and_read_text_lossy():
    """Positive: a method's second positional is `errors`. Negative: a module function's or an
    unbound method's second positional isn't, so those stay strict."""
    source = (
        "import codecs\nimport importlib.resources\n"
        "def f(raw, p):\n"
        "    raw.decode('utf-8', 'replace')\n    p.read_text('utf-8', 'ignore')\n"
        "    raw.decode('utf-8')\n    p.read_text('utf-8')\n"
        "    codecs.decode(raw, 'utf-8')\n    bytes.decode(raw, 'utf-8')\n"
        "    importlib.resources.read_text('pkg', 'x.txt')\n"
        "    (raw or b'').decode('utf-8', 'replace')\n    blobs[0].decode('ascii', 'replace')\n"
    )
    assert [(k, lossy) for _, k, _, lossy in _kinds(source)] == [
        ("decode", True),
        ("read_text", True),
        ("decode", False),
        ("read_text", False),
        ("decode", False),
        ("decode", False),
        ("read_text", False),
        ("decode", True),
        ("decode", True),
    ]


def test_a_relative_import_unbinds_the_alias():
    source = (
        "from subprocess import run\nfrom .compat import run\nimport subprocess\n"
        "from .compat import subprocess\n"
        "def f():\n    subprocess.run(['git'], encoding='utf-8')\n    run(['git'], text=True)\n"
    )
    assert [(scope, k) for scope, k, _, _ in _kinds(source)] == [("f", "subprocess")] * 2
