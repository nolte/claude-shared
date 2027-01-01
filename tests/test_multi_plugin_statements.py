"""Class guard: spec/ and docs/ prose doesn't claim the repository ships one plugin (#846).

Guard origin (spec/project/defect-class-guards/ G5): #846, where the
installation, architecture, glossary, interfaces, project-structure,
troubleshooting and index pages -- and the plugin-scoping spec itself --
still said the repository ships a single Claude Code plugin, or that every
skill is invoked as ``/nolte-shared:<skill>``, after the repository had
grown to six plugins (``.claude-plugin/marketplace.json``). The class is
"prose that states the pre-split plugin count or namespace as current fact",
which no other gate catches: the text lints clean and every link resolves.

Selector (G6). Every ``*.md`` that ``git -C ROOT ls-files -z -- spec docs``
lists, minus any path containing ``/research/`` (research notes quote the
state they researched and are not current-fact prose); a file joins by being
committed, not by being named. Fallback when git isn't available, ``ROOT``
isn't a work tree, or a caller forces it (``use_git=False``): ``rglob("*.md")``
below ``spec`` and ``docs``.

Predicate (G3). None of these fixed, case-sensitive phrases occurs anywhere
in a selected file (fixed vocabulary, no free-text regex):

- ``nolte-shared:<skill>``
- ``single Claude Code plugin``
- ``exactly one such plugin``
- ``einzelnes Claude-Code-Plugin``
- ``genau ein solches Plugin``

Code spans and fences are NOT exempt: the defect is usually written in
backticks (```/nolte-shared:<skill>```). Each occurrence fails with
``file:line`` and the phrase; the fix is ``/<plugin>:<skill>`` or naming the
plugin that owns the skill, per spec/claude/plugin-scoping/.

Not covered: ``nolte-shared:<name>`` is deliberately absent from the list,
because docs/*/project/index.md correctly names nolte-shared's own
supporting skills that way; a ``/nolte-shared:<name>`` used for a skill that
another plugin owns therefore passes. Paraphrases also pass ("ein einzelnes
Plugin", "this plugin", "the plugin", "one plugin"), as do the phrases split
across a line break, a stale plugin count written as a number ("ships two
plugins"), and files outside spec/ and docs/ (skills, agents, README,
CLAUDE.md).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SELECTED_ROOTS = ("spec", "docs")
EXCLUDED_SEGMENT = "/research/"
PHRASES = (
    "nolte-shared:<skill>",
    "single Claude Code plugin",
    "exactly one such plugin",
    "einzelnes Claude-Code-Plugin",
    "genau ein solches Plugin",
)
FIX = "use `/<plugin>:<skill>` or name the plugin that owns the skill (spec/claude/plugin-scoping/)"


def prose_files(root: Path, use_git: bool = True) -> list[str]:
    """Every tracked ``*.md`` below spec/ and docs/ outside ``/research/``, relative to `root`."""
    listed = None
    if use_git:
        try:
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--", *SELECTED_ROOTS], capture_output=True, timeout=60
            )
        except (OSError, subprocess.TimeoutExpired):
            listed = None
    if listed is not None and listed.returncode == 0:
        rels = [rel for rel in listed.stdout.decode("utf-8").split("\0") if rel]
    else:
        rels = [
            p.relative_to(root).as_posix()
            for top in SELECTED_ROOTS
            if (root / top).is_dir()
            for p in (root / top).rglob("*.md")
        ]
    return sorted(
        rel for rel in rels if rel.endswith(".md") and EXCLUDED_SEGMENT not in f"/{rel}" and (root / rel).is_file()
    )


def single_plugin_claims(text: str, name: str) -> list[str]:
    """One ``name:line: 'phrase'`` entry per occurrence of a listed phrase, code included."""
    problems: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for phrase in PHRASES:
            problems.extend(f"{name}:{number}: {phrase!r}" for _ in range(line.count(phrase)))
    return problems


FILES = prose_files(ROOT)


@pytest.mark.parametrize("rel", FILES)
def test_prose_does_not_claim_a_single_plugin(rel):
    problems = single_plugin_claims((ROOT / rel).read_text(encoding="utf-8"), rel)
    assert not problems, (
        f"{len(problems)} statement(s) still claim the repository ships one plugin or that every "
        f"skill is `/nolte-shared:<skill>`; the repository ships six plugins "
        f"(.claude-plugin/marketplace.json) -- {FIX}:\n" + "\n".join(problems)
    )


def test_selector_reaches_the_index_and_the_scoping_spec():
    """G6: the selection is derived and non-empty, and covers both pages the class was found on."""
    assert "docs/en/index.md" in FILES
    assert "spec/claude/plugin-scoping/en.md" in FILES
    assert all(rel.endswith(".md") and rel.split("/", 1)[0] in SELECTED_ROOTS for rel in FILES)
    assert not any(EXCLUDED_SEGMENT in f"/{rel}" for rel in FILES)


# --- the predicate, on synthetic input --------------------------------------------


@pytest.mark.parametrize("phrase", PHRASES)
def test_each_phrase_is_refused_with_file_and_line(phrase):
    problems = single_plugin_claims(f"# Title\n\nThe repo is {phrase} here.\n", "docs/x.md")
    assert problems == [f"docs/x.md:3: {phrase!r}"]


def test_phrase_in_code_span_and_fence_is_refused():
    text = "Call `/nolte-shared:<skill>`.\n\n```text\n/nolte-shared:<skill>\n```\n"
    assert single_plugin_claims(text, "f.md") == [
        "f.md:1: 'nolte-shared:<skill>'",
        "f.md:4: 'nolte-shared:<skill>'",
    ]


def test_every_occurrence_on_a_line_is_reported():
    problems = single_plugin_claims("`/nolte-shared:<skill>` or `/nolte-shared:<skill>`\n", "f.md")
    assert problems == ["f.md:1: 'nolte-shared:<skill>'"] * 2


@pytest.mark.parametrize(
    "line",
    [
        "The supporting skills keep the `/nolte-shared:<name>` prefix.",
        "Skills are invoked as `/<plugin>:<skill>`, e.g. `/nolte-planning:sprint-plan`.",
        "The repository ships six Claude Code plugins.",
        "Ein einzelnes Plugin bleibt überschaubar.",
    ],
)
def test_correct_forms_pass(line):
    assert single_plugin_claims(f"{line}\n", "f.md") == []


def test_matching_is_case_sensitive():
    assert single_plugin_claims("Single Claude Code Plugin\n", "f.md") == []
    # positive control: the exact casing is refused
    assert single_plugin_claims("single Claude Code plugin\n", "f.md") == ["f.md:1: 'single Claude Code plugin'"]


@pytest.mark.parametrize("use_git", [True, False])
def test_selector_excludes_research_and_non_markdown(tmp_path, use_git):
    for rel in (
        "spec/a/en.md",
        "spec/a/research/notes.md",
        "docs/en/index.md",
        "docs/en/research/x.md",
        "docs/en/img.svg",
        "skills/s/SKILL.md",
        "README.md",
    ):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("single Claude Code plugin\n", encoding="utf-8")
    if use_git:
        subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True, timeout=60)
        subprocess.run(["git", "-C", str(tmp_path), "add", "-A"], check=True, timeout=60)
    selected = prose_files(tmp_path, use_git=use_git)
    assert selected == ["docs/en/index.md", "spec/a/en.md"]
    # positive control: an excluded research file does carry the phrase
    text = (tmp_path / "spec/a/research/notes.md").read_text(encoding="utf-8")
    assert single_plugin_claims(text, "spec/a/research/notes.md") != []


def test_selector_with_git_ignores_untracked_files(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "tracked.md").write_text("x\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True, timeout=60)
    subprocess.run(["git", "-C", str(tmp_path), "add", "-A"], check=True, timeout=60)
    (tmp_path / "docs" / "untracked.md").write_text("x\n", encoding="utf-8")
    assert prose_files(tmp_path) == ["docs/tracked.md"]
    # positive control: the rglob fallback does see the untracked file
    assert prose_files(tmp_path, use_git=False) == ["docs/tracked.md", "docs/untracked.md"]
