#!/usr/bin/env python3
"""Lightweight skill / agent frontmatter validator.

Implements the structural checks named in `spec/claude/skill-management/`
§"Frontmatter validation" and `spec/claude/agent-management/` §Structure.
This is a stop-gap for the upstream `skills-ref` CLI mentioned in
`spec/claude/skill-review/` §"Checks derived from external skill-structure
validation"; once an official binary ships under `anthropics/skills`, this
script can be retired.

Exit codes:
  0  every checked artifact passes
  1  at least one error (`Critical`-grade per `review-plan` §Severity scale)
  2  internal error (file unreadable, YAML unrecoverable, etc.)

Usage:
  python scripts/validate_skills.py              # checks every skill + agent
  python scripts/validate_skills.py skills/foo/  # checks one target
  python scripts/validate_skills.py --version    # prints the validator version

Targets resolve against the current working directory, and findings name paths
relative to it, so the same script validates a consuming repository when it
runs there (the `validate-skills` pre-commit hook in `.pre-commit-hooks.yaml`).
Only the hub-only checks stay keyed to this repository's own layout and are inert
elsewhere: the per-plugin description budget, and the spec-precondition-fallback
check, which counts a spec as shipped only when it exists under this script's own
`spec/` tree (the hub's), so it stays silent in a pip-installed consumer hook.

Output is one finding per line, prefixed with severity in Title Case so
downstream tooling can grep deterministically.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - PyYAML is a declared package dependency
    yaml = None  # the strict-parse check degrades to a no-op rather than crashing

REPO = Path(__file__).resolve().parent.parent


def _display(path: Path) -> str:
    """The path a finding names: relative to the caller's working directory,
    or absolute when the path lies outside it."""
    try:
        return path.relative_to(Path.cwd()).as_posix()
    except ValueError:
        return path.as_posix()


# Recorded in every skill-review plan's `## Scope` so a later re-review can
# detect validator drift (`spec/claude/skill-review/` §"Checks derived from
# external skill-structure validation", #588). Bump the minor version when a
# check is added or its severity changes, the major version when one is removed.
VALIDATOR_VERSION = "1.2.0"

STARTER_TAGS = {
    "pull-request",
    "review",
    "audit",
    "scaffolding",
    "prose",
    "audience",
    "release",
    "quality-gate",
    "dependency",
    "requirements",
    "design",
    "media",
    "privacy",
    "orchestrate",
    "implementation",
    "planning",
    "frontend",
    "ui",
    "fullstack",
    "issue",
    "lifecycle",
    "triage",
    "validation",
}
RESERVED_TOKENS = {"anthropic", "claude"}
GENERIC_NAMES = {"helper", "utils", "tools", "documents", "data", "files"}
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")

# --- Name-form convention --------------------------------------------------
# spec/claude/skill-management/ §"Frontmatter validation" and
# spec/claude/skill-agent-naming/ (normative owner) fixes one name form per artefact type:
#   skills  -> <object-noun>-<action>   (trailing token names the action,
#              a finite verb like `apply`/`create` or a deverbal action noun
#              like `audit`/`review`/`handoff`/`management`)
#   agents  -> <subject>-<role-noun>    (trailing token names the actor role,
#              in English almost always carrying -er/-or/-ist morphology)
# Both checks below are Suggestion-grade: a form deviation is a discoverability
# smell, never a platform-validator failure, so it never breaks CI. The
# allowlists are bootstrapped from the current surface; a genuinely new action
# verb or role noun is added here in the same PR that introduces the artefact.
#
# Trailing action tokens established across the skill surface. Extend when a new
# skill legitimately introduces a new action token.
SKILL_ACTION_TOKENS = {
    "apply",
    "assess",
    "audit",
    "author",
    "capture",
    "check",
    "create",
    "curate",
    "decompose",
    "define",
    "derive",
    "elicit",
    "execute",
    "generate",
    "handoff",
    "identify",
    "init",
    "maintain",
    "manage",
    "management",
    "merge",
    "optimize",
    "orchestrate",
    "plan",
    "refactor",
    "refine",
    "review",
    "revise",
    "scope",
    "start",
    "sweep",
    "triage",
    "trigger",
    "add",
    "augment",
    "scaffold",
    "migrate",
    "sync",
    "determine",
    "release",
    "map",
    "design",
    "partition",
    "implement",
    "verify",
    "order",
}
# Closed exception list: established skill names whose trailing token is not an
# action token and that predate or otherwise outweigh a breaking rename. Kept in
# sync with skill-management §Frontmatter validation §"Documented exceptions".
SKILL_NAME_FORM_EXCEPTIONS = {"spec", "yaml-json-schema", "quality-gate"}
# Agent role-noun morphology: an object-role name ends in an actor noun, which
# in English almost always carries one of these derivational suffixes.
AGENT_ROLE_SUFFIXES = ("er", "or", "ist", "ian", "eur")
# Actor nouns that name a role without -er/-or/-ist morphology.
AGENT_ROLE_NOUNS = {"expert"}
# Closed exception list: established agent names that don't fit
# <subject>-<role-noun>. Kept in sync with agent-management §Structure
# §"Documented exceptions".
AGENT_NAME_FORM_EXCEPTIONS = {"png-to-transparent-svg", "audience-review"}
DOUBLE_HYPHEN_RE = re.compile(r"--")
# Match only HTML-shaped tags that the upstream Anthropic platform validator
# rejects: a known HTML-element name (lowercased) optionally followed by
# attributes. Spec-placeholder tokens like `<n>`, `<slug>`, `<topic>`,
# `<canonical_language>` use angle brackets but are documented placeholder
# notation, not XML; the upstream validator accepts them.
HTML_TAG_NAMES = {
    "a",
    "abbr",
    "address",
    "area",
    "article",
    "aside",
    "audio",
    "b",
    "base",
    "bdi",
    "bdo",
    "blockquote",
    "body",
    "br",
    "button",
    "canvas",
    "caption",
    "cite",
    "code",
    "col",
    "colgroup",
    "data",
    "datalist",
    "dd",
    "del",
    "details",
    "dfn",
    "dialog",
    "div",
    "dl",
    "dt",
    "em",
    "embed",
    "fieldset",
    "figcaption",
    "figure",
    "footer",
    "form",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "head",
    "header",
    "hr",
    "html",
    "i",
    "iframe",
    "img",
    "input",
    "ins",
    "kbd",
    "label",
    "legend",
    "li",
    "link",
    "main",
    "map",
    "mark",
    "menu",
    "meta",
    "meter",
    "nav",
    "noscript",
    "object",
    "ol",
    "optgroup",
    "option",
    "output",
    "p",
    "param",
    "picture",
    "pre",
    "progress",
    "q",
    "rp",
    "rt",
    "ruby",
    "s",
    "samp",
    "script",
    "section",
    "select",
    "small",
    "source",
    "span",
    "strong",
    "style",
    "sub",
    "summary",
    "sup",
    "svg",
    "table",
    "tbody",
    "td",
    "template",
    "textarea",
    "tfoot",
    "th",
    "thead",
    "time",
    "title",
    "tr",
    "track",
    "u",
    "ul",
    "var",
    "video",
    "wbr",
}
XML_TAG_RE = re.compile(r"<(/?)([a-z][a-z0-9]*)(\s[^>]*)?/?>")
FORBIDDEN_PRONOUNS_RE = re.compile(r"\b(I|you|your|yours|yourself|we|our|ours|us)\b")

# Strip text inside double-quoted spans (`"..."`) before applying the
# third-person check. Quoted spans are user-trigger phrases or sample
# operator-voice quotes, not author voice; the spec rule bans first /
# second person in *author voice* only (per
# `agentskills.io/skill-creation/best-practices`).
QUOTED_SPAN_RE = re.compile(r'"[^"]*"')


@dataclass
class Finding:
    severity: str  # Critical | Warning | Suggestion | Info
    target: str
    rule: str
    message: str

    def __str__(self) -> str:
        return f"{self.severity:11s} {self.target}  [{self.rule}] {self.message}"


def _read_utf8(path: Path, kind: str) -> tuple[str | None, Finding | None]:
    """Read an artifact as UTF-8, or return a Critical finding naming the file.

    An undecodable file is reported, never decoded lossily, and an unreadable
    one (a directory, missing permissions) is reported too, so one bad file
    can't abort the run or hide the findings of every other artifact (#814, #816).
    """
    try:
        return path.read_text(encoding="utf-8"), None
    except UnicodeDecodeError as exc:
        return None, Finding(
            "Critical",
            _display(path),
            f"{kind}-management.unreadable",
            f"file is not valid UTF-8 ({exc}); re-save it as UTF-8",
        )
    except OSError as exc:
        return None, Finding("Critical", _display(path), f"{kind}-management.unreadable", f"file can't be read ({exc})")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _split_tool_names(raw: str) -> list[str]:
    """Split an inline `tools` value: `A, B` or the YAML flow list `[A, "B"]`."""
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    return [_unquote(t) for t in raw.split(",") if t.strip()]


def parse_frontmatter(text: str) -> dict | None:
    """Return a dict of frontmatter scalars, or None when no `---` block exists.

    Hand-rolled to avoid yaml.safe_load tripping on `: ` inside unquoted
    description values. Only handles the keys this validator needs:
    `name`, `description`, `tags`, `distribution`, `tools`, `model`,
    `when_to_use`, `phase`. Block scalars (`>-`) are folded.
    """
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    fm = parts[1]
    out: dict = {}

    # description / name / distribution / model / when_to_use / phase are scalar
    for key in ("name", "description", "distribution", "model", "when_to_use", "phase", "resumable"):
        m = re.search(
            rf"^{key}:\s*(.+?)(?=\n[a-z_-]+:\s|\n---|\Z)",
            fm,
            re.M | re.S,
        )
        if not m:
            continue
        raw = m.group(1).strip()
        if raw.startswith('"') and raw.endswith('"'):
            raw = raw[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        elif raw.startswith("'") and raw.endswith("'"):
            raw = raw[1:-1]
        elif raw.startswith(">-"):
            body = raw.split("\n", 1)[1] if "\n" in raw else ""
            raw = re.sub(r"\n\s+", " ", body).strip()
        out[key] = raw

    # tags: [..] inline OR multi-line
    m = re.search(r"^tags:\s*\[([^\]]*)\]", fm, re.M)
    if m:
        out["tags"] = [t.strip().strip('"').strip("'") for t in m.group(1).split(",") if t.strip()]
    else:
        m2 = re.search(r"^tags:\s*\n((?:\s+- .+\n)+)", fm, re.M)
        if m2:
            out["tags"] = [line.strip().lstrip("- ").strip() for line in m2.group(1).split("\n") if line.strip()]

    # tools: comma list, flow list `[a, b]`, OR block list (`- a` lines).
    # `[ \t]*` (not `\s*`) so an empty inline value can't swallow the next line.
    m = re.search(r"^tools:[ \t]*(\S.*)?$", fm, re.M)
    if m:
        if m.group(1):
            out["tools"] = _split_tool_names(m.group(1))
        else:
            m2 = re.search(r"^tools:[ \t]*\n((?:[ \t]+- .+\n?)+)", fm, re.M)
            out["tools"] = (
                [_unquote(line.strip()[2:]) for line in m2.group(1).splitlines() if line.strip()] if m2 else None
            )  # bare `tools:` is YAML null: inherits every tool

    return out


def check_name(name: str | None, target: str, kind: str, expected_basename: str, body: str = "") -> list[Finding]:
    findings: list[Finding] = []
    if not name:
        findings.append(
            Finding("Critical", target, f"{kind}-management.frontmatter-name-missing", "frontmatter `name` is missing")
        )
        return findings
    if not (1 <= len(name) <= 64):
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-name-length",
                f"`name` length {len(name)} is outside the 1–64 character range",
            )
        )
    if not NAME_RE.match(name):
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-name-charset",
                f"`name` `{name}` contains characters outside lowercase ASCII letters, digits, and hyphens, or starts/ends with `-`",
            )
        )
    if DOUBLE_HYPHEN_RE.search(name):
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-name-double-hyphen",
                f"`name` `{name}` contains consecutive hyphens",
            )
        )
    if any(t in name.lower() for t in RESERVED_TOKENS):
        # Narrow exception per `skill-management` §Frontmatter validation /
        # `agent-management` §Structure: artefacts whose primary
        # responsibility targets the Claude / Anthropic platform surface
        # MAY waive the ban when the body carries a
        # `## Reserved-token rationale` section.
        if "## Reserved-token rationale" in body:
            findings.append(
                Finding(
                    "Info",
                    target,
                    f"{kind}-management.frontmatter-name-reserved-exception",
                    f"`name` `{name}` contains a reserved token; exception accepted via `## Reserved-token rationale` section in body",
                )
            )
        else:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    f"{kind}-management.frontmatter-name-reserved",
                    f"`name` `{name}` contains a reserved token (`anthropic` / `claude`)",
                )
            )
    if name.lower() in GENERIC_NAMES:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-name-generic",
                f"`name` `{name}` is in the generic-names blocklist (defeats discovery)",
            )
        )
    if name != expected_basename:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-name-filename",
                f"`name` `{name}` does not match expected basename `{expected_basename}`",
            )
        )
    return findings


def check_name_form(name: str | None, target: str, kind: str) -> list[Finding]:
    """Suggestion-grade name-form check.

    Skills are `<object-noun>-<action>`; agents are `<subject>-<role-noun>`
    (normative owner: `spec/claude/skill-agent-naming/`; the closed lists here
    mirror that spec and change with it in the same PR).
    Never emits Critical: a form deviation is a discoverability smell, not a
    platform-validator failure. Names in the closed per-kind exception lists are
    silent; the lists themselves are the audit trail.
    """
    if not name:
        return []
    last = name.rsplit("-", 1)[-1]
    if kind == "skill":
        if name in SKILL_NAME_FORM_EXCEPTIONS or last in SKILL_ACTION_TOKENS:
            return []
        return [
            Finding(
                "Suggestion",
                target,
                "skill-management.name-form",
                f"`name` `{name}` does not end in a known action token "
                f"(`<object-noun>-<action>`, e.g. `…-apply`); if `{last}` is a "
                f"legitimate action, add it to SKILL_ACTION_TOKENS, otherwise rename "
                f"or record a closed exception (skill-management §Frontmatter validation)",
            )
        ]
    if name in AGENT_NAME_FORM_EXCEPTIONS or last in AGENT_ROLE_NOUNS or last.endswith(AGENT_ROLE_SUFFIXES):
        return []
    return [
        Finding(
            "Suggestion",
            target,
            "agent-management.name-form",
            f"`name` `{name}` does not end in a role noun "
            f"(`<subject>-<role-noun>`, e.g. `…-reviewer`); if `{last}` names an "
            f"actor role, add it to AGENT_ROLE_NOUNS, otherwise rename or record a "
            f"closed exception (agent-management §Structure)",
        )
    ]


def check_description(desc: str | None, target: str, kind: str) -> list[Finding]:
    findings: list[Finding] = []
    if desc is None:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-description-missing",
                "frontmatter `description` is missing",
            )
        )
        return findings
    if len(desc) == 0:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-description-empty",
                "frontmatter `description` is empty",
            )
        )
    if len(desc) > 1024:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-description-cap",
                f"`description` length {len(desc)} exceeds the 1024-character platform cap",
            )
        )
    for m in XML_TAG_RE.finditer(desc):
        if m.group(2) in HTML_TAG_NAMES:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    f"{kind}-management.frontmatter-description-xml",
                    f"`description` contains an HTML tag (`{m.group(0)}`)",
                )
            )
            break  # one finding per description is enough
    # Apply the third-person check on author-voice text only: strip every
    # double-quoted span (operator-voice trigger phrases, sample requests)
    # before the search so quoted `I`/`you`/`our` does not fire.
    author_voice = QUOTED_SPAN_RE.sub(" ", desc)
    pron_match = FORBIDDEN_PRONOUNS_RE.search(author_voice)
    if pron_match:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-description-third-person",
                f"`description` contains the non-third-person token `{pron_match.group(0)}` in author voice",
            )
        )
    return findings


def check_tags(tags: list[str] | None, target: str, kind: str) -> list[Finding]:
    findings: list[Finding] = []
    if tags is None:
        if kind == "agent":
            findings.append(
                Finding(
                    "Suggestion",
                    target,
                    f"{kind}-management.frontmatter-tags-missing",
                    "no `tags` field; consider adding 1–2 starter-vocabulary tags",
                )
            )
        return findings
    if len(tags) > 5:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-tags-too-many",
                f"`tags` contains {len(tags)} entries; max 5",
            )
        )
    for t in tags:
        if len(t) > 30:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    f"{kind}-management.frontmatter-tags-length",
                    f"tag `{t}` is {len(t)} chars; max 30",
                )
            )
        if not NAME_RE.match(t):
            findings.append(
                Finding(
                    "Critical",
                    target,
                    f"{kind}-management.frontmatter-tags-charset",
                    f"tag `{t}` is not lowercase ASCII kebab-case",
                )
            )
    out_of_starter = [t for t in tags if t not in STARTER_TAGS]
    if out_of_starter:
        findings.append(
            Finding(
                "Warning",
                target,
                f"{kind}-management.tag-vocabulary",
                f"tags outside the starter vocabulary: {out_of_starter}",
            )
        )
    return findings


def check_when_to_use(desc: str | None, when_to_use: str | None, target: str, kind: str) -> list[Finding]:
    if not when_to_use or not desc:
        return []
    if len(desc) + len(when_to_use) > 1536:
        return [
            Finding(
                "Warning",
                target,
                f"{kind}-management.frontmatter-when-to-use-cap",
                f"`description` + `when_to_use` combined length {len(desc) + len(when_to_use)} exceeds 1536-char runtime cap",
            )
        ]
    return []


def check_distribution(distribution: str | None, target: str) -> list[Finding]:
    if distribution is None:
        return [
            Finding(
                "Critical",
                target,
                "agent-management.frontmatter-distribution-missing",
                "agent has no `distribution` field; must be exactly `plugin` or `project`",
            )
        ]
    if distribution not in ("plugin", "project"):
        return [
            Finding(
                "Critical",
                target,
                "agent-management.frontmatter-distribution-value",
                f"`distribution` is `{distribution}`; must be exactly `plugin` or `project`",
            )
        ]
    return []


# Closed phase vocabulary per spec/claude/skill-agent-catalog/ §Phase classification.
PHASE_VOCABULARY = frozenset(
    {
        "vision",
        "plan",
        "design",
        "build",
        "review",
        "quality",
        "close-release",
        "cross-cutting",
    }
)


def check_phase(phase: str | None, target: str, kind: str) -> list[Finding]:
    if phase is None or phase == "":
        return [
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-phase-missing",
                f"frontmatter `phase` is missing; expected one of {sorted(PHASE_VOCABULARY)}",
            )
        ]
    if phase not in PHASE_VOCABULARY:
        return [
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-phase-value",
                f"`phase` value `{phase}` is not in the closed vocabulary {sorted(PHASE_VOCABULARY)}",
            )
        ]
    return []


def _split_body(text: str) -> str:
    """Return the markdown body (everything after the closing `---` of the frontmatter)."""
    parts = text.split("---", 2)
    return parts[2] if len(parts) >= 3 else text


def check_resumable_wiring(
    resumable: str | None,
    description: str | None,
    name: str | None,
    body: str,
    target: str,
    kind: str,
) -> list[Finding]:
    """Guard the resume contract from spec/claude/resumable-work/.

    A `resumable: true` declaration that the body never backs with a concrete
    `.resume/<name>/` checkpoint instruction is exactly the failure that left the
    convention inert (41 skills declared it, zero ever wrote a file). This is the
    static, regression-catching slice: it cannot prove a checkpoint *fires* at
    runtime (the spec notes that has no post-hoc observable — that is the
    behavioural eval's job), but it refuses a flag with no wiring behind it.
    """
    findings: list[Finding] = []
    declared = (resumable or "").strip().lower()
    if declared != "true":
        # Reverse direction of the same contract. The forward checks below refuse a
        # flag with no wiring; this refuses wiring with no flag. Without it a skill
        # can ship a `## Resumability` section, promise resume in `description`, and
        # still never be treated as resumable by the runtime — which is exactly what
        # the 2026-08-22 sweep found in two skills that passed CI green.
        # A `## Resumability` heading alone proves nothing: the section is also where
        # a skill documents a deliberate opt-out ("this skill is deliberately not
        # resumable, because ..."). Only a concrete `.resume/` persistence path is
        # evidence of actual wiring, so that is what the reverse check keys on.
        # An explicit `resumable: false` is a *declared* opt-out, which
        # skill-management §Resumable runs covers with its own SHOULD NOT for
        # one-shot skills. Only silence — no key at all — is ambiguous enough to
        # flag, otherwise an opt-out whose rationale mentions the `.resume/` path
        # it deliberately avoids would raise an unsuppressable Critical.
        if declared == "false":
            return findings
        if ".resume/" in body:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    f"{kind}-management.resumable-flag-missing",
                    "body wires resume (references a `.resume/` persistence path) but "
                    f"frontmatter omits `resumable: true` ({kind}-management "
                    "\u00a7Resumable runs; spec/claude/resumable-work/)",
                )
            )
        return findings

    expected_path = f".resume/{name}/" if name else ".resume/"
    if expected_path not in body and ".resume/" not in body:
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.resumable-no-persistence",
                f"frontmatter declares `resumable: true` but the body never references "
                f"`{expected_path}` per spec/claude/resumable-work/ §Persistence location",
            )
        )

    if "resume" not in (description or "").lower():
        findings.append(
            Finding(
                "Critical",
                target,
                f"{kind}-management.resumable-description-silent",
                "`resumable: true` requires a resume clause in `description` "
                "(spec/claude/resumable-work/ §Scope of applicability)",
            )
        )

    if not re.search(r"start-new|discard|resume detection|on re-invocation", body, re.I):
        findings.append(
            Finding(
                "Warning",
                target,
                f"{kind}-management.resumable-no-detection",
                "`resumable: true` body has no resume-detection step "
                "(expected `resume / start-new / discard` prompt on re-invocation)",
            )
        )
    return findings


def check_frontmatter_yaml(text: str, target: str, kind: str) -> list[Finding]:
    """Parse the frontmatter block with a standard YAML parser.

    `parse_frontmatter` above is deliberately lenient (regex, tolerant of `: `
    inside unquoted scalars) so the other checks always get their values. But the
    Claude Code runtime loader (js-yaml) and every spec-mandated tool
    (`skill-agent-catalog/en.md:127` — the catalog generator MUST use a standard
    YAML parser) apply *strict* YAML: an unquoted `description:` whose value
    embeds `: ` (a colon-space, e.g. `Read-only: reports…` or `` `status: planned` ``)
    is a mapping-indicator and makes the whole block unparseable. Such a skill may
    silently fail to load in a consumer. This check is the regression guard for
    that class: strict parse failure = Critical.
    """
    if yaml is None or not text.startswith("---"):
        return []
    parts = text.split("---", 2)
    if len(parts) < 3:
        return []
    try:
        yaml.safe_load(parts[1])
    except yaml.YAMLError as exc:  # noqa: BLE001 - any YAML error is a hard fail
        detail = str(getattr(exc, "problem", None) or exc).strip().splitlines()[0]
        return [
            Finding(
                "Critical",
                target,
                f"{kind}-management.frontmatter-yaml-invalid",
                f"frontmatter is not valid YAML ({detail}); a standard parser rejects it "
                f"— quote any scalar value that embeds `: ` (colon-space)",
            )
        ]
    return []


# Body-size hard cap per skill-management/en.md §96,138: SKILL.md body ≤ 5,000
# tokens (AND ≤ 500 lines). Token count is estimated with the spec's 4-char/token
# heuristic. The ≥5,000 band names a MUST violation and is emitted at Critical:
# the T2 backlog of pre-existing over-cap skills (tracked in the 2026-07-01
# skills/agents sweep) has been split into references/, so the cap is now
# enforcing — a SKILL.md body crossing 5,000 est. tokens fails CI. The 4,500–4,999
# band stays a Warning (advisory headroom before the hard cap).
BODY_TOKEN_WARN = 4500
BODY_TOKEN_CAP = 5000
BODY_TOKEN_CAP_SEVERITY = "Critical"


def check_body_token_estimate(body: str, target: str, kind: str) -> list[Finding]:
    """Estimate the SKILL.md body token count and flag the 5,000-token hard cap.

    Content beyond ~5,000 tokens is silently truncated on re-attach after
    compaction — typically the Hard rules / Gotchas at the end. The estimate uses
    the spec's 4-char/token heuristic; it is intentionally approximate, so the
    4,500-token Warning band gives headroom before the enforcing 5,000-token
    Critical cap (BODY_TOKEN_CAP_SEVERITY).
    """
    est = len(body) // 4
    if est >= BODY_TOKEN_CAP:
        return [
            Finding(
                BODY_TOKEN_CAP_SEVERITY,
                target,
                f"{kind}-management.body-token-cap",
                f"body ~{est} tokens (est., 4-char heuristic) exceeds the 5,000-token "
                f"hard cap; split detail into references/ (skill-management §Body size)",
            )
        ]
    if est >= BODY_TOKEN_WARN:
        return [
            Finding(
                "Warning",
                target,
                f"{kind}-management.body-token-approaching",
                f"body ~{est} tokens (est., 4-char heuristic) is approaching the "
                f"5,000-token hard cap; consider moving detail into references/",
            )
        ]
    return []


# Use-case-metadata field limits enforced by the catalog generator
# (scripts/docs/gen_catalog.py). gen_catalog aborts `mkdocs build` (the `docs`
# and `links` CI jobs) when a field crosses these, so mirroring them here catches
# the violation in the fast local validator / pre-commit rather than only in the
# docs build. Kept in sync with gen_catalog's SUMMARY_MAX_LEN / USE_WHEN_* /
# DONT_USE_WHEN_* / SEE_ALSO_MAX_ENTRIES / EXAMPLES_* constants.
SUMMARY_MAX_LEN = 200
USE_WHEN_MAX_LEN = 120
USE_WHEN_MAX_ENTRIES = 6
DONT_USE_WHEN_SITUATION_MAX_LEN = 120
DONT_USE_WHEN_MAX_ENTRIES = 6
SEE_ALSO_MAX_ENTRIES = 8
EXAMPLES_MAX_ENTRIES = 4
EXAMPLES_FIELD_MAX_LEN = 200


def check_use_case_field_lengths(text: str, target: str, kind: str) -> list[Finding]:
    """Mirror the catalog generator's use-case-metadata field caps.

    Because the frontmatter is guaranteed valid YAML by `check_frontmatter_yaml`,
    it can be `safe_load`ed and inspected structurally. Each cap here matches a
    `gen_catalog.py` limit whose violation aborts `mkdocs build` (fatal in CI);
    emitting Critical keeps the local signal aligned with that hard failure.
    """
    if yaml is None or not text.startswith("---"):
        return []
    parts = text.split("---", 2)
    if len(parts) < 3:
        return []
    try:
        data = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return []  # already reported by check_frontmatter_yaml
    if not isinstance(data, dict):
        return []
    rule = f"{kind}-management.frontmatter-use-case-field"
    findings: list[Finding] = []

    # gen_catalog measures the *stripped* value (raw.strip()); mirror that so a
    # value that is within the cap after stripping trailing whitespace is not a
    # local-only false positive.
    for key, value in data.items():
        if (
            (key == "summary" or key.startswith("summary_"))
            and isinstance(value, str)
            and len(value.strip()) > SUMMARY_MAX_LEN
        ):
            findings.append(
                Finding(
                    "Critical",
                    target,
                    rule,
                    f"`{key}` is {len(value.strip())} characters; catalog limit is {SUMMARY_MAX_LEN}",
                )
            )

    uw = data.get("use_when")
    if isinstance(uw, list):
        if len(uw) > USE_WHEN_MAX_ENTRIES:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    rule,
                    f"`use_when` has {len(uw)} entries; catalog limit is {USE_WHEN_MAX_ENTRIES}",
                )
            )
        for i, entry in enumerate(uw):
            if isinstance(entry, str) and len(entry.strip()) > USE_WHEN_MAX_LEN:
                findings.append(
                    Finding(
                        "Critical",
                        target,
                        rule,
                        f"`use_when[{i}]` is {len(entry.strip())} characters; catalog limit is {USE_WHEN_MAX_LEN}",
                    )
                )

    dw = data.get("dont_use_when")
    if isinstance(dw, list):
        if len(dw) > DONT_USE_WHEN_MAX_ENTRIES:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    rule,
                    f"`dont_use_when` has {len(dw)} entries; catalog limit is {DONT_USE_WHEN_MAX_ENTRIES}",
                )
            )
        for i, entry in enumerate(dw):
            situation = entry.get("situation") if isinstance(entry, dict) else None
            if isinstance(situation, str) and len(situation.strip()) > DONT_USE_WHEN_SITUATION_MAX_LEN:
                findings.append(
                    Finding(
                        "Critical",
                        target,
                        rule,
                        f"`dont_use_when[{i}].situation` is {len(situation.strip())} characters; catalog limit is {DONT_USE_WHEN_SITUATION_MAX_LEN}",
                    )
                )

    sa = data.get("see_also")
    if isinstance(sa, list) and len(sa) > SEE_ALSO_MAX_ENTRIES:
        findings.append(
            Finding(
                "Critical", target, rule, f"`see_also` has {len(sa)} entries; catalog limit is {SEE_ALSO_MAX_ENTRIES}"
            )
        )

    ex = data.get("examples")
    if isinstance(ex, list):
        if len(ex) > EXAMPLES_MAX_ENTRIES:
            findings.append(
                Finding(
                    "Critical",
                    target,
                    rule,
                    f"`examples` has {len(ex)} entries; catalog limit is {EXAMPLES_MAX_ENTRIES}",
                )
            )
        for i, entry in enumerate(ex):
            if isinstance(entry, dict):
                for fk, fv in entry.items():
                    if isinstance(fv, str) and len(fv.strip()) > EXAMPLES_FIELD_MAX_LEN:
                        findings.append(
                            Finding(
                                "Critical",
                                target,
                                rule,
                                f"`examples[{i}].{fk}` is {len(fv.strip())} characters; catalog limit is {EXAMPLES_FIELD_MAX_LEN}",
                            )
                        )

    return findings


# --- 2026-07 audit guards (WP-B6) -----------------------------------------

RATIONALE_HEADINGS = {
    "skill": "## Why this is a skill, not an agent",
    "agent": "## Why this is an agent, not a skill",
}
# Sanctioned nominal description leads that are third-person without a verb.
NOMINAL_LEAD_PREFIXES = (
    "Read-only",
    "Top-level",
    "Whole-picture",
    "Bilingual",
    # role-noun / participle leads that are third-person without an -s verb
    "Senior",
    "Given",
)
DESCRIPTION_HEADROOM_CHARS = 975  # 95% of the 1024 platform cap


# research-plan-implement §"Binding on skill and agent authoring" binds every
# write-bearing skill to three statements in its own body: the spec citation, the
# tier (or tier range) it targets, and the point at which it crosses the write gate.
#
# All 65 skills predate the spec (#553, 2026-08-21), so enforcing the citation as a
# Critical would fail CI on the entire backlog at once — precisely what
# test-tier-static-analysis §"Severity gating and the baseline-and-ratchet model"
# forbids. The ratchet is adoption-keyed instead of a frozen file list:
#
#   citation absent            -> counted into ONE aggregate Info finding
#   citation present, tier or
#   write gate missing         -> Critical, per skill (the ratchet)
#
# The baseline is aggregated rather than reported per skill on purpose. Emitting
# 65 individual warnings would raise this report from 11 warnings to 76 and bury
# the actionable ones — the alert-fatigue cost the same spec section names as a
# reason a tier "loses trust". One line states the size of the backlog; the
# ratchet does the enforcing.
RPI_SPEC = "spec/claude/research-plan-implement"
RPI_ADOPTED_SEVERITY = "Critical"
# Collected across the run by check_rpi_binding, drained by check_rpi_backlog.
RPI_UNADOPTED: list[str] = []

# A tier statement names one of the four tiers, or a range across them.
_RPI_TIER = re.compile(r"\bTier\s*[0-3]\b")
# The write gate is named as such; the spec fixes the term, so the check keys on it.
_RPI_GATE = re.compile(r"\bwrite gate\b", re.I)


def check_rpi_binding(body: str, target: str, kind: str) -> list[Finding]:
    """Check the research-plan-implement binding statements in a skill body.

    Mechanical half only. Whether the declared tier *fits* the work, and whether
    the write gate is named at the *right* point, need judgement and stay with
    `skill-review` per `spec/claude/skill-review/` §"Checks derived from
    research-plan-implement".
    """
    outside_fences = re.sub(r"^```.*?^```", "", body, flags=re.M | re.S)
    if RPI_SPEC not in outside_fences:
        RPI_UNADOPTED.append(target)
        return []
    findings = []
    if not _RPI_TIER.search(outside_fences):
        findings.append(
            Finding(
                RPI_ADOPTED_SEVERITY,
                target,
                f"{kind}-management.rpi-tier-missing",
                f'body cites `{RPI_SPEC}/` but names no tier; §"Phase depth scales with '
                f'blast radius" requires the targeted tier or tier range to be stated '
                f"(`Tier 0`..`Tier 3`)",
            )
        )
    if not _RPI_GATE.search(outside_fences):
        findings.append(
            Finding(
                RPI_ADOPTED_SEVERITY,
                target,
                f"{kind}-management.rpi-write-gate-missing",
                f"body cites `{RPI_SPEC}/` but never names its **write gate**; "
                f'§"Binding on skill and agent authoring" requires the point at which '
                f"the {kind} first writes tracked state to be identified",
            )
        )
    return findings


def check_rpi_backlog(total_skills: int) -> list[Finding]:
    """Report the un-adopted backlog once, as a single corpus-level finding."""
    if not RPI_UNADOPTED:
        return []
    return [
        Finding(
            "Info",
            "skills/",
            "skill-management.rpi-adoption-backlog",
            f"{len(RPI_UNADOPTED)} of {total_skills} skills cite no `{RPI_SPEC}/` and "
            f"state neither a tier nor a write gate. The corpus predates the spec, so "
            f"this is the grandfathered baseline, reported once rather than per skill; "
            f"adopting the citation in a skill promotes its tier and write-gate rules "
            f"to Critical for that skill. The count is over all skills, not only "
            f"write-bearing ones: the binding rule scopes to a skill that writes "
            f"tracked state, and that property isn't reliably decidable from the body "
            f"(a read-only skill such as `quality-gate` writes nothing, and a review "
            f"skill writes only its findings artifact, which the spec places on the "
            f"read-only side of the boundary). The over-count is deliberate and costs "
            f"nothing: an un-adopted skill produces no per-file finding either way",
        )
    ]


def check_operations_heading(body: str, target: str, kind: str) -> list[Finding]:
    """Enforce the plural `## Operations` heading for the operations block.

    skill-management \u00a7Operations vocabulary: "MUST use `## Operations` (plural)
    as the heading for the operations block; singular `## Operation` is
    non-conformant". Sub-operations belong one level down as `### N. <verb>`.
    Purely mechanical, and previously unchecked: the 2026-08-22 sweep found two
    skills shipping the singular form with CI green.
    """
    outside_fences = re.sub(r"^```.*?^```", "", body, flags=re.M | re.S)
    bad = re.findall(r"^## Operation(?!s)\b.*$", outside_fences, re.M)
    if not bad:
        return []
    return [
        Finding(
            "Critical",
            target,
            f"{kind}-management.operations-heading-singular",
            f"operations block uses the singular `## Operation` heading "
            f"({len(bad)} occurrence(s), first: {bad[0].strip()[:60]!r}); "
            f"skill-management \u00a7Operations vocabulary requires `## Operations` "
            f"with sub-operations as `### N. <verb>`",
        )
    ]


def check_rationale_heading(body: str, target: str, kind: str) -> list[Finding]:
    """Exact-wording rationale heading per `skill-vs-agent` §Rationale section heading.

    The heading is a MUST with fixed wording because grep-based portfolio
    audits key on the exact string; variants defeat them silently.
    """
    heading = RATIONALE_HEADINGS[kind]
    if re.search(rf"^{re.escape(heading)}\s*$", body, re.MULTILINE):
        return []
    return [
        Finding(
            "Critical",
            target,
            f"{kind}-management.rationale-heading-missing",
            f"body lacks the exact rationale heading `{heading}` (skill-vs-agent §Rationale section heading)",
        )
    ]


def check_description_lead_voice(desc: str | None, target: str, kind: str) -> list[Finding]:
    """Heuristic third-person lead-verb check (imperative-description detector).

    The pronoun gate misses imperative leads ("Audit the..." instead of
    "Audits the..."). Heuristic: the first word of the description should be
    a third-person-singular verb (ends in `s`) or a sanctioned nominal lead.
    Warning severity: a heuristic, not a platform rule.
    """
    if not desc:
        return []
    first = desc.split(" ", 1)[0].strip('"')
    if not first or not first[0].isupper():
        return []
    if first.startswith(NOMINAL_LEAD_PREFIXES):
        return []
    if not first.isalpha() or first.endswith("s"):
        return []
    # Adverb-led third person ("Visually reviews ..."): pass when the second
    # word carries the -s verb instead.
    rest = desc.split(" ", 2)
    if len(rest) > 1 and rest[1].strip('"').endswith("s"):
        return []
    return [
        Finding(
            "Warning",
            target,
            f"{kind}-management.frontmatter-description-lead-voice",
            f"`description` opens with `{first}` — reads as imperative; use the "
            f"third-person form (`{first}s ...`) or a sanctioned nominal lead",
        )
    ]


def check_description_headroom(desc: str | None, target: str, kind: str) -> list[Finding]:
    """Early-warning headroom hint below the hard 1024 cap (R-9 guardrail)."""
    if not desc or len(desc) > 1024 or len(desc) < DESCRIPTION_HEADROOM_CHARS:
        return []
    return [
        Finding(
            "Info",
            target,
            f"{kind}-management.frontmatter-description-headroom",
            f"`description` length {len(desc)} is within 5% of the 1024 cap; "
            "trim on the next edit before an addition breaks the MUST",
        )
    ]


def _tools_list(tools) -> list[str]:
    if tools is None:
        return []
    if isinstance(tools, list):
        return [_unquote(str(t)) for t in tools]
    return _split_tool_names(str(tools))


def check_bash_justification(tools, desc: str | None, body: str, target: str) -> list[Finding]:
    """Agents holding `Bash` carry a greppable justification heading.

    Read-only-shaped agents (description leads with "Read-only" or names a
    read-only responsibility) require `## Read-only Bash justification`
    (agent-management §Tool access narrow exception — a MUST, so Critical).
    Write-capable agents document shell usage under the neutral
    `## Bash justification` (a convention, so Warning when absent).
    """
    if "Bash" not in _tools_list(tools):
        return []
    has_ro = bool(re.search(r"^## Read-only Bash justification\s*$", body, re.MULTILINE))
    has_neutral = bool(re.search(r"^## Bash justification\s*$", body, re.MULTILINE))
    if has_ro or has_neutral:
        return []
    read_only_shaped = bool(re.search(r"\bread-only\b", (desc or ""), re.IGNORECASE))
    if read_only_shaped:
        return [
            Finding(
                "Critical",
                target,
                "agent-management.bash-justification-missing",
                "read-only agent declares `Bash` without a `## Read-only Bash "
                "justification` section (agent-management §Tool access)",
            )
        ]
    return [
        Finding(
            "Warning",
            target,
            "agent-management.bash-justification-missing",
            "write-capable agent declares `Bash` without a `## Bash justification` "
            "section naming its command envelope (agent-management §Tool access)",
        )
    ]


# Tool-enforced read-only claims (#758, defect-class-guards G1/G3/G6).
#
# Predicate: an agent whose body claims that its tool set or the harness
# *enforces* read-only behaviour, while its `tools` frontmatter grants a
# write-capable tool. Write-capable = `Edit`, `Write`, `NotebookEdit`, `Bash`
# (a shell can write any file), or an MCP tool whose final name segment isn't
# a read verb (`get_*`, `list_*`, `search_*`, `*_read`); a missing `tools`
# field inherits every tool and counts as write-capable. Claim vocabulary is a
# fixed phrase list, not a negation-aware regex: "harness level"/"harness-level",
# "the harness enforces", "enforced by/at the harness", "tool-set
# construction", "read-only surface ... enforces", and "absence of ...
# enforces". Selector: every agent `check_agent` sees, plugin and consumer
# trees alike — no per-file opt-in. Fenced code blocks are ignored.
WRITE_CAPABLE_TOOLS = frozenset({"Edit", "Write", "NotebookEdit", "Bash"})
_MCP_READ_SEGMENT = re.compile(r"^(?:get|list|search)_|_read$|^read$")
_TOOL_ENFORCEMENT_CLAIM = re.compile(
    r"\bharness[- ]level\b"
    r"|\bthe harness enforces\b"
    r"|\benforced (?:by|at) the harness\b"
    r"|\btool-set construction\b"
    r"|\bread-only surface\b[^.\n]{0,120}\benforces?\b"
    r"|\babsence of\b[^.\n]{0,120}\benforces?\b",
    re.IGNORECASE,
)


def _write_capable(tool: str) -> bool:
    if tool in WRITE_CAPABLE_TOOLS:
        return True
    if tool.startswith("mcp__"):
        return not _MCP_READ_SEGMENT.search(tool.rsplit("__", 1)[-1])
    return False


def check_tool_enforcement_claim(tools, body: str, target: str, line_offset: int = 0) -> list[Finding]:
    """Flag a tool-enforced read-only claim the declared tool set can't keep.

    See the predicate in the comment block above. One finding per agent,
    citing the first claiming line (`line_offset` maps a body line to its
    file line); Critical, because the claim misstates the agent's safety
    boundary (agent-management §Tool access).
    """
    if tools is None:  # no `tools` field: the agent inherits every tool, writers included
        writers = ["all tools (no `tools` field)"]
    else:
        writers = [t for t in _tools_list(tools) if _write_capable(t)]
    if not writers:
        return []
    for lineno, line in enumerate(_CODE_FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), body).splitlines(), 1):
        m = _TOOL_ENFORCEMENT_CLAIM.search(line)
        if m:
            return [
                Finding(
                    "Critical",
                    target,
                    "agent-management.tool-enforcement-claim",
                    f'line {lineno + line_offset} claims tool-enforced read-only ("{m.group(0)}") '
                    f"but `tools` grants write-capable {', '.join(writers)}; say what the "
                    "tool set enforces and that the rest holds by instruction "
                    "(agent-management §Tool access)",
                )
            ]
    return []


_BACKTICKED = re.compile(r"`([a-z0-9][a-z0-9-]*)`")
_AGENT_TOOLS_CACHE: dict[Path, dict[str, object]] = {}


def _agent_tools_in(agents_dir: Path) -> dict[str, object]:
    """Map agent name -> parsed `tools` (None = field absent) for one agents/ dir."""
    key = agents_dir.resolve()
    if key not in _AGENT_TOOLS_CACHE:
        index: dict[str, object] = {}
        for f in sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []:
            text, _ = _read_utf8(f, "agent")  # check_agent reports the file itself
            # Undecodable: record `tools` as absent, which counts as unbacked (fail closed).
            fm = (parse_frontmatter(text) or {}) if text is not None else {}
            index[f.stem] = fm.get("tools")
        _AGENT_TOOLS_CACHE[key] = index
    return _AGENT_TOOLS_CACHE[key]


def check_skill_tool_enforcement_claim(
    body: str, target: str, agent_tools: dict[str, object], line_offset: int = 0
) -> list[Finding]:
    """Skill-side twin of `check_tool_enforcement_claim` (#758).

    A skill declares no tools, so a harness/tool-set enforcement claim in its
    body can only be about a dispatched agent. Predicate: a body line (outside
    fences) matches `_TOOL_ENFORCEMENT_CLAIM` and either names no known agent
    in backticks, or names one whose `tools` is write-capable or absent.
    `agent_tools` holds every agent in scope (see `check_skill`).
    """
    clean = _CODE_FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), body)
    for lineno, line in enumerate(clean.splitlines(), 1):
        m = _TOOL_ENFORCEMENT_CLAIM.search(line)
        if not m:
            continue
        named = [n for n in _BACKTICKED.findall(line) if n in agent_tools]
        unbacked = [
            n for n in named if agent_tools[n] is None or any(_write_capable(t) for t in _tools_list(agent_tools[n]))
        ]
        if named and not unbacked:
            continue
        why = (
            f"agent(s) {', '.join(unbacked)} hold a write-capable tool or no `tools` field"
            if named
            else "it names no agent whose `tools` field could back it"
        )
        return [
            Finding(
                "Critical",
                target,
                "skill-management.tool-enforcement-claim",
                f'line {lineno + line_offset} claims tool-enforced read-only ("{m.group(0)}") but '
                f"{why}; say the bound holds by instruction (agent-management §Tool access)",
            )
        ]
    return []


def check_skill(path: Path) -> list[Finding]:
    rel = _display(path)
    text, unreadable = _read_utf8(path, "skill")
    if text is None:
        return [unreadable]
    fm = parse_frontmatter(text)
    if fm is None:
        return [Finding("Critical", rel, "skill-management.frontmatter-missing", "no YAML frontmatter")]
    expected_name = path.parent.name
    body = _split_body(text)
    findings = []
    findings += check_frontmatter_yaml(text, rel, "skill")
    findings += check_use_case_field_lengths(text, rel, "skill")
    findings += check_body_token_estimate(body, rel, "skill")
    findings += check_name(fm.get("name"), rel, "skill", expected_name, body)
    findings += check_name_form(fm.get("name"), rel, "skill")
    findings += check_description(fm.get("description"), rel, "skill")
    findings += check_tags(fm.get("tags"), rel, "skill")
    findings += check_phase(fm.get("phase"), rel, "skill")
    findings += check_when_to_use(fm.get("description"), fm.get("when_to_use"), rel, "skill")
    findings += check_resumable_wiring(fm.get("resumable"), fm.get("description"), fm.get("name"), body, rel, "skill")
    findings += check_operations_heading(body, rel, "skill")
    findings += check_rpi_binding(body, rel, "skill")
    findings += check_rationale_heading(body, rel, "skill")
    findings += check_description_lead_voice(fm.get("description"), rel, "skill")
    findings += check_description_headroom(fm.get("description"), rel, "skill")
    findings += check_spec_precondition_fallback(body, rel, _in_subdirectory_plugin(path))
    # Agents in scope: the skill's own plugin root plus every in-repo plugin root
    # of the working directory (a skill may dispatch a sibling plugin's agent).
    agent_tools: dict[str, object] = {}
    for agents_dir in [
        Path.cwd() / "agents",
        *sorted(Path.cwd().glob("plugins/*/agents")),
        path.parent.parent.parent / "agents",
    ]:
        agent_tools.update(_agent_tools_in(agents_dir))
    findings += check_skill_tool_enforcement_claim(
        body, rel, agent_tools, line_offset=text[: len(text) - len(body)].count("\n")
    )
    return findings


def _in_subdirectory_plugin(path: Path) -> bool:
    """True for `plugins/<name>/skills/<skill>/SKILL.md`, whose `${CLAUDE_PLUGIN_ROOT}`
    is the subdirectory plugin's root, not the `nolte-shared` root that ships `spec/`."""
    try:
        parts = path.resolve().relative_to(Path.cwd().resolve()).parts
    except ValueError:
        parts = path.parts
    return len(parts) >= 5 and parts[-5] == "plugins"


# A spec path, backticked or bare: groups are the full path, the area, and the slug.
_SPEC_PATH = r"`?(spec/([a-z0-9-]+)/([a-z0-9-]+)/[A-Za-z0-9<>_.-]*)`?"
# The spec is the object of a presence check: a verb right before the path, or a
# presence predicate right after it. A plain "Read `spec/...` for the rules" is a
# citation, not a check, so `read` counts only as "read `spec/...` from <location>".
_PRESENCE_VERB = re.compile(
    r"\b(?:confirm|verify|check|ensure|locate|carries|carry|requires?|if)"
    r"(?:\s+that)?(?:\s+the)?\s+" + _SPEC_PATH + r"|\bread\s+" + _SPEC_PATH + r"\s+from\b",
    re.I,
)
_PRESENCE_PREDICATE = re.compile(
    _SPEC_PATH + r"\s+(?:must exist|exists?|is present|is reachable|resolves?|"
    r"is absent|is missing|is not present|isn't present|doesn't exist|does not exist|"
    r"is not reachable|isn't reachable)\b",
    re.I,
)
# A list item that leads with a spec path checks it when its lead-in paragraph does.
_LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+")
_LEAD_ITEM_PATH = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(?:\*\*)?" + _SPEC_PATH)
_LEAD_IN_PRESENCE = re.compile(r"\b(?:exists?|present|reachable|resolves?)\b", re.I)
# A stop sentence names both a stop and the condition it fires on, so "Stop the server
# afterwards" next to a checked spec isn't one.
_STOP = re.compile(
    r"\b(?:stops?|abort|aborts|halt|halts|refuse to run|refuses to run|"
    r"do not proceed|don't proceed|doesn't proceed|cannot run|can't run)\b",
    re.I,
)
_STOP_CONDITION = re.compile(
    r"\b(?:missing|absent|not present|isn't present|doesn't exist|does not exist|"
    r"unreachable|not reachable|isn't reachable|neither|otherwise|without (?:it|them))\b",
    re.I,
)
_SENTENCE = re.compile(r"(?<=[.;!?])\s+")
_CODE_FENCE = re.compile(r"(?ms)^\s*(```|~~~).*?^\s*\1[^\n]*$")
_PLUGIN_ROOT_SPEC = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/spec/")
# The copy has to be located ("installed", "via the", "in the", "from the" plugin); a bare
# "part of the `nolte-shared` plugin" names the owner, not a fallback.
_SHARED_PLUGIN_COPY = re.compile(r"\b(?:installed|via the|in the|from the)\s+`?nolte-shared`? plugin", re.I)
# The one recorded way to keep a stop without a fallback. No shipped skill uses it since
# #716 gave cookiecutter-template-manage its fallback; the escape hatch stays tested.
_DELIBERATE_NO_FALLBACK = "deliberately has no plugin-copy fallback"
SHIPPED_SPEC = REPO / "spec"


def _units(section: str) -> list[tuple[bool, str]]:
    """Split a section into (is_list_item, text) units: list items with their
    continuation lines, and blank-line-separated paragraphs."""
    units: list[tuple[bool, list[str]]] = []
    for line in section.splitlines():
        if not line.strip():
            if units and not units[-1][0]:
                units.append((False, []))
            continue
        if _LIST_ITEM.match(line):
            units.append((True, [line]))
        elif units and units[-1][1] and (units[-1][0] or not line.lstrip().startswith("#")):
            units[-1][1].append(line)
        else:
            units.append((False, [line]))
    return [(is_item, "\n".join(lines)) for is_item, lines in units if lines]


def _is_stop_sentence(sentence: str) -> bool:
    return bool(_STOP.search(sentence) and _STOP_CONDITION.search(sentence))


def _checked_shipped_specs(section: str) -> tuple[set[str], bool]:
    """The shipped specs a section presence-checks, and whether a stop binds to them."""
    shipped: set[str] = set()
    stops = False
    lead_in = ""
    for is_item, unit in _units(section):
        paths = [m for rx in (_PRESENCE_VERB, _PRESENCE_PREDICATE) for m in rx.finditer(unit)]
        found = set()
        for m in paths:
            for i in range(1, len(m.groups()) + 1, 3):
                if m.group(i) and (SHIPPED_SPEC / m.group(i + 1) / m.group(i + 2)).is_dir():
                    found.add(m.group(i).rstrip("."))
        lead = _LEAD_ITEM_PATH.match(unit) if is_item else None
        if lead and _LEAD_IN_PRESENCE.search(lead_in) and (SHIPPED_SPEC / lead.group(2) / lead.group(3)).is_dir():
            found.add(lead.group(1).rstrip("."))
        if not is_item:
            lead_in = unit
        stop_here = any(_is_stop_sentence(s) for s in _SENTENCE.split(unit))
        if found:
            shipped |= found
            stops = stops or stop_here
        elif stop_here and not is_item and not re.search(r"spec/[a-z0-9-]+/", unit):
            # "If any is missing, stop." after the checked list binds to it.
            stops = stops or bool(shipped)
    return shipped, stops


def check_spec_precondition_fallback(body: str, target: str, subdirectory_plugin: bool) -> list[Finding]:
    """A skill that stops on a missing shipped spec names the plugin copy it falls back to.

    Guard origin (spec/project/defect-class-guards/ G1/G3): #690/#691. A consuming
    project rarely carries `spec/`, so a precondition that stops when the project lacks a
    spec the `nolte-shared` plugin ships blocks the skill everywhere but this hub. Scope:
    each `#`/`##` section (deeper headings fold into their parent; code fences are
    dropped) that presence-checks a shipped spec and binds a stop sentence to it must
    locate the installed `nolte-shared` copy. In a subdirectory plugin the
    `${CLAUDE_PLUGIN_ROOT}/spec/` form can't resolve (that plugin carries no `spec/`), so
    only the installed-plugin form counts there, and the unresolvable path is refused.
    Known gap: one fallback in a section covers every spec that section checks. Agents
    are out of scope; `check_spec_fallback` reports them as a backlog.
    """
    findings: list[Finding] = []
    if subdirectory_plugin and _PLUGIN_ROOT_SPEC.search(body):
        findings.append(
            Finding(
                "Critical",
                target,
                "skill-management.spec-fallback-unresolvable",
                "`${CLAUDE_PLUGIN_ROOT}/spec/` doesn't resolve in a subdirectory plugin, which "
                "carries no `spec/`; read the spec from the installed `nolte-shared` plugin instead",
            )
        )
    for section in re.split(r"(?m)^#{1,2} ", _CODE_FENCE.sub("", body)):
        if _DELIBERATE_NO_FALLBACK in section:
            continue
        shipped, stops = _checked_shipped_specs(section)
        if not (shipped and stops):
            continue
        has_fallback = _SHARED_PLUGIN_COPY.search(section) or (
            not subdirectory_plugin and _PLUGIN_ROOT_SPEC.search(section)
        )
        if not has_fallback:
            heading = section.splitlines()[0].strip() if section.strip() else "(preamble)"
            findings.append(
                Finding(
                    "Critical",
                    target,
                    "skill-management.spec-precondition-no-fallback",
                    f"section `{heading}` stops when the project lacks {', '.join(sorted(shipped))} "
                    f"but names no plugin copy; read the spec from "
                    + (
                        "the installed `nolte-shared` plugin"
                        if subdirectory_plugin
                        else "`${CLAUDE_PLUGIN_ROOT}/spec/...` (the installed `nolte-shared` plugin)"
                    )
                    + f" before stopping, or state that the skill {_DELIBERATE_NO_FALLBACK}",
                )
            )
    return findings


# Collected per agent by check_spec_fallback, drained by check_spec_fallback_backlog.
SPEC_FALLBACK_UNSTATED: list[str] = []
AGENTS_CHECKED: list[str] = []
_SPEC_INPUT = re.compile(r"`?spec/[a-z0-9-]+/[a-z0-9-]+/")
# Only a statement about the absent spec counts; a stray "absent" or "fallback" elsewhere
# in the body doesn't (review of #610).
_SPEC_FALLBACK = re.compile(
    r"(spec tree is absent|spec tree isn't reachable|spec isn't present|spec is absent|"
    r"installed `nolte-shared`|stop and report the missing spec)",
    re.I,
)


def check_spec_fallback(body: str, target: str) -> list[Finding]:
    """agent-management §Runtime location: an agent reading spec paths states its fallback.

    Guard origin (spec/project/defect-class-guards/ G5): #592. Most agents predate
    the rule, so the unstated ones are reported once as a backlog, like the
    research-plan-implement adoption, rather than one finding per file.
    """
    AGENTS_CHECKED.append(target)
    if _SPEC_INPUT.search(body) and not _SPEC_FALLBACK.search(body):
        SPEC_FALLBACK_UNSTATED.append(target)
    return []


def check_spec_fallback_backlog() -> list[Finding]:
    if not SPEC_FALLBACK_UNSTATED:
        return []
    return [
        Finding(
            "Info",
            "agents/",
            "agent-management.spec-fallback-backlog",
            f"{len(SPEC_FALLBACK_UNSTATED)} of {len(AGENTS_CHECKED)} agents name `spec/<topic>/<slug>/` "
            f"files as input without stating what they do when the spec is absent in a consuming "
            f"project; per agent-management §Runtime location (consuming project) each should read the "
            f"installed `nolte-shared` spec tree, apply an inlined baseline, or stop and report. Reported "
            f"once as the grandfathered baseline",
        )
    ]


def check_agent(path: Path) -> list[Finding]:
    rel = _display(path)
    text, unreadable = _read_utf8(path, "agent")
    if text is None:
        return [unreadable]
    fm = parse_frontmatter(text)
    if fm is None:
        return [Finding("Critical", rel, "agent-management.frontmatter-missing", "no YAML frontmatter")]
    expected_name = path.stem
    body = _split_body(text)
    findings = []
    findings += check_frontmatter_yaml(text, rel, "agent")
    findings += check_use_case_field_lengths(text, rel, "agent")
    findings += check_name(fm.get("name"), rel, "agent", expected_name, body)
    findings += check_name_form(fm.get("name"), rel, "agent")
    findings += check_description(fm.get("description"), rel, "agent")
    findings += check_tags(fm.get("tags"), rel, "agent")
    findings += check_distribution(fm.get("distribution"), rel)
    findings += check_phase(fm.get("phase"), rel, "agent")
    findings += check_resumable_wiring(fm.get("resumable"), fm.get("description"), fm.get("name"), body, rel, "agent")
    findings += check_rationale_heading(body, rel, "agent")
    findings += check_spec_fallback(body, rel)
    findings += check_description_lead_voice(fm.get("description"), rel, "agent")
    findings += check_description_headroom(fm.get("description"), rel, "agent")
    findings += check_bash_justification(fm.get("tools"), fm.get("description"), body, rel)
    findings += check_tool_enforcement_claim(
        fm.get("tools"), body, rel, line_offset=text[: len(text) - len(body)].count("\n")
    )
    return findings


def check_agent_tree(agents_dir: Path) -> list[Finding]:
    """Flag any markdown nested under `agents/<name>/`.

    Per `spec/claude/agent-management/` §Structure an agent is exactly one
    top-level file `agents/<name>.md`. Claude Code's default agent discovery
    scans `agents/` *recursively*, so a companion markdown file in a sibling
    folder is registered as a phantom, scope-prefixed agent (`<name>:<file>`)
    that — lacking frontmatter — inherits the full tool surface with no `tools`
    restriction. Supporting assets that cannot be inlined live outside the
    `agents/` tree (for example `agent-assets/<name>/`).
    """
    findings: list[Finding] = []
    for md in sorted(agents_dir.rglob("*.md")):
        if md.parent == agents_dir:
            continue  # top-level agent file — the only legitimate shape
        rel = _display(md)
        findings.append(
            Finding(
                "Critical",
                rel,
                "agent-management.nested-companion-markdown",
                "markdown nested under agents/ is registered as a phantom all-tools "
                "agent by recursive discovery; inline it into the agent body or move "
                "it outside the agents/ tree (agent-management §Structure)",
            )
        )
    return findings


# Per-plugin agent-description routing-budget guardrail (R-9 / sprint 0005).
# Claude Code loads every agent `description` into its ~15k-token agent-routing
# budget on every turn, and a consumer installing these plugins inherits that
# weight. This gate freezes the F-7 post-remediation baseline per plugin so the
# aggregate cannot silently creep back toward the ceiling. Metric: the 4-char/
# token estimate (len(concat) // 4) over the concatenated `description` of every
# agent under a plugin's agents/ root — the single method fixed in F-5 and reused
# by check_body_token_estimate. Baseline chars are recorded in
# the F-7 remediation record (git history; re-baselined per PR #438); raising
# one requires re-measuring and updating both places with a recorded rationale.
AGENT_DESC_BUDGET_HEADROOM = 0.15  # +15% slack for legitimately-added agents
# key = agents/ dir relative to REPO ; value = post-remediation baseline chars (F-7)
AGENT_DESC_BASELINE_CHARS = {
    "agents": 9413,  # nolte-shared (18 agents; re-baselined 2026-08-28 downward when the planning surface — sprint-readiness-reviewer, roadmap-coherence-reviewer, feature-consistency-reviewer — was carved out to nolte-planning. A carve-out must lower the ceiling it vacates, or the freed weight silently becomes headroom for regression.)
    "plugins/nolte-planning/agents": 1508,  # nolte-planning (3 agents; baseline captured at carve-out 2026-08-28)
    "plugins/nolte-claude-dev/agents": 386,  # nolte-claude-dev (1 agent: claude-plugin-developer)
    "plugins/nolte-engineering/agents": 21869,  # nolte-engineering (37 agents; re-baselined 2026-08-01: error-tracking-audit-scanner added, #516 — the 2026-07-24 baseline of 30 agents had 159 chars of headroom left, so a deliberate new capability tripped a gate meant to catch regression, not growth; platform-wide agent-description weight across all four plugins is ~8.6k est. tokens against the ~15k routing budget)
    "plugins/nolte-media/agents": 1108,  # nolte-media (2 agents)
    "plugins/nolte-linux/agents": 1188,  # nolte-linux (2 agents: linux-image-scanner, linux-image-developer; baseline captured at carve-out 2026-11-14)
}


def check_agent_description_budget(agents_dir: Path) -> list[Finding]:
    """Fail when a plugin's aggregate agent-`description` weight exceeds its
    frozen R-9 ceiling (baseline + headroom). Reuses the 4-char/token estimate.

    A plugin without a recorded baseline is not gated (returns no findings), so a
    newly-added plugin doesn't fail closed before its baseline is captured. An
    agents/ tree outside this repository is never gated: the baselines describe
    this repository's plugins, and a consuming repository's own `agents/` must not
    be measured against the `nolte-shared` ceiling that shares its key.
    """
    try:
        key = agents_dir.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return []
    baseline = AGENT_DESC_BASELINE_CHARS.get(key)
    if baseline is None:
        return []
    findings: list[Finding] = []
    descriptions: list[str] = []
    for md in sorted(agents_dir.glob("*.md")):
        text, unreadable = _read_utf8(md, "agent")
        if text is None:
            # Reported here as well as by check_agent: this check must not pass on
            # an unmeasured file even where check_agent didn't run over the tree.
            findings.append(unreadable)
            continue
        descriptions.append((parse_frontmatter(text) or {}).get("description") or "")
    concat = "".join(descriptions)
    ceiling = int(baseline * (1 + AGENT_DESC_BUDGET_HEADROOM))
    if len(concat) > ceiling:
        findings.append(
            Finding(
                "Critical",
                key,
                "agent-management.description-budget-regression",
                f"aggregate agent `description` weight {len(concat)} chars "
                f"(~{len(concat) // 4} est. tokens) exceeds the frozen R-9 ceiling "
                f"{ceiling} chars (~{ceiling // 4} tokens = baseline {baseline} + "
                f"{int(AGENT_DESC_BUDGET_HEADROOM * 100)}% headroom); trim descriptions "
                f"to agent-management §Description contract, or raise the baseline in "
                f"AGENT_DESC_BASELINE_CHARS and the post-remediation-baseline artefact "
                f"with a recorded rationale",
            )
        )
    return findings


def discover_default_targets() -> list[str]:
    """Default scan scope: the root plugin's skills/ + agents/, plus every
    in-repo plugin under plugins/<name>/ that ships a skills/ or agents/ tree.
    Keeps `task test` and CI (which call this script with no arguments) covering
    every plugin in a multi-plugin repo without per-plugin wiring. Discovery runs
    in the current working directory, where the targets are resolved; only roots
    that exist there are returned, so a consumer shipping just one of them is
    scanned rather than rejected as a missing path."""
    cwd = Path.cwd()
    targets = [f"{sub}/" for sub in ("skills", "agents") if (cwd / sub).is_dir()]
    plugins_dir = cwd / "plugins"
    if plugins_dir.is_dir():
        for plugin in sorted(plugins_dir.iterdir()):
            if not plugin.is_dir():
                continue
            for sub in ("skills", "agents"):
                if (plugin / sub).is_dir():
                    targets.append(f"plugins/{plugin.name}/{sub}/")
    return targets


def _rel_parts(p: Path, root: Path, target: str) -> tuple[str, ...]:
    """Path segments of a target below the working directory; for a target
    outside it, the segments of the target string as given."""
    try:
        return p.relative_to(root).parts
    except ValueError:
        return Path(target).parts


def _enclosing_agents_dir(p: Path, rel_parts: tuple[str, ...]) -> Path | None:
    """The nearest `agents/` directory holding file target `p`, searched only
    within its working-directory-relative segments; None outside any."""
    for depth in range(len(rel_parts) - 2, -1, -1):
        if rel_parts[depth] == "agents":
            return p.parents[len(rel_parts) - 2 - depth]
    return None


def main() -> int:
    if sys.argv[1:] == ["--version"]:
        print(f"validate_skills.py {VALIDATOR_VERSION}")
        return 0
    targets = sys.argv[1:] or discover_default_targets()
    root = Path.cwd()
    if not targets:
        # Nothing passed and nothing discovered: a green run here would check
        # zero artifacts, so it is a usage error like an unknown path.
        print(
            f"ERROR: no targets given and none discovered in {root} "
            f"(looked for skills/, agents/, plugins/<name>/skills/, "
            f"plugins/<name>/agents/)",
            file=sys.stderr,
        )
        return 2
    paths: list[Path] = []
    # agents/ trees owed the recursive phantom-agent scan because a file inside
    # them was passed (pre-commit invokes per file), keyed by resolved path.
    file_agent_trees: dict[Path, Path] = {}
    for t in targets:
        p = root / t
        if not p.exists():
            print(f"ERROR: path not found: {p}", file=sys.stderr)
            return 2
        # Classify on the segments below the working directory, never on the
        # absolute path: a consumer checked out under e.g. /home/me/skills/repo
        # must not have its agents/ tree mistaken for a skills tree.
        rel_parts = _rel_parts(p, root, t)
        if p.is_dir():
            if "skills" in rel_parts:
                paths.extend(sorted(p.rglob("SKILL.md")))
            elif "agents" in rel_parts:
                paths.extend(sorted(p.glob("*.md")))
            else:
                paths.extend(sorted(p.rglob("SKILL.md")))
                paths.extend(sorted(p.glob("*.md")))
        else:
            paths.append(p)
            agents_dir = _enclosing_agents_dir(p, rel_parts)
            if agents_dir is not None:
                file_agent_trees.setdefault(agents_dir.resolve(), agents_dir)

    all_findings: list[Finding] = []
    for path in paths:
        # Classify by path segment, not a root-anchored prefix, so a skill or
        # agent living under an in-repo plugin root (plugins/<name>/skills/...,
        # plugins/<name>/agents/...) is validated exactly like the root plugin's.
        if path.name == "SKILL.md" and path.parent.parent.name == "skills":
            all_findings.extend(check_skill(path))
        elif path.suffix == ".md" and path.parent.name == "agents":
            all_findings.extend(check_agent(path))

    # Phantom-agent leak scan: the per-file glob above only visits top-level
    # `agents/*.md`, so nested companion markdown would slip through. Run the
    # recursive tree check over every agents/ tree in scope — the root plugin's
    # and each in-repo plugin's (plugins/<name>/agents/).
    for t in targets:
        p = root / t
        if p.is_dir() and p.name == "agents":
            all_findings.extend(check_agent_tree(p))
            all_findings.extend(check_agent_description_budget(p))
            file_agent_trees.pop(p.resolve(), None)
    # Per-file invocation (the consumer pre-commit hook): scan each agents/ tree
    # that holds a passed file once, unless the tree itself was a target above.
    # The description budget stays a directory-target (hub) check.
    for agents_dir in file_agent_trees.values():
        all_findings.extend(check_agent_tree(agents_dir))

    # Drain the spec-fallback backlog (#592) and the research-plan-implement adoption backlog.
    all_findings.extend(check_spec_fallback_backlog())
    all_findings.extend(check_rpi_backlog(sum(1 for p in paths if p.name == "SKILL.md")))

    if not all_findings:
        print(f"validate_skills: {len(paths)} artifacts checked, no findings")
        return 0

    by_severity = {"Critical": 0, "Warning": 0, "Suggestion": 0, "Info": 0}
    for f in all_findings:
        by_severity[f.severity] = by_severity.get(f.severity, 0) + 1
        print(f)

    print(
        f"\nvalidate_skills: {len(paths)} artifacts; "
        f"{by_severity['Critical']}C / {by_severity['Warning']}W / "
        f"{by_severity['Suggestion']}S / {by_severity['Info']}I",
        file=sys.stderr,
    )
    return 1 if by_severity["Critical"] else 0


if __name__ == "__main__":
    sys.exit(main())
