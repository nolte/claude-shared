"""Class guard: no unhashed package install in bootstrap, CI or templates (#904, #908, #910, #911).

Guard origin (spec/project/defect-class-guards/ G5): #904, #908, #910, #911,
#916. #904 moved the CI and audit installs onto hashed locks by a sweep; #908
found the sweep had missed ``task install``, which still ran ``pip install
--upgrade pip`` and two ``pip install -r`` lines without ``--require-hashes``,
so every developer venv was built from whatever the index served that day. Nothing refused a new
unhashed install, so the class stayed open after each sweep. #911 found two
paths the command walk couldn't see: the docs release handed the unhashed
``docs/requirements.txt`` to a reusable workflow as its ``requirements``
input, and two pre-commit hooks installed unpinned ``additional_dependencies``.
#910 found the consumer reference template
``spec/project/taskfile/templates/Taskfile.yml`` shipping the pre-#908
bootstrap to every consumer, ``pip install --upgrade pip`` plus three unhashed
``pip install -r requirements*.txt`` lines, outside the selector.
#916 found that an interpreter or pip named only through a template or shell
expansion (``{{.PYTHON}} -m pip install``, ``$PIP install``) passed unseen.
Every check here runs in the required ``test`` check (plain ``pytest tests``).

Selector (G6). ``Taskfile.yml``, every ``*.yml`` / ``*.yaml`` file tracked
below ``.github/``, and every ``*.yml`` / ``*.yaml`` file tracked below
``spec/`` whose path has a ``templates`` directory segment
(``spec/**/templates/**``, the reference templates consumers copy, such as
``spec/project/taskfile/templates/Taskfile.yml`` and ``ci.yml``), all read via
``git -C ROOT ls-files``. A new workflow, composite action or template joins
by being committed, not by being named here. Only the selector's git path
exists: without git the guard fails instead of passing on an empty set. The
two #911 checks select as follows:

- requirement inputs: the tracked ``.github/`` files only, and in them every
  mapping that carries ``uses:`` and a ``with:`` mapping with a
  ``requirements`` key, so a reusable-workflow job and an action step are
  both read. ``Taskfile.yml`` has no ``uses:``, and a template's input names
  a path in the consumer's repository, which this repository's tracked files
  can't resolve;
- hook dependencies: ``.pre-commit-config.yaml``, read only when ``git
  ls-files`` lists it; an untracked or absent file fails the check instead of
  passing on nothing.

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
A template expression written with spaces (``{{ .PY }}``, ``${{
steps.x.outputs.python-path }}``) is one word to the runner, which expands it
before the shell runs, so the split rejoins it: a word that opens more ``{{``
than it closes is joined to the words after it until the ``}}`` balance on the
same line, and nothing is joined when they never do (#916). The split
is read both ways: every command of the plain split is read, and the joined
reading only adds commands, so a ``{{`` and a later ``}}`` that aren't one
expression (``echo "{{" ; pip install x ; echo "}}"``, where the shell strips
the quotes, or ``--config-settings "k={{"``) can't hide an install.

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
   An expansion-only interpreter (rule 5) counts too (``$PY -m venv
   --upgrade-deps .venv``, #916); or
5. runs an expansion-only program (#916) as pip or as an interpreter. A
   program is expansion-only when its name (the last path component, so
   ``{{.VENV}}/bin/{{.PY}}`` counts) or the whole program word is nothing but
   one Task/Go template expression ``{{...}}`` (``{{ .PY }}`` with spaces
   too), one GitHub Actions expression ``${{...}}``, one shell ``${NAME}`` /
   ``${NAME:-default}`` expansion or one ``$NAME`` (quotes are already gone:
   ``"$PY"`` reads as ``$PY``). Its name is only known at run time, so the
   guard reads it both ways: followed by interpreter options and ``-m pip
   install|download|wheel`` exactly as a named ``python`` in rule 1, or
   followed directly by ``install|download|wheel`` as a named ``pip``. Either
   form is a member when it names something to fetch without
   ``--require-hashes``, with the same message as the named program, and
   counts as an install site either way. Anything else after it (``$TASK
   lint``, ``{{.X}} install`` with nothing to fetch) isn't read, and a
   program whose last component is a plain name stays that name
   (``{{.VENV}}/bin/pre-commit install`` is ``pre-commit``). The rule is
   fail-closed on purpose: a future command that calls another tool through
   a variable with ``install <x>`` is flagged too and needs a named
   allowlist entry with its reason (G4).

``pip install --upgrade pip`` is a member: it fetches pip itself from the index
unverified, which is exactly the line #908 removed. ``pip install .`` and
``pip install -e .`` are members too: the local project needs no download, but
its build backend (build isolation) and its declared dependencies do, all
unhashed. Neither occurs in the selected files today (the ``.gitignore`` note
about ``pip install .`` describes a manual developer step, outside the
selector), so there is no allowlist (G4). A future legitimate member must be
added as a named allowlist entry with its reason, and a stale entry must fail.

The message names ``file:line`` and the offending command.

Predicate, requirement inputs (#911). A ``requirements`` input is a member
when its value (a leading ``./`` dropped) isn't a tracked file, which includes
a template expansion the guard can't resolve, or when the named file holds a
requirement without ``--hash``. The called workflow at the pinned
``gh-plumbing`` commit runs a plain ``pip install -r``; pip turns hash
checking on by itself once a requirement carries ``--hash``, so a fully
hashed file is installed hash-verified without the explicit flag. In the
file, backslash continuations are joined into one logical line reported at
its first physical line, pip comments (``#`` at the start or after
whitespace) and blank lines are dropped. A requirement needs a well-formed
``--hash=<alg>:<hex>`` or ``--hash <alg>:<hex>`` (``--hashes`` or an empty
``--hash=`` doesn't count). Option lines are skipped except ``-r`` /
``--requirement``, ``-e`` / ``--editable`` and ``-c`` / ``--constraint``,
short forms with an attached value too (``-rother.txt``, ``-e.``), which are
members because pip then reads a file or project this check doesn't follow. A file with no requirement
line at all is a member too (reported at line 0): pip's hash mode never
turns on for it. The message names the workflow's ``file:line``, the input
path and the requirement's ``path:line``.

Predicate, hook dependencies (#911). Any mapping in
``.pre-commit-config.yaml`` that declares ``additional_dependencies``, even an
empty list, is a member: pre-commit installs them with plain ``pip`` and has
no hash mode, so the only hashed form is not installing them at all and
running the hook as ``language: system`` from the dev venv built from the
hashed lock. The message names ``file:line`` and the hook id.

Not covered (check by hand):

- every tracked YAML outside ``Taskfile.yml``, ``.github/`` and the
  ``spec/**/templates/**`` trees; templates in another format (Markdown code
  blocks, shell, Dockerfiles); the remote task files that ``Taskfile.yml``
  ``includes``; shell scripts (``scripts/*.sh``) and Dockerfiles;
- Markdown templates in particular (#917, operator decision D1): an install
  command there sits in a prose code block, which needs a second parser to
  tell a command from an example. The corpus holds one such occurrence today,
  ``spec/project/e2e-test-automation/templates/README.md``, now hashed.
  ``agents/project-structure-reviewer.md`` audits a consumer's Taskfile and
  ``scripts/`` bootstrap, not an install command a README documents, so a
  copied e2e README is checked by hand;
- ``requirements`` inputs in a template (see the selector above): the
  command walk reads a template, the requirement-input check doesn't;
- what pre-commit installs for a remote hook repository of a non-system
  language: the hook package itself and its declared dependencies (for
  ``language: python``, ``pre-commit-hooks`` and ``yamllint`` here; for
  ``language: node``, ``markdownlint-cli``), resolved by plain ``pip`` /
  ``npm`` without hashes. The ``rev:`` pins the hook's source, not its
  dependency tree;
- requirements handed to a reusable workflow or an action under an input
  name other than ``requirements``, and installs the called workflow performs
  beyond its ``requirements`` input (its own steps, ``setup-python``'s pip,
  a fallback to ``requirements.txt``): the guard reads only the caller's
  ``with:`` data, the install runs in another repository at its pinned
  commit;
- installs a ``uses:`` action performs (``actions/setup-python``'s own pip,
  third-party install actions), and ``actions/github-script`` bodies;
- ``pip-audit -r``: it resolves the named manifests into a throwaway virtual
  environment without hashes. That is kept on purpose (#911): auditing what
  the source manifests resolve to today is the tool's purpose, the
  resolution installs nothing the build or the docs use and, in CI, runs in a
  read-only job (the ``deps:audit`` task and
  ``.github/workflows/audit-gates.yml``); its own install comes from a hashed
  lock, which this guard does check. The resolution can build sdists, so it
  may run third-party build code: in CI under a read-only token, locally on
  the developer's machine. That is accepted for the audit's purpose;
- hash checking enabled without the flag (``PIP_REQUIRE_HASHES``,
  ``UV_REQUIRE_HASHES``, ``pip.conf``, or pip's implicit hash mode when a
  requirement file carries ``--hash``): for a command in the selected files
  the guard demands the explicit flag. Only the requirement-input check
  relies on the implicit mode, because the command it feeds runs in another
  repository and the guard can't add the flag there;
- an interpreter or tool held in an expansion that isn't expansion-only
  (rule 5): one mixed with literal text in its last path component (``$PY-dev
  -m pip``), a template expression whose ``}}`` isn't on the same logical line,
  an expansion-only program before a pip or interpreter it wraps (``$SUDO
  pip install x``), positional parameters (``$1 -m pip``, ``"$@"``), a command
  substitution as the program (``$(which pip) install x``), and an install
  inside a template's control flow (``{{ if .CI }} pip install x {{ end }}``);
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

Wheels only (#972). Every recognised command with ``--require-hashes`` must also
carry ``--only-binary :all:``, because a lock doesn't cover an sdist's build
backend; see ``_wheels_only``.
"""

from __future__ import annotations

import re
import shlex
import subprocess
from collections.abc import Callable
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
            {
                "--chdir",
                "--close-from",
                "--command-timeout",
                "--group",
                "--host",
                "--other-user",
                "--prompt",
                "--role",
                "--type",
                "--user",
            }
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
# A program word that is only an expansion (#916): one Task/Go template
# expression ``{{...}}``, one GitHub Actions expression ``${{...}}``, one
# ``${NAME}`` / ``${NAME:-default}`` shell expansion, or ``$NAME``.
EXPANSION_ONLY = re.compile(
    r"\$?\{\{.*\}\}"
    r"|\$\{[A-Za-z_][A-Za-z0-9_]*(?::?[-=?+][^}]*)?\}"
    r"|\$[A-Za-z_][A-Za-z0-9_]*"
)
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
    {
        "--cache-dir",
        "--color",
        "--config-file",
        "--config-setting",
        "-C",
        "--default-index",
        "--directory",
        "--env-file",
        "--exclude-newer",
        "--extra",
        "--extra-index-url",
        "--find-links",
        "-f",
        "--group",
        "--index",
        "--index-strategy",
        "--index-url",
        "-i",
        "--keyring-provider",
        "--link-mode",
        "--no-binary-package",
        "--no-build-package",
        "--no-group",
        "--only-group",
        "--package",
        "--prerelease",
        "--project",
        "--python",
        "-p",
        "--python-platform",
        "--refresh-package",
        "--reinstall-package",
        "--resolution",
        "--upgrade-package",
        "-P",
        *UV_RUN_WITH,
    }
)


# --- selector -----------------------------------------------------------------


YAML_SUFFIXES = frozenset({".yml", ".yaml"})


def _is_spec_template(rel: str) -> bool:
    """A ``*.yml``/``*.yaml`` path below ``spec/`` with a ``templates`` directory segment."""
    path = PurePosixPath(rel)
    return path.parts[:1] == ("spec",) and "templates" in path.parts[1:-1] and path.suffix in YAML_SUFFIXES


def selected_files(root: Path = ROOT) -> list[str]:
    """``Taskfile.yml``, every tracked ``*.yml``/``*.yaml`` under ``.github/``, and
    every tracked ``*.yml``/``*.yaml`` under ``spec/**/templates/`` (#910)."""
    listed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", "Taskfile.yml", ".github/", "spec/"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split("\0")
    return sorted(
        rel
        for rel in listed
        if rel == "Taskfile.yml"
        or (rel.startswith(".github/") and PurePosixPath(rel).suffix in YAML_SUFFIXES)
        or _is_spec_template(rel)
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
                            isinstance(k, yaml.ScalarNode) and k.value in TASKFILE_CMD_KEYS for k, _ in item.value
                        ):
                            found.append((item.start_mark.line + 1, _render(item)))
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for document in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(document)
    return found


def _join_templates(tokens: list[str]) -> list[str]:
    """Rejoin a template expression the split cut at its spaces (#916).

    ``{{ .PY }}`` and ``${{ steps.x.outputs.python-path }}`` are one word to the
    runner, which expands them before the shell runs, but the shell split
    cuts them apart (and at a ``|`` inside, as in ``{{ .X | default "y" }}``).
    A token that opens more ``{{`` than it closes is joined, with single
    spaces, to the tokens after it until the ``}}`` balance. Without a
    closing ``}}`` on the line nothing is joined. The join alone can still
    swallow commands between a stray ``{{`` and a later ``}}``, so
    ``simple_commands`` reads the line both ways.
    """
    out: list[str] = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        depth = token.count("{{") - token.count("}}")
        end = index
        while depth > 0 and end + 1 < len(tokens):
            end += 1
            depth += tokens[end].count("{{") - tokens[end].count("}}")
        if depth > 0 or end == index:
            out.append(token)
            index += 1
            continue
        out.append(" ".join(tokens[index : end + 1]))
        index = end + 1
    return out


def shell_tokens(line: str, join: bool = True) -> list[str]:
    """Shell words and operators of one logical line; comments and quotes removed.

    With ``join``, a template expression written with spaces stays one word
    (``_join_templates``).
    """
    finish = _join_templates if join else list
    lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return finish(list(lexer))
    except ValueError:  # unbalanced quote: fall back to a plain split
        return finish(line.split("#", 1)[0].split())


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
        for ends in heredoc_terminators(shell_tokens(text, join=False)):
            close = next((k for k in range(index, len(lines)) if lines[k][1].strip() in ends), None)
            if close is None:
                break
            index = close + 1
    if pending:
        out.append(pending)
    return out


def simple_commands(line: str) -> list[list[str]]:
    """Split one logical shell line into simple commands, comments and redirections dropped.

    Every command of the plain split is kept as it is, and the reading with
    template expressions rejoined only adds what it reads differently, so the
    join can never hide a command the plain split shows (fail-closed, #916).
    A joined command whose text a recognised plain command already has
    (``pip install {{ .PKG }}``) isn't added again, even where the joined
    reading would judge it differently (``pip install {{ --require-hashes }}
    -r a.lock.txt``, whose template renders the flag). When the join lengthens a
    member (a stray ``{{`` and a later ``}}``), both readings stay: the line
    then reports that command twice, which errs on the flagging side.
    """
    plain = _commands(shell_tokens(line, join=False))
    seen = {" ".join(command) for command in plain if recognised(command)}
    return plain + [
        command for command in _commands(shell_tokens(line)) if command not in plain and " ".join(command) not in seen
    ]


def _commands(tokens: list[str]) -> list[list[str]]:
    """The simple commands of one token stream."""
    commands: list[list[str]] = [[]]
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


def _expansion_only(token: str) -> bool:
    """True when the program is only a template or shell expansion (#916).

    Its last path component (``{{.VENV}}/bin/{{.PY}}``) or the whole word
    (``${PY:-/usr/bin/python3}``, whose default holds a ``/``) is one expansion.
    """
    return bool(EXPANSION_ONLY.fullmatch(_program(token)) or EXPANSION_ONLY.fullmatch(token))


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
    return any(not arg.startswith("-") or arg.split("=", 1)[0] in INSTALL_TARGET_OPTIONS for arg in args)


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
    """True for ``python -m venv ... --upgrade-deps``, also through an expansion-only program."""
    if not (PYTHON.match(_program(tokens[0])) or _expansion_only(tokens[0])):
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


def _pip_fetch(args: list[str]) -> tuple[str, list[str]] | None:
    """(verb, arguments) when `args`, after a pip program, start a fetching subcommand."""
    found = _subcommand(args, PIP_FETCHES)
    return None if found is None else (PIP_FETCHES[found[0]], found[1])


def _python_pip_fetch(args: list[str]) -> tuple[str, list[str]] | None:
    """(verb, arguments) when `args`, after an interpreter, run ``-m pip`` fetching."""
    module = _python_module(args)
    if module is None or module[0] != "pip":
        return None
    return _pip_fetch(module[1])


def _fetch(tokens: list[str]) -> tuple[str, list[str]] | None:
    """(verb, arguments) when `tokens` is a pip / uv pip command that fetches packages.

    An expansion-only program (#916) is read both as an interpreter and as pip.
    """
    program = _program(tokens[0])
    if PIP.match(program):
        return _pip_fetch(tokens[1:])
    if program == "uv":
        pip = _subcommand(tokens[1:], {"pip": "pip"})
        found = None if pip is None else _subcommand(pip[1], UV_PIP_FETCHES)
        return None if found is None else (UV_PIP_FETCHES[found[0]], found[1])
    if PYTHON.match(program):
        return _python_pip_fetch(tokens[1:])
    if _expansion_only(tokens[0]):
        return _python_pip_fetch(tokens[1:]) or _pip_fetch(tokens[1:])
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
        _unlocked_runner(tokens) is not None or _venv_upgrade_deps(tokens) or _fetch(tokens) is not None
    )


def findings_in_text(rel: str, text: str) -> list[str]:
    """``file:line: reason: command`` for every class member in one selected file."""
    problems = [f"{rel}:{number}: cmds entry is not a command: {item}" for number, item in malformed_cmds(text)]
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


# --- requirement files handed to a reusable workflow or an action (#911) ----------


def tracked_files(root: Path = ROOT) -> frozenset[str]:
    """Every path ``git`` tracks: what a CI checkout of the commit contains."""
    # Bytes decoded here, not ``text=True``: that would translate newlines
    # inside a NUL-separated path (#849, #850).
    listed = (
        subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            check=True,
            capture_output=True,
        )
        .stdout.decode("utf-8")
        .split("\0")
    )
    return frozenset(rel for rel in listed if rel)


def requirement_inputs(text: str) -> list[tuple[int, str]]:
    """(1-based line, value) of every ``with: requirements:`` beside a ``uses:``.

    Any mapping that carries ``uses`` and a ``with`` mapping is read, so a
    reusable-workflow job and an action step are both reached.
    """
    found: list[tuple[int, str]] = []

    def walk(node: yaml.Node | None) -> None:
        if isinstance(node, yaml.MappingNode):
            keys = {key.value: value for key, value in node.value if isinstance(key, yaml.ScalarNode)}
            inputs = keys.get("with")
            if "uses" in keys and isinstance(inputs, yaml.MappingNode):
                for key, value in inputs.value:
                    if isinstance(key, yaml.ScalarNode) and key.value == "requirements":
                        found.append((value.start_mark.line + 1, _render(value)))
            for _, value in node.value:
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for document in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(document)
    return found


# Requirement-file options that pull further requirements or constraints in from
# outside the file: pip would read them, and this check doesn't follow them. The
# short forms also match with an attached value (``-rother.txt``, ``-e.``).
REQUIREMENT_INCLUDE_SHORT = ("-r", "-e", "-c")
REQUIREMENT_INCLUDE_LONG = frozenset({"--requirement", "--editable", "--constraint"})
# A well-formed hash option: ``--hash=<alg>:<hex>``, or ``--hash`` with the
# ``<alg>:<hex>`` value as the next word.
HASH_VALUE = re.compile(r"[a-z0-9]+:[0-9a-fA-F]+")
# pip's requirement-file comment: ``#`` at the start or after whitespace.
REQUIREMENT_COMMENT = re.compile(r"(^|\s)#.*$")


def _includes_requirements(option: str) -> bool:
    """True for ``-r`` / ``-e`` / ``-c`` (value attached or not) and their long forms."""
    if option.startswith("--"):
        return option.split("=", 1)[0] in REQUIREMENT_INCLUDE_LONG
    return option.startswith(REQUIREMENT_INCLUDE_SHORT)


def _carries_hash(words: list[str]) -> bool:
    """True when `words` hold a well-formed ``--hash`` option."""
    for index, word in enumerate(words):
        if word.startswith("--hash="):
            value = word[len("--hash=") :]
        elif word == "--hash" and index + 1 < len(words):
            value = words[index + 1]
        else:
            continue
        if HASH_VALUE.fullmatch(value):
            return True
    return False


def unhashed_requirement_lines(text: str) -> list[tuple[int, str]]:
    """(1-based line, requirement) of every requirement in `text` without a well-formed hash.

    Backslash continuations are joined into one logical line, reported at its
    first physical line; comments and blank lines are dropped. A requirement
    needs ``--hash=<alg>:<hex>`` or ``--hash <alg>:<hex>``; ``--hashes`` or an
    empty ``--hash=`` doesn't count. An option line (``--index-url``) is
    skipped, except one that names further requirements or constraints
    (``-r`` / ``--requirement``, ``-e`` / ``--editable``, ``-c`` /
    ``--constraint``, the short forms also with an attached value like
    ``-rother.txt``), which is reported because pip then reads what this
    check doesn't follow. A file without a single requirement
    line is reported at line 0: pip turns hash checking on only when a
    requirement carries ``--hash``, so such a file never installs hash-verified.
    """
    found: list[tuple[int, str]] = []
    requirements = 0
    logical: list[tuple[int, str]] = []
    pending: tuple[int, str] | None = None
    for number, raw in enumerate(text.splitlines(), start=1):
        start, joined = pending if pending else (number, "")
        joined += REQUIREMENT_COMMENT.sub("", raw).rstrip()
        if joined.endswith("\\"):
            pending = (start, joined[:-1] + " ")
            continue
        pending = None
        logical.append((start, joined))
    if pending:
        logical.append(pending)
    for number, line in logical:
        words = line.split()
        if not words:
            continue
        if words[0].startswith("-"):
            if _includes_requirements(words[0]):
                found.append((number, " ".join(words)))
            continue
        requirements += 1
        if not _carries_hash(words[1:]):
            found.append((number, " ".join(words)))
    if requirements == 0:
        found.append((0, "no requirement line, so pip never enables hash checking"))
    return found


def requirement_input_findings(rel: str, text: str, read: Callable[[str], str | None]) -> list[str]:
    """``file:line: reason`` for every requirement input that isn't a fully hashed file.

    `read` returns a tracked file's text, or None when the path isn't tracked.
    """
    problems: list[str] = []
    for number, value in requirement_inputs(text):
        problems += _input_findings(rel, number, value, read)
    return problems


def _input_findings(rel: str, number: int, value: str, read: Callable[[str], str | None]) -> list[str]:
    """Findings for one ``requirements`` input named at `rel`:`number`."""
    path = value[2:] if value.startswith("./") else value
    content = read(path)
    if content is None:
        return [f"{rel}:{number}: requirements input {value!r} is not a tracked file"]
    return [
        f"{rel}:{number}: requirements input {path} has an unhashed requirement at {path}:{line}: {requirement}"
        for line, requirement in unhashed_requirement_lines(content)
    ]


def repository_requirement_inputs(root: Path = ROOT) -> list[tuple[str, int, str]]:
    """(file, line, value) of every ``requirements`` input in the selected ``.github/`` files.

    ``Taskfile.yml`` has no ``uses:``, and a template's input names a path in
    the consumer's repository, which this repository's tracked files can't resolve.
    """
    return [
        (rel, number, value)
        for rel in selected_files(root)
        if rel.startswith(".github/")
        for number, value in requirement_inputs((root / rel).read_text(encoding="utf-8"))
    ]


def repository_requirement_input_findings(root: Path = ROOT) -> list[str]:
    tracked = tracked_files(root)

    def read(path: str) -> str | None:
        return (root / path).read_text(encoding="utf-8") if path in tracked else None

    problems: list[str] = []
    for rel, number, value in repository_requirement_inputs(root):
        problems += _input_findings(rel, number, value, read)
    return problems


# --- pre-commit hook dependencies (#911) --------------------------------------------

PRE_COMMIT_CONFIG = ".pre-commit-config.yaml"


def pre_commit_config(root: Path = ROOT) -> str:
    """The tracked ``.pre-commit-config.yaml``; fails instead of passing when it is absent."""
    listed = (
        subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--", PRE_COMMIT_CONFIG],
            check=True,
            capture_output=True,
        )
        .stdout.decode("utf-8")
        .split("\0")
    )
    assert PRE_COMMIT_CONFIG in listed, f"{PRE_COMMIT_CONFIG} is not tracked; the check has no subject"
    return (root / PRE_COMMIT_CONFIG).read_text(encoding="utf-8")


def additional_dependency_findings(rel: str, text: str) -> list[str]:
    """``file:line: hook <id> ...`` for every mapping that declares ``additional_dependencies``."""
    problems: list[str] = []

    def walk(node: yaml.Node | None) -> None:
        if isinstance(node, yaml.MappingNode):
            hook_id = next(
                (_render(value) for key, value in node.value if isinstance(key, yaml.ScalarNode) and key.value == "id"),
                "<no id>",
            )
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode) and key.value == "additional_dependencies":
                    problems.append(
                        f"{rel}:{key.start_mark.line + 1}: hook {hook_id} installs "
                        f"additional_dependencies without hashes: {_render(value)}"
                    )
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for document in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(document)
    return problems


# --- the guard ------------------------------------------------------------------


TEMPLATE_TASKFILE = "spec/project/taskfile/templates/Taskfile.yml"
TEMPLATE_CI = "spec/project/taskfile/templates/ci.yml"


def test_no_unhashed_install_in_bootstrap_ci_or_templates():
    problems = repository_findings()
    assert problems == [], (
        "unhashed package installs in the bootstrap, CI or a consumer template; "
        "install from a hashed lock with --require-hashes (#904, #908, #910):\n" + "\n".join(problems)
    )


def test_selector_reaches_the_taskfile_workflows_and_templates():
    """G6 positive control: the selector is non-empty and holds the known carriers."""
    files = selected_files()
    assert "Taskfile.yml" in files
    assert ".github/workflows/ci.yml" in files
    assert ".github/workflows/audit-gates.yml" in files
    assert TEMPLATE_TASKFILE in files
    assert TEMPLATE_CI in files
    assert all(f == "Taskfile.yml" or f.startswith(".github/") or _is_spec_template(f) for f in files)


def test_spec_template_selector_shape():
    """Only YAML below ``spec/`` with a ``templates`` directory segment is a template."""
    assert _is_spec_template(TEMPLATE_TASKFILE)
    assert _is_spec_template("spec/x/templates/nested/ci.yaml")
    assert not _is_spec_template("spec/x/templates/README.md")
    assert not _is_spec_template("spec/x/templates.yml")
    assert not _is_spec_template("spec/templates.yml")
    assert not _is_spec_template("spec/x/en.yml")
    assert not _is_spec_template("docs/templates/ci.yml")


def test_walk_recognises_the_existing_hashed_installs():
    """The command walk reaches the real installs, so a green run isn't an empty walk."""
    carriers = (
        "Taskfile.yml",
        ".github/workflows/ci.yml",
        ".github/workflows/audit-gates.yml",
        TEMPLATE_TASKFILE,
    )
    sites: list[tuple[str, int]] = []
    for rel in carriers:
        sites += install_sites(rel, (ROOT / rel).read_text(encoding="utf-8"))
    files = {rel for rel, _ in sites}
    assert files == set(carriers)
    assert len([site for site in sites if site[0] == TEMPLATE_TASKFILE]) >= 3, sites
    assert len(sites) >= 11, sites


def _wheels_only(tokens: list[str]) -> bool:
    """`--only-binary :all:` (or `=:all:`), not weakened by any `--no-binary`.

    uv's `--no-build` is not accepted: the repository uses one spelling.
    """
    command = " ".join(tokens).replace("--only-binary=", "--only-binary ")
    return "--only-binary :all:" in command and "--no-binary" not in command


def source_build_findings(rel: str, text: str) -> list[str]:
    """Hashed installs that still allow an sdist, whose build backend carries no hash (#972)."""
    return [
        f"{rel}:{number}: {' '.join(tokens)}"
        for node in command_scalars(text)
        for number, line in logical_lines(_scalar_lines(node))
        for tokens in simple_commands(line)
        if "--require-hashes" in tokens and recognised(tokens) and not _wheels_only(tokens)
    ]


def test_hashed_installs_accept_wheels_only():
    """spec/project/project-structure/ §Python; raised by the 2027-Q1 code-security audit (#972)."""
    problems: list[str] = []
    for rel in selected_files():
        problems += source_build_findings(rel, (ROOT / rel).read_text(encoding="utf-8"))
    assert problems == [], "add --only-binary :all: to these installs:\n" + "\n".join(problems)


def test_a_hashed_install_that_allows_source_builds_is_flagged():
    text = (ROOT / ".github/workflows/audit-gates.yml").read_text(encoding="utf-8")
    broken = text.replace(" --only-binary :all:", "")
    assert source_build_findings("x.yml", text) == []
    assert len(source_build_findings("x.yml", broken)) == 2
    weakened = text.replace("--only-binary :all:", "--only-binary=:all: --no-binary foo")
    assert len(source_build_findings("x.yml", weakened)) == 2
    assert source_build_findings("x.yml", text.replace("--only-binary :all:", "--only-binary=:all:")) == []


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
        "Taskfile.yml:10: installs without --require-hashes: .venv/bin/python -m pip install --upgrade pip",
        "Taskfile.yml:11: installs without --require-hashes: .venv/bin/python -m pip install -r requirements.txt",
        "Taskfile.yml:12: installs without --require-hashes: .venv/bin/python -m pip install -r requirements-dev.txt",
    ]


# Verbatim install lines of the consumer template before #910.
PRE_910_TEMPLATE_INSTALL = """\
version: '3'

vars:
  VENV: .venv

tasks:
  install:
    cmds:
      - python3 -m venv {{.VENV}}
      - "{{.VENV}}/bin/python -m pip install --upgrade pip"
      - "{{.VENV}}/bin/python -m pip install -r requirements.txt"
      - "{{.VENV}}/bin/python -m pip install -r requirements-dev.txt"
      - "{{.VENV}}/bin/python -m pip install -r docs/requirements.txt"
"""


def test_pre_910_template_install_task_is_red():
    assert findings_in_text(TEMPLATE_TASKFILE, PRE_910_TEMPLATE_INSTALL) == [
        f"{TEMPLATE_TASKFILE}:10: installs without --require-hashes: "
        "{{.VENV}}/bin/python -m pip install --upgrade pip",
        f"{TEMPLATE_TASKFILE}:11: installs without --require-hashes: "
        "{{.VENV}}/bin/python -m pip install -r requirements.txt",
        f"{TEMPLATE_TASKFILE}:12: installs without --require-hashes: "
        "{{.VENV}}/bin/python -m pip install -r requirements-dev.txt",
        f"{TEMPLATE_TASKFILE}:13: installs without --require-hashes: "
        "{{.VENV}}/bin/python -m pip install -r docs/requirements.txt",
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
    assert (
        _findings(
            "pip install --require-hashes -r requirements-dev.lock.txt\n"
            "python3 -m pip install --quiet --require-hashes -r a.lock.txt\n"
            "uv pip install --python .venv --require-hashes -r a.lock.txt\n"
            ".sbom-venv/bin/pip install --quiet --require-hashes \\\n"
            "  -r a.lock.txt \\\n"
            "  -r b.lock.txt\n"
            "pip --version\n"
            "pip install\n"
            "python3 scripts/pip install -r x.txt\n"
        )
        == []
    )


def test_unhashed_requirement_file_is_flagged_with_its_line():
    problems = _findings("echo start\npip3 install -r requirements.txt\n")
    assert problems == [
        ".github/workflows/x.yml:10: installs without --require-hashes: pip3 install -r requirements.txt"
    ]


def test_continuation_without_the_flag_is_flagged_at_its_first_line():
    problems = _findings("echo start\nuv pip install --python .venv \\\n  -r a.lock.txt\n")
    assert problems == [
        ".github/workflows/x.yml:10: installs without --require-hashes: uv pip install --python .venv -r a.lock.txt"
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
    assert [p.split(": ", 1)[0] for p in problems] == [f".github/workflows/x.yml:{n}" for n in range(9, 15)]


def test_unlocked_runners_are_flagged():
    problems = _findings(
        "uvx ruff check .\nuv tool run ruff\nuv tool install pre-commit\npipx run cowsay\necho ok | uvx --from x y\n"
    )
    assert len(problems) == 5
    assert problems[0] == (".github/workflows/x.yml:9: uvx runs a package without a hashed lock: uvx ruff check .")


EXPANSION_ONLY_UNHASHED = (
    "{{.PYTHON}} -m pip install -r requirements.txt",
    "{{.PIP}} install -r requirements.txt",
    "${PY} -m pip install x",
    "$PIP install x",
    "{{.VENV}}/bin/{{.PY}} -m pip install x",
    "$PIP download x",
)


def test_expansion_only_programs_are_read_as_pip_or_interpreter():
    """#916: a program known only at run time is read as pip and as python."""
    assert _findings("".join(f"{line}\n" for line in EXPANSION_ONLY_UNHASHED)) == [
        ".github/workflows/x.yml:9: installs without --require-hashes: {{.PYTHON}} -m pip install -r requirements.txt",
        ".github/workflows/x.yml:10: installs without --require-hashes: {{.PIP}} install -r requirements.txt",
        ".github/workflows/x.yml:11: installs without --require-hashes: ${PY} -m pip install x",
        ".github/workflows/x.yml:12: installs without --require-hashes: $PIP install x",
        ".github/workflows/x.yml:13: installs without --require-hashes: {{.VENV}}/bin/{{.PY}} -m pip install x",
        ".github/workflows/x.yml:14: downloads without --require-hashes: $PIP download x",
    ]


def test_expansion_only_programs_in_a_taskfile_are_red():
    taskfile = (
        "version: '3'\n"
        "tasks:\n"
        "  install:\n"
        "    cmds:\n"
        "      - '{{.PYTHON}} -m pip install -r requirements.txt'\n"
        "      - '\"${PY:-/usr/bin/python3}\" -I -m pip install x'\n"
    )
    assert findings_in_text(TEMPLATE_TASKFILE, taskfile) == [
        f"{TEMPLATE_TASKFILE}:5: installs without --require-hashes: {{{{.PYTHON}}}} -m pip install -r requirements.txt",
        f"{TEMPLATE_TASKFILE}:6: installs without --require-hashes: ${{PY:-/usr/bin/python3}} -I -m pip install x",
    ]


def test_hashed_expansion_only_installs_pass_and_count_as_sites():
    hashed = [
        line.replace(" install", " install --require-hashes", 1).replace(" download", " download --require-hashes", 1)
        for line in EXPANSION_ONLY_UNHASHED
    ]
    run = "".join(f"{line}\n" for line in hashed)
    assert _findings(run) == []
    assert install_sites(".github/workflows/x.yml", _workflow(run)) == [
        (".github/workflows/x.yml", n) for n in range(9, 15)
    ]


def test_spaced_template_expressions_are_one_program():
    """#916: ``{{ .PY }}`` and ``${{ ... }}`` stay one word, so they are read as programs."""
    taskfile = (
        "version: '3'\n"
        "tasks:\n"
        "  install:\n"
        "    cmds:\n"
        "      - '{{ .PYTHON }} -m pip install -r r.txt'\n"
        "      - '{{ .PYTHON }} -m pip install --require-hashes -r r.lock.txt'\n"
        "      - '{{ .VENV | default \".venv\" }}/bin/pip install x'\n"
    )
    assert findings_in_text(TEMPLATE_TASKFILE, taskfile) == [
        f"{TEMPLATE_TASKFILE}:5: installs without --require-hashes: {{{{ .PYTHON }}}} -m pip install -r r.txt",
        f"{TEMPLATE_TASKFILE}:7: installs without --require-hashes: {{{{ .VENV | default .venv }}}}/bin/pip install x",
    ]
    assert _findings(
        "${{ steps.py.outputs.python-path }} -m pip install x\n"
        "${{ steps.py.outputs.python-path }} -m pip install --require-hashes -r a.lock.txt\n"
    ) == [
        ".github/workflows/x.yml:9: installs without --require-hashes: "
        "${{ steps.py.outputs.python-path }} -m pip install x",
    ]


def test_unclosed_or_quoted_templates_are_not_joined():
    assert shell_tokens("echo {{ x && pip install a") == ["echo", "{{", "x", "&&", "pip", "install", "a"]
    assert shell_tokens("echo '{{ .X }}' && pip install a") == ["echo", "{{ .X }}", "&&", "pip", "install", "a"]
    assert _findings("echo {{ x && pip install a\n") == [
        ".github/workflows/x.yml:9: installs without --require-hashes: pip install a"
    ]


SWALLOW_CASES = (
    'echo "{{" ; pip install x ; echo "}}"',
    "echo '${{' && pip install x && echo '}}'",
    'echo "{{" || pip install x || echo "}}"',
    "echo {{ `pip install x` }}",
    "X={{ $(pip install x) }}",
    "sed -e 's/{{/X/' f; pip install x; sed -e 's/}}/Y/' f",
    "printf %s {{ ; pip install x ; printf }}",
    "echo {{.A}}{{ ; pip install x ; echo }}",
)
SWALLOW_INTO_THE_INSTALL = (
    ('pip install x --config-settings "k={{" ; echo "}}" --require-hashes', "pip install x --config-settings k={{"),
    ("echo {{ ; pip install x }}", "pip install x }}"),
    ("pip install x {{ ; true }} --require-hashes", "pip install x {{"),
)


def test_the_template_join_swallows_no_command():
    for run in SWALLOW_CASES:
        assert _findings(run + "\n") == [
            ".github/workflows/x.yml:9: installs without --require-hashes: pip install x"
        ], run


def test_the_template_join_swallows_no_install_it_reaches_into():
    for run, command in SWALLOW_INTO_THE_INSTALL:
        assert _findings(run + "\n") == [f".github/workflows/x.yml:9: installs without --require-hashes: {command}"], (
            run
        )


def test_both_readings_count_a_template_argument_once():
    run = "pip install --require-hashes -r {{ .LOCK }}\npip install {{ .PKG }}\n"
    assert _findings(run) == [".github/workflows/x.yml:10: installs without --require-hashes: pip install {{ .PKG }}"]
    assert len(install_sites(".github/workflows/x.yml", _workflow(run))) == 2
    hashed = "pip install --require-hashes -r a.lock.txt"
    twice = f"{hashed} && {hashed}\n"
    assert len(install_sites(".github/workflows/x.yml", _workflow(twice))) == 2


def test_expansion_only_venv_upgrade_deps_is_flagged():
    assert _findings("$PY -m venv --upgrade-deps .venv\n$PY -m venv .venv\n") == [
        ".github/workflows/x.yml:9: venv --upgrade-deps fetches pip without hashes: $PY -m venv --upgrade-deps .venv"
    ]


def test_expansion_only_programs_without_a_fetch_are_not_read():
    run = (
        "$TASK lint\n"
        "{{.TASK}} install\n"
        "{{.VENV}}/bin/pre-commit install\n"
        "${PY} -m venv .venv\n"
        "$PY scripts/x.py install y\n"
        "{{.PIP}} --version\n"
        "$PY-dev -m pip install x\n"
    )
    assert _findings(run) == []
    # ``{{.TASK}} install`` is read as a bare ``pip install``: an install site
    # that fetches nothing, as a named ``pip install`` without arguments is.
    assert install_sites(".github/workflows/x.yml", _workflow(run)) == [(".github/workflows/x.yml", 10)]


def test_comments_prose_and_heredocs_are_not_flagged():
    assert (
        _findings(
            "# pip install -r requirements.txt\n"
            "echo done  # then uvx something\n"
            "echo 'pip install -r quoted.txt'\n"
            "cat <<'EOF' > notes.md\n"
            "pip install -r heredoc-body.txt\n"
            "uvx heredoc\n"
            "EOF\n"
        )
        == []
    )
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
    assert _findings('for pkg in pip install x; do echo "$pkg"; done\nif [ -f x ]; then echo pip install x; fi\n') == []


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
    assert (
        _findings(
            "sudo -H pip install --require-hashes -r a.lock.txt\n"
            "timeout 60 python3 -m pip install --require-hashes -r a.lock.txt\n"
            "command -v pip\n"
            "env -i pip --version\n"
        )
        == []
    )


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
    assert (
        _findings(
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
        )
        == []
    )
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
        ".github/workflows/x.yml:9: downloads without --require-hashes: pip download -r requirements.txt -d wheels",
        ".github/workflows/x.yml:10: downloads without --require-hashes: python3 -m pip wheel -w dist .",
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
    assert (
        _findings(
            "python -X utf8 -c 'import pip'\n"
            "python -W ignore script.py -m pip install x\n"
            "py -m pip install --require-hashes -r a.lock.txt\n"
        )
        == []
    )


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
        ".github/workflows/x.yml:9: venv --upgrade-deps fetches pip without hashes: python3 -m venv --upgrade-deps .v",
        ".github/workflows/x.yml:10: venv --upgrade-deps fetches pip without hashes: python3 -m venv .v --upgrade-deps",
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
    assert (
        _findings(
            "pip install --help > /dev/null\n"
            "pip --version 2>&1 | tee v.txt\n"
            "pip install --require-hashes -r a.lock.txt >log 2>&1\n"
            "echo 'see `pip install x` in the docs'\n"
        )
        == []
    )


def test_more_unlocked_runners_are_flagged():
    problems = _findings("pipx inject a b\npipx upgrade a\npipx upgrade-all\nuv tool upgrade ruff\n")
    assert _flagged_lines("pipx inject a b\npipx upgrade a\npipx upgrade-all\nuv tool upgrade ruff\n") == [
        9,
        10,
        11,
        12,
    ]
    assert problems[0].endswith("pipx inject runs a package without a hashed lock: pipx inject a b")


def test_non_installs_stay_unflagged():
    assert (
        _findings(
            "pip --version\n"
            "pip list\n"
            "pip show pip\n"
            "pip freeze\n"
            "pip install --help\n"
            "echo do pip install x\n"
            "xargs echo pip install\n"
            "pipx list\n"
            "uv tool list\n"
        )
        == []
    )


# --- #911: requirement inputs and pre-commit hook dependencies ---------------------


def test_requirement_inputs_are_fully_hashed_files():
    problems = repository_requirement_input_findings()
    assert problems == [], (
        "a reusable workflow or action receives a requirements file that isn't "
        "fully hashed; hand it the hashed lock (#911):\n" + "\n".join(problems)
    )


def test_pre_commit_hooks_declare_no_additional_dependencies():
    problems = additional_dependency_findings(PRE_COMMIT_CONFIG, pre_commit_config())
    assert problems == [], (
        "pre-commit installs additional_dependencies with plain pip and has no "
        "hash mode; run the hook as `language: system` from the dev venv built "
        "from the hashed lock (#911):\n" + "\n".join(problems)
    )


def test_requirement_input_walk_reaches_the_docs_deploy():
    """G6 positive control: the walk finds the real input, so a green run isn't an empty walk."""
    rel = ".github/workflows/release-cd-deliver-docs.yml"
    found = requirement_inputs((ROOT / rel).read_text(encoding="utf-8"))
    assert [value for _, value in found] == ["docs/requirements.lock.txt"]
    lock = (ROOT / "docs/requirements.lock.txt").read_text(encoding="utf-8")
    assert unhashed_requirement_lines(lock) == []
    assert lock.count("--hash=") >= 35


def test_pre_commit_check_reads_the_real_hooks():
    """Positive control: the walk reads the real file and flags a dependency injected into it."""
    text = pre_commit_config()
    assert "validate-schemas" in text and "check-spec-inheritance" in text
    assert additional_dependency_findings(
        PRE_COMMIT_CONFIG, text.replace("pass_filenames: false", "additional_dependencies: [x]", 1)
    ), "the walk must flag a dependency injected into the real file"


# Verbatim shapes of the two #911 sites before the fix (develop 0a8deafe):
# .github/workflows/release-cd-deliver-docs.yml lines 48-52, the
# .pre-commit-config.yaml hooks at lines 72-86, and docs/requirements.txt.
PRE_911_DOCS_WORKFLOW = """\
jobs:
  publish_docs:
    uses: nolte/gh-plumbing/.github/workflows/reusable-mkdocs.yaml@a4655795b1c9927947db97467d30d9e7c5868384 # v2.4.0
    with:
      requirements: docs/requirements.txt
    secrets:
      token: ${{ secrets.GITHUB_TOKEN }}
"""
PRE_911_DOCS_REQUIREMENTS = """\
mkdocs==1.6.1
mkdocs-material==9.8.2
mkdocs-static-i18n==1.3.1
mkdocs-literate-nav==0.6.3
mkdocs-include-markdown-plugin==7.3.2
pymdown-extensions==14.0
PyYAML==6.0.5
"""
PRE_911_PRE_COMMIT = """\
repos:
  - repo: local
    hooks:
      - id: validate-schemas
        name: validate JSON schema files and governed data
        entry: python scripts/validate_schemas.py
        language: python
        additional_dependencies: ["jsonschema>=4.20", "PyYAML>=6"]
        always_run: true
        pass_filenames: false

      - id: check-spec-inheritance
        name: local-vs-inherited spec drift (portfolio-inherited-spec-layer)
        entry: python scripts/check_spec_inheritance.py
        language: python
        additional_dependencies: ["PyYAML>=6"]
        always_run: true
        pass_filenames: false
"""


def test_pre_911_docs_requirements_input_is_red():
    files = {"docs/requirements.txt": PRE_911_DOCS_REQUIREMENTS}
    problems = requirement_input_findings("x.yml", PRE_911_DOCS_WORKFLOW, files.get)
    assert len(problems) == 7
    assert problems[0] == (
        "x.yml:5: requirements input docs/requirements.txt has an unhashed "
        "requirement at docs/requirements.txt:1: mkdocs==1.6.1"
    )
    assert problems[-1].endswith("docs/requirements.txt:7: PyYAML==6.0.5")


def test_pre_911_pre_commit_hooks_are_red():
    assert additional_dependency_findings(".pre-commit-config.yaml", PRE_911_PRE_COMMIT) == [
        ".pre-commit-config.yaml:8: hook validate-schemas installs additional_dependencies "
        "without hashes: [jsonschema>=4.20, PyYAML>=6]",
        ".pre-commit-config.yaml:16: hook check-spec-inheritance installs "
        "additional_dependencies without hashes: [PyYAML>=6]",
    ]


HASHED_LOCK = """\
# compiled with --generate-hashes
--index-url https://pypi.org/simple
babel==2.19.0 \\
    --hash=sha256:aa \\
    --hash=sha256:bb
    # via mkdocs-material
pyyaml==6.0.5 --hash=sha256:cc  # trailing comment
"""


def test_hashed_requirement_file_passes():
    assert unhashed_requirement_lines(HASHED_LOCK) == []
    files = {"docs/requirements.lock.txt": HASHED_LOCK}
    for value in ("docs/requirements.lock.txt", "./docs/requirements.lock.txt"):
        workflow = PRE_911_DOCS_WORKFLOW.replace("docs/requirements.txt", value)
        assert requirement_input_findings("x.yml", workflow, files.get) == []


def test_unhashed_requirement_lines_are_flagged_at_their_first_line():
    assert unhashed_requirement_lines(
        "a==1 \\\n    --hash=sha256:aa\n"
        "b==2 \\\n    # --hash=sha256:only-a-comment\n"
        "\n"
        "c==3 \\\n    --no-binary c\n"
        "d==4  # --hash=sha256:in-a-comment\n"
    ) == [(3, "b==2"), (6, "c==3 --no-binary c"), (8, "d==4")]


def test_includes_and_empty_requirement_files_are_flagged():
    assert unhashed_requirement_lines("-r other.txt\na==1 --hash=sha256:aa\n") == [(1, "-r other.txt")]
    assert unhashed_requirement_lines("--editable=.\na==1 --hash=sha256:aa\n") == [(1, "--editable=.")]
    assert unhashed_requirement_lines("# only a comment\n--index-url x\n") == [
        (0, "no requirement line, so pip never enables hash checking")
    ]


def test_untracked_or_templated_requirement_input_is_flagged():
    files: dict[str, str] = {}
    assert requirement_input_findings("x.yml", PRE_911_DOCS_WORKFLOW, files.get) == [
        "x.yml:5: requirements input 'docs/requirements.txt' is not a tracked file"
    ]
    templated = PRE_911_DOCS_WORKFLOW.replace("docs/requirements.txt", "${{ inputs.requirements }}")
    assert requirement_input_findings("x.yml", templated, files.get) == [
        "x.yml:5: requirements input '${{ inputs.requirements }}' is not a tracked file"
    ]


def test_requirement_inputs_need_uses_and_are_read_on_steps_too():
    step = (
        "jobs:\n"
        "  build:\n"
        "    steps:\n"
        "      - uses: some/action@abc\n"
        "        with:\n"
        "          requirements: r.txt\n"
        "      - name: no uses here\n"
        "        with:\n"
        "          requirements: ignored.txt\n"
        "      - run: echo\n"
        "        env:\n"
        "          requirements: ignored-too.txt\n"
    )
    assert requirement_inputs(step) == [(6, "r.txt")]
    assert requirement_input_findings("x.yml", step, {"r.txt": "a==1\n"}.get) == [
        "x.yml:6: requirements input r.txt has an unhashed requirement at r.txt:1: a==1"
    ]


def test_pre_commit_without_dependencies_passes_and_any_declaration_is_flagged():
    assert (
        additional_dependency_findings(
            "p.yaml",
            "repos:\n"
            "  - repo: local\n"
            "    hooks:\n"
            "      - id: a\n"
            "        entry: python3 scripts/a.py\n"
            "        language: system\n",
        )
        == []
    )
    assert additional_dependency_findings(
        "p.yaml",
        "repos:\n"
        "  - repo: https://example.invalid/hooks\n"
        "    rev: abc\n"
        "    hooks:\n"
        "      - id: b\n"
        "        additional_dependencies:\n"
        "          - x==1\n"
        "      - additional_dependencies: []\n",
    ) == [
        "p.yaml:6: hook b installs additional_dependencies without hashes: [x==1]",
        "p.yaml:8: hook <no id> installs additional_dependencies without hashes: []",
    ]


# --- regressions from the #911 review ---------------------------------------------


def test_repository_walk_reaches_the_docs_deploy_input():
    """I-1 positive control: the repository-level walk itself sees the real input."""
    rel = ".github/workflows/release-cd-deliver-docs.yml"
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    number = lines.index("      requirements: docs/requirements.lock.txt") + 1
    assert (rel, number, "docs/requirements.lock.txt") in repository_requirement_inputs()


def _git_repo(root: Path, files: dict[str, str], tracked: list[str]) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    subprocess.run(["git", "-C", str(root), "add", "--", *tracked], check=True)


_TMP_WORKFLOW = (
    "jobs:\n  docs:\n    uses: some/repo/.github/workflows/w.yaml@abc\n    with:\n      requirements: r.lock.txt\n"
)


def test_repository_check_flags_an_untracked_input_file(tmp_path: Path):
    """M-4: a file that exists on disk but isn't tracked is absent from a CI checkout."""
    _git_repo(
        tmp_path,
        {".github/workflows/d.yml": _TMP_WORKFLOW, "r.lock.txt": "a==1 --hash=sha256:aa\n"},
        tracked=[".github/workflows/d.yml"],
    )
    assert repository_requirement_input_findings(tmp_path) == [
        ".github/workflows/d.yml:5: requirements input 'r.lock.txt' is not a tracked file"
    ]


def test_repository_check_flags_a_tracked_unhashed_input(tmp_path: Path):
    _git_repo(
        tmp_path,
        {".github/workflows/d.yml": _TMP_WORKFLOW, "r.lock.txt": "a==1\n"},
        tracked=[".github/workflows/d.yml", "r.lock.txt"],
    )
    assert repository_requirement_input_findings(tmp_path) == [
        ".github/workflows/d.yml:5: requirements input r.lock.txt has an unhashed requirement at r.lock.txt:1: a==1"
    ]


def test_include_and_constraint_options_are_flagged_in_every_form():
    """M-1: attached short values and ``-c`` / ``--constraint`` count as includes."""
    hashed = "a==1 --hash=sha256:aa\n"
    for option in (
        "-r other.txt",
        "-rother.txt",
        "--requirement=other.txt",
        "--requirement other.txt",
        "-e .",
        "-e.",
        "--editable=.",
        "--editable .",
        "-c c.txt",
        "-cc.txt",
        "--constraint=c.txt",
        "--constraint c.txt",
    ):
        assert unhashed_requirement_lines(f"{option}\n{hashed}") == [(1, option)], option
    for option in ("--index-url https://x", "-i https://x", "--find-links x", "--no-binary :all:"):
        assert unhashed_requirement_lines(f"{option}\n{hashed}") == [], option


def test_only_a_well_formed_hash_counts():
    """M-2: ``--hash`` needs an ``<alg>:<hex>`` value."""
    for line in ("a==1 --hash=sha256:0aF9", "a==1 --hash sha256:0af9", "a==1 --hash=sha512:ab"):
        assert unhashed_requirement_lines(line + "\n") == [], line
    for line in (
        "a==1 --hashes=sha256:aa",
        "a==1 --hash=",
        "a==1 --hash",
        "a==1 --hash=sha256:",
        "a==1 --hash=sha256:not-hex",
        "a==1 --hash=aa",
        "a==1 --hashx sha256:aa",
    ):
        assert unhashed_requirement_lines(line + "\n") == [(1, line)], line
