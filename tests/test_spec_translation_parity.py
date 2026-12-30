"""Class guard: a spec translation keeps the canonical's structure and RFC 2119 keywords (#829, #840, #852, #856).

Guard origin (spec/project/defect-class-guards/ G5): #829, where
``spec/claude/skill-management/de.md`` was missing two ``###`` sections that
its canonical ``en.md`` carries. The class is "a translation drifts
structurally from its canonical", which no other gate catches: both files
lint clean on their own. #840 extended it to list items after
``spec/claude/agent-management/de.md`` had lost a requirement bullet inside a
section whose heading tree still matched. #852 extended it to keywords after
``spec/project/e2e-test-stability/de.md`` glossed ``**MUSS [MUST]**`` on a
line where ``en.md`` had only an imperative. #856 made the keyword count
read a keyword wrapped across a soft line break (``**MUST`` / ``NOT**`` in
``spec/project/elicitation-implementation-separation/en.md``) as one keyword.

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
   and both counts;
4. once 1 to 3 hold, per section, no RFC 2119 keyword is glossed in the
   translation (``[K]``, e.g. ``**MUSS [MUST]**``) more often than the
   canonical section states it as an all-caps word (bold or not, not touching
   a word character or a bracket). Keywords are counted per block, on both
   sides: the lines of one paragraph or list item are joined with a space
   (a block ends at a blank line, a fence, a heading, a table row, or the next line
   that opens a list item, ``-``/``*``/``+``/``1.``/``1)``), so a keyword or
   a bold run wrapped across a soft line break (``**MUST`` / ``NOT**``,
   ``[MUST`` / ``NOT]``) counts once, as written. A heading line is its own
   block and counts into the section it opens. Keywords are matched longest
   first, so ``MUST NOT`` isn't a ``MUST``; inline code spans, then HTML
   comments within a block are removed on both sides first (spans first, so
   a comment marker inside a span can't swallow text between spans). The check is one-sided: a
   canonical's prose mention ("every MUST below") may exceed. Excesses that
   predate the guard are listed (none since #856) in ``KEYWORD_EXCESS_ALLOWLIST`` as (folder,
   language, canonical section title, keyword, size of the excess); the found
   set must equal it exactly, so a grown or a stale entry fails as well, and
   two found excesses sharing one key (same-titled sections) fail too. A pair
   that fails 1 to 3 is reported as not keyword-checked, and its allowlist
   entries are exempt from the stale check until its structure is synced.

A fence still open at the end of a file is itself a failure, because it would
hide every heading, checkbox and list item after it from the comparison.

Not covered: heading text (a swap of two same-level headings keeps the
sequence); the order or nesting depth of list items within a section (only
the two counts); ordered list items (``1.``); list items after a tab
indent; table rows; Setext headings; checked boxes (``- [x]``); indented
checkboxes as checkboxes (they count as nested list items); fences indented
by four or more spaces (inside deep list items) are not recognised as fences;
a keyword moved from one item to another within the same section (only the
per-section count); HTML comments spanning a blank line, a heading or a list
item (their keywords count); a keyword wrapped inside a blockquote (the
``>`` of the continuation line stays between its words); a keyword moved between a heading and its section body (both count
into the same section); an excess masked by a canonical prose mention of the same keyword in
the same section; a keyword the translation drops (predicate 4 is one-sided).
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


def outside_fences(text: str, mark_fences: bool = False) -> tuple[list[str], bool]:
    """The lines outside fenced code blocks, and whether a fence is still open at EOF.

    With `mark_fences`, an empty line stands in for each fenced block, so a caller that joins
    lines (`blocks`) sees the fence as a boundary.
    """
    lines: list[str] = []
    fence: str | None = None  # the opening run, e.g. "```" or "~~~~"
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence is None:
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                fence = match.group(1)
                if mark_fences:
                    lines.append("")
                continue
            lines.append(line)
        elif (
            match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) and not match.group(2).strip()
        ):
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
            return (
                f"{where}: {g.top_items} top-level / {g.nested_items} nested list items, "
                f"{canonical_name} has {w.top_items} / {w.nested_items}"
            )
    return None


def spec_files(root: Path, spec_root: str, use_git: bool = True) -> set[str]:
    """Every tracked *.md below `spec_root`, relative to `root` (rglob without git)."""
    listed = None
    if use_git:
        try:
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--", spec_root], capture_output=True, timeout=60
            )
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
        return (
            f"{folder}: {lang}.md {items}; "
            f"sync {lang}.md from {canonical}.md via the spec skill "
            f"(spec/project/docs-multilingual-authoring/ §Structural parity)"
        )
    if want.headings != got.headings:
        at = next(
            (i for i, pair in enumerate(zip(want.headings, got.headings)) if pair[0] != pair[1]),
            min(len(want.headings), len(got.headings)),
        )
        where = f"heading levels differ from heading #{at + 1}"
    else:
        where = "heading levels match"
    return (
        f"{folder}: {lang}.md has {len(got.headings)} headings / {got.checkboxes} AC checkboxes, "
        f"{canonical}.md has {len(want.headings)} / {want.checkboxes} ({where}); sync {lang}.md "
        f"from {canonical}.md via the spec skill (spec/project/docs-multilingual-authoring/ "
        f"§Structural parity)"
    )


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
        Section("", 1, 0),
        Section("Title", 0, 0),
        Section("Requirements", 0, 0),
        Section("Alpha", 2, 2),
        Section("Beta", 2, 1),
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
    fenced = LISTS.replace(
        "### Beta\n\n", "### Beta\n\n```text\n- not an item\n  - nor this\n```\n\n~~~\n* nor this\n~~~\n\n"
    )
    assert count_sections(fenced)[-1] == Section("Beta", 2, 1)
    assert _lists_pair(tmp_path, fenced) is None
    # positive control: a list item outside a fence is counted and fails
    problem = _lists_pair(tmp_path / "control", LISTS.replace("### Beta\n\n", "### Beta\n\n- an item\n\n"))
    assert problem is not None and 'section #4 "Beta": 3 top-level' in problem


# --- RFC 2119 keywords a translation states beyond its canonical (#852) -----------

KEYWORDS = (
    "MUST NOT",
    "SHALL NOT",
    "SHOULD NOT",
    "NOT RECOMMENDED",
    "MUST",
    "SHALL",
    "SHOULD",
    "REQUIRED",
    "RECOMMENDED",
    "MAY",
    "OPTIONAL",
)  # longest first: MUST NOT is not a MUST
_ALTERNATION = "|".join(re.escape(k) for k in KEYWORDS)
CANONICAL_KEYWORD = re.compile(rf"(?<![\w\[\]])(?:{_ALTERNATION})(?![\w\[\]])")
GLOSSED_KEYWORD = re.compile(rf"\[({_ALTERNATION})\]")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
HTML_COMMENT = re.compile(r"<!--.*?-->")
LIST_ITEM = re.compile(r"^ *(?:[-*+]|\d{1,9}[.)])(?:[ \t]|$)")

AllowlistKey = tuple[str, str, str, str, int]  # (folder, lang, canonical section title, keyword, excess)

# Translations that, before this guard existed, already stated a keyword more often than their
# canonical section; remove an entry once its section is synced via the spec skill. #854 synced
# the measured remainder; #856 removed the last entry, a canonical **MUST NOT** wrapped across a
# line break that the then line-based count read as a MUST. Empty: every excess is a failure.
KEYWORD_EXCESS_ALLOWLIST: frozenset[AllowlistKey] = frozenset()


@dataclass(frozen=True)
class KeywordExcess:
    folder: str
    lang: str
    number: int  # the 1-based heading position, 0 for the part before the first heading
    title: str  # the canonical heading text
    keyword: str
    got: int  # `[K]` glosses in the translation section
    want: int  # all-caps K in the canonical section

    @property
    def key(self) -> AllowlistKey:
        return (self.folder, self.lang, self.title, self.keyword, self.got - self.want)

    def message(self) -> str:
        where = f'section #{self.number} "{self.title}"' if self.number else "the part before the first heading"
        return (
            f"{self.folder}: {self.lang}.md {where} states [{self.keyword}] {self.got}x, "
            f"the canonical states {self.keyword} {self.want}x; drop the keyword from the translation "
            f"or add it to the canonical via the spec skill "
            f"(spec/project/docs-multilingual-authoring/ §Structural parity)"
        )


def strip_inline(line: str) -> str:
    """The line without inline code spans, then without single-line HTML comments.

    Spans go first: a `<!--` or `-->` inside a span must neither start nor end a comment.
    """
    return HTML_COMMENT.sub("", CODE_SPAN.sub("", line))


def blocks(text: str) -> list[tuple[str, bool]]:
    """The text outside fenced code blocks as blocks, each paragraph or list item joined into one
    line, paired with whether the block is a heading.

    A block ends at a blank line, a fence, a heading, a table row or a line opening a list item; a
    heading and a table row are blocks of their own. Joining the lines with a space reads a keyword
    or a bold run wrapped across a soft line break (``**MUST`` / ``NOT**``) as written (#856). The
    heading flag comes from the raw line, as in `count_sections`, so an indented ``#`` line that
    opens a paragraph block never opens a section.
    """
    found: list[tuple[str, bool]] = []
    current: list[str] = []

    def flush() -> None:
        if current:
            found.append((" ".join(line.strip() for line in current), False))
            current.clear()

    for line in outside_fences(text, mark_fences=True)[0]:
        if not line.strip():
            flush()
        elif HEADING.match(line) or line.lstrip().startswith("|"):
            flush()
            found.append((line, bool(HEADING.match(line))))
        else:
            if LIST_ITEM.match(line):
                flush()
            current.append(line)
    flush()
    return found


def keyword_counts(text: str, pattern: re.Pattern[str]) -> list[dict[str, int]]:
    """Per section (segmented as in `count_sections`), how often each keyword matches `pattern`.

    Counted per block (`blocks`), so a keyword wrapped across a soft line break counts once.
    A heading line counts into the section it opens.
    """
    sections: list[dict[str, int]] = [{}]
    for block, heading in blocks(text):
        if heading:
            sections.append({})
        for match in pattern.finditer(strip_inline(block)):
            keyword = match.group(0).strip("[]")
            sections[-1][keyword] = sections[-1].get(keyword, 0) + 1
    return sections


def keyword_excesses(root: Path, folder: str, canonical: str, lang: str) -> list[KeywordExcess]:
    """Keywords the translation glosses more often per section than the canonical states them.

    Only meaningful once `parity_problem` is None (the sections align by index).
    """
    want_text = (root / folder / f"{canonical}.md").read_text(encoding="utf-8")
    got_text = (root / folder / f"{lang}.md").read_text(encoding="utf-8")
    titles = [s.title for s in count_sections(want_text)]
    want = keyword_counts(want_text, CANONICAL_KEYWORD)
    got = keyword_counts(got_text, GLOSSED_KEYWORD)
    return [
        KeywordExcess(folder, lang, number, titles[number], keyword, count, w.get(keyword, 0))
        for number, (w, g) in enumerate(zip(want, got, strict=True))
        for keyword, count in sorted(g.items())
        if count > w.get(keyword, 0)
    ]


def allowlist_problems(found: list[KeywordExcess], allowlist: frozenset[AllowlistKey]) -> list[str]:
    """A message per new excess (not allowlisted), per key shared by several found excesses
    (same-titled sections; one allowlist entry would hide the other) and per stale allowlist
    entry (no longer found)."""
    keys: dict[AllowlistKey, list[KeywordExcess]] = {}
    for excess in found:
        keys.setdefault(excess.key, []).append(excess)
    problems = [excess.message() for excess in found if excess.key not in allowlist]
    problems += [
        f"{key[0]}: {key[1]}.md sections "
        f"{', '.join(f'#{e.number}' for e in shared)} share the allowlist key {key!r}; "
        f"an allowlist entry can't tell them apart, sync them via the spec skill"
        for key, shared in keys.items()
        if len(shared) > 1 and key in allowlist
    ]
    problems += [
        f'{folder}: {lang}.md section "{title}" no longer states [{keyword}] {excess}x beyond '
        f"the canonical; remove or correct {(folder, lang, title, keyword, excess)!r} in "
        f"KEYWORD_EXCESS_ALLOWLIST"
        for folder, lang, title, keyword, excess in sorted(allowlist - keys.keys())
    ]
    return problems


def keyword_problems(
    found: list[KeywordExcess], skipped: list[tuple[str, str]], allowlist: frozenset[AllowlistKey]
) -> list[str]:
    """`allowlist_problems`, plus one message per (folder, lang) pair the keyword check skipped
    because its structure differs; allowlist entries of a skipped pair are not reported stale."""
    skipped_set = set(skipped)
    problems = [
        f"{folder}: {lang}.md structure differs from the canonical; keyword check not run "
        f"(see test_translation_matches_canonical_structure)"
        for folder, lang in skipped
    ]
    live = frozenset(entry for entry in allowlist if (entry[0], entry[1]) not in skipped_set)
    return problems + allowlist_problems(found, live)


def test_translation_states_no_keyword_beyond_canonical():
    """Predicate 4 over the real corpus: the found excesses equal the allowlist exactly."""
    found: list[KeywordExcess] = []
    skipped: list[tuple[str, str]] = []
    for folder, lang in PAIRS:
        if parity_problem(ROOT, folder, CFG.canonical, lang) is None:
            found += keyword_excesses(ROOT, folder, CFG.canonical, lang)
        else:
            skipped.append((folder, lang))
    problems = keyword_problems(found, skipped, KEYWORD_EXCESS_ALLOWLIST)
    assert not problems, "\n".join(problems)


KEYWORDS_EN = (
    "# Title\n\n## Requirements\n\n- A suite **MUST** keep an inventory.\n"
    "- Fixes **SHOULD** add a test.\n- A client **MUST NOT** retry.\n"
    "- When auditing, **enumerate the resource**.\n"
)


def _keyword_pair(tmp_path: Path, en: str, de: str) -> list[KeywordExcess]:
    folder = tmp_path / "spec" / "topic" / "keywords"
    folder.mkdir(parents=True)
    (folder / "en.md").write_text(en, encoding="utf-8")
    (folder / "de.md").write_text(de, encoding="utf-8")
    pairs = translation_pairs(tmp_path, Config("en", ("en", "de"), "spec"), use_git=False)
    assert pairs == [("spec/topic/keywords", "de")], pairs
    assert parity_problem(tmp_path, "spec/topic/keywords", "en", "de") is None
    return keyword_excesses(tmp_path, "spec/topic/keywords", "en", "de")


KEYWORDS_DE = (
    "# Titel\n\n## Anforderungen\n\n- Eine Suite **MUSS [MUST]** ein Inventar führen.\n"
    "- Fixes **SOLLTEN [SHOULD]** einen Test ergänzen.\n"
    "- Ein Client **DARF NICHT [MUST NOT]** wiederholen.\n"
    "- Bei einem Audit **zähle die Ressource auf**.\n"
)


def test_equal_keywords_pass(tmp_path):
    assert _keyword_pair(tmp_path, KEYWORDS_EN, KEYWORDS_DE) == []


def test_excess_gloss_is_detected_and_named(tmp_path):
    de = KEYWORDS_DE.replace("**SOLLTEN [SHOULD]**", "**MÜSSEN [MUST]**")
    found = _keyword_pair(tmp_path, KEYWORDS_EN, de)
    assert found == [KeywordExcess("spec/topic/keywords", "de", 2, "Requirements", "MUST", 2, 1)]
    message = found[0].message()
    assert message.startswith('spec/topic/keywords: de.md section #2 "Requirements" states [MUST] 2x')
    assert "the canonical states MUST 1x" in message and "via the spec skill" in message


def test_issue_852_shape_is_detected(tmp_path):
    """en.md:60 had an imperative in bold, de.md:60 glossed `**MUSS [MUST]**`."""
    de = KEYWORDS_DE.replace("**zähle die Ressource auf**", "**MUSS [MUST]** die Ressource aufgezählt werden")
    found = _keyword_pair(tmp_path, KEYWORDS_EN, de)
    assert [(e.number, e.keyword, e.got, e.want) for e in found] == [(2, "MUST", 2, 1)]


def test_canonical_prose_mention_exceeding_passes(tmp_path):
    en = KEYWORDS_EN.replace("- When auditing", "Every MUST and MAY below is binding.\n\n- When auditing")
    assert _keyword_pair(tmp_path, en, KEYWORDS_DE) == []


def test_must_not_is_not_a_must(tmp_path):
    de = KEYWORDS_DE.replace("**DARF NICHT [MUST NOT]**", "**MUSS NICHT [MUST]**")
    found = _keyword_pair(tmp_path, KEYWORDS_EN, de)
    assert [(e.keyword, e.got, e.want) for e in found] == [("MUST", 2, 1)]
    assert keyword_counts("- **MUST NOT** x\n- NOT RECOMMENDED y\n", CANONICAL_KEYWORD) == [
        {"MUST NOT": 1, "NOT RECOMMENDED": 1}
    ]


def test_keywords_in_code_spans_and_html_comments_are_ignored(tmp_path):
    hidden = "- Literal `[MAY]` and ``a `MAY` b`` and <!-- [MAY] MAY --> stay out.\n"
    assert keyword_counts(hidden, GLOSSED_KEYWORD) == [{}]
    assert keyword_counts(hidden, CANONICAL_KEYWORD) == [{}]
    found = _keyword_pair(tmp_path, KEYWORDS_EN + hidden, KEYWORDS_DE + hidden)
    assert found == []
    # positive control: the same gloss outside a code span counts
    found = _keyword_pair(tmp_path / "control", KEYWORDS_EN + hidden, KEYWORDS_DE + "- Ein [MAY] Beispiel.\n")
    assert [(e.keyword, e.got, e.want) for e in found] == [("MAY", 1, 0)]


def test_keywords_in_fences_are_ignored(tmp_path):
    fence = "\n```text\n**KANN [MAY]**\n```\n"
    assert _keyword_pair(tmp_path, KEYWORDS_EN, KEYWORDS_DE + fence) == []


def test_canonical_gloss_brackets_are_not_canonical_keywords():
    assert keyword_counts("- [MUST] and MUSTARD and MAYBE\n", CANONICAL_KEYWORD) == [{}]


def test_allowlist_flags_new_and_stale_entries():
    excess = KeywordExcess("spec/a", "de", 3, "Alpha", "MUST", 2, 1)
    assert allowlist_problems([excess], frozenset({("spec/a", "de", "Alpha", "MUST", 1)})) == []
    new = allowlist_problems([excess], frozenset())
    assert len(new) == 1 and new[0].startswith('spec/a: de.md section #3 "Alpha" states [MUST] 2x')
    stale = allowlist_problems([], frozenset({("spec/b", "de", "Beta", "MAY", 1)}))
    assert len(stale) == 1 and 'de.md section "Beta" no longer states [MAY] 1x beyond' in stale[0]
    assert "remove or correct ('spec/b', 'de', 'Beta', 'MAY', 1) in KEYWORD_EXCESS_ALLOWLIST" in stale[0]


def test_allowlisted_excess_that_grows_fails():
    """The allowlist pins the size of each excess, not only its existence."""
    grown = KeywordExcess("spec/a", "de", 3, "Alpha", "MUST", 3, 1)
    problems = allowlist_problems([grown], frozenset({("spec/a", "de", "Alpha", "MUST", 1)}))
    assert len(problems) == 2
    assert problems[0].startswith('spec/a: de.md section #3 "Alpha" states [MUST] 3x')
    assert "remove or correct ('spec/a', 'de', 'Alpha', 'MUST', 1)" in problems[1]


def test_allowlist_key_includes_the_language():
    """An entry allowlisted for one translation doesn't cover the same excess in another."""
    de = KeywordExcess("spec/a", "de", 3, "Alpha", "MUST", 2, 1)
    fr = KeywordExcess("spec/a", "fr", 3, "Alpha", "MUST", 2, 1)
    assert de.key == ("spec/a", "de", "Alpha", "MUST", 1) != fr.key
    problems = allowlist_problems([de, fr], frozenset({de.key}))
    assert len(problems) == 1 and problems[0].startswith('spec/a: fr.md section #3 "Alpha" states [MUST] 2x')


def test_same_titled_sections_sharing_a_key_fail():
    """Two found excesses with one key: the allowlist entry would hide the second one."""
    first = KeywordExcess("spec/a", "de", 3, "Context", "MUST", 2, 1)
    second = KeywordExcess("spec/a", "de", 7, "Context", "MUST", 2, 1)
    assert first.key == second.key
    assert allowlist_problems([first], frozenset({first.key})) == []
    problems = allowlist_problems([first, second], frozenset({first.key}))
    assert len(problems) == 1
    assert problems[0].startswith("spec/a: de.md sections #3, #7 share the allowlist key")


def test_keyword_order_strips_code_spans_before_html_comments(tmp_path):
    """A comment marker inside a code span must not swallow a gloss (SCR-001)."""
    shapes = ("`<!-- x -->` a **MUSS [MUST]** b ``a``", "`<!--` a **MUSS [MUST]** b `-->`")
    for shape in shapes:
        assert strip_inline(shape) == " a **MUSS [MUST]** b ", shape
        assert keyword_counts(shape, GLOSSED_KEYWORD) == [{"MUST": 1}], shape
    for number, shape in enumerate(shapes):
        found = _keyword_pair(tmp_path / str(number), KEYWORDS_EN, KEYWORDS_DE + "\n" + shape + "\n")
        assert [(e.keyword, e.got, e.want) for e in found] == [("MUST", 2, 1)], shape


def test_heading_keywords_count_into_their_section(tmp_path):
    """`### … DÜRFEN [MUST NOT]` in a heading against a keyword-free canonical heading."""
    en = KEYWORDS_EN + "\n### Retries\n\nText.\n"
    de = KEYWORDS_DE + "\n### Wiederholungen DÜRFEN NICHT [MUST NOT] erfolgen\n\nText.\n"
    assert keyword_counts(de, GLOSSED_KEYWORD)[3] == {"MUST NOT": 1}
    found = _keyword_pair(tmp_path, en, de)
    assert found == [KeywordExcess("spec/topic/keywords", "de", 3, "Retries", "MUST NOT", 1, 0)]
    # the canonical heading stating the keyword balances it
    stated = en.replace("### Retries", "### Retries MUST NOT happen")
    assert _keyword_pair(tmp_path / "control", stated, de) == []


def test_structurally_broken_pair_is_reported_not_skipped():
    """A pair failing predicates 1 to 3 is named, and its allowlist entries are not called stale."""
    allowlist = frozenset({("spec/a", "de", "Alpha", "MUST", 1), ("spec/b", "de", "Beta", "MAY", 1)})
    problems = keyword_problems([], [("spec/a", "de")], allowlist)
    assert problems[0] == (
        "spec/a: de.md structure differs from the canonical; keyword check not run "
        "(see test_translation_matches_canonical_structure)"
    )
    assert len(problems) == 2 and "remove or correct ('spec/b', 'de', 'Beta', 'MAY', 1)" in problems[1]
    assert not any("('spec/a'" in problem for problem in problems)
    assert keyword_problems([], [], frozenset()) == []


# --- a keyword wrapped across a soft line break (#856) ---------------------------

WRAPPED_EN = KEYWORDS_EN.replace(
    "- A client **MUST NOT** retry.\n", "- A client **MUST\n  NOT** retry, and a server\n  **MAY** answer.\n"
)
WRAPPED_DE = KEYWORDS_DE.replace(
    "- Ein Client **DARF NICHT [MUST NOT]** wiederholen.\n",
    "- Ein Client **DARF NICHT [MUST NOT]** wiederholen, ein Server\n  **KANN [MAY]** antworten.\n",
)


def test_wrapped_canonical_keyword_counts_as_written(tmp_path):
    """en.md:145-146 of elicitation-implementation-separation: `**MUST` / `NOT**` is one MUST NOT."""
    assert keyword_counts(WRAPPED_EN, CANONICAL_KEYWORD)[2] == {"MUST": 1, "SHOULD": 1, "MUST NOT": 1, "MAY": 1}
    assert _keyword_pair(tmp_path, WRAPPED_EN, WRAPPED_DE) == []
    # positive control: read line by line, as before #856, the wrap is a second MUST and no MUST NOT
    by_line: dict[str, int] = {}
    for line in WRAPPED_EN.splitlines():
        for match in CANONICAL_KEYWORD.finditer(line):
            by_line[match.group(0)] = by_line.get(match.group(0), 0) + 1
    assert by_line == {"MUST": 2, "SHOULD": 1, "MAY": 1}


def test_wrapped_gloss_bracket_counts_as_written():
    assert keyword_counts("- Ein Client **DARF NICHT [MUST\n  NOT]** wiederholen.\n", GLOSSED_KEYWORD) == [
        {"MUST NOT": 1}
    ]


def test_blocks_join_soft_breaks_but_not_items_paragraphs_or_tables():
    text = (
        "# T\n\nA client MUST\nNOT retry.\n\n- one MUST\n- NOT two\n  MAY\n* three\n1. four\n"
        "2) five\n\nMUST\n\nNOT\n| MUST |\n| NOT |\n"
    )
    assert [block for block, _ in blocks(text)] == [
        "# T",
        "A client MUST NOT retry.",
        "- one MUST",
        "- NOT two MAY",
        "* three",
        "1. four",
        "2) five",
        "MUST",
        "NOT",
        "| MUST |",
        "| NOT |",
    ]
    assert [heading for _, heading in blocks(text)] == [True] + [False] * 10
    assert keyword_counts(text, CANONICAL_KEYWORD) == [{}, {"MUST NOT": 1, "MUST": 3, "MAY": 1}]


def test_wrapped_excess_is_still_detected(tmp_path):
    """Joining doesn't swallow an excess: a wrapped gloss the canonical doesn't state fails."""
    de = WRAPPED_DE.replace("ein Server\n  **KANN [MAY]** antworten.", "ein Server\n  **MUSS [MUST]** antworten.")
    found = _keyword_pair(tmp_path, WRAPPED_EN, de)
    assert [(e.keyword, e.got, e.want) for e in found] == [("MUST", 2, 1)]


def test_fence_ends_a_block(tmp_path):
    """A paragraph before a fence and one after it, without blank lines, stay two blocks."""
    text = "A client MUST\n```text\nx\n```\nNOT retry.\n"
    assert keyword_counts(text, CANONICAL_KEYWORD) == [{"MUST": 1}]
    assert [block for block, _ in blocks(text)] == ["A client MUST", "NOT retry."]
    # positive control: without the fence the two lines are one block and one MUST NOT
    assert keyword_counts("A client MUST\nNOT retry.\n", CANONICAL_KEYWORD) == [{"MUST NOT": 1}]


def test_indented_hash_line_opens_no_section(tmp_path):
    """An indented `#` line (indented code) is no heading for `count_sections`, nor for the keywords."""
    text = KEYWORDS_EN + "\nText.\n\n    # comment MAY\n"
    assert len(keyword_counts(text, CANONICAL_KEYWORD)) == len(count_sections(text)) == 3
    assert keyword_counts(text, CANONICAL_KEYWORD)[2]["MAY"] == 1
    de = KEYWORDS_DE + "\nText.\n\n    # comment MAY\n"
    assert _keyword_pair(tmp_path, text, de) == []
