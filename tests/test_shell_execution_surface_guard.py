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

Each predicate below is a fixed vocabulary, not a free-text regex over prose
(the guard must refuse the class, not every sentence that mentions it).

Selectors (G6): predicate 1 reads ``permissions.allow`` of the tracked
``.claude/settings.json``; predicate 2 reads every ``TASK_COLLECTION_BASE:``
line of the tracked root ``Taskfile.yml``; predicate 3 reads every Markdown
file under ``skills/``, ``agents/`` and ``plugins/`` listed by
``git ls-files``, so a new skill joins by being committed.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Commands that take an option which runs a program, sets configuration, or
# writes a named file. A prefix-form allowlist entry for any of them is a class
# member. Extend the list when another such command is allowlisted.
EXEC_OPTION_COMMANDS = (
    "git fetch",
    "git ls-remote",
    "git clone",
    "git pull",
    "git archive",
    "git submodule",
    "git -c",
    "git",
)

# `gh` subcommands whose --title/--body take operator- or issue-derived text.
GH_TEXT_COMMANDS = ("gh pr create", "gh pr edit", "gh issue create", "gh issue edit", "gh issue comment", "gh pr comment")

SHA_PIN = re.compile(r"https://raw\.githubusercontent\.com/nolte/taskfiles/[0-9a-f]{40}/src(\s|$)")


def prefix_form_exec_entries(allow: list[str]) -> list[str]:
    """Return allowlist entries that use the prefix form for an exec-option command."""
    hits = []
    for entry in allow:
        if not (entry.startswith("Bash(") and entry.endswith(" *)")):
            continue
        command = entry[len("Bash(") : -len(" *)")]
        if command in EXEC_OPTION_COMMANDS:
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
    """Return lines that pass a placeholder title or body to a gh text command in double quotes."""
    hits = []
    for line in markdown.splitlines():
        if not any(cmd in line for cmd in GH_TEXT_COMMANDS) and "--title" not in line:
            continue
        if '--title "<' in line or '--body "<' in line:
            hits.append(line.strip())
    return hits


def _tracked_markdown() -> list[Path]:
    out = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", "skills/*.md", "agents/*.md", "plugins/*.md"],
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


@pytest.mark.parametrize("entry", ["Bash(git fetch *)", "Bash(git ls-remote *)", "Bash(git *)"])
def test_predicate_flags_prefix_form(entry: str) -> None:
    assert prefix_form_exec_entries([entry, "Bash(git fetch origin develop)", "Bash(git log *)"]) == [entry]


def test_predicate_flags_tag_pin() -> None:
    tag = "  TASK_COLLECTION_BASE: https://raw.githubusercontent.com/nolte/taskfiles/v0.1.4/src\n"
    sha = "  TASK_COLLECTION_BASE: https://raw.githubusercontent.com/nolte/taskfiles/" + "a" * 40 + "/src  # v0.1.4\n"
    assert unpinned_collection_bases(tag) == ["https://raw.githubusercontent.com/nolte/taskfiles/v0.1.4/src"]
    assert unpinned_collection_bases(sha) == []


def test_predicate_flags_double_quoted_title() -> None:
    bad = 'gh pr create --base develop --title "<title>" --body "$(cat <<\'EOF\'\n'
    good = "gh pr create --base develop --title '<title>' --body \"$(cat <<'PR_BODY_EOF'\n"
    assert double_quoted_gh_text(bad) == [bad.strip()]
    assert double_quoted_gh_text(good) == []
