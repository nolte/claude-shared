"""Guard: a skill that a skill, agent or spec delegates to exists (#782, #799).

`pull-request-merge` delegated its pre-merge review to a skill named `review` long after
the harness stopped shipping it; the text still read as an instruction and the gate
degraded to whatever the session improvised (#772, #778). The first guard knew three
literal spellings, read one line at a time and dropped the plugin prefix, so the same
dead delegation passed in every other spelling the corpus uses (#799).

Predicate: in every Markdown file under `skills/`, `agents/`, `spec/` and
`plugins/*/{skills,agents}/`, every skill form names a skill that resolves, unless the
allowlist accepts it. The skill forms (spec/claude/skill-management/ §"Naming a skill in
prose") are "`<name>` skill" after any word, "Skill `<name>`", "`<name>`-Skill",
`Skill("<name>")` and `Skill(skill="<name>")`, plus the German genitive singular
"`<name>`-Skills" with one of the articles des, eines, keines, dieses, jenes, seines,
ihres, unseres directly before the name. Each form takes an optional leading `/` and also
matches when the reference wraps across line breaks inside a paragraph; a blank line, or a
line holding only blockquote markers, ends the text a reference can span. Fenced code is
checked like prose. The plural ("`x` skills", "`x`-Skills" without such an article in front,
"der|die `x`-Skills") and compounds ("`x` skill-layer") name a family or a spec and are
not skill forms. Known limit: a genitive with an attribute between article and name ("des
früheren `<name>`-Skills") is not a skill form either, because telling an attribute from a
partitive or prepositional phrase ("eines der `<name>`-Skills", "eines zwischen den
`<name>`-Skills liegenden") would need German grammar (#799). A name resolves when:
- it carries the prefix of one of this repository's plugins (`name` in
  `.claude-plugin/plugin.json` and `plugins/*/.claude-plugin/plugin.json`) and that plugin
  ships the skill;
- it carries any other prefix (a third-party plugin);
- it carries no prefix and some plugin of this repository ships it or the harness provides
  it (`tests/data/harness-builtin-skills.txt`).
An unresolved reference is accepted only by an entry in
`tests/data/unshipped-skill-references.txt` for its file and name whose count equals the
number of unresolved references of that name in that file. An entry that matches nothing
or a different count, a kind outside `planned | absent | third-party`, a duplicate entry,
and a `planned` entry whose skill now resolves all fail (spec/project/defect-class-guards/
G4).
"""

import json
import re
from bisect import bisect_right
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILTINS_FILE = Path(__file__).resolve().parent / "data" / "harness-builtin-skills.txt"
ALLOWLIST_FILE = Path(__file__).resolve().parent / "data" / "unshipped-skill-references.txt"

# The name as written: an optional invocation slash, an optional plugin prefix, the name.
NAME = r"/?((?:[a-z0-9][a-z0-9-]*:)?[a-z0-9][a-z0-9-]*)"
# `\s` spans the line breaks a wrapped reference carries; the trailing lookahead
# keeps the plural and compounds out. "-Skills" is also the German genitive singular, which
# only the article in front tells apart; `der` and `die` are left out because they are
# plural articles as well, and so is `welches`, which is nominative or accusative in
# current prose ("das Plugin, welches die `x`-Skills bündelt"). The article stands directly
# before the name: no word may come between them, since telling an attribute ("des
# früheren") from a partitive or prepositional phrase ("eines der", "eines zwischen den")
# needs grammar; that genitive with an attribute is the known limit the docstring states.
GENITIVE = r"\b(?:[Dd]es|[Ee]ines|[Kk]eines|[Dd]ieses|[Jj]enes|[Ss]eines|[Ii]hres|[Uu]nseres)"
FORMS = (
    ("`<name>` skill", re.compile(r"`" + NAME + r"`\s+skill(?![\w-])")),
    ("Skill `<name>`", re.compile(r"\bSkill\s+`" + NAME + r"`")),
    ("`<name>`-Skill", re.compile(r"`" + NAME + r"`-Skill(?![\w-])")),
    ('Skill("<name>")', re.compile(r"""\bSkill\(\s*["']""" + NAME + r"""["']""")),
    ('Skill(skill="<name>")', re.compile(r"""\bSkill\(\s*skill\s*=\s*["']""" + NAME + r"""["']""")),
    ("des `<name>`-Skills", re.compile(GENITIVE + r"\s+`" + NAME + r"`-Skills(?![\w-])")),
)
# Indentation and blockquote markers in front of a continuation line.
LINE_LEAD = re.compile(r"\s*(?:>\s?)*")
KINDS = ("planned", "absent", "third-party")


def blocks(text: str) -> list[tuple[int, list[str]]]:
    """Runs of consecutive lines a reference may span, each with its first line number.

    A blank line, or one holding only blockquote markers, ends a run.
    """
    runs: list[tuple[int, list[str]]] = []
    current: list[str] = []
    start = 0
    for lineno, line in enumerate(text.splitlines(), 1):
        if not LINE_LEAD.sub("", line, count=1).strip():
            if current:
                runs.append((start, current))
            current = []
            continue
        if not current:
            start = lineno
        current.append(line)
    if current:
        runs.append((start, current))
    return runs


def matches(text: str) -> list[tuple[int, str, int]]:
    """Every (line number where it starts, name as written, form index) a skill form names."""
    hits = []
    for first, lines in blocks(text):
        stripped = [LINE_LEAD.sub("", line, count=1) for line in lines]
        joined = "\n".join(stripped)
        offsets = []
        position = 0
        for line in stripped:
            offsets.append(position)
            position += len(line) + 1
        for index, (_, form) in enumerate(FORMS):
            for match in form.finditer(joined):
                lineno = first + bisect_right(offsets, match.start()) - 1
                hits.append((lineno, match.group(1), index))
    return sorted(hits)


def references(text: str) -> list[tuple[int, str]]:
    """Every (line number, name as written) a skill form names; a plugin prefix is kept."""
    return [(lineno, name) for lineno, name, _ in matches(text)]


def plugin_skills() -> dict[str, set[str]]:
    """This repository's plugins, each mapped to the skills it ships."""
    roots = [ROOT, *sorted(path.parent.parent for path in ROOT.glob("plugins/*/.claude-plugin/plugin.json"))]
    catalog = {}
    for root in roots:
        name = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["name"]
        catalog[name] = {manifest.parent.name for manifest in root.glob("skills/*/SKILL.md")}
    return catalog


def shipped_skills() -> set[str]:
    return set().union(*plugin_skills().values())


def builtin_skills() -> set[str]:
    lines = BUILTINS_FILE.read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.strip() and not line.strip().startswith("#")}


def agent_names() -> set[str]:
    return {path.stem for path in [*ROOT.glob("agents/*.md"), *ROOT.glob("plugins/*/agents/*.md")]}


def resolves(name: str, catalog: dict[str, set[str]], builtins: set[str]) -> bool:
    prefix, _, skill = name.rpartition(":")
    if prefix:
        return skill in catalog[prefix] if prefix in catalog else True
    return any(skill in skills for skills in catalog.values()) or skill in builtins


def unresolved(text: str, catalog: dict[str, set[str]], builtins: set[str]) -> list[tuple[int, str]]:
    return [(lineno, name) for lineno, name in references(text) if not resolves(name, catalog, builtins)]


def parse_allowlist(text: str) -> tuple[dict[tuple[str, str], tuple[int, str]], list[str]]:
    """(path, name) -> (count, kind) for every well-formed entry, plus every format error."""
    entries: dict[tuple[str, str], tuple[int, str]] = {}
    errors = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = [field.strip() for field in line.split("|", 4)]
        if len(fields) != 5 or not all(fields):
            errors.append(f"line {lineno}: expected `path | name | count | kind | reason`: {line!r}")
            continue
        path, name, count, kind, _reason = fields
        if not count.isdigit() or int(count) < 1:
            errors.append(f"line {lineno}: count {count!r} is not a positive integer")
            continue
        if kind not in KINDS:
            errors.append(f"line {lineno}: kind {kind!r} is not one of {' | '.join(KINDS)}")
            continue
        if (path, name) in entries:
            errors.append(f"line {lineno}: duplicate entry for {path} | {name}")
            continue
        entries[(path, name)] = (int(count), kind)
    return entries, errors


def allowlist_violations(
    entries: dict[tuple[str, str], tuple[int, str]],
    found: Counter,
    catalog: dict[str, set[str]],
    builtins: set[str],
) -> list[str]:
    """Every entry the unresolved references `found` per (path, name) don't bear out."""
    violations = []
    for (path, name), (count, kind) in sorted(entries.items()):
        if kind == "planned" and resolves(name, catalog, builtins):
            violations.append(f"{path} | {name}: planned skill now resolves; remove the entry")
        elif found[(path, name)] != count:
            violations.append(
                f"{path} | {name}: allowlist states {count} unresolved references, the file has "
                f"{found[(path, name)]}"
            )
    return violations


def scanned_roots() -> list[Path]:
    return [
        ROOT / "skills",
        ROOT / "agents",
        ROOT / "spec",
        *sorted(ROOT.glob("plugins/*/skills")),
        *sorted(ROOT.glob("plugins/*/agents")),
    ]


def scanned_files() -> list[Path]:
    return sorted(path for root in scanned_roots() for path in root.rglob("*.md"))


# Detector tests: a small synthetic catalog keeps them independent of the corpus.
CATALOG = {"nolte-shared": {"spec"}, "nolte-engineering": {"quality-gate"}}
BUILTINS = {"security-review"}


def test_detector_flags_each_form_and_accepts_known_names():
    dead = (
        'Run `Skill(skill="no-such-skill")` first.\n'
        "The `no-such-skill` skill takes the result.\n"
        "Danach übernimmt der `no-such-skill`-Skill.\n"
        "Then the `no-such-skill` skill again.\n"
        "Hand it to a `no-such-skill` skill.\n"
        "Danach übernimmt die Skill `no-such-skill`.\n"
        "Ein künftiger Skill `no-such-skill` folgt.\n"
        "Skill `no-such-skill` runs next.\n"
        'Call Skill("no-such-skill") or Skill(\'no-such-skill\').\n'
    )
    assert unresolved(dead, CATALOG, BUILTINS) == [
        (1, "no-such-skill"),
        (2, "no-such-skill"),
        (3, "no-such-skill"),
        (4, "no-such-skill"),
        (5, "no-such-skill"),
        (6, "no-such-skill"),
        (7, "no-such-skill"),
        (8, "no-such-skill"),
        (9, "no-such-skill"),
        (9, "no-such-skill"),
    ]

    alive = (
        'Run `Skill(skill="nolte-shared:spec")` first.\n'
        "Hand the result to the `/nolte-shared:spec` skill.\n"
        "Danach übernimmt der `security-review`-Skill.\n"
        "Then Skill `/quality-gate` runs.\n"
        'Call Skill("spec").\n'
    )
    assert [name for _, name in references(alive)] == [
        "nolte-shared:spec",
        "nolte-shared:spec",
        "security-review",
        "quality-gate",
        "spec",
    ]
    assert unresolved(alive, CATALOG, BUILTINS) == []


def test_detector_ignores_plurals_and_compounds():
    text = (
        "It dispatches the `release-skill-layer` skills.\n"
        "Es dispatcht `release-skill-layer`-Skills.\n"
        "Es dispatcht die `release-skill-layer`-Skills.\n"
        "Die Aufgabe der `release-skill-layer`-Skills.\n"
        "Die Aufgabe des `release-skill-layer`-Skills-Pakets.\n"
        # Known limit, see the module docstring: an attribute between article and name.
        "Eigentum des früheren `release-skill-layer`-Skills.\n"
        "Die Aufgabe der früheren `release-skill-layer`-Skills.\n"
        "Die beiden `release-skill-layer`-Skills.\n"
        "Eigentum des Plugins `release-skill-layer`-Skills.\n"
        "Eigentum des sehr viel früheren `release-skill-layer`-Skills.\n"
        "Es ist eines der `release-skill-layer`-Skills.\n"
        "Keines der `release-skill-layer`-Skills liefert das.\n"
        "Das Plugin, welches die `release-skill-layer`-Skills bündelt.\n"
        "Das Plugin, welches `release-skill-layer`-Skills bündelt.\n"
        "Statt eines oder mehrerer `release-skill-layer`-Skills.\n"
        "See the `spec` skill-management notes.\n"
        "Skills `release-skill-layer` and others.\n"
    )
    assert references(text) == []


def test_detector_flags_the_german_genitive_singular():
    # "-Skills" is the plural and the genitive singular alike; a singular genitive article
    # in front decides it (#799: "Eigentum des `review`-Skills" named a removed skill).
    text = (
        "Eigentum des `no-such-skill`-Skills.\n"
        "Die Ausgabe eines\n"
        "`/other-missing`-Skills folgt.\n"
        "Dieses `third-missing`-Skills wegen, jenes `fourth-missing`-Skills halber.\n"
    )
    assert unresolved(text, CATALOG, BUILTINS) == [
        (1, "no-such-skill"),
        (2, "other-missing"),
        (4, "fourth-missing"),
        (4, "third-missing"),
    ]


def test_detector_flags_the_genitive_singular_after_the_possessive_and_negative_articles():
    text = (
        "Ohne Ausgabe keines\n"
        "`no-such-skill`-Skills.\n"
        "Wegen seines `other-missing`-Skills, ihres `third-missing`-Skills und\n"
        "unseres `fourth-missing`-Skills.\n"
    )
    assert unresolved(text, CATALOG, BUILTINS) == [
        (1, "no-such-skill"),
        (3, "other-missing"),
        (3, "third-missing"),
        (4, "fourth-missing"),
    ]


def test_detector_matches_a_reference_wrapped_across_a_line_break():
    text = (
        "Intro line.\n"
        "- hand the result to the `no-such-skill`\n"
        "  skill when done\n"
        "> Danach übernimmt die Skill\n"
        "> `other-missing` den Rest.\n"
        "Run `Skill(\n"
        '    skill="third-missing")`.\n'
    )
    assert unresolved(text, CATALOG, BUILTINS) == [
        (2, "no-such-skill"),
        (4, "other-missing"),
        (6, "third-missing"),
    ]


def test_detector_does_not_join_across_a_paragraph_break():
    text = (
        "The last word here is `no-such-skill`\n"
        "\n"
        "skill is the first word of the next paragraph.\n"
        "> Use the `other-missing`\n"
        ">\n"
        "> skill is the first word of the next quoted paragraph.\n"
    )
    assert references(text) == []


def test_detector_reports_a_reference_inside_a_fenced_block():
    # A code block is checked too: a multi-line `Skill(` call there is a delegation.
    text = (
        "Text.\n"
        "\n"
        "```python\n"
        "Skill(\n"
        '    skill="no-such-skill",\n'
        ")\n"
        "```\n"
    )
    assert unresolved(text, CATALOG, BUILTINS) == [(4, "no-such-skill")]


def test_prefix_resolves_within_its_own_plugin_only():
    assert unresolved("Use the `nolte-shared:quality-gate` skill.\n", CATALOG, BUILTINS) == [
        (1, "nolte-shared:quality-gate")
    ]
    assert unresolved("Use the `nolte-engineering:quality-gate` skill.\n", CATALOG, BUILTINS) == []
    assert unresolved("Use the `frontend-design:frontend-design` skill.\n", CATALOG, BUILTINS) == []
    # A built-in has no plugin; prefixed with one of ours, it doesn't resolve.
    assert not resolves("nolte-shared:security-review", CATALOG, BUILTINS)


def test_allowlist_accepts_the_exact_count_only():
    entry = "spec/a/en.md | no-such-skill | 2 | absent | removed in #1, named as history\n"
    entries, errors = parse_allowlist(entry)
    assert errors == []
    assert allowlist_violations(entries, Counter({("spec/a/en.md", "no-such-skill"): 2}), CATALOG, BUILTINS) == []
    assert allowlist_violations(entries, Counter({("spec/a/en.md", "no-such-skill"): 3}), CATALOG, BUILTINS)
    assert allowlist_violations(entries, Counter({("spec/a/en.md", "no-such-skill"): 1}), CATALOG, BUILTINS)


def test_allowlist_entry_that_matches_nothing_fails():
    entries, errors = parse_allowlist("spec/a/en.md | gone | 1 | absent | was mentioned once\n")
    assert errors == []
    assert allowlist_violations(entries, Counter(), CATALOG, BUILTINS)


def test_allowlist_rejects_unknown_kind_malformed_and_duplicate_entries():
    _, errors = parse_allowlist("spec/a/en.md | x | 1 | maybe | not in the vocabulary\n")
    assert len(errors) == 1 and "kind" in errors[0]
    _, errors = parse_allowlist("spec/a/en.md | x | 1 | absent\n")
    assert len(errors) == 1
    _, errors = parse_allowlist("spec/a/en.md | x | 0 | absent | zero matches nothing\n")
    assert len(errors) == 1 and "count" in errors[0]
    _, errors = parse_allowlist("spec/a/en.md | x | 1 | absent | one\nspec/a/en.md | x | 2 | planned | two\n")
    assert len(errors) == 1 and "duplicate" in errors[0]


def test_allowlist_planned_entry_fails_once_the_skill_resolves():
    entries, errors = parse_allowlist("spec/a/en.md | quality-gate | 1 | planned | arrives with #2\n")
    assert errors == []
    violations = allowlist_violations(entries, Counter({("spec/a/en.md", "quality-gate"): 1}), CATALOG, BUILTINS)
    assert violations and "now resolves" in violations[0]


def test_builtin_list_names_no_shipped_skill():
    # A name in both sets would hide the removal of the shipped skill.
    assert builtin_skills() & shipped_skills() == set()


def test_every_delegation_reference_names_an_existing_skill():
    catalog = plugin_skills()
    builtins = builtin_skills()
    assert len(catalog) >= 2, "a plugin manifest is missing; the layout moved"
    roots = scanned_roots()
    # The three top-level roots plus at least one plugin's skills and one plugin's agents.
    assert len(roots) >= 5, "a scanned root is missing; the layout moved"
    for root in roots:
        assert any(root.rglob("*.md")), f"{root.relative_to(ROOT)} holds no Markdown file; the layout moved"
    entries, errors = parse_allowlist(ALLOWLIST_FILE.read_text(encoding="utf-8"))
    assert not errors, f"{ALLOWLIST_FILE.relative_to(ROOT)}:\n" + "\n".join(errors)

    per_form = [0] * len(FORMS)
    sites: dict[tuple[str, str], list[int]] = {}
    for path in scanned_files():
        relative = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        for lineno, name, index in matches(text):
            per_form[index] += 1
            if not resolves(name, catalog, builtins):
                sites.setdefault((relative, name), []).append(lineno)

    # `Skill("…")` and `Skill(skill="…")` have no corpus hit today; the detector tests alone
    # cover them.
    for index in (0, 1, 2, 5):
        assert per_form[index], f"the {FORMS[index][0]!r} form no longer matches the corpus"

    found = Counter({key: len(lines) for key, lines in sites.items()})
    violations = allowlist_violations(entries, found, catalog, builtins)
    plugins, agents = set(catalog), agent_names()
    dead = []
    for (path, name), lines in sorted(sites.items()):
        if (path, name) in entries:
            continue
        hint = " (a plugin name)" if name in plugins else " (an agent)" if name in agents else ""
        dead.extend(f"{path}:{lineno}: `{name}`{hint}" for lineno in lines)
    assert not violations, f"{ALLOWLIST_FILE.relative_to(ROOT)} doesn't match the corpus:\n" + "\n".join(violations)
    assert not dead, (
        "delegation to a skill that neither this repository ships nor the harness provides "
        f"({BUILTINS_FILE.relative_to(ROOT)}), and no entry in "
        f"{ALLOWLIST_FILE.relative_to(ROOT)} accepts it:\n" + "\n".join(dead)
    )
