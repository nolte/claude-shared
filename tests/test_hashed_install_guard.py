"""Class guard: no unhashed package install in the bootstrap or in CI (#904, #908).

Guard origin (spec/project/defect-class-guards/ G5): #904, #908. #904 moved the
CI and audit installs onto hashed locks by a sweep; #908 found the sweep had
missed ``task install``, which still ran ``pip install --upgrade pip`` and two
``pip install -r`` lines without ``--require-hashes``, so every developer venv
was built from whatever the index served that day. Nothing refused a new
unhashed install, so the class stayed open after each sweep. This guard runs
in the required ``test`` check (plain ``pytest tests``).

Selector (G6). ``Taskfile.yml`` plus every ``*.yml`` / ``*.yaml`` file tracked
below ``.github/`` (``git -C ROOT ls-files``), so a new workflow or composite
action joins by being committed, not by being named here. Only the selector's
git path exists: without git the guard fails instead of passing on an empty set.

Commands versus prose. Each selected file is parsed as YAML (``yaml.compose``,
which keeps source line numbers), and only string values that the runner
executes as shell are read: values of a ``run``, ``cmd``, ``sh`` or ``defer``
key at any depth, and string items of a ``cmds`` list. A ``desc``, ``summary``,
``name`` or any other key's text is never read, and YAML ``#`` comments aren't
part of the parsed document. Inside a command string, shell ``#`` comments are
dropped (``shlex`` comment handling, so a quoted ``#`` survives), backslash
continuations are joined into one logical line reported at its first physical
line, and the body of a heredoc (``<<EOF`` ... ``EOF``) is skipped as data.
Each logical line is split into simple commands at ``;``, ``&&``, ``||``,
``|``, ``&`` and parentheses; leading ``VAR=value`` assignments and the
wrappers ``sudo``, ``env``, ``exec``, ``command``, ``time`` are stripped.

Predicate (G3). A simple command is a class member when it

1. is ``pip install`` / ``pipN[.M] install`` (any path, e.g.
   ``.sbom-venv/bin/pip``), ``pythonN[.M] -m pip install`` (any path and
   interpreter options before ``-m``), or ``uv pip install`` / ``uv pip sync``,
   and it names something to install (a positional argument, ``-r`` /
   ``--requirement``, ``-e`` / ``--editable``) but carries no
   ``--require-hashes``; or
2. runs a package without a lock at all: ``uvx``, ``uv tool run``,
   ``uv tool install``, ``pipx install``, ``pipx run``. These have no hash
   mode, so any use is a member.

``pip install --upgrade pip`` is a member: it fetches pip itself from the index
unverified, which is exactly the line #908 removed. ``pip install .`` and
``pip install -e .`` are members too: the local project needs no download, but
its build backend (build isolation) and its declared dependencies do, all
unhashed. Neither occurs in the selected files today (the ``.gitignore`` note
about ``pip install .`` describes a manual developer step, outside the
selector), so there is no allowlist (G4). A future legitimate member must be
added as a named allowlist entry with its reason, and a stale entry must fail.

The message names ``file:line`` and the offending command.

Not covered (check by hand):

- ``spec/project/taskfile/templates/*.yml`` and every other tracked YAML
  outside ``Taskfile.yml`` and ``.github/``; the remote task files that
  ``Taskfile.yml`` ``includes``; shell scripts (``scripts/*.sh``) and
  Dockerfiles;
- hash checking enabled without the flag (``PIP_REQUIRE_HASHES``,
  ``UV_REQUIRE_HASHES``, ``pip.conf``, or pip's implicit hash mode when a
  requirement file carries ``--hash``): the guard demands the explicit flag;
- install arguments hidden behind a variable or a template expansion
  (``pip install $ARGS``), commands built with ``eval`` / ``bash -c``, and
  pip global options with a separate value written before the subcommand
  (``pip --log x install``);
- installs a ``uses:`` action performs (``actions/setup-python``'s own pip,
  third-party install actions), and ``actions/github-script`` bodies;
- whether the hashed lock itself is complete (that is ``pip``'s job at install
  time) and whether ``--require-hashes`` is honoured by the tool version run.
"""

from __future__ import annotations

import re
import shlex
import subprocess
from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[1]

COMMAND_KEYS = frozenset({"run", "cmd", "sh", "defer"})
LIST_COMMAND_KEYS = frozenset({"cmds"})
WRAPPERS = frozenset({"sudo", "env", "exec", "command", "time"})
SEPARATORS = frozenset({";", "&&", "||", "|", "&", "(", ")", ";;", "|&"})
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PIP = re.compile(r"^pip[0-9.]*$")
PYTHON = re.compile(r"^python[0-9.]*$")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
INSTALL_TARGET_OPTIONS = frozenset({"-r", "--requirement", "-e", "--editable"})
# Every package runner below has no hash mode, so any use is a class member.
UNLOCKED_RUNNERS = {
    ("uvx",): "uvx",
    ("uv", "tool", "run"): "uv tool run",
    ("uv", "tool", "install"): "uv tool install",
    ("pipx", "install"): "pipx install",
    ("pipx", "run"): "pipx run",
}


# --- selector -----------------------------------------------------------------


def selected_files(root: Path = ROOT) -> list[str]:
    """``Taskfile.yml`` and every tracked ``*.yml``/``*.yaml`` under ``.github/``."""
    listed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", "Taskfile.yml", ".github/"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split("\0")
    return sorted(
        rel
        for rel in listed
        if rel == "Taskfile.yml"
        or (rel.startswith(".github/") and PurePosixPath(rel).suffix in {".yml", ".yaml"})
    )


# --- commands, as the runner sees them -------------------------------------------


def _scalar_lines(node: yaml.ScalarNode) -> list[tuple[int, str]]:
    """(1-based source line, text) for each line of a command scalar.

    A literal block (``|``) maps line for line, starting on the line after the
    indicator. Any other style (plain, quoted, folded) is reported at the line
    the scalar starts on, joined into one line where YAML folded it.
    """
    if node.style == "|":
        first = node.start_mark.line + 2
        return [(first + i, line) for i, line in enumerate(node.value.split("\n"))]
    return [(node.start_mark.line + 1, node.value.replace("\n", " "))]


def command_scalars(text: str) -> list[yaml.ScalarNode]:
    """Every scalar the runner executes as shell, in document order."""
    found: list[yaml.ScalarNode] = []

    def walk(node: yaml.Node | None) -> None:
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                name = key.value if isinstance(key, yaml.ScalarNode) else None
                if name in COMMAND_KEYS and isinstance(value, yaml.ScalarNode):
                    found.append(value)
                elif name in LIST_COMMAND_KEYS and isinstance(value, yaml.SequenceNode):
                    for item in value.value:
                        if isinstance(item, yaml.ScalarNode):
                            found.append(item)
                        else:
                            walk(item)
                else:
                    walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for document in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(document)
    return found


def logical_lines(lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Join backslash continuations and drop heredoc bodies; keep the first line number."""
    out: list[tuple[int, str]] = []
    pending: tuple[int, str] | None = None
    heredoc_end: str | None = None
    for number, raw in lines:
        if heredoc_end is not None:
            if raw.strip() == heredoc_end:
                heredoc_end = None
            continue
        start, text = pending if pending else (number, "")
        text += raw
        if text.endswith("\\"):
            pending = (start, text[:-1] + " ")
            continue
        pending = None
        out.append((start, text))
        marker = HEREDOC.search(text)
        if marker:
            heredoc_end = marker.group(2)
    if pending:
        out.append(pending)
    return out


def simple_commands(line: str) -> list[list[str]]:
    """Split one logical shell line into simple commands, comments dropped."""
    lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:  # unbalanced quote: fall back to a plain split
        tokens = line.split("#", 1)[0].split()
    commands: list[list[str]] = [[]]
    for token in tokens:
        if token in SEPARATORS:
            commands.append([])
        else:
            commands[-1].append(token)
    return [command for command in commands if command]


def _strip_prefix(tokens: list[str]) -> list[str]:
    index = 0
    while index < len(tokens) and (
        ASSIGNMENT.match(tokens[index]) or tokens[index] in WRAPPERS
    ):
        index += 1
    return tokens[index:]


def _after_subcommand(args: list[str], subcommands: tuple[str, ...]) -> list[str] | None:
    """Arguments after the first non-option token, if that token is a wanted subcommand."""
    for index, arg in enumerate(args):
        if arg.startswith("-"):
            continue
        return args[index + 1 :] if arg in subcommands else None
    return None


def _installs_something(args: list[str]) -> bool:
    return any(
        not arg.startswith("-") or arg.split("=", 1)[0] in INSTALL_TARGET_OPTIONS
        for arg in args
    )


def _unlocked_runner(tokens: list[str]) -> str | None:
    """The runner's label when `tokens` start one of UNLOCKED_RUNNERS."""
    words = [PurePosixPath(tokens[0]).name, *tokens[1:]]
    for prefix, label in UNLOCKED_RUNNERS.items():
        if tuple(words[: len(prefix)]) == prefix:
            return label
    return None


def _install_args(tokens: list[str]) -> list[str] | None:
    """Arguments after ``install``/``sync`` when `tokens` is a pip or uv pip install."""
    program = PurePosixPath(tokens[0]).name
    if PIP.match(program):
        return _after_subcommand(tokens[1:], ("install",))
    if program == "uv":
        pip_args = _after_subcommand(tokens[1:], ("pip",))
        return None if pip_args is None else _after_subcommand(pip_args, ("install", "sync"))
    if PYTHON.match(program):
        rest = tokens[1:]
        for index, arg in enumerate(rest):
            if arg == "-mpip":
                return _after_subcommand(rest[index + 1 :], ("install",))
            if arg == "-m":
                module = rest[index + 1 : index + 2]
                if module == ["pip"]:
                    return _after_subcommand(rest[index + 2 :], ("install",))
                return None
            if not arg.startswith("-"):
                return None  # running a script, not a module
    return None


def violation(tokens: list[str]) -> str | None:
    """Why this simple command is a class member, or None when it isn't one."""
    tokens = _strip_prefix(tokens)
    if not tokens:
        return None
    runner = _unlocked_runner(tokens)
    if runner:
        return f"{runner} runs a package without a hashed lock"
    install_args = _install_args(tokens)
    if install_args is None or not _installs_something(install_args):
        return None
    if "--require-hashes" in install_args:
        return None
    return "installs without --require-hashes"


def recognised(tokens: list[str]) -> bool:
    """True for every install or runner command the predicate inspects, member or not."""
    tokens = _strip_prefix(tokens)
    return bool(tokens) and (
        _unlocked_runner(tokens) is not None or _install_args(tokens) is not None
    )


def findings_in_text(rel: str, text: str) -> list[str]:
    """``file:line: reason: command`` for every class member in one selected file."""
    problems = []
    for node in command_scalars(text):
        for number, line in logical_lines(_scalar_lines(node)):
            for tokens in simple_commands(line):
                reason = violation(tokens)
                if reason:
                    problems.append(f"{rel}:{number}: {reason}: {' '.join(tokens)}")
    return problems


def install_sites(rel: str, text: str) -> list[tuple[str, int]]:
    """(file, line) of every install or runner command the walk recognises, member or not."""
    return [
        (rel, number)
        for node in command_scalars(text)
        for number, line in logical_lines(_scalar_lines(node))
        for tokens in simple_commands(line)
        if recognised(tokens)
    ]


def repository_findings(root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    for rel in selected_files(root):
        problems += findings_in_text(rel, (root / rel).read_text(encoding="utf-8"))
    return problems


# --- the guard ------------------------------------------------------------------


def test_no_unhashed_install_in_taskfile_or_github():
    problems = repository_findings()
    assert problems == [], (
        "unhashed package installs in the bootstrap or CI; install from a hashed "
        "lock with --require-hashes (#904, #908):\n" + "\n".join(problems)
    )


def test_selector_reaches_the_taskfile_and_workflows():
    """G6 positive control: the selector is non-empty and holds the known carriers."""
    files = selected_files()
    assert "Taskfile.yml" in files
    assert ".github/workflows/ci.yml" in files
    assert ".github/workflows/audit-gates.yml" in files
    assert all(f == "Taskfile.yml" or f.startswith(".github/") for f in files)


def test_walk_recognises_the_existing_hashed_installs():
    """The command walk reaches the real installs, so a green run isn't an empty walk."""
    sites: list[tuple[str, int]] = []
    for rel in ("Taskfile.yml", ".github/workflows/ci.yml", ".github/workflows/audit-gates.yml"):
        sites += install_sites(rel, (ROOT / rel).read_text(encoding="utf-8"))
    files = {rel for rel, _ in sites}
    assert files == {
        "Taskfile.yml",
        ".github/workflows/ci.yml",
        ".github/workflows/audit-gates.yml",
    }
    assert len(sites) >= 8, sites


# --- the predicate, on synthetic inputs -------------------------------------------

# Verbatim shape of develop's install task before #908 (ad2f4e12, lines 45-59).
PRE_908_TASKFILE = """\
version: '3'

tasks:
  install:
    desc: |
      Create the project-local virtual environment and run
      pip install -r requirements.txt without hashes, as prose.
    cmds:
      - python3 -m venv .venv
      - .venv/bin/python -m pip install --upgrade pip
      - .venv/bin/python -m pip install -r requirements.txt
      - .venv/bin/python -m pip install -r requirements-dev.txt
      - 'echo "Virtual environment ready: source .venv/bin/activate"'
"""


def test_pre_908_install_task_is_red():
    assert findings_in_text("Taskfile.yml", PRE_908_TASKFILE) == [
        "Taskfile.yml:10: installs without --require-hashes: "
        ".venv/bin/python -m pip install --upgrade pip",
        "Taskfile.yml:11: installs without --require-hashes: "
        ".venv/bin/python -m pip install -r requirements.txt",
        "Taskfile.yml:12: installs without --require-hashes: "
        ".venv/bin/python -m pip install -r requirements-dev.txt",
    ]


def _workflow(run: str) -> str:
    body = "\n".join(f"          {line}" if line else "" for line in run.splitlines())
    return (
        "on: push\n"
        "jobs:\n"
        "  build:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      # pip install -r unhashed.txt in a YAML comment\n"
        "      - name: pip install -r prose-in-a-name.txt\n"
        "        run: |\n"
        f"{body}\n"
    )


def _findings(run: str) -> list[str]:
    return findings_in_text(".github/workflows/x.yml", _workflow(run))


def test_hashed_installs_pass():
    assert _findings(
        "pip install --require-hashes -r requirements-dev.lock.txt\n"
        "python3 -m pip install --quiet --require-hashes -r a.lock.txt\n"
        "uv pip install --python .venv --require-hashes -r a.lock.txt\n"
        ".sbom-venv/bin/pip install --quiet --require-hashes \\\n"
        "  -r a.lock.txt \\\n"
        "  -r b.lock.txt\n"
        "pip --version\n"
        "pip install\n"
        "python3 scripts/pip install -r x.txt\n"
    ) == []


def test_unhashed_requirement_file_is_flagged_with_its_line():
    problems = _findings("echo start\npip3 install -r requirements.txt\n")
    assert problems == [
        ".github/workflows/x.yml:10: installs without --require-hashes: "
        "pip3 install -r requirements.txt"
    ]


def test_continuation_without_the_flag_is_flagged_at_its_first_line():
    problems = _findings("echo start\nuv pip install --python .venv \\\n  -r a.lock.txt\n")
    assert problems == [
        ".github/workflows/x.yml:10: installs without --require-hashes: "
        "uv pip install --python .venv -r a.lock.txt"
    ]


def test_package_args_upgrades_and_local_projects_are_flagged():
    problems = _findings(
        "pip install requests==2.0\n"
        "python -m pip install --upgrade pip\n"
        "pip install -e .\n"
        "pip install .\n"
        "uv pip sync requirements.txt\n"
        "cd x && FOO=1 sudo python3.14 -I -m pip install yq\n"
    )
    assert [p.split(": ", 1)[0] for p in problems] == [
        f".github/workflows/x.yml:{n}" for n in range(9, 15)
    ]


def test_unlocked_runners_are_flagged():
    problems = _findings(
        "uvx ruff check .\n"
        "uv tool run ruff\n"
        "uv tool install pre-commit\n"
        "pipx run cowsay\n"
        "echo ok | uvx --from x y\n"
    )
    assert len(problems) == 5
    assert problems[0] == (
        ".github/workflows/x.yml:9: uvx runs a package without a hashed lock: uvx ruff check ."
    )


def test_comments_prose_and_heredocs_are_not_flagged():
    assert _findings(
        "# pip install -r requirements.txt\n"
        "echo done  # then uvx something\n"
        "echo 'pip install -r quoted.txt'\n"
        "cat <<'EOF' > notes.md\n"
        "pip install -r heredoc-body.txt\n"
        "uvx heredoc\n"
        "EOF\n"
    ) == []
    taskfile = (
        "version: '3'\n"
        "tasks:\n"
        "  docs:\n"
        "    desc: run uvx mkdocs or pip install -r docs/requirements.txt\n"
        "    summary: |\n"
        "      pip install -r requirements.txt\n"
        "    cmds:\n"
        "      - task: install\n"
        "      - echo built\n"
    )
    assert findings_in_text("Taskfile.yml", taskfile) == []


def test_taskfile_command_shapes_are_all_read():
    taskfile = (
        "version: '3'\n"
        "vars:\n"
        "  V:\n"
        "    sh: pip install x\n"
        "tasks:\n"
        "  a:\n"
        "    cmds:\n"
        "      - cmd: pip install -r a.txt\n"
        "      - defer: uvx cleanup\n"
        "      - |\n"
        "        echo one\n"
        "        pip install -r b.txt\n"
    )
    assert [p.split(": ", 1)[0] for p in findings_in_text("Taskfile.yml", taskfile)] == [
        "Taskfile.yml:4",
        "Taskfile.yml:8",
        "Taskfile.yml:9",
        "Taskfile.yml:12",
    ]
