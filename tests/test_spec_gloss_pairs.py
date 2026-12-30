"""Class guard: a German spec glosses each RFC 2119 keyword with a modal that means it (#841, #856).

Guard origin (spec/project/defect-class-guards/ G5): #841, where German
translations glossed ``MUST NOT`` as ``MUSS NICHT`` ("need not"), ``MAY`` as
``DARF`` and ``MUST`` as ``DARF``, or split the modal from its keyword
(``**DARF** der Agent **NICHT [MUST NOT]**``). The class is "the German
modal and the bracketed English keyword say different things", which no
other gate catches: the text lints clean and the heading tree is intact.

Selector (G6). ``spec_root`` comes from ``spec/.spec-config.yml`` (default
``spec``). Every ``de.md`` that ``git -C ROOT ls-files -z -- <spec_root>``
lists below it is checked; a file joins by being committed, not by being
named. Fallback when git isn't available, ``ROOT`` isn't a work tree, or a
caller forces it (``use_git=False``): ``rglob`` below ``spec_root``.

Predicate (G3). Outside fenced code blocks (````` ``` ````` or ``~~~``, closed
by the same character with at least the opening run length) and outside
inline code spans (a backtick run closed by a run of the same length), and
per block -- the lines of one paragraph or list item joined with a space, a
block ending at a blank line, a fence, a heading, a table row, or the next
line that opens a list item, so a gloss or a bold run wrapped across a soft
line break (``**DARF`` / ``NICHT [MUST NOT]**``) is read as written (#856);
a failure names the line its match starts on -- every
gloss -- an uppercase German word sequence followed by one space and a
bracketed RFC 2119 keyword, ``MUSS [MUST]`` -- is one of the allowed pairs of
spec/project/docs-multilingual-authoring/ §"Structural parity of the
translation", sub-bullet "Gloss pairs (German)":

- ``MUST`` <- ``MUSS``, ``MÜSSEN``
- ``MUST NOT`` <- ``DARF NICHT``, ``DÜRFEN NICHT``
- ``SHOULD`` <- ``SOLLTE``, ``SOLLTEN``
- ``SHOULD NOT`` <- ``SOLLTE NICHT``, ``SOLLTEN NICHT``
- ``MAY`` <- ``KANN``, ``KÖNNEN``
- ``REQUIRED`` <- ``ERFORDERLICH``

Any other pair fails with ``file:line`` and the offending text, including a
keyword without an allowed German form (``RECOMMENDED``, ``OPTIONAL``,
``SHALL``, and the non-keyword ``[NOT]``) and an uppercase word run that only ends in an allowed modal
(``API MUSS [MUST]``: rephrase so the modal stands alone). Code spans and
fences are exempt because the convention bullet itself quotes the forbidden
forms in backticks. A positive gloss (``MUSS [MUST]``, ``KANN [MAY]``,
``SOLLTE [SHOULD]``) followed in the same sentence (up to ``.``, ``;`` or
``:``) by a bold ``**NICHT`` also fails: the negation was split off, so the
German forbids what the gloss permits or requires -- the shape the
review of #841 found twice after a token swap. A fence still open at the end of a file is a failure,
because it would hide every gloss after it.

Three further shapes fail (#844), each outside code like the pairs above:

- a bold run holding an uppercase German keyword that no gloss bracket
  follows (``**MUSS**``, ``**DARF NICHT**``, ``**DARF KEIN**``,
  ``**DARF NIEMALS**``, ``**ERFORDERLICH**``, ``**Die Ebene MUSS null …**``;
  also ``**MUSS** [MUST]``, whose bold closes before the bracket): the gloss
  is missing;
- an English keyword in bold (``**MUST**``, ``**MUST** [MUST]``,
  ``**MUST** [MUSS]``, ``**MUST [MUSS]**``) or a bracketed English keyword
  that isn't the gloss of an uppercase German modal (``** [MUST]``,
  ``[MAY NOT]``, a non-RFC 2119 keyword): the German keyword is missing or
  sits in the bracket; a keyword mentioned as a term in prose (``das SHOULD
  aus …``) isn't bold and passes, and neither does a hyphenated compound,
  bold or not (``MUST-Regel``, ``**MUST-Ebene**``);
- a German keyword in brackets (``[MUSS]``): the gloss is inverted;
- a prohibition followed in the same sentence by a second bold ``**NICHT``
  (``**DARF NICHT [MUST NOT]** es **NICHT**``): the negation is doubled.

Not covered: bold written with underscores (``__MUSS__``, unused in the
corpus); a permission followed by a lowercase ``kein`` (``KANN [MAY] keine
Datei``), which German also uses for "may omit"; a gloss wrapped inside a blockquote (the ``>`` of the
continuation line stays between its words); lowercase modals and a
lowercase split ``**nicht**`` (the corpus uses it for contrast); a stray
``**`` earlier in the block (``a**b``), which pairs with the opener of a
later bold keyword and hides it (#856 widened this from a line to a block); a gloss
without bold before a split ``NICHT``; Setext headings or HTML blocks
(checked like prose).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "spec" / ".spec-config.yml"

GLOSS = re.compile(
    r"\b([A-ZÄÖÜ]+(?: [A-ZÄÖÜ]+)*) "
    r"\[(MUST NOT|MUST|SHOULD NOT|SHOULD|MAY|REQUIRED|RECOMMENDED|OPTIONAL|SHALL NOT|SHALL|NOT)\]"
)
ALLOWED: dict[str, frozenset[str]] = {
    "MUST": frozenset({"MUSS", "MÜSSEN"}),
    "MUST NOT": frozenset({"DARF NICHT", "DÜRFEN NICHT"}),
    "SHOULD": frozenset({"SOLLTE", "SOLLTEN"}),
    "SHOULD NOT": frozenset({"SOLLTE NICHT", "SOLLTEN NICHT"}),
    "MAY": frozenset({"KANN", "KÖNNEN"}),
    "REQUIRED": frozenset({"ERFORDERLICH"}),
}
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
# A positive gloss whose negation was split off into a later bold NICHT in the same sentence:
# the German says "must/may not" while the gloss says MUST/MAY.
SPLIT_NEGATION = re.compile(
    r"\b(?:MUSS|MÜSSEN|KANN|KÖNNEN|SOLLTE|SOLLTEN) \[(?:MUST|MAY|SHOULD)\]\*\*[^.;:\n]*?\*\*NICHT\b"
)
# A bold run, and an uppercase German keyword inside it that no gloss bracket follows:
# **MUSS**, **DARF NICHT**, **DARF KEIN**, **DARF NIEMALS**, **Die Ebene MUSS null …**; one in a
# bracket is the inverted shape (INVERTED), one in a hyphenated compound a term (MUSS-Regel).
BOLD_RUN = re.compile(r"\*\*(?=\S)(.+?)\*\*")
UNGLOSSED = re.compile(
    r"(?<![\w[-])(?:MUSS|MÜSSEN|SOLLTEN?|KANN|KÖNNEN|DARF|DÜRFEN|ERFORDERLICH)(?![\w-])(?!(?: NICHT)? \[(?:MUST|SHOULD|MAY|REQUIRED|RECOMMENDED|OPTIONAL|SHALL|NOT)\b)"
)
# A prohibition followed in the same sentence by a second bold NICHT: the negation is doubled.
DOUBLE_NEGATION = re.compile(r"\b(?:DARF|DÜRFEN|SOLLTEN?) NICHT \[(?:MUST|SHOULD) NOT\]\*\*[^.;:\n]*?\*\*NICHT\b")
# An English keyword opening a bold run, or a bracketed one left over once every gloss is blanked.
ENGLISH = re.compile(
    r"\*\*(?:MUST|SHOULD|SHALL|MAY|REQUIRED|RECOMMENDED|OPTIONAL)(?![\w-])"
    r"|\[(?:MUST|SHOULD|SHALL|MAY|REQUIRED|RECOMMENDED|OPTIONAL)(?: NOT)?\]"
)
# A German keyword in the bracket where the English one belongs: [MUSS].
INVERTED = re.compile(r"\[(?:MUSS|MÜSSEN|SOLLTEN?|KANN|KÖNNEN|DARF|DÜRFEN)(?: NICHT)?\]")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
# Block boundaries (`blocks`): an ATX heading and a line opening a list item.
HEADING = re.compile(r"^#{1,6}(?:[ \t]|$)")
LIST_ITEM = re.compile(r"^ *(?:[-*+]|\d{1,9}[.)])(?:[ \t]|$)")


def load_spec_root(path: Path = CONFIG) -> str:
    """``spec_root`` from the spec config, shape-checked; a missing file means ``spec``."""
    if not path.is_file():
        return "spec"
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be a mapping, got {type(data).__name__}")
    spec_root = data.get("spec_root", "spec")
    if not isinstance(spec_root, str) or not spec_root:
        raise ValueError(f"{path}: spec_root must be a non-empty string")
    return spec_root


def german_specs(root: Path, spec_root: str, use_git: bool = True) -> list[str]:
    """Every tracked ``de.md`` below `spec_root`, relative to `root` (rglob without git)."""
    listed = None
    if use_git:
        try:
            listed = subprocess.run(
                ["git", "-C", str(root), "ls-files", "-z", "--", spec_root], capture_output=True, timeout=60
            )
        except (OSError, subprocess.TimeoutExpired):
            listed = None
    if listed is not None and listed.returncode == 0:
        rels = [rel for rel in listed.stdout.decode("utf-8").split("\0") if rel]
    else:
        rels = [p.relative_to(root).as_posix() for p in (root / spec_root).rglob("de.md")]
    return sorted(rel for rel in rels if rel.rpartition("/")[2] == "de.md" and (root / rel).is_file())


def _blank_code_spans(line: str) -> str:
    """The line with every inline code span replaced by spaces (columns kept)."""
    return CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line)


def _shape_problems(line: str) -> list[tuple[int, str]]:
    """Unglossed, English-only, and inverted keywords on a code-blanked block, by position (#844)."""
    found = [
        (run.start(), f"{run.group(0)!r} (German keyword without its English gloss)")
        for run in BOLD_RUN.finditer(line)
        if UNGLOSSED.search(run.group(1))
    ]
    found += [
        (m.start(), f"{m.group(0)!r} (negation doubled after the keyword)") for m in DOUBLE_NEGATION.finditer(line)
    ]
    # Blank each gloss's bracket, so only an English keyword that isn't a gloss remains.
    rest = GLOSS.sub(lambda g: g.group(1) + " " * (len(g.group(0)) - len(g.group(1))), line)
    found += [
        (m.start(), f"{m.group(0)!r} (English keyword not glossing a German one)") for m in ENGLISH.finditer(rest)
    ]
    found += [(m.start(), f"{m.group(0)!r} (German keyword in the gloss bracket)") for m in INVERTED.finditer(line)]
    return found


Block = tuple[str, list[tuple[int, int]]]  # the joined text, and (offset, line number) per joined line


def blocks(text: str) -> tuple[list[Block], bool]:
    """The text outside fenced code blocks as blocks, and whether a fence is still open at EOF.

    A block is a paragraph or a list item, its lines stripped and joined with a space, so a gloss
    or a bold run wrapped across a soft line break (``**DARF`` / ``NICHT [MUST NOT]**``) is read
    as written (#856). A block ends at a blank line, a fence, a heading, a table row or a line
    opening a list item; a heading and a table row are blocks of their own.
    """
    found: list[Block] = []
    current: list[tuple[int, str]] = []

    def flush() -> None:
        if current:
            starts, offset = [], 0
            for number, line in current:
                starts.append((offset, number))
                offset += len(line.strip()) + 1
            found.append((" ".join(line.strip() for _, line in current), starts))
            current.clear()

    fence: str | None = None  # the opening run, e.g. "```" or "~~~~"
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if fence is None:
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                flush()
                fence = match.group(1)
            elif not line.strip():
                flush()
            elif HEADING.match(line) or line.lstrip().startswith("|"):
                flush()
                current.append((number, line))
                flush()
            else:
                if LIST_ITEM.match(line):
                    flush()
                current.append((number, line))
        elif (
            match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) and not match.group(2).strip()
        ):
            fence = None
    flush()
    return found, fence is not None


def gloss_problems(text: str, name: str) -> list[str]:
    """One ``name:line: text`` entry per gloss outside code that isn't an allowed pair.

    Checked per block (`blocks`); an entry names the line its match starts on.
    """
    problems: list[str] = []
    found_blocks, unclosed = blocks(text)
    for joined, starts in found_blocks:
        line = _blank_code_spans(joined)

        def at(pos: int, starts: list[tuple[int, int]] = starts) -> int:
            return next(number for offset, number in reversed(starts) if offset <= pos)

        found = [
            (at(g.start()), 0, g.start(), repr(g.group(0)))
            for g in GLOSS.finditer(line)
            if g.group(1) not in ALLOWED.get(g.group(2), frozenset())
        ]
        found += [
            (at(m.start()), 1, m.start(), f"{m.group(0)!r} (negation split from its modal)")
            for m in SPLIT_NEGATION.finditer(line)
        ]
        found += [(at(pos), 2, pos, text) for pos, text in _shape_problems(line)]
        problems += [f"{name}:{number}: {text}" for number, _, _, text in sorted(found)]
    if unclosed:
        problems.append(f"{name}: ends inside a fenced code block; close the fence")
    return problems


SPEC_ROOT = load_spec_root()
FILES = german_specs(ROOT, SPEC_ROOT)


@pytest.mark.parametrize("rel", FILES)
def test_german_glosses_use_allowed_pairs(rel):
    problems = gloss_problems((ROOT / rel).read_text(encoding="utf-8"), rel)
    assert not problems, (
        f"{len(problems)} gloss(es) pair a German modal with an English keyword it doesn't mean "
        f"(allowed pairs: spec/project/docs-multilingual-authoring/ §Structural parity, "
        f"'Gloss pairs (German)'):\n" + "\n".join(problems)
    )


def test_selector_reaches_the_convention_spec():
    """G6: the selection is derived and non-empty, and covers the spec that states the rule."""
    assert f"{SPEC_ROOT}/project/docs-multilingual-authoring/de.md" in FILES
    assert all(rel.endswith("/de.md") for rel in FILES)


# --- the predicate, on synthetic input --------------------------------------------

FORBIDDEN = [
    "Der Agent **MUSS NICHT [MUST NOT]** schreiben.",
    "Der Agent **DARF [MAY]** schreiben.",
    "**DARF** der Agent **NICHT [MUST NOT]** schreiben.",
    "Der Agent **DARF [MUST]** nur lesen.",
    "Der Agent **SOLLTE [MUST]** lesen.",
    "Der Agent **KANN [RECOMMENDED]** lesen.",
    "Die API MUSS [MUST] antworten.",
    "Zurückspringen ist erlaubt, **NICHT [NOT]** still.",
    "Sie **KANN [MAY]** es **NICHT** kombinieren.",
    "Sie **MUSS [MUST]** aber **NICHT** schreiben.",
]


@pytest.mark.parametrize("line", FORBIDDEN)
def test_forbidden_gloss_is_refused(line):
    problems = gloss_problems(f"# Titel\n\n- {line}\n", "spec/x/de.md")
    # the split form also leaves a bold **DARF** without its gloss (#844)
    assert len(problems) == (2 if line.startswith("**DARF**") else 1), problems
    assert all(problem.startswith("spec/x/de.md:3: ") for problem in problems)


def test_refusal_names_the_offending_text():
    assert gloss_problems("a\nDer Agent **MUSS NICHT [MUST NOT]** b\n", "f.md") == ["f.md:2: 'MUSS NICHT [MUST NOT]'"]


@pytest.mark.parametrize(("german", "keyword"), [(g, k) for k, forms in ALLOWED.items() for g in sorted(forms)])
def test_allowed_pair_passes(german, keyword):
    line = f"- Der Agent **{german} [{keyword}]** lesen.\n"
    assert GLOSS.search(line) is not None  # positive control: the pattern does see the gloss
    assert gloss_problems(line, "f.md") == []


def test_forbidden_form_in_code_span_passes():
    line = "- `MUSS NICHT [MUST NOT]` heißt need not; ``DARF [MAY]`` und ```NICHT [MUST NOT]```.\n"
    assert gloss_problems(line, "f.md") == []
    # positive control: the same text without backticks is refused three times
    assert len(gloss_problems(line.replace("`", ""), "f.md")) == 3


def test_code_span_does_not_hide_a_gloss_after_it():
    problems = gloss_problems("`MUSS NICHT [MUST NOT]` und **DARF [MAY]**\n", "f.md")
    assert problems == ["f.md:1: 'DARF [MAY]'"]


def test_forbidden_form_in_fence_passes():
    text = "```text\nMUSS NICHT [MUST NOT]\n```\n\n~~~~\nDARF [MAY]\n~~~\nDARF [MUST]\n~~~~\n"
    assert gloss_problems(text, "f.md") == []
    # positive control: after the fence closes, the check is live again
    assert gloss_problems(text + "DARF [MAY]\n", "f.md") == ["f.md:10: 'DARF [MAY]'"]


def test_unclosed_fence_fails_instead_of_hiding_the_rest():
    problems = gloss_problems("```\nMUSS NICHT [MUST NOT]\n", "f.md")
    assert problems == ["f.md: ends inside a fenced code block; close the fence"]


def test_selector_without_git_finds_only_german_specs(tmp_path):
    for rel in ("spec/a/b/de.md", "spec/a/b/en.md", "spec/c/de.md", "docs/de.md"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("x\n", encoding="utf-8")
    assert german_specs(tmp_path, "spec", use_git=False) == ["spec/a/b/de.md", "spec/c/de.md"]


def test_malformed_config_fails_closed(tmp_path):
    bad = tmp_path / ".spec-config.yml"
    bad.write_text("- spec\n", encoding="utf-8")
    with pytest.raises(ValueError, match="top level must be a mapping"):
        load_spec_root(bad)
    bad.write_text("spec_root: 3\n", encoding="utf-8")
    with pytest.raises(ValueError, match="spec_root must be a non-empty string"):
        load_spec_root(bad)
    assert load_spec_root(tmp_path / "absent.yml") == "spec"


def test_split_negation_is_refused_but_a_later_sentence_is_not():
    assert gloss_problems("Sie **KANN [MAY]** lesen. **NICHT** gemeint ist X.\n", "f.md") == []
    assert gloss_problems("Sie **MUSS [MUST]** lesen; **NICHT** gemeint ist X.\n", "f.md") == []
    problems = gloss_problems("Sie **KANN [MAY]** es **NICHT** tun.\n", "f.md")
    assert problems == ["f.md:1: 'KANN [MAY]** es **NICHT' (negation split from its modal)"]


# --- the #844 shapes --------------------------------------------------------------

SHAPES = [
    ("Der Agent **MUSS** lesen.", ["'**MUSS**' (German keyword without its English gloss)"]),
    ("Der Agent **DARF NICHT** lesen.", ["'**DARF NICHT**' (German keyword without its English gloss)"]),
    (
        "Der Agent **MUSS** [MUST] lesen.",
        [
            "'**MUSS**' (German keyword without its English gloss)",
            "'[MUST]' (English keyword not glossing a German one)",
        ],
    ),
    ("Der Agent **MUST** lesen.", ["'**MUST' (English keyword not glossing a German one)"]),
    ("Der Agent **MUST NOT** lesen.", ["'**MUST' (English keyword not glossing a German one)"]),
    (
        "Der Agent **MUST** [MUST] lesen.",
        [
            "'**MUST' (English keyword not glossing a German one)",
            "'[MUST]' (English keyword not glossing a German one)",
        ],
    ),
    (
        "Der Agent **MUST** [MUSS] lesen.",
        ["'**MUST' (English keyword not glossing a German one)", "'[MUSS]' (German keyword in the gloss bracket)"],
    ),
    (
        "Der Agent **MUST [MUSS]** lesen.",
        ["'**MUST' (English keyword not glossing a German one)", "'[MUSS]' (German keyword in the gloss bracket)"],
    ),
    ("Eine Seite **DARF NICHT [MAY NOT]** beides.", ["'[MAY NOT]' (English keyword not glossing a German one)"]),
    ("Er **DARF KEIN** Finding melden.", ["'**DARF KEIN**' (German keyword without its English gloss)"]),
    ("Er **DARF NIEMALS** pass melden.", ["'**DARF NIEMALS**' (German keyword without its English gloss)"]),
    ("Ein **Feld** ist **ERFORDERLICH**.", ["'**ERFORDERLICH**' (German keyword without its English gloss)"]),
    (
        "**Die Ebene MUSS null Abhängigkeit haben.**",
        ["'**Die Ebene MUSS null Abhängigkeit haben.**' (German keyword without its English gloss)"],
    ),
    (
        "- **Die Ebene MUSS [siehe R1]** x.",
        ["'**Die Ebene MUSS [siehe R1]**' (German keyword without its English gloss)"],
    ),
    (
        "Er **DARF NICHT [MUST NOT]** es **NICHT** tun.",
        ["'DARF NICHT [MUST NOT]** es **NICHT' (negation doubled after the keyword)"],
    ),
]


@pytest.mark.parametrize(("line", "expected"), SHAPES)
def test_844_shape_is_refused(line, expected):
    assert gloss_problems(f"# Titel\n\n- {line}\n", "f.md") == [f"f.md:3: {e}" for e in expected]


@pytest.mark.parametrize(
    "line",
    [
        "Der Agent **MUSS [MUST]** lesen und **DARF NICHT [MUST NOT]** schreiben.",
        "Eine Regel kehrt das SHOULD aus der Kanonik um; die MUST-Regel bleibt, **MUST-Liste** auch.",
        "Schweregrade: MUST, SHOULD, MAY.",
        "**Die Ebene** **MUSS [MUST]** **null Abhängigkeit haben.**",
        "Ein Feld ist **ERFORDERLICH [REQUIRED]**; **KEINE** Ausnahme.",
    ],
)
def test_844_conforming_line_passes(line):
    assert gloss_problems(f"- {line}\n", "f.md") == []


def test_844_shapes_in_code_pass():
    line = "- `**MUSS**`, ``**MUST** [MUSS]`` und `DARF NICHT [MAY NOT]`.\n"
    assert gloss_problems(line, "f.md") == []
    # positive control: without the backticks all three shapes are refused
    assert len(gloss_problems(line.replace("`", ""), "f.md")) == 4


# --- a gloss or a bold run wrapped across a soft line break (#856) -----------------


def test_wrapped_gloss_is_read_as_written():
    text = "# Titel\n\n- Ein Client **DARF\n  NICHT [MUST NOT]** wiederholen, ein Server **KANN\n  [MAY]** antworten.\n"
    assert gloss_problems(text, "f.md") == []
    # positive control: line by line, `NICHT [MUST NOT]` would be a forbidden pair
    assert gloss_problems("- NICHT [MUST NOT]** wiederholen.\n", "f.md") == ["f.md:1: 'NICHT [MUST NOT]'"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "# Titel\n\nEin Client **DARF\nNICHT** wiederholen.\n",
            ["f.md:3: '**DARF NICHT**' (German keyword without its English gloss)"],
        ),
        (
            "Text.\n\n- **Die Ebene MUSS\n  null Abhängigkeit haben.**\n",
            ["f.md:3: '**Die Ebene MUSS null Abhängigkeit haben.**' (German keyword without its English gloss)"],
        ),
        (
            "- Sie **KANN [MAY]** es\n  **NICHT** kombinieren.\n",
            ["f.md:1: 'KANN [MAY]** es **NICHT' (negation split from its modal)"],
        ),
        ("- Der Agent **MUSS NICHT\n  [MUST NOT]** schreiben.\n", ["f.md:1: 'MUSS NICHT [MUST NOT]'"]),
        ("- Er liest.\n  Der Agent **DARF [MAY]** schreiben.\n", ["f.md:2: 'DARF [MAY]'"]),
    ],
)
def test_wrapped_defect_is_refused_at_its_line(text, expected):
    assert gloss_problems(text, "f.md") == expected


def test_blocks_end_at_items_headings_fences_and_tables():
    text = (
        "# T\nA **DARF\n\nNICHT** b\n- **DARF\n- NICHT** c\n```\nx\n```\n| **DARF |\n| NICHT** |\n"
        "1. **DARF\n2) NICHT** d\n"
    )
    found, unclosed = blocks(text)
    assert [joined for joined, _ in found] == [
        "# T",
        "A **DARF",
        "NICHT** b",
        "- **DARF",
        "- NICHT** c",
        "| **DARF |",
        "| NICHT** |",
        "1. **DARF",
        "2) NICHT** d",
    ]
    assert not unclosed
    assert found[1] == ("A **DARF", [(0, 2)])
