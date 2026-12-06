"""Class guard: git output that lists paths is read NUL-separated or unquoted (#828).

Guard origin (spec/project/defect-class-guards/ G5): #828. Under git's default
``core.quotePath=true`` every path command C-quotes a name with a byte above
0x7f: ``project/features/fäature.md`` comes back as
``"project/features/f\\303\\244ature.md"``. ``validate_features.py`` read
``git diff --cached --name-status -M`` line by line, handed the quoted string
to ``git show :<path>``, resolved nothing, and its slug-rename gate passed a
renamed post-draft feature silently. The class is "a script that reads a
path-listing git command without ``-z`` and without switching quoting off",
which never fails loudly: the quoted path just names no file.

Selector (G6). The criterion is "a ``*.py`` file tracked by the repository",
derived from ``git -C ROOT ls-files -z -- '*.py'``: the shipped scripts
(``scripts/``), the plugin- and skill-bundled scripts
(``plugins/*/skills/*/scripts/``, ``skills/*/scripts/``), the eval harness
(``evals/``), the spec templates handed to consumers (``spec/**/templates/``)
and ``design/``. Any of them can shell out to git, so the selector isn't
narrowed to the three script trees; a new file joins by being committed, not by
being named. Excluded from the tracked set:

- ``tests/`` (top level): the test suite. Its fixtures drive git freely, and
  this guard's own self-tests write members on purpose.

Fallback: when git isn't available or ``ROOT`` isn't a git work tree, or when
a caller forces it (``use_git=False``: the synthetic self-tests below, whose
temporary directory may itself sit inside a work tree and would then list as
empty; they also assert a non-empty selection), the selector is
``ROOT.rglob("*.py")`` minus ``tests/`` and any path with a ``.git``, ``.venv``,
``venv``, ``node_modules``, ``site``, ``__pycache__``, ``build``, ``dist`` or
``.tox`` segment. That name list is an approximation of "tracked"; only the git
path is the honest criterion.

Predicate (G3). The vocabulary is fixed; nothing is matched by a free-text
pattern. A *word* is a whitespace-separated piece of a string literal (so
``"--name-status"`` and ``"git ls-files --cached"`` both yield their tokens).
String literals that are a statement of their own (docstrings) or a piece of an
f-string (message text such as ``f"`git ls-tree {x}` failed"``) carry no words.

1. A *path token* is one of ``--name-status``, ``--name-only``,
   ``--porcelain``, ``ls-files``, ``ls-tree``, ``diff-tree``, ``--raw`` and
   ``--numstat``: each makes git print paths, quoted by default. A word of the
   form ``<token>=<value>`` counts as its token (``--porcelain=v2``).
2. A site is a string literal holding a path token. Its *call* is the smallest
   call expression that contains it; a literal outside any call (``LS_FILES =
   ("ls-files", "-z", ...)``) is judged by its enclosing statement instead. The
   call is read from the syntax tree, so it spans lines exactly as written: no
   line window, no parenthesis counting, comments never count.
3. A site is a class member unless a word ``-z`` appears in a string literal
   anywhere in that call (or statement), or the file holds a string literal
   whose word, lowercased, is ``core.quotepath=false``, ``core.quotepath=off``,
   ``core.quotepath=no`` or ``core.quotepath=0``: the file's git helper passes
   quoting off (``-c core.quotePath=false``), so the names arrive verbatim.

No exemption for ``--quiet``: measured on this tree, no call combines a path
token with ``--quiet`` (the one ``diff-index --quiet`` call holds no path token,
since ``diff-index`` isn't in the vocabulary), so an exemption would allow
nothing and could only hide a future member; adding ``-z`` to a silent call
costs nothing.

Every member must be covered by exactly one ALLOWLIST entry, keyed by (file,
enclosing function, token) and carrying the exact number of sites it covers
(G4): a second matching site, or a site that disappears, fails the guard. The
list is empty: #828 measured exactly one member
(``scripts/validate_features.py``, ``check_slug_rename_gate``,
``--name-status``) and repaired it with ``-z``; no known-unrepaired member
remains.

Not covered (a reader deciding whether a new case is caught should check these
by hand):

- path-listing commands outside the vocabulary: ``diff-index`` and
  ``diff-files`` without ``--quiet`` (raw output by default), ``status``
  without ``--porcelain``, ``--stat``, ``grep -l``, ``log --name-only`` built
  from a variable, ``for-each-ref`` with a path-valued format.
- the quotePath exemption is file-wide: a file whose helper sets it but that
  also calls ``subprocess.run(["git", ...])`` directly elsewhere passes. And
  ``core.quotePath=false`` only stops quoting of bytes above 0x7f; a name with
  a tab, newline, ``"`` or ``\\`` is still quoted, which only ``-z`` avoids.
- a ``-z`` inside a call nested in the site's call (``_git("diff", "--name-only",
  helper("-z"))``) counts for the outer call too.
- tokens or ``-z`` that reach the call through a variable, a ``*args`` splat
  of a name defined elsewhere, ``cmd += [...]`` after the literal, or an
  f-string; a command assembled that way is judged only by the literals in the
  call or statement that holds the token.
- ``-z`` present but the output still split on newlines by the reader.
- git invoked through a shell script, a Taskfile target or a non-Python file.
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

PATH_TOKENS = frozenset({
    "--name-status", "--name-only", "--porcelain", "ls-files", "ls-tree", "diff-tree", "--raw", "--numstat",
})
NUL_FLAG = "-z"
QUOTEPATH_OFF = frozenset({
    "core.quotepath=false", "core.quotepath=off", "core.quotepath=no", "core.quotepath=0",
})

Key = tuple[str, str, str]  # (path relative to ROOT, enclosing function, path token)

# key -> (exact number of sites, reason it is safe)
ALLOWLIST: dict[Key, tuple[int, str]] = {}


@dataclass(frozen=True)
class Member:
    path: str
    line: int
    scope: str
    token: str

    @property
    def key(self) -> Key:
        return (self.path, self.scope, self.token)

    def __str__(self) -> str:
        return (f"{self.path}:{self.line} ({self.scope}): `{self.token}` without `-z` "
                f"and no core.quotePath=false in the file")


def python_files(root: Path, use_git: bool = True) -> list[Path]:
    """The selector: every tracked *.py below `root` outside tests/ (rglob without git).

    `use_git=False` forces the filesystem path; the synthetic self-tests use it, since
    a temporary directory inside some work tree would otherwise list as empty.
    """
    listed = None
    if use_git:
        try:
            listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", "*.py"],
                                    capture_output=True, timeout=60)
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


def _parents(tree: ast.AST) -> dict[ast.AST, ast.AST]:
    return {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}


def _words(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> list[str]:
    """Words of a string literal that is a command piece; none for docstrings or f-string text."""
    if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
        return []
    parent = parents.get(node)
    if isinstance(parent, (ast.Expr, ast.JoinedStr, ast.FormattedValue)):
        return []
    return node.value.split()


def _scope_name(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> str:
    cur = parents.get(node)
    while cur is not None:
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return cur.name
        cur = parents.get(cur)
    return "<module>"


def _call_or_statement(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> ast.AST:
    """The smallest call around `node`, else its enclosing statement."""
    cur = parents.get(node)
    statement: ast.AST | None = None
    while cur is not None:
        if isinstance(cur, ast.Call):
            return cur
        if statement is None and isinstance(cur, ast.stmt):
            statement = cur
        cur = parents.get(cur)
    assert statement is not None, "a string literal always sits inside a statement"
    return statement


def file_members(root: Path, path: Path) -> list[Member]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    parents = _parents(tree)
    literals = [(node, _words(node, parents)) for node in ast.walk(tree)]
    if any(w.lower() in QUOTEPATH_OFF for _, words in literals for w in words):
        return []
    rel = path.relative_to(root).as_posix()
    members = []
    for node, words in literals:
        tokens = sorted(PATH_TOKENS.intersection(w.split("=", 1)[0] for w in words))
        if not tokens:
            continue
        scope = _call_or_statement(node, parents)
        if any(NUL_FLAG in _words(inner, parents) for inner in ast.walk(scope)):
            continue
        members.extend(Member(rel, node.lineno, _scope_name(node, parents), t) for t in tokens)
    return members


def find_members(root: Path, use_git: bool = True) -> list[Member]:
    members: list[Member] = []
    for path in python_files(root, use_git):
        members.extend(file_members(root, path))
    return sorted(members, key=lambda m: (m.path, m.line, m.token))


def evaluate(members: list[Member], allowlist: dict[Key, tuple[int, str]]) -> list[str]:
    counts = Counter(m.key for m in members)
    problems = [str(m) for m in members if m.key not in allowlist]
    for key, (expected, _reason) in allowlist.items():
        if counts[key] != expected:
            problems.append(f"allowlist entry {key} expects {expected} site(s), found {counts[key]}"
                            + (" (stale: remove the entry)" if counts[key] == 0 else ""))
    return problems


def test_every_path_listing_git_call_is_nul_separated_or_unquoted():
    problems = evaluate(find_members(ROOT), ALLOWLIST)
    assert not problems, "git path output read without -z or core.quotePath=false (#828):\n" + "\n".join(problems)


def test_allowlist_entries_carry_a_site_count_and_a_reason():
    for key, (count, reason) in ALLOWLIST.items():
        assert count >= 1 and reason.strip(), key


def test_selector_reaches_every_tree_that_holds_git_calls():
    selected = {p.relative_to(ROOT).as_posix() for p in python_files(ROOT)}
    assert "scripts/validate_features.py" in selected
    assert any(s.startswith("plugins/") and "/skills/" in s and "/scripts/" in s for s in selected)
    assert any(s.startswith("skills/") and "/scripts/" in s for s in selected)
    assert not any(s.startswith("tests/") for s in selected)


# --- self-tests on synthetic trees -------------------------------------------


def _members_of(tmp_path: Path, source: str, name: str = "scripts/tool.py") -> list[Member]:
    target = tmp_path / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source, encoding="utf-8")
    assert python_files(tmp_path, use_git=False), "the synthetic tree must select something"
    return find_members(tmp_path, use_git=False)


def test_guard_refuses_each_token_without_z(tmp_path):
    for token in sorted(PATH_TOKENS):
        members = _members_of(tmp_path, f'import subprocess\n\ndef f():\n    subprocess.run(["git", "x", "{token}"])\n')
        assert [(m.scope, m.token) for m in members] == [("f", token)], token


def test_guard_refuses_a_token_with_a_value(tmp_path):
    members = _members_of(tmp_path, 'import subprocess\nsubprocess.run(["git", "status", "--porcelain=v2"])\n')
    assert [m.token for m in members] == ["--porcelain"]
    # positive control: the same call with -z passes
    assert _members_of(tmp_path, 'import subprocess\nsubprocess.run(["git", "status", "--porcelain=v2", "-z"])\n') == []


def test_guard_accepts_each_token_with_z(tmp_path):
    for token in sorted(PATH_TOKENS):
        assert _members_of(tmp_path, f'import subprocess\nsubprocess.run(["git", "x", "{token}", "-z"])\n') == [], token


def test_guard_accepts_a_file_whose_helper_turns_quotepath_off(tmp_path):
    for flag in ("core.quotePath=false", "core.quotepath=off", "core.quotePath=off", "core.quotepath=false"):
        source = (
            "import subprocess\n\n"
            f'def _git(*a):\n    return subprocess.run(["git", "-c", "{flag}", *a])\n\n'
            'def f():\n    return _git("status", "--porcelain")\n'
        )
        assert _members_of(tmp_path, source) == [], flag


def test_guard_ignores_quotepath_named_only_in_a_docstring(tmp_path):
    source = '"""Sets core.quotePath=false somewhere."""\n_git("diff", "--name-only")\n'
    assert [m.token for m in _members_of(tmp_path, source)] == ["--name-only"]


def test_guard_reads_a_call_that_spans_lines(tmp_path):
    with_z = '_git(\n    "diff",\n    "--cached",\n    "--name-status",\n    # comment: -z\n    "-z",\n)\n'
    assert _members_of(tmp_path, with_z) == []
    without_z = '_git(\n    "diff",\n    "--name-status",\n    # "-z" in a comment counts for nothing\n)\n'
    assert [(m.line, m.token) for m in _members_of(tmp_path, without_z)] == [(3, "--name-status")]


def test_guard_judges_the_smallest_call_not_the_line(tmp_path):
    source = 'out = run(_git("diff", "--name-only"), "-z")\n'
    assert [m.token for m in _members_of(tmp_path, source)] == ["--name-only"]


def test_guard_judges_a_literal_outside_a_call_by_its_statement(tmp_path):
    assert _members_of(tmp_path, 'LS = ("ls-files", "-z", "--", "*.md")\n') == []
    assert [m.token for m in _members_of(tmp_path, 'LS = ("ls-files", "--", "*.md")\n')] == ["ls-files"]


def test_guard_reads_words_of_a_shell_string(tmp_path):
    assert [m.token for m in _members_of(tmp_path, 'run("git ls-tree -r HEAD")\n')] == ["ls-tree"]
    assert _members_of(tmp_path, 'run("git ls-tree -r -z HEAD")\n') == []


def test_guard_ignores_docstrings_and_fstring_message_text(tmp_path):
    source = (
        'def f(x):\n    """Reads git ls-files --name-only output."""\n'
        '    raise SystemExit(f"`git ls-tree {x}` failed")\n'
    )
    assert _members_of(tmp_path, source) == []


def test_guard_refuses_the_pre_828_slug_rename_gate_verbatim(tmp_path):
    source = ('def check_slug_rename_gate():\n'
              '    out = _git("diff", "--cached", "--name-status", "-M", "--", "project/features/")\n')
    members = _members_of(tmp_path, source, "scripts/validate_features.py")
    assert [str(m) for m in members] == [
        "scripts/validate_features.py:2 (check_slug_rename_gate): `--name-status` without `-z` "
        "and no core.quotePath=false in the file"]
    fixed = source.replace('_git("diff", ', '_git("diff", "-z", ')
    assert _members_of(tmp_path, fixed, "scripts/validate_features.py") == []


def test_selector_excludes_top_level_tests(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text('run(["git", "ls-files"])\n', encoding="utf-8")
    members = _members_of(tmp_path, 'run(["git", "ls-files"])\n')
    assert [m.path for m in members] == ["scripts/tool.py"]


def test_selector_skips_untracked_python(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "tracked.py").write_text('run(["git", "ls-files"])\n', encoding="utf-8")
    (tmp_path / "scripts" / "untracked.py").write_text('run(["git", "ls-files"])\n', encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "scripts/tracked.py"], check=True)
    assert [p.name for p in python_files(tmp_path)] == ["tracked.py"]
    assert [m.path for m in find_members(tmp_path)] == ["scripts/tracked.py"]


def test_a_second_site_under_an_allowlisted_key_fails(tmp_path):
    members = _members_of(tmp_path, 'def f():\n    run(["ls-files"])\n    run(["ls-files"])\n')
    allow = {("scripts/tool.py", "f", "ls-files"): (1, "synthetic")}
    assert evaluate(members, allow) == [
        "allowlist entry ('scripts/tool.py', 'f', 'ls-files') expects 1 site(s), found 2"]


def test_a_repaired_allowlisted_site_makes_its_entry_stale(tmp_path):
    members = _members_of(tmp_path, 'def f():\n    run(["ls-files", "-z"])\n')
    allow = {("scripts/tool.py", "f", "ls-files"): (1, "synthetic")}
    assert evaluate(members, allow) == [
        "allowlist entry ('scripts/tool.py', 'f', 'ls-files') expects 1 site(s), found 0 (stale: remove the entry)"]
