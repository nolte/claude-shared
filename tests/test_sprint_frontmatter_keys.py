"""Lint: a sprint's frontmatter carries only the keys the sprint schema declares.

Rule owner: ``spec/project/sprint/`` §"Frontmatter schema". Selector: every
``project/sprints/*.md`` file. Predicate: the frontmatter has no key beyond the
nine required ones and the optional ``cancelled_reason``, and none twice.
``closed`` gets its own message, since the spec rejects it by name: the field is
``ended``, because it covers both ``closed`` and ``cancelled``.

Not covered: missing keys, their order, and their values, which
``sprint-readiness-reviewer`` checks.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SPRINTS = sorted((ROOT / "project" / "sprints").glob("*.md"))
REQUIRED = (
    "number",
    "status",
    "started",
    "ended",
    "value_statement",
    "artifact_ref",
    "last_commit",
    "roadmap_items",
    "features",
)
ALLOWED = {*REQUIRED, "cancelled_reason"}


def _key_problems(text: str) -> list[str]:
    """The frontmatter keys the schema doesn't declare, or why the frontmatter can't be read."""
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        return ["no frontmatter fence on the first line"]
    end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), None)
    if end is None:
        return ["the frontmatter fence isn't closed"]
    try:
        # The node tree keeps a repeated key, which safe_load would drop silently.
        node = yaml.compose("\n".join(lines[1:end]), Loader=yaml.SafeLoader)
    except yaml.YAMLError as exc:
        return [f"the frontmatter isn't valid YAML: {exc}"]
    if not isinstance(node, yaml.MappingNode):
        return ["the frontmatter isn't a mapping"]
    problems = []
    seen: set[str] = set()
    for key_node, _ in node.value:
        key = key_node.value if isinstance(key_node, yaml.ScalarNode) else str(key_node.tag)
        if key == "closed":
            problems.append("`closed` isn't a sprint field; the terminal date is `ended`")
        elif key not in ALLOWED:
            problems.append(f"unknown frontmatter key `{key}`")
        if key in seen:
            problems.append(f"frontmatter key `{key}` appears twice")
        seen.add(key)
    return problems


def _sprint(*extra: str) -> str:
    fields = [f"{key}: null" for key in REQUIRED]
    return "\n".join(["---", *fields, *extra, "---", "", "## Goal", "", "closed: body text", ""])


def test_the_sprint_directory_is_not_empty():
    """An empty glob would leave the parametrised lint below without a single case."""
    assert SPRINTS


@pytest.mark.parametrize("path", SPRINTS, ids=lambda p: p.name)
def test_sprint_frontmatter_has_only_declared_keys(path):
    assert _key_problems(path.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("extra", [(), ("cancelled_reason: replanned",)])
def test_the_declared_keys_are_accepted(extra):
    assert _key_problems(_sprint(*extra)) == []


@pytest.mark.parametrize(
    ("extra", "problem"),
    [
        ("velocity: 21", "unknown frontmatter key `velocity`"),
        ("verifies_sprint_value: acceptance-1", "unknown frontmatter key `verifies_sprint_value`"),
        ("Status: closed", "unknown frontmatter key `Status`"),
        ("closed: 2026-12-30", "`closed` isn't a sprint field; the terminal date is `ended`"),
        ("status: closed", "frontmatter key `status` appears twice"),
    ],
)
def test_an_undeclared_key_is_rejected(extra, problem):
    assert _key_problems(_sprint(extra)) == [problem]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("# Sprint\n", "no frontmatter fence on the first line"),
        ("---\nnumber: 1\n", "the frontmatter fence isn't closed"),
        ("---\n- number\n---\n", "the frontmatter isn't a mapping"),
    ],
)
def test_unreadable_frontmatter_is_rejected(text, problem):
    assert _key_problems(text) == [problem]
