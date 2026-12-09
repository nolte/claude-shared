"""Class guard: a spec copy bundled inside a plugin equals its source byte for byte (#857).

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

Not covered: copies outside a ``references/spec/`` directory (the research
notes under ``webview-ui-optimize/references/research-notes/`` are a different
artifact with their own README); a source that is itself wrong (the spec guards
own that).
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
    return sorted(rel for rel in rels
                  if rel.endswith(".md") and f"/{BUNDLE_DIR}/" in f"/{rel}"
                  and not rel.startswith(f"{spec_root}/") and (root / rel).is_file())


def spec_folders(root: Path, config: Config, use_git: bool = True) -> list[str]:
    """Every folder below `spec_root` holding a canonical spec, relative to `root`."""
    rels = tracked(root, use_git)
    if rels is None:
        rels = [p.relative_to(root).as_posix() for p in (root / config.spec_root).rglob(f"{config.canonical}.md")]
    return sorted(rel.rpartition("/")[0] for rel in rels
                  if rel.startswith(f"{config.spec_root}/") and rel.endswith(f"/{config.canonical}.md")
                  and (root / rel).is_file())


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
    line = next((i for i, pair in enumerate(zip(want_lines, got_lines), start=1) if pair[0] != pair[1]),
                min(len(want_lines), len(got_lines)) + 1)
    where = ("only in its line endings or final newline" if want_lines == got_lines
             else f"from line {line}")
    return (f"{copy}: differs from its source {source} {where}; "
            f"resync it with `cp {source} {copy}` (edit the source, never the copy)")


CFG = load_config()
COPIES = bundled_copies(ROOT, CFG.spec_root)
FOLDERS = spec_folders(ROOT, CFG)


@pytest.mark.parametrize("copy", COPIES)
def test_bundled_copy_equals_its_source(copy):
    problem = copy_problem(ROOT, copy, FOLDERS, CFG)
    assert problem is None, problem


def test_selector_reaches_the_known_copies():
    """G6: the selection is derived and non-empty, and holds the #857 copy and its siblings."""
    base = "plugins/nolte-engineering/skills"
    assert {f"{base}/webview-ui-optimize/references/spec/webview-ui-optimization.md",
            f"{base}/webview-ui-optimize/references/spec/webview-ui-optimization.de.md",
            f"{base}/frontend-audit/references/spec/third-party-audit-skills.md",
            f"{base}/frontend-audit/references/spec/third-party-audit-skills.de.md"} <= set(COPIES)
    assert not any(copy.startswith(f"{CFG.spec_root}/") for copy in COPIES)
    assert source_of(f"{base}/webview-ui-optimize/references/spec/webview-ui-optimization.de.md",
                     FOLDERS, CFG) == ("spec/frontend/webview-ui-optimization/de.md", "")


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
    files = {**SOURCE, COPY: SOURCE["spec/area/topic/de.md"],
             COPY.replace(".de.md", ".md"): SOURCE["spec/area/topic/en.md"]}
    assert _problems(tmp_path, files) == [None, None]


def test_drifted_copy_fails_and_names_the_line(tmp_path):
    """The #857 shape: the source gained its gloss, the copy kept the bare **MUSS**."""
    problems = _problems(tmp_path, {**SOURCE, COPY: "# T\n\n- **MUSS** x\n"})
    assert problems == [f"{COPY}: differs from its source spec/area/topic/de.md from line 3; "
                        f"resync it with `cp spec/area/topic/de.md {COPY}` (edit the source, never the copy)"]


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
    assert problems == ["plugins/p/skills/s/references/spec/other.md: no spec folder named 'other' "
                        "below spec/ holds en.md"]


def test_copy_in_an_unconfigured_language_fails(tmp_path):
    problems = _problems(tmp_path, {**SOURCE, COPY.replace(".de.md", ".fr.md"): "# T\n"})
    assert problems == [f"{COPY.replace('.de.md', '.fr.md')}: no spec folder named 'topic.fr' below spec/ "
                        f"holds en.md"]


def test_copy_whose_translation_is_missing_fails(tmp_path):
    problems = _problems(tmp_path, {"spec/area/topic/en.md": "# T\n", COPY: "# T\n"})
    assert problems == [f"{COPY}: its source spec/area/topic/de.md doesn't exist"]


def test_ambiguous_slug_fails(tmp_path):
    files = {**SOURCE, "spec/other/topic/en.md": "# T\n", COPY: SOURCE["spec/area/topic/de.md"]}
    assert _problems(tmp_path, files) == [
        f"{COPY}: 2 spec folders are named 'topic': spec/area/topic, spec/other/topic"]


def test_selector_skips_spec_tree_and_other_directories(tmp_path):
    files = {**SOURCE, COPY: "x\n", "spec/area/references/spec/inner.md": "x\n",
             "plugins/p/skills/s/references/notes/topic.md": "x\n", "references/spec/topic.md": "x\n"}
    assert _tree(tmp_path, files) == [COPY, "references/spec/topic.md"]


def test_copy_in_a_subfolder_is_selected_and_checked(tmp_path):
    """A copy one level deeper isn't dropped from the selection: it is paired by its file name."""
    nested = "plugins/p/skills/s/references/spec/sub/topic.de.md"
    assert _problems(tmp_path, {**SOURCE, nested: "# T\n\n- **MUSS** x\n"}) == [
        f"{nested}: differs from its source spec/area/topic/de.md from line 3; "
        f"resync it with `cp spec/area/topic/de.md {nested}` (edit the source, never the copy)"]
