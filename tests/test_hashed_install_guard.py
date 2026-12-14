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
key at any depth, and string items of a ``cmds``, ``status`` or
``preconditions`` list (Taskfile runs all three through its shell). A ``cmds``
item that YAML parsed as a mapping without any of ``cmd``, ``task``,
``defer``, ``for`` is a finding of its own (``cmds entry is not a command``):
it is what an unquoted command containing ``: `` turns into (``--only-binary
:all: -r x``), and the walk would otherwise read nothing from it. A ``desc``,
``summary``, ``name`` or any other key's text is never read, and YAML ``#``
comments aren't part of the parsed document. Inside a command string, shell
``#`` comments are dropped (``shlex`` comment handling, so a quoted ``#``
survives), backslash continuations are joined into one logical line reported
at its first physical line, and the body of a heredoc is skipped as data. A
heredoc opens only at an unquoted ``<<WORD`` / ``<<-WORD`` operator token
outside a comment (a here-string ``<<<`` opens none), and only when a line
equal to ``WORD`` closes it later in the same string; without that closing
line nothing is skipped, so a stray ``<<`` can't silence the rest of a block.

Each logical line is split into simple commands at ``;``, ``&&``, ``||``,
``|``, ``&``, ``;;``, parentheses (so ``$( cmd )`` and a function body after
``f()`` are read) and unquoted backticks (`` `cmd` ``). Redirections are
dropped wherever they stand, with their target word and a leading file
descriptor (``>log``, ``2>&1``, ``<in``), so ``>log pip install x`` is read
and a redirect target isn't taken for a package. Before the program, the
guard strips, in any order and repeatedly:

- the reserved words ``!``, ``{``, ``}``, ``if``, ``then``, ``else``,
  ``elif``, ``do``, ``while``, ``until`` (so ``do pip install x`` inside a
  loop, ``! pip install x`` and ``{ pip install x; }`` are read);
- leading ``VAR=value`` assignments;
- the wrappers ``sudo``, ``doas``, ``env``, ``exec``, ``command``, ``time``,
  ``timeout``, ``nice``, ``nohup``, ``stdbuf`` and ``xargs`` (any path), with
  their options: every ``-x`` / ``--long`` option is skipped, the options
  that take a separate value skip that value too (``sudo -u root``,
  ``env -u VAR``, ``nice -n 5``, ``xargs -n 1``, listed in ``WRAPPERS``), and
  ``timeout`` skips its duration operand. After ``xargs`` the install's
  arguments come from stdin, so ``xargs pip install`` counts as naming
  something to install.

Program names are matched on their last path component (``/`` or ``\\``) with
a trailing ``.exe`` dropped.

Predicate (G3). A simple command is a class member when it

1. is ``pip install`` / ``pip download`` / ``pip wheel`` (``pipN[.M]`` too,
   any path, e.g. ``.sbom-venv/bin/pip``), the same through
   ``pythonN[.M] -m pip`` or the Windows launcher ``py -m pip`` (any path and
   interpreter options before ``-m``, including ``-X opt`` / ``-W arg`` with
   their separate value and clustered flags like ``-Im pip``), or
   ``uv pip install`` / ``uv pip sync``, and it names something to fetch (a
   positional argument, ``-r`` / ``--requirement``, ``-e`` /
   ``--editable``) but carries no ``--require-hashes``. ``pip download`` and
   ``pip wheel`` are members because they fetch and, for an sdist, build
   packages from the index exactly like ``pip install``. Interpreter names
   include the free-threaded build (``python3.14t``); or
2. runs a package without a lock at all: ``uvx``, ``uv tool run``,
   ``uv tool install``, ``uv tool upgrade``, ``uv add``, ``pipx install``,
   ``pipx run``, ``pipx inject``, ``pipx upgrade``, ``pipx upgrade-all``.
   These have no hash mode, so any use is a member; or
3. is ``uv run`` that resolves outside a lock: with ``--with`` /
   ``--with-editable`` / ``--with-requirements`` or ``--script`` before the
   command (always, since those packages and a script's inline dependencies
   aren't in the project lock), or without ``--locked`` / ``--frozen``. This
   repository has no ``uv.lock`` and ``pyproject.toml`` declares
   dependencies, so a plain ``uv run`` resolves and installs them from the
   index without hashes; ``--locked`` / ``--frozen`` make it fail instead of
   resolving freely. Options after the command (``uv run -- python --with
   x``) belong to the command and aren't read; or
4. is ``pythonN[.M] -m venv --upgrade-deps``, which upgrades the new venv's
   ``pip`` (and on older Pythons ``setuptools``) from the index without
   hashes, the same fetch as the ``pip install --upgrade pip`` #908 removed.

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
- ``.pre-commit-config.yaml`` ``additional_dependencies``: outside the
  selector, and pre-commit installs them with plain ``pip`` and offers no
  hash mode, so there is no hashed form to demand;
- installs a reusable workflow performs from its inputs (a job's ``uses:``
  plus ``with: requirements: ...``, e.g. the ``docs/requirements.txt`` handed
  to ``reusable-mkdocs.yaml`` in ``.github/workflows/release-cd-deliver-docs.yml``):
  the guard sees only the ``with:`` data, the ``pip install`` runs in the
  called workflow in another repository at its pinned commit;
- installs a ``uses:`` action performs (``actions/setup-python``'s own pip,
  third-party install actions), and ``actions/github-script`` bodies;
- ``pip-audit -r``: it resolves the named manifests into a throwaway virtual
  environment without hashes, but auditing the unhashed source manifests is
  that tool's deliberate use here (the ``audit`` task and
  ``.github/workflows/audit-gates.yml``); its own install comes from a hashed
  lock, which this guard does check;
- hash checking enabled without the flag (``PIP_REQUIRE_HASHES``,
  ``UV_REQUIRE_HASHES``, ``pip.conf``, or pip's implicit hash mode when a
  requirement file carries ``--hash``): the guard demands the explicit flag;
- an interpreter or tool held in a variable or a template expansion
  (``"$PY" -m pip install``, ``${{ steps.x.outputs.python-path }} -m pip``,
  ``$PIP install``): the program's name is only known at run time, so the
  guard can't tell it is pip;
- install arguments hidden behind a variable or a template expansion
  (``pip install $ARGS``), commands built with ``eval`` / ``bash -c`` /
  ``env -S``, and global options with a separate value written before the
  subcommand (``pip --log x install``, ``uv --directory x run``);
- a heredoc body fed to a shell (``bash <<EOF``, ``ssh host sh -s <<'EOF'``):
  the body is data to the guard and skipped, as every heredoc body is;
  telling a shell's stdin from a file's content would need the receiving
  program's semantics;
- backticks inside double quotes (``echo "`pip install x`"``): the quotes
  make it one word, which the guard reads as an argument, not a command;
- ``uv run`` exempted by ``UV_LOCKED`` / ``UV_FROZEN`` in the environment
  instead of the flag: the guard demands the explicit flag, as for hashes;
- ``uv venv --seed`` and ``virtualenv`` seeding pip from the index;
- reserved words and wrappers beyond the lists above (``case`` patterns
  aside, which the parenthesis split already reads), and a heredoc whose
  delimiter isn't a plain word;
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
# Taskfile lists whose string items are shell: ``cmds``, and the ``status`` and
# ``preconditions`` checks (a mapping item, ``- sh: ...``, is walked instead).
LIST_COMMAND_KEYS = frozenset({"cmds", "status", "preconditions"})
# A mapping item of a ``cmds`` list must carry one of these keys to be a
# command. Without one it is usually an unquoted command whose ``: `` (as in
# ``--only-binary :all: -r x``) made YAML read it as a mapping.
TASKFILE_CMD_KEYS = frozenset({"cmd", "task", "defer", "for"})
# Shell reserved words that can stand before a command in the same simple
# command once the line is split at the operators: ``! cmd``, ``{ cmd; }``,
# ``if cmd``, ``then cmd``, ``do cmd`` and so on.
RESERVED_WORDS = frozenset({"!", "{", "}", "if", "then", "else", "elif", "do", "while", "until"})
# Command wrappers that run their operand as a command, each with
# (short options taking a separate value, long options taking a separate value,
# positional operands before the command). Any other ``-option`` is a flag.
WRAPPERS: dict[str, tuple[str, frozenset[str], int]] = {
    "sudo": (
        "CDgpRrTtUu",
        frozenset(
            {"--chdir", "--close-from", "--command-timeout", "--group", "--host",
             "--other-user", "--prompt", "--role", "--type", "--user"}
        ),
        0,
    ),
    "doas": ("Cu", frozenset(), 0),
    "env": ("CSu", frozenset({"--chdir", "--split-string", "--unset"}), 0),
    "exec": ("a", frozenset(), 0),
    "command": ("", frozenset(), 0),
    "time": ("fo", frozenset({"--format", "--output"}), 0),
    "timeout": ("ks", frozenset({"--kill-after", "--signal"}), 1),
    "nice": ("n", frozenset({"--adjustment"}), 0),
    "nohup": ("", frozenset(), 0),
    "stdbuf": ("eio", frozenset({"--error", "--input", "--output"}), 0),
    "xargs": (
        "aEdILnPs",
        frozenset({"--arg-file", "--delimiter", "--max-args", "--max-chars", "--max-procs"}),
        0,
    ),
}
SEPARATORS = frozenset({";", "&&", "||", "|", "&", "(", ")", "()", ";;", "|&", ";&", ";;&"})
# Redirection operators as shlex splits them; each takes the next word as target.
REDIRECTIONS = frozenset({">", ">>", "<", ">&", "<&", "&>", "&>>", "<>", ">|", "<<", "<<<"})
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PIP = re.compile(r"^pip[0-9.]*$", re.IGNORECASE)
PYTHON = re.compile(r"^(python[0-9.]*t?|py)$", re.IGNORECASE)
HEREDOC_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*")
INSTALL_TARGET_OPTIONS = frozenset({"-r", "--requirement", "-e", "--editable"})
# pip subcommands that fetch packages from the index, and how the message names them.
PIP_FETCHES = {"install": "installs", "download": "downloads", "wheel": "downloads"}
UV_PIP_FETCHES = {"install": "installs", "sync": "installs"}
# Every package runner below has no hash mode, so any use is a class member.
UNLOCKED_RUNNERS = {
    ("uvx",): "uvx",
    ("uv", "tool", "run"): "uv tool run",
    ("uv", "tool", "install"): "uv tool install",
    ("uv", "tool", "upgrade"): "uv tool upgrade",
    ("uv", "add"): "uv add",
    ("pipx", "install"): "pipx install",
    ("pipx", "run"): "pipx run",
    ("pipx", "inject"): "pipx inject",
    ("pipx", "upgrade"): "pipx upgrade",
    ("pipx", "upgrade-all"): "pipx upgrade-all",
}
# ``uv run`` options that add packages outside any project lock, resolved from
# the index without hashes, whatever else is given.
UV_RUN_WITH = frozenset({"--with", "--with-editable", "--with-requirements", "--script"})
# ``uv run`` options that keep it on the project lock (fail instead of resolving).
UV_RUN_LOCKED = frozenset({"--locked", "--frozen"})
# ``uv run`` options taking a separate value, so the scan for UV_RUN_WITH does
# not stop at an option's value as if it were the command.
UV_RUN_VALUE_OPTIONS = frozenset(
    {"--cache-dir", "--color", "--config-file", "--config-setting", "-C",
     "--default-index", "--directory", "--env-file", "--exclude-newer", "--extra",
     "--extra-index-url", "--find-links", "-f", "--group", "--index",
     "--index-strategy", "--index-url", "-i", "--keyring-provider", "--link-mode",
     "--no-binary-package", "--no-build-package", "--no-group", "--only-group",
     "--package", "--prerelease", "--project", "--python", "-p",
     "--python-platform", "--refresh-package", "--reinstall-package",
     "--resolution", "--upgrade-package", "-P", *UV_RUN_WITH}
)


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


def _render(node: yaml.Node) -> str:
    """Source-like text of a small YAML node, for a finding's message."""
    if isinstance(node, yaml.ScalarNode):
        return node.value
    if isinstance(node, yaml.MappingNode):
        return ", ".join(f"{_render(k)}: {_render(v)}" for k, v in node.value)
    if isinstance(node, yaml.SequenceNode):
        return "[" + ", ".join(_render(item) for item in node.value) + "]"
    return ""


def malformed_cmds(text: str) -> list[tuple[int, str]]:
    """(1-based line, rendered item) of every ``cmds`` mapping item that is no command.

    A ``cmds`` item mapping without ``cmd``, ``task``, ``defer`` or ``for`` is
    the shape an unquoted command containing ``: `` parses into. The shell
    never sees it as written, and the command walk would read nothing from
    it, so it must not pass silently.
    """
    found: list[tuple[int, str]] = []

    def walk(node: yaml.Node | None) -> None:
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                name = key.value if isinstance(key, yaml.ScalarNode) else None
                if name == "cmds" and isinstance(value, yaml.SequenceNode):
                    for item in value.value:
                        if isinstance(item, yaml.MappingNode) and not any(
                            isinstance(k, yaml.ScalarNode) and k.value in TASKFILE_CMD_KEYS
                            for k, _ in item.value
                        ):
                            found.append((item.start_mark.line + 1, _render(item)))
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for document in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(document)
    return found


def shell_tokens(line: str) -> list[str]:
    """Shell words and operators of one logical line; comments and quotes removed."""
    lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:  # unbalanced quote: fall back to a plain split
        return line.split("#", 1)[0].split()


def heredoc_terminators(tokens: list[str]) -> list[frozenset[str]]:
    """For each heredoc the line opens, in order, the lines that would close it.

    Only a ``<<`` operator token opens one: a quoted or commented ``<<`` is no
    token at all, and a here-string ``<<<`` is skipped. ``<<-WORD`` reaches
    here as ``<<`` plus ``-WORD`` (``-`` isn't a shlex operator character), and
    ``<< -WORD`` looks the same, so both ``WORD`` and ``-WORD`` close it.
    """
    found: list[frozenset[str]] = []
    for index, token in enumerate(tokens):
        if not token.startswith("<<") or token.startswith("<<<"):
            continue
        word = token[2:] or (tokens[index + 1] if index + 1 < len(tokens) else "")
        word = word.strip("'\"\\")  # the quote-preserving fallback split
        bare = word[1:] if word.startswith("-") else word
        if HEREDOC_WORD.fullmatch(bare):
            found.append(frozenset({word, bare}))
    return found


def logical_lines(lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Join backslash continuations and drop heredoc bodies; keep the first line number.

    A heredoc whose closing line never comes is not skipped: the shell would
    fail on it anyway, and skipping to the end would hide every later command.
    """
    out: list[tuple[int, str]] = []
    pending: tuple[int, str] | None = None
    index = 0
    while index < len(lines):
        number, raw = lines[index]
        index += 1
        start, text = pending if pending else (number, "")
        text += raw
        if text.endswith("\\"):
            pending = (start, text[:-1] + " ")
            continue
        pending = None
        out.append((start, text))
        for ends in heredoc_terminators(shell_tokens(text)):
            close = next(
                (k for k in range(index, len(lines)) if lines[k][1].strip() in ends), None
            )
            if close is None:
                break
            index = close + 1
    if pending:
        out.append(pending)
    return out


def simple_commands(line: str) -> list[list[str]]:
    """Split one logical shell line into simple commands, comments and redirections dropped."""
    commands: list[list[str]] = [[]]
    tokens = shell_tokens(line)
    index = 0
    while index < len(tokens):
        token = tokens[index]
        index += 1
        if token in SEPARATORS:
            commands.append([])
            continue
        if token in REDIRECTIONS:
            index += 1  # the target word
            if commands[-1] and commands[-1][-1].isdigit():
                commands[-1].pop()  # the file descriptor written before it (2>log)
            continue
        # An unquoted backtick substitution: shlex keeps the backticks on the
        # words (``v=`pip``, ``x`"), so each backtick starts a new command. A
        # quoted one stays inside a single word with spaces and is left alone.
        if "`" in token and " " not in token:
            for position, part in enumerate(token.split("`")):
                if position:
                    commands.append([])
                if part:
                    commands[-1].append(part)
            continue
        commands[-1].append(token)
    return [command for command in commands if command]


def _program(token: str) -> str:
    """The program's name: last ``/`` or ``\\`` path component, ``.exe`` dropped."""
    name = re.split(r"[\\/]", token)[-1]
    return name[:-4] if name.lower().endswith(".exe") else name


def _skip_wrapper(tokens: list[str], index: int, spec: tuple[str, frozenset[str], int]) -> int:
    """Index of the wrapped command: past the wrapper's options and operands."""
    short_values, long_values, operands = spec
    while index < len(tokens):
        token = tokens[index]
        if token == "--":
            index += 1
            break
        if token.startswith("--"):
            takes_value = "=" not in token and token in long_values
            index += 2 if takes_value else 1
        elif token.startswith("-"):  # a lone "-" (env) is a flag too
            index += 1
            for position, flag in enumerate(token[1:], start=2):
                if flag in short_values:
                    if position == len(token):  # value is the next token
                        index += 1
                    break
        else:
            break
    return min(index + operands, len(tokens))


def _strip_prefix(tokens: list[str]) -> tuple[list[str], bool]:
    """The command after reserved words, assignments and wrappers.

    The flag is True when an ``xargs`` wrapper supplies further arguments from
    stdin.
    """
    index = 0
    from_stdin = False
    while index < len(tokens):
        token = tokens[index]
        if token in RESERVED_WORDS or ASSIGNMENT.match(token):
            index += 1
            continue
        spec = WRAPPERS.get(_program(token))
        if spec is None:
            break
        from_stdin = from_stdin or _program(token) == "xargs"
        index = _skip_wrapper(tokens, index + 1, spec)
    return tokens[index:], from_stdin


def _subcommand(args: list[str], subcommands: dict[str, str]) -> tuple[str, list[str]] | None:
    """(subcommand, arguments after it) when the first non-option token is wanted."""
    for index, arg in enumerate(args):
        if arg.startswith("-"):
            continue
        return (arg, args[index + 1 :]) if arg in subcommands else None
    return None


def _installs_something(args: list[str]) -> bool:
    return any(
        not arg.startswith("-") or arg.split("=", 1)[0] in INSTALL_TARGET_OPTIONS
        for arg in args
    )


def _python_module(rest: list[str]) -> tuple[str, list[str]] | None:
    """(module, its arguments) for ``python [options] -m module ...``, else None.

    Skips interpreter options, including ``-X opt`` / ``-W arg`` with their
    separate value and clustered flags (``-Im pip``, ``-mpip``). ``-c`` code or
    a script path means no module runs.
    """
    index = 0
    while index < len(rest):
        arg = rest[index]
        index += 1
        if arg == "--" or not arg.startswith("-") or arg == "-":
            return None  # a script (or stdin) runs, not a module
        if arg.startswith("--"):
            continue  # --version and friends take no separate value
        for position, flag in enumerate(arg[1:], start=2):
            attached = arg[position:]
            if flag == "c":
                return None
            if flag in "XW":
                index += 0 if attached else 1
                break
            if flag == "m":
                if attached:
                    return attached, rest[index:]
                return (rest[index], rest[index + 1 :]) if index < len(rest) else None
    return None


def _uv_run(tokens: list[str]) -> str | None:
    """Label of a ``uv run`` that resolves outside a lock, else None.

    Only ``uv run``'s own options are read: they end at ``--`` or the command.
    """
    if _program(tokens[0]) != "uv":
        return None
    run = _subcommand(tokens[1:], {"run": "run"})
    if run is None:
        return None
    args = run[1]
    locked = False
    index = 0
    while index < len(args) and args[index].startswith("-") and args[index] != "--":
        option = args[index].split("=", 1)[0]
        if option in UV_RUN_WITH:
            return f"uv run {option}"
        locked = locked or option in UV_RUN_LOCKED
        index += 2 if args[index] in UV_RUN_VALUE_OPTIONS else 1
    return None if locked else "uv run without --locked/--frozen"


def _venv_upgrade_deps(tokens: list[str]) -> bool:
    """True for ``python -m venv ... --upgrade-deps``."""
    if not PYTHON.match(_program(tokens[0])):
        return False
    module = _python_module(tokens[1:])
    return module is not None and module[0] == "venv" and "--upgrade-deps" in module[1]


def _unlocked_runner(tokens: list[str]) -> str | None:
    """The runner's label when `tokens` start one of UNLOCKED_RUNNERS."""
    words = [_program(tokens[0]), *tokens[1:]]
    for prefix, label in UNLOCKED_RUNNERS.items():
        if tuple(words[: len(prefix)]) == prefix:
            return label
    return _uv_run(tokens)


def _fetch(tokens: list[str]) -> tuple[str, list[str]] | None:
    """(verb, arguments) when `tokens` is a pip / uv pip command that fetches packages."""
    program = _program(tokens[0])
    found: tuple[str, list[str]] | None = None
    if PIP.match(program):
        found = _subcommand(tokens[1:], PIP_FETCHES)
        return None if found is None else (PIP_FETCHES[found[0]], found[1])
    if program == "uv":
        pip = _subcommand(tokens[1:], {"pip": "pip"})
        found = None if pip is None else _subcommand(pip[1], UV_PIP_FETCHES)
        return None if found is None else (UV_PIP_FETCHES[found[0]], found[1])
    if PYTHON.match(program):
        module = _python_module(tokens[1:])
        if module is None or module[0] != "pip":
            return None
        found = _subcommand(module[1], PIP_FETCHES)
        return None if found is None else (PIP_FETCHES[found[0]], found[1])
    return None


def violation(tokens: list[str]) -> str | None:
    """Why this simple command is a class member, or None when it isn't one."""
    tokens, from_stdin = _strip_prefix(tokens)
    if not tokens:
        return None
    runner = _unlocked_runner(tokens)
    if runner:
        return f"{runner} runs a package without a hashed lock"
    if _venv_upgrade_deps(tokens):
        return "venv --upgrade-deps fetches pip without hashes"
    fetch = _fetch(tokens)
    if fetch is None:
        return None
    verb, args = fetch
    if not (from_stdin or _installs_something(args)):
        return None
    if "--require-hashes" in args:
        return None
    return f"{verb} without --require-hashes"


def recognised(tokens: list[str]) -> bool:
    """True for every install or runner command the predicate inspects, member or not."""
    tokens, _ = _strip_prefix(tokens)
    return bool(tokens) and (
        _unlocked_runner(tokens) is not None
        or _venv_upgrade_deps(tokens)
        or _fetch(tokens) is not None
    )


def findings_in_text(rel: str, text: str) -> list[str]:
    """``file:line: reason: command`` for every class member in one selected file."""
    problems = [
        f"{rel}:{number}: cmds entry is not a command: {item}"
        for number, item in malformed_cmds(text)
    ]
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


# --- regressions from the #908 diff review --------------------------------------


def _flagged_lines(run: str) -> list[int]:
    return [int(p.split(": ", 1)[0].rsplit(":", 1)[1]) for p in _findings(run)]


def test_reserved_words_before_the_command_are_read():
    run = (
        "for i in 1 2 3; do pip install x && break; done\n"
        "! pip install x\n"
        "{ pip install x; }\n"
        "if pip install x; then echo ok; fi\n"
        "if true; then pip install x; fi\n"
        "if false; then :; else pip install x; fi\n"
        "if false; then :; elif pip install x; then :; fi\n"
        "while pip install x; do :; done\n"
        "until pip install x; do :; done\n"
        "(pip install x)\n"
        "case $a in b) pip install x ;; esac\n"
    )
    assert _flagged_lines(run) == list(range(9, 20))


def test_reserved_words_alone_are_not_installs():
    assert _findings(
        "for pkg in pip install x; do echo \"$pkg\"; done\n"
        "if [ -f x ]; then echo pip install x; fi\n"
    ) == []


def test_wrappers_with_options_and_operands_are_stripped():
    run = (
        "sudo -H pip install x\n"
        "sudo -u root -E pip install x\n"
        "sudo -Hu root pip install x\n"
        "env -i pip install x\n"
        "env -u HOME FOO=1 pip install x\n"
        "env - pip install x\n"
        "/usr/bin/env -- pip install x\n"
        "timeout 60 pip install x\n"
        "timeout -k 5 -s TERM 60 pip install x\n"
        "nice -n 5 pip install x\n"
        "nohup nice pip install x\n"
        "stdbuf -o L pip install x\n"
        "time -p pip install x\n"
        "exec -a name pip install x\n"
        "doas -u root pip install x\n"
        "sudo timeout 60 env -i python3 -m pip install x\n"
    )
    assert _flagged_lines(run) == list(range(9, 25))


def test_xargs_supplies_install_arguments_from_stdin():
    problems = _findings(
        "cat pkgs.txt | xargs pip install\n"
        "cat pkgs.txt | xargs -n 1 -P 4 pip install\n"
        "cat locks.txt | xargs -I{} pip install --require-hashes -r {}\n"
    )
    assert [p.split(": ", 1)[0] for p in problems] == [
        ".github/workflows/x.yml:9",
        ".github/workflows/x.yml:10",
    ]


def test_wrapped_hashed_installs_pass():
    assert _findings(
        "sudo -H pip install --require-hashes -r a.lock.txt\n"
        "timeout 60 python3 -m pip install --require-hashes -r a.lock.txt\n"
        "command -v pip\n"
        "env -i pip --version\n"
    ) == []


def test_only_a_real_heredoc_skips_lines():
    run = (
        'tr a b <<< "hi"\n'
        "pip install here-string\n"
        "echo hi # cat <<EOF\n"
        "pip install comment\n"
        "echo 'cat <<EOF'\n"
        "pip install quoted\n"
        'echo "x <<EOF"\n'
        "pip install double-quoted\n"
        "echo $((1<<2))\n"
        "pip install arithmetic\n"
        "cat <<NEVER_CLOSED\n"
        "pip install unclosed\n"
    )
    assert _flagged_lines(run) == [10, 12, 14, 16, 18, 20]


def test_real_heredocs_still_skip_their_bodies():
    assert _findings(
        "cat <<-EOF > a\n"
        "\tpip install dash-body\n"
        "\tEOF\n"
        'cat <<"Q" <<\\R\n'
        "pip install first-body\n"
        "Q\n"
        "uvx second-body\n"
        "R\n"
        "x=$(cat <<EOF\n"
        "pip install substitution-body\n"
        "EOF\n"
        ")\n"
    ) == []
    assert _flagged_lines("cat <<EOF\nbody\nEOF\npip install after\n") == [12]


def test_uv_run_with_and_uv_add_are_unlocked_runners():
    problems = _findings(
        "uv run --with requests python x.py\n"
        "uv run --python 3.12 --with-requirements r.txt pytest\n"
        "uv run --with=rich python x.py\n"
        "uv run --with-editable ./lib python x.py\n"
        "uv add requests\n"
        "uv run --locked pytest\n"
        "uv run --frozen python x.py --with y\n"
        "uv run --locked -- python --with x\n"
    )
    assert [p.split(": ", 2)[1] for p in problems] == [
        "uv run --with runs a package without a hashed lock",
        "uv run --with-requirements runs a package without a hashed lock",
        "uv run --with runs a package without a hashed lock",
        "uv run --with-editable runs a package without a hashed lock",
        "uv add runs a package without a hashed lock",
    ]


def test_pip_download_and_wheel_fetch_like_install():
    problems = _findings(
        "pip download -r requirements.txt -d wheels\n"
        "python3 -m pip wheel -w dist .\n"
        "pip download --require-hashes -r a.lock.txt -d wheels\n"
    )
    assert problems == [
        ".github/workflows/x.yml:9: downloads without --require-hashes: "
        "pip download -r requirements.txt -d wheels",
        ".github/workflows/x.yml:10: downloads without --require-hashes: "
        "python3 -m pip wheel -w dist .",
    ]


def test_interpreter_options_and_windows_launchers_are_read():
    run = (
        "python -X utf8 -m pip install x\n"
        "python3 -W ignore -m pip install x\n"
        "python -Im pip install x\n"
        "py -3.12 -m pip install x\n"
        "py -m pip install x\n"
        "C:/Python312/python.exe -m pip install x\n"
        "pip.exe install x\n"
    )
    assert _flagged_lines(run) == list(range(9, 16))
    assert _findings(
        "python -X utf8 -c 'import pip'\n"
        "python -W ignore script.py -m pip install x\n"
        "py -m pip install --require-hashes -r a.lock.txt\n"
    ) == []


def test_taskfile_status_and_preconditions_are_read():
    taskfile = (
        "version: '3'\n"
        "tasks:\n"
        "  a:\n"
        "    status:\n"
        "      - test -d .venv\n"
        "      - pip install x\n"
        "    preconditions:\n"
        "      - pip install y\n"
        "      - sh: uvx z\n"
        "        msg: pip install w is prose\n"
        "    cmds:\n"
        "      - echo ok\n"
    )
    assert [p.split(": ", 1)[0] for p in findings_in_text("Taskfile.yml", taskfile)] == [
        "Taskfile.yml:6",
        "Taskfile.yml:8",
        "Taskfile.yml:9",
    ]


def test_cmds_entry_parsed_as_a_mapping_is_flagged():
    """The broken form the #908 fix round first wrote: ``: `` inside an unquoted command."""
    taskfile = (
        "version: '3'\n"
        "tasks:\n"
        "  install:\n"
        "    cmds:\n"
        "      - python3 -m venv .venv\n"
        "      - .venv/bin/python -m pip install --require-hashes --only-binary :all: -r requirements.txt\n"
        "      - '.venv/bin/python -m pip install --require-hashes --only-binary :all: -r a.lock.txt'\n"
        "      - cmd: echo ok\n"
        "        silent: true\n"
        "      - task: lint\n"
        "      - defer: echo bye\n"
        "      - for: [a, b]\n"
        "        cmd: echo {{.ITEM}}\n"
        "    preconditions:\n"
        "      - sh: test -d .venv\n"
        "        msg: run task install\n"
    )
    assert findings_in_text("Taskfile.yml", taskfile) == [
        "Taskfile.yml:6: cmds entry is not a command: "
        ".venv/bin/python -m pip install --require-hashes --only-binary :all: "
        "-r requirements.txt"
    ]


def test_current_taskfile_has_no_mapping_cmds_entry():
    assert malformed_cmds((ROOT / "Taskfile.yml").read_text(encoding="utf-8")) == []


# --- regressions from the confirmatory #908 review --------------------------------


def test_uv_run_needs_locked_or_frozen():
    problems = _findings(
        "uv run pytest\n"
        "uv run -- python --with x\n"
        "uv run --python 3.12 pytest\n"
        "uv run --script x.py\n"
        "uv run --locked --with x pytest\n"
        "uv run --locked pytest\n"
        "uv run --frozen --python 3.12 pytest\n"
    )
    assert [p.split(": ", 2)[1] for p in problems] == [
        "uv run without --locked/--frozen runs a package without a hashed lock",
        "uv run without --locked/--frozen runs a package without a hashed lock",
        "uv run without --locked/--frozen runs a package without a hashed lock",
        "uv run --script runs a package without a hashed lock",
        "uv run --with runs a package without a hashed lock",
    ]


def test_venv_upgrade_deps_is_flagged():
    assert _findings(
        "python3 -m venv --upgrade-deps .v\n"
        "python3 -m venv .v --upgrade-deps\n"
        "python3 -m venv .v\n"
        "python3 -m venv --help\n"
    ) == [
        ".github/workflows/x.yml:9: venv --upgrade-deps fetches pip without hashes: "
        "python3 -m venv --upgrade-deps .v",
        ".github/workflows/x.yml:10: venv --upgrade-deps fetches pip without hashes: "
        "python3 -m venv .v --upgrade-deps",
    ]


def test_function_bodies_backticks_and_redirections_are_read():
    run = (
        "f() { pip install x; }\n"
        "v=`pip install x`\n"
        "echo `pip install x` done\n"
        ">log pip install x\n"
        "2>err.log pip install x\n"
        "<in.txt pip install x\n"
        "python3.14t -m pip install x\n"
    )
    assert _flagged_lines(run) == list(range(9, 16))


def test_redirect_targets_are_not_packages():
    assert _findings(
        "pip install --help > /dev/null\n"
        "pip --version 2>&1 | tee v.txt\n"
        "pip install --require-hashes -r a.lock.txt >log 2>&1\n"
        "echo 'see `pip install x` in the docs'\n"
    ) == []


def test_more_unlocked_runners_are_flagged():
    problems = _findings(
        "pipx inject a b\n"
        "pipx upgrade a\n"
        "pipx upgrade-all\n"
        "uv tool upgrade ruff\n"
    )
    assert _flagged_lines(
        "pipx inject a b\npipx upgrade a\npipx upgrade-all\nuv tool upgrade ruff\n"
    ) == [9, 10, 11, 12]
    assert problems[0].endswith("pipx inject runs a package without a hashed lock: pipx inject a b")


def test_non_installs_stay_unflagged():
    assert _findings(
        "pip --version\n"
        "pip list\n"
        "pip show pip\n"
        "pip freeze\n"
        "pip install --help\n"
        "echo do pip install x\n"
        "xargs echo pip install\n"
        "pipx list\n"
        "uv tool list\n"
    ) == []
