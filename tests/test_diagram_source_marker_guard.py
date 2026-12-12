"""Class guard: a Mermaid diagram-source marker writes its em-dash unspaced (#882).

Guard origin (spec/project/defect-class-guards/ G5): #882. The canonical marker
shapes in spec/project/mermaid-diagrams/en.md are ``derived`` and
``user-described`` joined to their payload by a bare em-dash (U+2014), with no
whitespace on either side. Several Markdown files (the German spec
translations, the docs landing pages, and the ``docs-freshness-checker``
agent) wrote the separator with spaces around it. The agent's extraction rule
then described a different literal from the one the spec and the
``mermaid-diagram-reviewer`` agent use, so a marker written to either shape
fails one of the two readers. The class is "a source-marker token followed by
an em-dash with whitespace on at least one side".

Selector (G6). The criterion is "a Markdown or Python file tracked by the
repository", derived from ``git -C ROOT ls-files -z -- '*.md' '*.py'`` with the
paths decoded as UTF-8. Two exclusions, both by path: anything under
``.audits/`` (audit records quote the defect as evidence and are point-in-time
history, not live guidance) and this guard file itself. A new file joins by
being committed, not by being named here.

Predicate (G3). A line is a class member when it matches ``MARKER_SPACED``: the
token ``derived`` or ``user-described``, preceded either by ``diagram-source:``
plus optional whitespace (the HTML-comment marker) or by a backtick (the bare
marker quoted in agent or spec prose), and followed by an em-dash with
whitespace before it, after it, or both. The anchor keeps ordinary prose out:
a sentence such as "the value is derived" followed by a spaced em-dash and a
clause isn't a marker and isn't flagged. Measured against the tree at the
pre-analysis commit for #882 (c3b7a3d5), the predicate hits exactly the 13
lines listed in the issue; the unanchored form hits the same 13 there, so the
anchor loses no known member. The anchor also accepts ``|`` plus optional
whitespace, the alternation shape ``user-described | derived<dash><pointer>``
that skills/mermaid-diagrams-apply/SKILL.md uses in prose.

Not covered: files other than ``*.md``/``*.py`` (no marker lives in one
today); an en-dash or ``--`` used as the separator; a spaced marker quoted in
other quotation marks without a ``diagram-source:``, backtick, or ``|`` anchor;
``.audits/`` by design.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()

EM_DASH = "\u2014"

# Anchored on the marker context, never on the bare word: see the module
# docstring (Predicate) for why the unanchored form is too wide for prose.
MARKER_SPACED = re.compile(
    r"(?:diagram-source:\s*|`|\|\s*)"
    r"(?:derived|user-described)"
    r"(?:\s+" + EM_DASH + r"\s*|" + EM_DASH + r"\s+)"
)

EXCLUDED_PREFIXES = (".audits/",)


def selected_files() -> list[Path]:
    """Return every tracked ``*.md`` / ``*.py`` file the guard scans.

    Fails loudly when git can't list the tree: an empty or failed listing
    would make the guard pass vacuously.
    """
    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", "*.md", "*.py"],
        capture_output=True,
        check=True,
    )
    paths: list[Path] = []
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8")
        if rel.startswith(EXCLUDED_PREFIXES):
            continue
        path = ROOT / rel
        if path.resolve() == SELF:
            continue
        paths.append(path)
    return paths


def spaced_marker_hits(text: str) -> list[int]:
    """Return the 1-based line numbers in ``text`` that carry a spaced marker."""
    return [
        number
        for number, line in enumerate(text.splitlines(), start=1)
        if MARKER_SPACED.search(line)
    ]


def test_selector_lists_tracked_markdown_and_python() -> None:
    files = selected_files()
    rels = {path.relative_to(ROOT).as_posix() for path in files}

    assert files, "selector listed no tracked *.md / *.py file"
    # Positive anchors: the canonical spec and a known marker host are in scope.
    assert "spec/project/mermaid-diagrams/en.md" in rels
    assert "agents/docs-freshness-checker.md" in rels
    # Exclusions apply: no audit record and not this guard itself.
    assert not any(rel.startswith(".audits/") for rel in rels)
    assert SELF.relative_to(ROOT).as_posix() not in rels


def test_no_tracked_file_spaces_the_diagram_source_em_dash() -> None:
    files = selected_files()
    assert files, "selector listed no tracked *.md / *.py file"

    offenders = [
        f"{path.relative_to(ROOT).as_posix()}:{number}"
        for path in files
        for number in spaced_marker_hits(path.read_text(encoding="utf-8"))
    ]

    assert offenders == [], (
        "diagram-source marker with a spaced em-dash; the canonical form is "
        f"'derived{EM_DASH}<path>' / 'user-described{EM_DASH}<summary>' "
        "(spec/project/mermaid-diagrams/en.md):\n" + "\n".join(offenders)
    )


@pytest.mark.parametrize(
    "line",
    [
        f"<!-- diagram-source: derived {EM_DASH} x -->",
        f"<!-- diagram-source: derived {EM_DASH}x -->",
        f"<!-- diagram-source: derived{EM_DASH} x -->",
        f"<!-- diagram-source: user-described {EM_DASH} y -->",
        f"<!-- diagram-source:derived {EM_DASH} x -->",
        f"<!-- diagram-source: derived\u00a0{EM_DASH} x -->",
        f"the literal `derived {EM_DASH}` separator",
        f"for example `derived {EM_DASH} spec/project/branching-model/en.md`",
        f"`user-described{EM_DASH} y`",
        f"`<!-- diagram-source: user-described | derived {EM_DASH} <pointer> -->`",
    ],
)
def test_predicate_flags_spaced_marker(line: str) -> None:
    assert spaced_marker_hits(line) == [1]


@pytest.mark.parametrize(
    "line",
    [
        f"<!-- diagram-source: derived{EM_DASH}x -->",
        f"<!-- diagram-source: user-described{EM_DASH}y -->",
        f"`derived{EM_DASH}<path>` or `user-described{EM_DASH}<summary>`",
        f"the value is derived {EM_DASH} like the parent's",
        f"a user-described {EM_DASH} that is, hand-drawn {EM_DASH} diagram",
        "<!-- diagram-source: derived - x -->",
        "",
    ],
)
def test_predicate_passes_canonical_marker_and_prose(line: str) -> None:
    assert spaced_marker_hits(line) == []


def test_predicate_reports_the_offending_line_number() -> None:
    text = "\n".join(
        [
            f"<!-- diagram-source: derived{EM_DASH}ok -->",
            "prose",
            f"<!-- diagram-source: user-described {EM_DASH} bad -->",
        ]
    )

    assert spaced_marker_hits(text) == [3]
