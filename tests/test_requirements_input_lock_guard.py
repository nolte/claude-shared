"""Class guard: a skill or agent that writes a requirements input names the lock step (#919).

Guard origin (spec/project/defect-class-guards/ G5): #919. Three shipped skills
told Claude to append a dependency to ``docs/requirements.txt`` and stopped
there, so the hashed lock beside it went stale and a consumer's hash-checked
docs install missed the new package. ``spec/project/project-structure/``
§"Requirements file format" requires the lock to be regenerated from the input.

Selector (G6). Every tracked Markdown file a plugin ships as a skill or agent:
``skills/**/*.md``, ``agents/*.md``, ``plugins/*/skills/**/*.md`` and
``plugins/*/agents/*.md``, read via ``git -C ROOT ls-files``. A new file joins
by being committed. Each of the four patterns has to select something, so an
empty walk fails.

Predicate (G3). A file is a class member when it holds a *write site* and no
*lock step*.

- The unit is one Markdown block outside frontmatter and fenced code: a list item, a table row,
  a heading, or a paragraph, with its wrapped lines joined. A block, not a
  file, because most files that mention an input only read it. Not a line,
  because a wrapped sentence would split verb and file name.
- A write site is a block that names a requirements input (``requirements.txt``,
  ``docs/requirements-dev.txt``, ``requirements/docs.txt``,
  ``requirements*.txt``; never ``*.lock.txt``) and has a word from
  ``WRITE_VERBS`` in it or in a list item it's nested under. The parent counts
  because ``mkdocs-structure-apply`` wrote "Patch the dep manifest:" and named
  the file only in the nested item.
- A lock step is a block that names a ``*.lock.txt`` file and has a term from
  ``LOCK_TERMS``. Naming the lock alone isn't enough: an audit item that only
  reads the lock would otherwise excuse an apply step that never refreshes it.

Write sites that need no lock step are in ALLOWLIST, keyed by file and by a
substring of the block. Other blocks of the same file stay checked, and an
entry that doesn't excuse exactly one block fails (G4).

Not covered (check these by hand):

- a write phrased without a listed verb, or one that never names the file
  ("add the docs dependencies"), including a SKILL.md that delegates to a
  reference; the reference itself is read.
- a verb in the paragraph that introduces a list, rather than in the list.
- anything inside fenced code (``echo x >> requirements.txt``, an agent's output
  template) or frontmatter, whose description routes rather than instructs.
- which write site a lock step belongs to: one lock step satisfies the file.
- whether the lock step is correct, and inputs named ``*.in``.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

SHIPPED = (
    "skills/**/*.md",
    "agents/*.md",
    "plugins/*/skills/**/*.md",
    "plugins/*/agents/*.md",
)

WRITE_VERBS = frozenset(
    """
    add adds adding append appends appending bump bumps bumping create creates creating
    edit edits editing insert inserts inserting patch patches patching
    propose proposes proposing scaffold scaffolds scaffolding update updates updating
    write writes writing
    """.split()
)
LOCK_TERMS = (
    "--generate-hashes",
    "regenerate",
    "regenerates",
    "regenerating",
    "refresh",
    "refreshes",
    "refreshing",
    "re-run",
    "re-runs",
    "re-running",
)

# (file, substring of the block) -> why that write site needs no lock step
ALLOWLIST: dict[tuple[str, str], str] = {
    (
        "plugins/nolte-claude-dev/skills/skill-agent-catalog-apply/references/audit-checklist.md",
        "Docs deps include the surface's plugins",
    ): "read-only audit row; 'write' is what the on_pre_build hook does to catalog pages",
    (
        "skills/mkdocs-structure-apply/SKILL.md",
        "detecting the project's package manager",
    ): "tool justification that only detects the file; 'create' is `gh pr create`, which it forbids",
    (
        "skills/project-structure-apply/examples/01-fresh-python-app-scaffolding.md",
        "scaffold as comment-only placeholder",
    ): "a comment-only placeholder lists no dependency, and the spec gives it no lock",
    (
        "skills/project-structure-apply/examples/01-fresh-python-app-scaffolding.md",
        "`pyproject.toml` patch: add",
    ): "patches pyproject.toml; requirements.txt is named only as the home of runtime dependencies",
    (
        "skills/project-structure-apply/examples/01-fresh-python-app-scaffolding.md",
        "MkDocs site skeleton: **dispatch",
    ): "dispatches mkdocs-structure-apply, whose references/operations.md carries the lock step",
    (
        "skills/project-structure-apply/examples/02-claude-plugin-github-config.md",
        "a hashed lock generated from `docs/requirements.txt`",
    ): "example output that already names the hashed lock as generated from the input",
}

REQUIREMENTS_FILE = re.compile(r"[\w./<>-]*requirements[\w./<>*-]*\.txt")
WORD = re.compile(r"[a-z]+")
LOCK_TERM = re.compile(
    r"(?<![\w-])(?:" + "|".join(map(re.escape, LOCK_TERMS)) + r")(?![\w-])"
)
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
FENCE = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)?(`{3,}|~{3,})([^`]*)$")
LIST_ITEM = re.compile(r"(\s*)(?:[-*+]|\d+[.)])\s+")
STANDALONE = re.compile(r"\s*(?:\||#{1,6}\s)")


@dataclass
class Block:
    line: int
    text: str
    parents: str  # joined text of the list items this block is nested under


@dataclass
class Site:
    path: str
    line: int
    verb: str
    target: str
    text: str

    def __str__(self) -> str:
        return (
            f"{self.path}:{self.line}: write verb {self.verb!r} on {self.target}, but the file has no "
            "lock step. Name the regeneration of the hashed <set>.lock.txt beside the input, per "
            "spec/project/project-structure/ §Requirements file format"
        )


def shipped_markdown(root: Path) -> dict[str, list[str]]:
    """Tracked files per SHIPPED pattern; raises when git can't list them."""
    return {
        pattern: [
            raw.decode("utf-8")
            for raw in subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--", f":(glob){pattern}"],
                check=True,
                capture_output=True,
            ).stdout.split(b"\0")
            if raw
        ]
        for pattern in SHIPPED
    }


def blocks(text: str) -> list[Block]:
    """Split Markdown into blocks, dropping frontmatter and fenced code, joining wrapped lines."""
    body = FRONTMATTER.sub(lambda match: "\n" * match[0].count("\n"), text)
    found: list[Block] = []
    items: list[tuple[int, Block]] = []  # open list items: (indent, block)
    current: Block | None = None
    fence: str | None = None
    for number, line in enumerate(body.splitlines(), 1):
        marker = FENCE.match(line)
        if fence is not None:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence, current = marker[1], None
            continue
        if not line.strip():
            current = None
            continue
        item = LIST_ITEM.match(line)
        if current is not None and item is None and not STANDALONE.match(line):
            current.text += " " + line.strip()
            continue
        indent = len(item[1]) if item else len(line) - len(line.lstrip())
        while items and items[-1][0] >= indent:
            items.pop()
        current = Block(
            number, line.strip(), " ".join(block.text for _, block in items)
        )
        found.append(current)
        if item:
            items.append((indent, current))
        elif STANDALONE.match(line):
            current = None
    if fence is not None:
        raise ValueError("unclosed code fence: the rest of the file would go unread")
    return found


def unlocked_write_sites(path: str, text: str) -> list[Site]:
    """Write sites of a file without a lock step; empty when it has one."""
    sites: list[Site] = []
    for block in blocks(text):
        if ".lock.txt" in block.text and LOCK_TERM.search(block.text.lower()):
            return []
        inputs = [
            name
            for name in REQUIREMENTS_FILE.findall(block.text)
            if not name.endswith(".lock.txt")
        ]
        words = WORD.findall(f"{block.text} {block.parents}".lower())
        verb = next((word for word in words if word in WRITE_VERBS), None)
        if inputs and verb:
            sites.append(Site(path, block.line, verb, inputs[0], block.text))
    return sites


def all_sites(root: Path, paths: list[str]) -> list[Site]:
    return [
        site
        for path in paths
        for site in unlocked_write_sites(
            path, (root / path).read_text(encoding="utf-8")
        )
    ]


def repo_sites() -> list[Site]:
    return all_sites(
        ROOT, [path for paths in shipped_markdown(ROOT).values() for path in paths]
    )


def excused(site: Site) -> bool:
    return any(site.path == path and part in site.text for path, part in ALLOWLIST)


def test_every_shipped_pattern_selects_files():
    selected = shipped_markdown(ROOT)
    assert [pattern for pattern in SHIPPED if not selected[pattern]] == []


def test_no_shipped_file_writes_a_requirements_input_without_the_lock_step():
    problems = [str(site) for site in repo_sites() if not excused(site)]
    assert problems == [], "\n".join(problems)


def test_every_allowlist_entry_excuses_exactly_one_write_site():
    sites = repo_sites()
    counts = {
        (path, part): sum(site.path == path and part in site.text for site in sites)
        for path, part in ALLOWLIST
    }
    assert len(ALLOWLIST) == 6
    assert {key: count for key, count in counts.items() if count != 1} == {}


APPEND = "- Append `mkdocs-foo` to `docs/requirements.txt`.\n"


@pytest.mark.parametrize(
    ("text", "line", "verb"),
    [
        pytest.param("# Apply\n\n" + APPEND, 3, "append", id="list-item"),
        pytest.param(
            "Then add the plugin\nto `requirements/docs.txt`.\n",
            1,
            "add",
            id="wrapped-paragraph",
        ),
        pytest.param(
            "- Patch the manifest:\n  - Detect `requirements-dev.txt`.\n",
            2,
            "patch",
            id="verb-in-parent",
        ),
        pytest.param(
            "---\nname: x\n---\n" + APPEND,
            4,
            "append",
            id="line-number-after-frontmatter",
        ),
        pytest.param("```\nx\n```\n" + APPEND, 4, "append", id="after-a-fence"),
        pytest.param(
            "```inline```\n\n" + APPEND, 3, "append", id="after-inline-triple-backticks"
        ),
        pytest.param(
            APPEND + "- A `docs/requirements.lock.txt` that lacks the pin is drift.\n",
            1,
            "append",
            id="lock-only-read",
        ),
    ],
)
def test_guard_reports_a_write_without_the_lock_step(text, line, verb):
    assert [
        (site.line, site.verb) for site in unlocked_write_sites("SKILL.md", text)
    ] == [(line, verb)]


@pytest.mark.parametrize(
    "lock_step",
    [
        "- Regenerate `docs/requirements.lock.txt` from it.\n",
        "- Run `uv pip compile docs/requirements.txt --output-file=docs/requirements.lock.txt --generate-hashes`.\n",
    ],
)
def test_guard_accepts_a_write_with_the_lock_step(lock_step):
    assert unlocked_write_sites("SKILL.md", APPEND) != []
    assert unlocked_write_sites("SKILL.md", APPEND + lock_step) == []


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(
            "- Add `docs/requirements.lock.txt` to the commit.\n", id="lock-only"
        ),
        pytest.param(
            "- Read `docs/requirements.txt`.\n- Add a nav entry.\n",
            id="verb-in-sibling-item",
        ),
    ],
)
def test_guard_ignores_a_block_that_writes_no_input(text):
    assert blocks(text) != []
    assert unlocked_write_sites("SKILL.md", text) == []


def test_guard_refuses_an_unclosed_fence():
    with pytest.raises(ValueError, match="unclosed code fence"):
        unlocked_write_sites("SKILL.md", "```\n" + APPEND)


def test_message_names_file_line_verb_and_remedy():
    message = str(unlocked_write_sites("skills/x/SKILL.md", APPEND)[0])
    for part in (
        "skills/x/SKILL.md:1",
        "'append'",
        "docs/requirements.txt",
        "<set>.lock.txt",
        "project-structure/",
    ):
        assert part in message
