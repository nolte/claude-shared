"""Class guard: a spec translation keeps the canonical's headings, AC checkboxes and list items (#829, #840).

Guard origin (spec/project/defect-class-guards/ G5): #829, where
``spec/claude/skill-management/de.md`` was missing two ``###`` sections that
its canonical ``en.md`` carries. The class is "a translation drifts
structurally from its canonical", which no other gate catches: both files
lint clean on their own. #840 extended it to list items after
``spec/claude/agent-management/de.md`` had lost a requirement bullet inside a
section whose heading tree still matched.

Selector (G6). The canonical language and the configured languages come from
``spec/.spec-config.yml`` (``canonical_language``, ``languages``,
``spec_root``; defaults ``en`` / ``[en, de]`` / ``spec``). A spec folder is
selected when ``git -C ROOT ls-files -z -- <spec_root>`` lists a
``<canonical>.md`` in it; each translation ``<lang>.md`` listed beside it, for
every other configured language, is compared with that canonical. A folder
joins by being committed, not by being named. A translation that doesn't exist
isn't this guard's concern and is never selected (so nothing is skipped).
Fallback when git isn't available, ``ROOT`` isn't a work tree, or a caller
forces it (``use_git=False``): ``rglob`` below ``spec_root``.

Predicate (G3). Outside fenced code blocks (````` ``` ````` or ``~~~``, closed
by the same character with at least the opening run length):

1. the sequence of ATX heading levels (``#`` to ``######`` followed by a
   space or the line end) equals the canonical's, so a dropped, reordered or
   re-levelled heading fails, not only a missing one;
2. the number of acceptance-criteria checkbox lines (``- [ ]`` at line start)
   equals the canonical's;
3. once 1 and 2 hold, per section -- the part before the first heading, then
   the text between one heading and the next -- the number of top-level list
   items (``^[-*+] ``) and the number of nested list items (``^ +[-*+] ``)
   equal the canonical's. Bold is irrelevant: ``- **MUST** x`` and ``- x``
   are both one item. A failure names the folder, the 1-based section number
   (the heading's position, as in "heading #N"), the canonical heading text
   and both counts.

A fence still open at the end of a file is itself a failure, because it would
hide every heading, checkbox and list item after it from the comparison.

Not covered: heading text (a swap of two same-level headings keeps the
sequence); the order or nesting depth of list items within a section (only
the two counts); ordered list items (``1.``); list items after a tab
indent; table rows; Setext headings; checked boxes (``- [x]``); indented
checkboxes as checkboxes (they count as nested list items); fences indented
by four or more spaces (inside deep list items) are not recognised as fences.
The rule itself is spec/project/docs-multilingual-authoring/ §"Structural
parity of the translation", applied to spec/ by the ``spec`` skill.
"""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "spec" / ".spec-config.yml"

HEADING = re.compile(r"^#{1,6}(?:[ \t]|$)")
CHECKBOX = re.compile(r"^- \[ \]")
TOP_ITEM = re.compile(r"^[-*+] ")
NESTED_ITEM = re.compile(r"^ +[-*+] ")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


@dataclass(frozen=True)
class Config:
    canonical: str
    languages: tuple[str, ...]
    spec_root: str


@dataclass(frozen=True)
class Counts:
    headings: tuple[int, ...]  # the level of each ATX heading, in order
    checkboxes: int
    unclosed_fence: bool = False


@dataclass(frozen=True)
class Section:
    title: str  # the heading line without its `#` run; "" for the part before the first heading
    top_items: int
    nested_items: int


def load_config(path: Path = CONFIG) -> Config:
    """The spec config, shape-checked; a missing file means the documented defaults."""
    if not path.is_file():
        return Config("en", ("en", "de"), "spec")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be a mapping, got {type(data).__name__}")
    canonical = data.get("canonical_language", "en")
    languages = data.get("languages", ["en", "de"])
    spec_root = data.get("spec_root", "spec")
    if not isinstance(canonical, str) or not canonical:
        raise ValueError(f"{path}: canonical_language must be a non-empty string")
    if not isinstance(languages, list) or not all(isinstance(x, str) and x for x in languages):
        raise ValueError(f"{path}: languages must be a list of non-empty strings")
    if not isinstance(spec_root, str) or not spec_root:
        raise ValueError(f"{path}: spec_root must be a non-empty string")
    return Config(canonical, tuple(languages), spec_root)


def outside_fences(text: str) -> tuple[list[str], bool]:
    """The lines outside fenced code blocks, and whether a fence is still open at EOF."""
    lines: list[str] = []
    fence: str | None = None  # the opening run, e.g. "```" or "~~~~"
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence is None:
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                fence = match.group(1)
                continue
            lines.append(line)
        elif (match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence)
              and not match.group(2).strip()):
            fence = None
    return lines, fence is not None


def count_structure(text: str) -> Counts:
    """Heading levels and `- [ ]` lines outside fenced code blocks."""
    headings: list[int] = []
    checkboxes = 0
    lines, unclosed = outside_fences(text)
    for line in lines:
        if HEADING.match(line):
            headings.append(len(line) - len(line.lstrip("#")))
        elif CHECKBOX.match(line):
            checkboxes += 1
    return Counts(tuple(headings), checkboxes, unclosed)


def count_sections(text: str) -> list[Section]:
    """Top-level and nested list items per section, outside fenced code blocks.

    Element 0 is the part before the first heading; element N the section
    opened by heading #N.
    """
    sections = [Section("", 0, 0)]
    for line in outside_fences(text)[0]:
        if HEADING.match(line):
            sections.append(Section(line.lstrip("#").strip(), 0, 0))
            continue
        last = sections[-1]
        if TOP_ITEM.match(line):
            sections[-1] = Section(last.title, last.top_items + 1, last.nested_items)
        elif NESTED_ITEM.match(line):
            sections[-1] = Section(last.title, last.top_items, last.nested_items + 1)
    return sections


def list_item_problem(want: list[Section], got: list[Section], canonical_name: str) -> str | None:
    """The first section whose list-item counts differ (both lists come from equal heading trees)."""
    for number, (w, g) in enumerate(zip(want, got)):
        if (w.top_items, w.nested_items) != (g.top_items, g.nested_items):
            where = f'section #{number} "{w.title}"' if number else "the part before the first heading"
            return (f"{where}: {g.top_items} top-level / {g.nested_items} nested list items, "
                    f"{canonical_name} has {w.top_items} / {w.nested_items}")
    return None


def spec_files(root: Path, spec_root: str, use_git: bool = True) -> set[str]:
    """Every tracked *.md below `spec_root`, relative to `root` (rglob without git)."""
    listed = None
    if use_git:
        try:
            listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", spec_root],
                                    capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            listed = None
    if listed is not None and listed.returncode == 0:
        rels = [rel for rel in listed.stdout.decode("utf-8").split("\0") if rel.endswith(".md")]
    else:
        rels = [p.relative_to(root).as_posix() for p in (root / spec_root).rglob("*.md")]
    return {rel for rel in rels if (root / rel).is_file()}


def translation_pairs(root: Path, config: Config, use_git: bool = True) -> list[tuple[str, str]]:
    """(folder, language) for each translation present beside a canonical."""
    files = spec_files(root, config.spec_root, use_git)
    pairs = []
    for rel in sorted(files):
        folder, _, name = rel.rpartition("/")
        if name != f"{config.canonical}.md":
            continue
        for lang in config.languages:
            if lang != config.canonical and f"{folder}/{lang}.md" in files:
                pairs.append((folder, lang))
    return pairs


def parity_problem(root: Path, folder: str, canonical: str, lang: str) -> str | None:
    want_text = (root / folder / f"{canonical}.md").read_text(encoding="utf-8")
    got_text = (root / folder / f"{lang}.md").read_text(encoding="utf-8")
    want = count_structure(want_text)
    got = count_structure(got_text)
    for name, counts in ((f"{canonical}.md", want), (f"{lang}.md", got)):
        if counts.unclosed_fence:
            return f"{folder}: {name} ends inside a fenced code block; close the fence"
    if want == got:
        items = list_item_problem(count_sections(want_text), count_sections(got_text), f"{canonical}.md")
        if items is None:
            return None
        return (f"{folder}: {lang}.md {items}; "
                f"sync {lang}.md from {canonical}.md via the spec skill "
                f"(spec/project/docs-multilingual-authoring/ §Structural parity)")
    if want.headings != got.headings:
        at = next((i for i, pair in enumerate(zip(want.headings, got.headings)) if pair[0] != pair[1]),
                  min(len(want.headings), len(got.headings)))
        where = f"heading levels differ from heading #{at + 1}"
    else:
        where = "heading levels match"
    return (f"{folder}: {lang}.md has {len(got.headings)} headings / {got.checkboxes} AC checkboxes, "
            f"{canonical}.md has {len(want.headings)} / {want.checkboxes} ({where}); sync {lang}.md "
            f"from {canonical}.md via the spec skill (spec/project/docs-multilingual-authoring/ "
            f"§Structural parity)")


CFG = load_config()
PAIRS = translation_pairs(ROOT, CFG)


@pytest.mark.parametrize(("folder", "lang"), PAIRS, ids=[f"{f}:{lang}" for f, lang in PAIRS])
def test_translation_matches_canonical_structure(folder, lang):
    problem = parity_problem(ROOT, folder, CFG.canonical, lang)
    assert problem is None, problem


def test_selector_reaches_every_spec_topic():
    """G6: the selection is derived and non-empty, and covers the #829 folder."""
    folders = {folder for folder, _ in PAIRS}
    assert "spec/claude/skill-management" in folders
    tops = {folder.split("/")[1] for folder in folders}
    assert {"ansible", "claude", "design", "frontend", "portfolio", "project", "tools"} <= tops


# --- the counter and the predicate, on synthetic input --------------------------

CANONICAL = (
    "# Title\n\n## Requirements\n\n### Alpha\n\n- **MUST** a\n\n### Beta\n\n- **MUST** b\n\n"
    "## Acceptance Criteria\n\n- [ ] one\n- [ ] two\n"
)


def _pair(tmp_path: Path, de: str) -> str | None:
    folder = tmp_path / "spec" / "topic" / "slug"
    folder.mkdir(parents=True)
    (folder / "en.md").write_text(CANONICAL, encoding="utf-8")
    (folder / "de.md").write_text(de, encoding="utf-8")
    config = Config("en", ("en", "de"), "spec")
    pairs = translation_pairs(tmp_path, config, use_git=False)
    assert pairs == [("spec/topic/slug", "de")], pairs  # an empty selection never passes silently
    return parity_problem(tmp_path, "spec/topic/slug", "en", "de")


def test_counter_counts_headings_and_checkboxes():
    assert count_structure(CANONICAL) == Counts(headings=(1, 2, 3, 3, 2), checkboxes=2)


def test_identical_structure_passes(tmp_path):
    assert _pair(tmp_path, CANONICAL.replace("Alpha", "Erstens")) is None


def test_missing_heading_is_detected(tmp_path):
    problem = _pair(tmp_path, CANONICAL.replace("### Beta\n\n", ""))
    assert problem is not None and "has 4 headings / 2 AC checkboxes, en.md has 5 / 2" in problem


def test_missing_checkbox_is_detected(tmp_path):
    problem = _pair(tmp_path, CANONICAL.replace("- [ ] two\n", ""))
    assert problem is not None and "has 5 headings / 1 AC checkboxes, en.md has 5 / 2" in problem


def test_fenced_lines_are_not_counted():
    text = (
        "# Real\n\n```bash\n# a shell comment\n- [ ] not an AC\n```\n\n"
        "~~~~\n## inside tilde fence\n~~~\n# still inside: shorter closer\n~~~~\n\n"
        "````markdown\n```\n# nested fence text\n```\n````\n\n- [ ] real AC\n"
    )
    assert count_structure(text) == Counts(headings=(1,), checkboxes=1)


def test_non_heading_hash_lines_are_not_counted():
    assert count_structure("#829 is an issue ref\n#hashtag\n####### seven\n## ok\n") == Counts((2,), 0)


def test_missing_translation_is_not_selected(tmp_path):
    folder = tmp_path / "spec" / "topic" / "slug"
    folder.mkdir(parents=True)
    (folder / "en.md").write_text(CANONICAL, encoding="utf-8")
    assert translation_pairs(tmp_path, Config("en", ("en", "de"), "spec"), use_git=False) == []


def test_malformed_config_fails_closed(tmp_path):
    bad = tmp_path / ".spec-config.yml"
    bad.write_text("- en\n- de\n", encoding="utf-8")
    with pytest.raises(ValueError, match="top level must be a mapping"):
        load_config(bad)
    bad.write_text("languages: en\n", encoding="utf-8")
    with pytest.raises(ValueError, match="languages must be a list"):
        load_config(bad)
    assert load_config(tmp_path / "absent.yml") == Config("en", ("en", "de"), "spec")


def test_relevelled_heading_is_detected(tmp_path):
    problem = _pair(tmp_path, CANONICAL.replace("### Beta", "## Beta"))
    assert problem is not None and "heading levels differ from heading #4" in problem


def test_unclosed_fence_fails_instead_of_hiding_the_rest(tmp_path):
    assert count_structure("# A\n```\n## B\n- [ ] x\n").unclosed_fence
    problem = _pair(tmp_path, CANONICAL + "\n```\n")
    assert problem is not None and "de.md ends inside a fenced code block" in problem


# --- list items per section (#840) ------------------------------------------------

LISTS = (
    "Intro\n\n- pre one\n\n# Title\n\n## Requirements\n\n"
    "### Alpha\n\n- **MUST** a\n- **SHOULD** b\n  - nested a1\n  - nested a2\n\n"
    "### Beta\n\n* **MUST** c\n+ **MAY** d\n    - deep\n"
)


def _lists_pair(tmp_path: Path, de: str) -> str | None:
    folder = tmp_path / "spec" / "topic" / "lists"
    folder.mkdir(parents=True)
    (folder / "en.md").write_text(LISTS, encoding="utf-8")
    (folder / "de.md").write_text(de, encoding="utf-8")
    pairs = translation_pairs(tmp_path, Config("en", ("en", "de"), "spec"), use_git=False)
    assert pairs == [("spec/topic/lists", "de")], pairs
    return parity_problem(tmp_path, "spec/topic/lists", "en", "de")


def test_sections_count_top_level_and_nested_items():
    assert count_sections(LISTS) == [
        Section("", 1, 0), Section("Title", 0, 0), Section("Requirements", 0, 0),
        Section("Alpha", 2, 2), Section("Beta", 2, 1),
    ]


def test_identical_lists_pass(tmp_path):
    assert _lists_pair(tmp_path, LISTS.replace("Alpha", "Erstens").replace("nested", "verschachtelt")) is None


def test_missing_top_level_item_is_detected_and_named(tmp_path):
    problem = _lists_pair(tmp_path, LISTS.replace("+ **MAY** d\n", ""))
    assert problem is not None
    assert problem.startswith("spec/topic/lists: de.md section #4")
    assert 'section #4 "Beta": 1 top-level / 1 nested list items, en.md has 2 / 1' in problem


def test_missing_item_before_first_heading_is_detected(tmp_path):
    problem = _lists_pair(tmp_path, LISTS.replace("- pre one\n", ""))
    assert problem is not None and "the part before the first heading: 0 top-level / 0 nested" in problem


def test_missing_nested_item_is_detected(tmp_path):
    problem = _lists_pair(tmp_path, LISTS.replace("  - nested a2\n", ""))
    assert problem is not None
    assert 'section #3 "Alpha": 2 top-level / 1 nested list items, en.md has 2 / 2' in problem


def test_bold_versus_plain_item_passes(tmp_path):
    plain = LISTS.replace("- **MUST** a", "- MUSS [MUST] a").replace("* **MUST** c", "* c")
    assert plain != LISTS
    assert _lists_pair(tmp_path, plain) is None


def test_list_markers_inside_fences_do_not_count(tmp_path):
    fenced = LISTS.replace("### Beta\n\n", "### Beta\n\n```text\n- not an item\n  - nor this\n```\n\n"
                           "~~~\n* nor this\n~~~\n\n")
    assert count_sections(fenced)[-1] == Section("Beta", 2, 1)
    assert _lists_pair(tmp_path, fenced) is None
    # positive control: a list item outside a fence is counted and fails
    problem = _lists_pair(tmp_path / "control", LISTS.replace("### Beta\n\n", "### Beta\n\n- an item\n\n"))
    assert problem is not None and 'section #4 "Beta": 3 top-level' in problem
