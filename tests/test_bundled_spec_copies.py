"""Class guard: a spec copy bundled inside a plugin equals its source byte for byte (#857, #862).

Guard origin (spec/project/defect-class-guards/ G5): #857, where
``plugins/nolte-engineering/skills/webview-ui-optimize/references/spec/webview-ui-optimization.de.md``
carried 120 bold ``**MUSS**`` and no ``[MUST]`` gloss: #853 glossed the spec
tree, and no gate looked at the copy. The class is "a bundled spec copy drifts
from the spec it copies". A plugin other than ``nolte-shared`` ships no
``spec/`` tree, so a skill that needs its spec in a consumer repository without
one reads the copy instead (``webview-ui-optimize``, ``frontend-audit``). Every
commit that changed a copy on purpose left it equal to its source (measured over
the git history of all four copies); the commits that left them different
changed only the source. The copies are therefore exact copies, not trimmed
excerpts, and the spec guards (structure parity, gloss pairs) reach them through
this equality: a copy that equals a passing source passes too.

Selector (G6). Every ``*.md`` that ``git -C ROOT ls-files -z`` lists below a
``references/spec/`` directory (at any depth) outside ``spec_root`` (from
``spec/.spec-config.yml``, default ``spec``); a copy joins by being committed,
not by being named. Fallback when git isn't available, ``ROOT`` isn't a work
tree, or a caller forces it (``use_git=False``): ``rglob`` for
``references/spec/**/*.md``.

Predicate (G3). A copy is named ``<slug>.md`` (the canonical language) or
``<slug>.<lang>.md`` (another configured language). Its source is
``<spec_root>/**/<slug>/<lang>.md``, where the folder is the one tracked spec
folder named ``<slug>`` that holds a canonical ``<canonical>.md``. The copy
fails when that source doesn't exist (a copy in a subfolder is paired by
its file name alone, so a misplaced one fails rather than drops out), when more than one folder is named
``<slug>``, or when its bytes differ from the source's. The repair is copying
the source over the copy (``cp <source> <copy>``), never editing the copy.

Research notes (#862). The same class reaches the research notes a skill bundles
beside its spec copy: ``webview-ui-optimize/references/research-notes/README.md``
still said the notes live under ``.audits/`` after its source moved them, and no
gate looked at it.

Guard origin (G5): #862. Selector (G6): every file that ``git -C ROOT ls-files
-z`` lists below a ``references/research-notes/`` directory (at any depth, any
extension) outside ``spec_root``, with the same ``rglob`` fallback.

Predicate (G3). A research-notes directory ``<skill>/references/research-notes/``
takes its source from the skill's own spec copy: the canonical copies
(``<slug>.md``) under ``<skill>/references/spec/`` must resolve, through the
pairing above, to exactly one spec folder ``<folder>``, and the source of
``research-notes/<path>`` is ``<folder>/research/<path>``. The copy fails when
the skill has no canonical spec copy, when its copies resolve to no or to more
than one spec folder, when the source doesn't exist, or when its bytes differ.
One allowance, and only in the directory's top-level ``README.md``: its first
line is a paragraph of its own (the title), and its second paragraph is a blockquote whose first line starts with ``> **Bundled copy.**``,
every line starts with ``>``, and one blank line follows it. That paragraph is
removed before the byte comparison; the README fails when the note is missing,
appears anywhere else, appears twice, or appears in the source. A directory also
fails when its source ``research/`` folder holds a tracked file it lacks, and a
skill whose spec copy resolves to a folder with a tracked ``research/`` fails for
every such file when it bundles no ``references/research-notes/`` at all.

Not covered: bundled copies outside ``references/spec/`` and
``references/research-notes/`` under another directory name (none is tracked
today); whether the bundled-copy
note's own wording is right; a source that is itself wrong (the spec guards own
that).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from tests.test_spec_translation_parity import Config, load_config

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_DIR = "references/spec"


def tracked(root: Path, use_git: bool = True) -> list[str] | None:
    """Every tracked path relative to `root`, or None when git can't list them."""
    if not use_git:
        return None
    try:
        listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if listed.returncode != 0:
        return None
    return [rel for rel in listed.stdout.decode("utf-8").split("\0") if rel]


def bundled_copies(root: Path, spec_root: str, use_git: bool = True) -> list[str]:
    """Every *.md below a references/spec/ directory outside `spec_root`, relative to `root`."""
    rels = tracked(root, use_git)
    if rels is None:
        rels = [p.relative_to(root).as_posix() for p in root.rglob(f"{BUNDLE_DIR}/**/*.md")]
    return sorted(
        rel
        for rel in rels
        if rel.endswith(".md")
        and f"/{BUNDLE_DIR}/" in f"/{rel}"
        and not rel.startswith(f"{spec_root}/")
        and (root / rel).is_file()
    )


def spec_folders(root: Path, config: Config, use_git: bool = True) -> list[str]:
    """Every folder below `spec_root` holding a canonical spec, relative to `root`."""
    rels = tracked(root, use_git)
    if rels is None:
        rels = [p.relative_to(root).as_posix() for p in (root / config.spec_root).rglob(f"{config.canonical}.md")]
    return sorted(
        rel.rpartition("/")[0]
        for rel in rels
        if rel.startswith(f"{config.spec_root}/") and rel.endswith(f"/{config.canonical}.md") and (root / rel).is_file()
    )


def source_of(copy: str, folders: list[str], config: Config) -> tuple[str | None, str]:
    """(source path, "") for a bundled copy, or (None, reason) when it has no single source."""
    name = copy.rpartition("/")[2][: -len(".md")]
    slug, lang = name, config.canonical
    for other in config.languages:
        if other != config.canonical and name.endswith(f".{other}"):
            slug, lang = name[: -len(other) - 1], other
    matches = [folder for folder in folders if folder.rpartition("/")[2] == slug]
    if not matches:
        return None, f"no spec folder named {slug!r} below {config.spec_root}/ holds {config.canonical}.md"
    if len(matches) > 1:
        return None, f"{len(matches)} spec folders are named {slug!r}: {', '.join(matches)}"
    return f"{matches[0]}/{lang}.md", ""


def copy_problem(root: Path, copy: str, folders: list[str], config: Config) -> str | None:
    """Why `copy` isn't an exact copy of its source, or None."""
    source, reason = source_of(copy, folders, config)
    if source is None:
        return f"{copy}: {reason}"
    if not (root / source).is_file():
        return f"{copy}: its source {source} doesn't exist"
    want, got = (root / source).read_bytes(), (root / copy).read_bytes()
    if want == got:
        return None
    want_lines, got_lines = want.splitlines(), got.splitlines()
    line = next(
        (i for i, pair in enumerate(zip(want_lines, got_lines), start=1) if pair[0] != pair[1]),
        min(len(want_lines), len(got_lines)) + 1,
    )
    where = "only in its line endings or final newline" if want_lines == got_lines else f"from line {line}"
    return (
        f"{copy}: differs from its source {source} {where}; "
        f"resync it with `cp {source} {copy}` (edit the source, never the copy)"
    )


RESEARCH_DIR = "references/research-notes"
NOTE_PREFIX = b"> **Bundled copy.**"


def research_copies(root: Path, spec_root: str, use_git: bool = True) -> list[str]:
    """Every file below a references/research-notes/ directory outside `spec_root`, relative to `root`."""
    rels = tracked(root, use_git)
    if rels is None:
        rels = [p.relative_to(root).as_posix() for p in root.rglob(f"{RESEARCH_DIR}/**/*") if p.is_file()]
    return sorted(
        rel
        for rel in rels
        if f"/{RESEARCH_DIR}/" in f"/{rel}" and not rel.startswith(f"{spec_root}/") and (root / rel).is_file()
    )


def research_folder_of(notes_dir: str, copies: list[str], folders: list[str], config: Config) -> tuple[str | None, str]:
    """(spec folder, "") a research-notes directory mirrors, or (None, reason) when there isn't exactly one."""
    skill = notes_dir[: -len(f"/{RESEARCH_DIR}")] if notes_dir != RESEARCH_DIR else ""
    spec_dir = f"{skill}/{BUNDLE_DIR}/" if skill else f"{BUNDLE_DIR}/"
    canonical = [
        copy
        for copy in copies
        if copy.startswith(spec_dir) and not any(copy.endswith(f".{lang}.md") for lang in config.languages)
    ]
    if not canonical:
        return None, f"no canonical spec copy under {spec_dir} names the spec it mirrors"
    resolved = set()
    for copy in canonical:
        source, reason = source_of(copy, folders, config)
        if source is None:
            return None, f"its spec copy {copy}: {reason}"
        resolved.add(source.rpartition("/")[0])
    if len(resolved) > 1:
        return None, f"its spec copies resolve to {len(resolved)} spec folders: {', '.join(sorted(resolved))}"
    return resolved.pop(), ""


def notes_dir_of(copy: str) -> str:
    """The references/research-notes directory `copy` sits in (the outermost one)."""
    head, _, _ = f"/{copy}".partition(f"/{RESEARCH_DIR}/")
    return f"{head[1:]}/{RESEARCH_DIR}" if head else RESEARCH_DIR


def strip_note(data: bytes) -> tuple[bytes | None, str]:
    """(data without the bundled-copy note, "") or (None, reason) when the note isn't where it may be."""
    lines = data.splitlines(keepends=True)
    if len(lines) < 3 or lines[1].strip() or not lines[2].startswith(NOTE_PREFIX):
        return None, f"its second paragraph isn't the {NOTE_PREFIX.decode()} note"
    end = 2
    while end < len(lines) and lines[end].strip():
        if not lines[end].startswith(b">"):
            return None, f"the {NOTE_PREFIX.decode()} note has a line {end + 1} that isn't a blockquote line"
        if end > 2 and lines[end].startswith(NOTE_PREFIX):
            return None, f"it carries the {NOTE_PREFIX.decode()} note more than once"
        end += 1
    if end == len(lines) or lines[end] not in (b"\n", b"\r\n"):
        return None, f"no single blank line follows the {NOTE_PREFIX.decode()} note"
    rest = lines[:2] + lines[end + 1 :]
    if any(line.startswith(NOTE_PREFIX) for line in rest):
        return None, f"it carries the {NOTE_PREFIX.decode()} note more than once"
    return b"".join(rest), ""


def research_problem(root: Path, copy: str, copies: list[str], folders: list[str], config: Config) -> str | None:
    """Why the research note `copy` isn't an exact copy of its source (bar the README's note), or None."""
    notes_dir = notes_dir_of(copy)
    folder, reason = research_folder_of(notes_dir, copies, folders, config)
    if folder is None:
        return f"{copy}: {reason}"
    source = f"{folder}/research/{copy[len(notes_dir) + 1 :]}"
    if not (root / source).is_file():
        return f"{copy}: its source {source} doesn't exist"
    want, got = (root / source).read_bytes(), (root / copy).read_bytes()
    if any(line.startswith(NOTE_PREFIX) for line in want.splitlines()):
        return f"{copy}: its source {source} carries the {NOTE_PREFIX.decode()} note, which belongs to the copy only"
    if copy == f"{notes_dir}/README.md":
        got, reason = strip_note(got)
        if got is None:
            return f"{copy}: {reason}"
    if want == got:
        return None
    return (
        f"{copy}: differs from its source {source} (outside the bundled-copy note); "
        f"resync it from the source (edit the source, never the copy)"
    )


def missing_research_copies(
    root: Path, notes: list[str], copies: list[str], folders: list[str], config: Config, use_git: bool = True
) -> list[str]:
    """Every tracked source research file a research-notes directory (or a skill whose spec has one) lacks."""
    rels = tracked(root, use_git)
    if rels is None:
        rels = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
    notes_dirs = {notes_dir_of(note) for note in notes}
    for copy in copies:  # a skill whose spec has research notes bundles them, even before its first note
        head, _, _ = f"/{copy}".partition(f"/{BUNDLE_DIR}/")
        notes_dir = f"{head[1:]}/{RESEARCH_DIR}" if head else RESEARCH_DIR
        folder, _ = research_folder_of(notes_dir, copies, folders, config)
        if folder is not None and any(rel.startswith(f"{folder}/research/") for rel in rels):
            notes_dirs.add(notes_dir)
    missing = []
    for notes_dir in sorted(notes_dirs):
        folder, _ = research_folder_of(notes_dir, copies, folders, config)
        if folder is None:
            continue  # research_problem reports the directory's every file
        prefix = f"{folder}/research/"
        missing += [
            f"{notes_dir}/{rel[len(prefix) :]}: missing copy of {rel}"
            for rel in rels
            if rel.startswith(prefix) and (root / rel).is_file() and f"{notes_dir}/{rel[len(prefix) :]}" not in notes
        ]
    return missing


CFG = load_config()
COPIES = bundled_copies(ROOT, CFG.spec_root)
FOLDERS = spec_folders(ROOT, CFG)
NOTES = research_copies(ROOT, CFG.spec_root)


@pytest.mark.parametrize("copy", COPIES)
def test_bundled_copy_equals_its_source(copy):
    problem = copy_problem(ROOT, copy, FOLDERS, CFG)
    assert problem is None, problem


def test_selector_reaches_the_known_copies():
    """G6: the selection is derived and non-empty, and holds the #857 copy and its siblings."""
    base = "plugins/nolte-engineering/skills"
    assert {
        f"{base}/webview-ui-optimize/references/spec/webview-ui-optimization.md",
        f"{base}/webview-ui-optimize/references/spec/webview-ui-optimization.de.md",
        f"{base}/frontend-audit/references/spec/third-party-audit-skills.md",
        f"{base}/frontend-audit/references/spec/third-party-audit-skills.de.md",
    } <= set(COPIES)
    assert not any(copy.startswith(f"{CFG.spec_root}/") for copy in COPIES)
    assert source_of(f"{base}/webview-ui-optimize/references/spec/webview-ui-optimization.de.md", FOLDERS, CFG) == (
        "spec/frontend/webview-ui-optimization/de.md",
        "",
    )


@pytest.mark.parametrize("note", NOTES)
def test_bundled_research_note_equals_its_source(note):
    """#862: a bundled research note equals its source, the README bar its bundled-copy note."""
    problem = research_problem(ROOT, note, COPIES, FOLDERS, CFG)
    assert problem is None, problem


def test_every_source_research_file_is_bundled():
    assert missing_research_copies(ROOT, NOTES, COPIES, FOLDERS, CFG) == []


def test_selector_reaches_the_known_research_notes():
    """G6: the selection is derived and non-empty, and holds the #862 README and its siblings."""
    base = "plugins/nolte-engineering/skills/webview-ui-optimize/references/research-notes"
    assert {
        f"{base}/{name}.md" for name in ("README", "accessibility", "i18n", "performance", "security", "ux")
    } <= set(NOTES)
    assert not any(note.startswith(f"{CFG.spec_root}/") for note in NOTES)
    assert research_folder_of(base, COPIES, FOLDERS, CFG) == ("spec/frontend/webview-ui-optimization", "")


# --- the predicate, on synthetic input --------------------------------------------

SYNTH = Config("en", ("en", "de"), "spec")
COPY = "plugins/p/skills/s/references/spec/topic.de.md"


def _tree(tmp_path: Path, files: dict[str, str]) -> list[str]:
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    copies = bundled_copies(tmp_path, "spec", use_git=False)
    assert copies, "an empty selection never passes silently"
    return copies


def _problems(tmp_path: Path, files: dict[str, str]) -> list[str | None]:
    copies = _tree(tmp_path, files)
    folders = spec_folders(tmp_path, SYNTH, use_git=False)
    return [copy_problem(tmp_path, copy, folders, SYNTH) for copy in copies]


SOURCE = {"spec/area/topic/en.md": "# T\n\n- **MUST** x\n", "spec/area/topic/de.md": "# T\n\n- **MUSS [MUST]** x\n"}


def test_identical_copies_pass(tmp_path):
    files = {
        **SOURCE,
        COPY: SOURCE["spec/area/topic/de.md"],
        COPY.replace(".de.md", ".md"): SOURCE["spec/area/topic/en.md"],
    }
    assert _problems(tmp_path, files) == [None, None]


def test_drifted_copy_fails_and_names_the_line(tmp_path):
    """The #857 shape: the source gained its gloss, the copy kept the bare **MUSS**."""
    problems = _problems(tmp_path, {**SOURCE, COPY: "# T\n\n- **MUSS** x\n"})
    assert problems == [
        f"{COPY}: differs from its source spec/area/topic/de.md from line 3; "
        f"resync it with `cp spec/area/topic/de.md {COPY}` (edit the source, never the copy)"
    ]


def test_truncated_copy_fails(tmp_path):
    problems = _problems(tmp_path, {**SOURCE, COPY: "# T\n"})
    assert problems[0] is not None and "from line 2;" in problems[0]
    problems = _problems(tmp_path / "eol", {**SOURCE, COPY: SOURCE["spec/area/topic/de.md"].rstrip("\n")})
    assert problems[0] is not None and "only in its line endings or final newline;" in problems[0]
    problems = _problems(tmp_path / "crlf", {**SOURCE, COPY: SOURCE["spec/area/topic/de.md"].replace("\n", "\r\n")})
    assert problems[0] is not None and "only in its line endings or final newline;" in problems[0]


def test_copy_without_source_fails(tmp_path):
    files = {**SOURCE, "plugins/p/skills/s/references/spec/other.md": "# O\n"}
    problems = _problems(tmp_path, files)
    assert problems == [
        "plugins/p/skills/s/references/spec/other.md: no spec folder named 'other' below spec/ holds en.md"
    ]


def test_copy_in_an_unconfigured_language_fails(tmp_path):
    problems = _problems(tmp_path, {**SOURCE, COPY.replace(".de.md", ".fr.md"): "# T\n"})
    assert problems == [f"{COPY.replace('.de.md', '.fr.md')}: no spec folder named 'topic.fr' below spec/ holds en.md"]


def test_copy_whose_translation_is_missing_fails(tmp_path):
    problems = _problems(tmp_path, {"spec/area/topic/en.md": "# T\n", COPY: "# T\n"})
    assert problems == [f"{COPY}: its source spec/area/topic/de.md doesn't exist"]


def test_ambiguous_slug_fails(tmp_path):
    files = {**SOURCE, "spec/other/topic/en.md": "# T\n", COPY: SOURCE["spec/area/topic/de.md"]}
    assert _problems(tmp_path, files) == [
        f"{COPY}: 2 spec folders are named 'topic': spec/area/topic, spec/other/topic"
    ]


def test_selector_skips_spec_tree_and_other_directories(tmp_path):
    files = {
        **SOURCE,
        COPY: "x\n",
        "spec/area/references/spec/inner.md": "x\n",
        "plugins/p/skills/s/references/notes/topic.md": "x\n",
        "references/spec/topic.md": "x\n",
    }
    assert _tree(tmp_path, files) == [COPY, "references/spec/topic.md"]


def test_copy_in_a_subfolder_is_selected_and_checked(tmp_path):
    """A copy one level deeper isn't dropped from the selection: it is paired by its file name."""
    nested = "plugins/p/skills/s/references/spec/sub/topic.de.md"
    assert _problems(tmp_path, {**SOURCE, nested: "# T\n\n- **MUSS** x\n"}) == [
        f"{nested}: differs from its source spec/area/topic/de.md from line 3; "
        f"resync it with `cp spec/area/topic/de.md {nested}` (edit the source, never the copy)"
    ]


# --- the research-notes predicate, on synthetic input (#862) ------------------------

NOTES_DIR = "plugins/p/skills/s/references/research-notes"
README_SRC = "# R\n\nThis folder is the source.\n"
NOTE = "> **Bundled copy.** A mirror of the hub notes.\n> Refresh both together.\n\n"
README_COPY = "# R\n\n" + NOTE + "This folder is the source.\n"
RESEARCH = {
    **SOURCE,
    COPY.replace(".de.md", ".md"): SOURCE["spec/area/topic/en.md"],
    "spec/area/topic/research/README.md": README_SRC,
    "spec/area/topic/research/a.md": "# A\n",
    f"{NOTES_DIR}/README.md": README_COPY,
    f"{NOTES_DIR}/a.md": "# A\n",
}


def _research(tmp_path: Path, files: dict[str, str]) -> list[str]:
    """Every research-notes problem of the tree, plus every missing copy."""
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    notes = research_copies(tmp_path, "spec", use_git=False)
    assert notes, "an empty selection never passes silently"
    copies = bundled_copies(tmp_path, "spec", use_git=False)
    folders = spec_folders(tmp_path, SYNTH, use_git=False)
    problems = [research_problem(tmp_path, note, copies, folders, SYNTH) for note in notes]
    return [p for p in problems if p] + missing_research_copies(tmp_path, notes, copies, folders, SYNTH, use_git=False)


def test_research_notes_equal_to_their_source_pass(tmp_path):
    assert _research(tmp_path, RESEARCH) == []


def test_the_862_shape_fails(tmp_path):
    """The README kept a paragraph its source rewrote."""
    stale = README_COPY.replace("is the source", "lives under .audits/")
    assert _research(tmp_path, {**RESEARCH, f"{NOTES_DIR}/README.md": stale}) == [
        f"{NOTES_DIR}/README.md: differs from its source spec/area/topic/research/README.md (outside the "
        f"bundled-copy note); resync it from the source (edit the source, never the copy)"
    ]


def test_edited_note_fails(tmp_path):
    assert _research(tmp_path, {**RESEARCH, f"{NOTES_DIR}/a.md": "# A, edited\n"}) == [
        f"{NOTES_DIR}/a.md: differs from its source spec/area/topic/research/a.md (outside the "
        f"bundled-copy note); resync it from the source (edit the source, never the copy)"
    ]


@pytest.mark.parametrize(
    "readme, reason",
    [
        (README_SRC, "its second paragraph isn't the > **Bundled copy.** note"),
        ("# R\n" + NOTE + "This folder is the source.\n", "its second paragraph isn't the > **Bundled copy.** note"),
        (
            "# R\n\n> **Bundled copy.** A mirror.\nplain line\n\nThis folder is the source.\n",
            "the > **Bundled copy.** note has a line 4 that isn't a blockquote line",
        ),
        ("# R\n\n> **Bundled copy.** A mirror.\n", "no single blank line follows the > **Bundled copy.** note"),
        (
            "# R\n\n> **Bundled copy.** A mirror.\n  \nThis folder is the source.\n",
            "no single blank line follows the > **Bundled copy.** note",
        ),
        (
            "# R\n\n" + NOTE + NOTE + "This folder is the source.\n",
            "it carries the > **Bundled copy.** note more than once",
        ),
        ("# R\n\nThis folder is the source.\n\n" + NOTE, "its second paragraph isn't the > **Bundled copy.** note"),
    ],
)
def test_readme_without_its_note_in_place_fails(tmp_path, readme, reason):
    assert _research(tmp_path, {**RESEARCH, f"{NOTES_DIR}/README.md": readme}) == [f"{NOTES_DIR}/README.md: {reason}"]


def test_note_is_allowed_only_in_the_readme(tmp_path):
    assert _research(tmp_path, {**RESEARCH, f"{NOTES_DIR}/a.md": "# A\n\n" + NOTE}) == [
        f"{NOTES_DIR}/a.md: differs from its source spec/area/topic/research/a.md (outside the "
        f"bundled-copy note); resync it from the source (edit the source, never the copy)"
    ]


def test_note_in_the_source_fails(tmp_path):
    files = {**RESEARCH, "spec/area/topic/research/README.md": README_COPY}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/README.md: its source spec/area/topic/research/README.md carries the > **Bundled copy.** "
        f"note, which belongs to the copy only"
    ]


def test_missing_source_and_missing_copy_fail(tmp_path):
    files = {**RESEARCH, f"{NOTES_DIR}/b.md": "# B\n", "spec/area/topic/research/c.md": "# C\n"}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/b.md: its source spec/area/topic/research/b.md doesn't exist",
        f"{NOTES_DIR}/c.md: missing copy of spec/area/topic/research/c.md",
    ]


def test_nested_note_pairs_by_its_relative_path(tmp_path):
    files = {**RESEARCH, "spec/area/topic/research/sub/d.md": "# D\n", f"{NOTES_DIR}/sub/d.md": "# D, edited\n"}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/sub/d.md: differs from its source spec/area/topic/research/sub/d.md (outside the "
        f"bundled-copy note); resync it from the source (edit the source, never the copy)"
    ]


def test_skill_without_a_spec_copy_fails_closed(tmp_path):
    files = {rel: text for rel, text in RESEARCH.items() if "/references/spec/" not in rel}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/{name}: no canonical spec copy under plugins/p/skills/s/references/spec/ names the spec "
        f"it mirrors"
        for name in ("README.md", "a.md")
    ]


def test_skill_whose_spec_copies_name_two_folders_fails_closed(tmp_path):
    files = {**RESEARCH, "spec/other/second/en.md": "# S\n", "plugins/p/skills/s/references/spec/second.md": "# S\n"}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/{name}: its spec copies resolve to 2 spec folders: spec/area/topic, spec/other/second"
        for name in ("README.md", "a.md")
    ]


def test_skill_whose_spec_copy_is_ambiguous_fails_closed(tmp_path):
    files = {**RESEARCH, "spec/other/topic/en.md": "# T\n"}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/{name}: its spec copy plugins/p/skills/s/references/spec/topic.md: 2 spec folders are named "
        f"'topic': spec/area/topic, spec/other/topic"
        for name in ("README.md", "a.md")
    ]


def test_research_selector_skips_the_spec_tree(tmp_path):
    files = {**RESEARCH, "spec/area/references/research-notes/x.md": "x\n"}
    for rel, text in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    assert research_copies(tmp_path, "spec", use_git=False) == [f"{NOTES_DIR}/README.md", f"{NOTES_DIR}/a.md"]


def test_nested_spec_copy_counts_for_the_pairing(tmp_path):
    files = {
        **RESEARCH,
        "spec/other/second/en.md": "# S\n",
        "plugins/p/skills/s/references/spec/sub/second.md": "# S\n",
    }
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/{name}: its spec copies resolve to 2 spec folders: spec/area/topic, spec/other/second"
        for name in ("README.md", "a.md")
    ]


def test_skill_with_only_a_translation_copy_fails_closed(tmp_path):
    files = {rel: text for rel, text in RESEARCH.items() if not rel.endswith("/references/spec/topic.md")}
    files[COPY] = SOURCE["spec/area/topic/de.md"]
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/{name}: no canonical spec copy under plugins/p/skills/s/references/spec/ names the spec "
        f"it mirrors"
        for name in ("README.md", "a.md")
    ]


def test_non_markdown_note_is_selected_and_checked(tmp_path):
    files = {**RESEARCH, "spec/area/topic/research/data.json": "{}\n", f"{NOTES_DIR}/data.json": "[]\n"}
    assert _research(tmp_path, files) == [
        f"{NOTES_DIR}/data.json: differs from its source spec/area/topic/research/data.json (outside the "
        f"bundled-copy note); resync it from the source (edit the source, never the copy)"
    ]


def test_second_note_inside_the_note_paragraph_fails(tmp_path):
    readme = "# R\n\n> **Bundled copy.** A.\n> **Bundled copy.** B.\n\nThis folder is the source.\n"
    assert _research(tmp_path, {**RESEARCH, f"{NOTES_DIR}/README.md": readme}) == [
        f"{NOTES_DIR}/README.md: it carries the > **Bundled copy.** note more than once"
    ]


def test_skill_whose_spec_has_research_but_bundles_none_fails(tmp_path):
    other = "plugins/p/skills/t/references/spec/second.md"
    files = {**RESEARCH, "spec/other/second/en.md": "# S\n", "spec/other/second/research/n.md": "# N\n", other: "# S\n"}
    assert _research(tmp_path, files) == [
        "plugins/p/skills/t/references/research-notes/n.md: missing copy of spec/other/second/research/n.md"
    ]
