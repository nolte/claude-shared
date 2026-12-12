"""Class guards for the three execution surfaces of the 2026-Q4 code-security audit (#677).

Guard origin (spec/project/defect-class-guards/ G5): the 2026-Q4 whole-codebase
code-security review found three ways for unreviewed input to reach a shell:

1. ``.claude/settings.json`` allowlisted ``Bash(git fetch *)`` and
   ``Bash(git ls-remote *)``. Both commands accept ``--upload-pack=<command>``,
   so the wildcard let a prompt-injected invocation run a program without a
   permission prompt (spec/claude/permission-allowlist/, prefix-form MUST NOT).
2. ``Taskfile.yml`` pinned the remote ``nolte/taskfiles`` include to a tag that
   no ruleset protects while CI runs ``task --yes`` (spec/project/taskfile/,
   §Shared Taskfiles).
3. ``skills/pull-request-create`` templated ``gh pr create --title "<title>"``;
   double quotes hand backticks and ``$(…)`` in an issue-derived title to the
   shell.

Predicate 1 fails closed: every wildcard entry must name a command on a short,
reviewed list of commands without such an option, so a new wildcard is refused
until someone adds it there. Predicates 2 and 3 are fixed shapes, not free-text
regexes over prose.

Selectors (G6): predicate 1 reads ``permissions.allow`` of the tracked
``.claude/settings.json``; predicate 2 reads every ``TASK_COLLECTION_BASE:``
line of the tracked root ``Taskfile.yml``; predicate 3 reads every Markdown
file under ``skills/``, ``agents/``, ``plugins/`` and ``spec/`` listed by
``git ls-files``, so a new skill or template joins by being committed.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Commands reviewed to take no option that runs a program, sets configuration,
# or writes a named file (spec/claude/permission-allowlist/). Only these may
# carry a wildcard; add a command here only after reading its option list.
SAFE_PREFIX_COMMANDS = frozenset(
    {
        "git merge-base",
        "git check-ignore",
        "gh label list",
    }
)

# Text options whose value is operator-, issue- or PR-derived prose, in the
# long, short, and `=` forms (`gh` -t/-b/-n, `git commit -m`).
TEXT_OPTION_DOUBLE_QUOTED = re.compile(r'(?<![\w-])(?:--title|--body|--notes|-t|-b|-n|-m)(?:=|\s+)"<')

SHA_PIN = re.compile(r"https://raw\.githubusercontent\.com/nolte/taskfiles/[0-9a-f]{40}/src(\s|$)")


def prefix_form_exec_entries(allow: list[str]) -> list[str]:
    """Return Bash wildcard entries whose command isn't on the reviewed safe list."""
    hits = []
    for entry in allow:
        if entry == "Bash":
            hits.append(entry)
            continue
        if not (entry.startswith("Bash(") and entry.endswith(")")):
            continue
        pattern = " ".join(entry[len("Bash(") : -1].split())
        if "*" not in pattern:
            continue
        command = pattern
        for suffix in (" *", ":*"):
            if command.endswith(suffix):
                command = command[: -len(suffix)]
                break
        if "*" in command or command not in SAFE_PREFIX_COMMANDS:
            hits.append(entry)
    return hits


def unpinned_collection_bases(taskfile_text: str) -> list[str]:
    """Return TASK_COLLECTION_BASE values that aren't a commit-SHA pin."""
    hits = []
    for line in taskfile_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("TASK_COLLECTION_BASE:"):
            continue
        value = stripped.split(":", 1)[1].strip()
        if not SHA_PIN.match(value):
            hits.append(value)
    return hits


def double_quoted_gh_text(markdown: str) -> list[str]:
    """Return statements that pass a placeholder text option in double quotes.

    Lines are joined across shell continuations (a trailing backslash) and
    across a line break between an option and its value, so a template split
    over several lines is read as one statement.
    """
    joined = re.sub(r"\\\n\s*", " ", markdown)
    joined = re.sub(r"(--(?:title|body|notes))\s*\n\s*", r"\1 ", joined)
    hits = []
    for line in joined.splitlines():
        if TEXT_OPTION_DOUBLE_QUOTED.search(line):
            hits.append(line.strip())
    return hits


def _tracked_markdown() -> list[Path]:
    out = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", "skills/*.md", "agents/*.md", "plugins/*.md", "spec/*.md"],
        capture_output=True,
        check=True,
    ).stdout
    paths = [ROOT / p.decode("utf-8") for p in out.split(b"\0") if p]
    assert paths, "selector listed no Markdown files"
    return paths


def test_allowlist_has_no_prefix_form_for_exec_option_commands() -> None:
    allow = json.loads((ROOT / ".claude/settings.json").read_text())["permissions"]["allow"]
    assert prefix_form_exec_entries(allow) == []


def test_task_collection_base_is_pinned_to_a_commit_sha() -> None:
    text = (ROOT / "Taskfile.yml").read_text()
    assert "TASK_COLLECTION_BASE:" in text
    assert unpinned_collection_bases(text) == []


def test_no_gh_text_template_double_quotes_a_placeholder() -> None:
    hits = {
        str(path.relative_to(ROOT)): found
        for path in _tracked_markdown()
        if (found := double_quoted_gh_text(path.read_text(encoding="utf-8")))
    }
    assert hits == {}


# Positive controls: each predicate fires on the shape it guards against.


@pytest.mark.parametrize(
    "entry",
    [
        "Bash(git fetch *)",
        "Bash(git ls-remote *)",
        "Bash(git *)",
        "Bash(git fetch:*)",
        "Bash(git  fetch *)",
        "Bash(git fetch * develop)",
        "Bash(git log *)",
        "Bash(vale *)",
        "Bash(*)",
        "Bash",
    ],
)
def test_predicate_flags_prefix_form(entry: str) -> None:
    safe = ["Bash(git fetch origin develop)", "Bash(git merge-base *)", "Bash(gh label list:*)", "Read"]
    assert prefix_form_exec_entries([entry, *safe]) == [entry]


def test_predicate_flags_tag_pin() -> None:
    tag = "  TASK_COLLECTION_BASE: https://raw.githubusercontent.com/nolte/taskfiles/v0.1.4/src\n"
    sha = "  TASK_COLLECTION_BASE: https://raw.githubusercontent.com/nolte/taskfiles/" + "a" * 40 + "/src  # v0.1.4\n"
    assert unpinned_collection_bases(tag) == ["https://raw.githubusercontent.com/nolte/taskfiles/v0.1.4/src"]
    assert unpinned_collection_bases(sha) == []


@pytest.mark.parametrize(
    "bad",
    [
        'gh pr create --base develop --title "<title>" --body x\n',
        'gh release edit v1 --notes "<full-body>"\n',
        'gh pr create --base develop \\\n   --body "<body>"\n',
        'gh pr create --title\n   "<title>"\n',
        'gh pr create --title="<title>"\n',
        'gh pr create -t "<title>" -b x\n',
        'git commit -m "<message>"\n',
    ],
)
def test_predicate_flags_double_quoted_text(bad: str) -> None:
    assert len(double_quoted_gh_text(bad)) == 1


def test_predicate_passes_safe_text_forms() -> None:
    good = (
        "gh pr create --base develop --title '<title>' --body \"$(cat <<'PR_BODY_EOF'\n"
        "gh release edit v1 --notes-file <tempfile>\n"
    )
    assert double_quoted_gh_text(good) == []
