"""Class guard: a German spec glosses each RFC 2119 keyword with a modal that means it (#841).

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
inline code spans (a backtick run closed by a run of the same length), every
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

Not covered, tracked in #844: unglossed bold keywords (``**MUSS**`` without
a bracket), an English keyword glossed by itself (``**MUST** [MUST]``) or by
its German form (``**MUST** [MUSS]``), and the non-RFC ``[MAY NOT]`` that a
canonical itself uses; also glosses split across a
line break; lowercase modals and a lowercase split ``**nicht**`` (the corpus uses it
for contrast); a gloss without bold before a split ``NICHT``; Setext headings or HTML blocks (checked like
prose).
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
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")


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
            listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", spec_root],
                                    capture_output=True, timeout=60)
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


def gloss_problems(text: str, name: str) -> list[str]:
    """One ``name:line: text`` entry per gloss outside code that isn't an allowed pair."""
    problems: list[str] = []
    fence: str | None = None  # the opening run, e.g. "```" or "~~~~"
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if fence is None:
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                fence = match.group(1)
                continue
            for gloss in GLOSS.finditer(_blank_code_spans(line)):
                german, keyword = gloss.group(1), gloss.group(2)
                if german not in ALLOWED.get(keyword, frozenset()):
                    problems.append(f"{name}:{number}: {gloss.group(0)!r}")
            for split in SPLIT_NEGATION.finditer(_blank_code_spans(line)):
                problems.append(f"{name}:{number}: {split.group(0)!r} (negation split from its modal)")
        elif (match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence)
              and not match.group(2).strip()):
            fence = None
    if fence is not None:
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
    assert len(problems) == 1, problems
    assert problems[0].startswith("spec/x/de.md:3: ")


def test_refusal_names_the_offending_text():
    assert gloss_problems("a\nDer Agent **MUSS NICHT [MUST NOT]** b\n", "f.md") == [
        "f.md:2: 'MUSS NICHT [MUST NOT]'"
    ]


@pytest.mark.parametrize(("german", "keyword"),
                         [(g, k) for k, forms in ALLOWED.items() for g in sorted(forms)])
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
