"""Conformance tests for the two frontmatter gates added in
`fix/skill-frontmatter-yaml-gates`, closing T1/T2 of the 2026-07-01 sweep
(.audits/skills-agents-sweep/).

- `check_frontmatter_yaml` — the strict-YAML parse gate. Pins the exact defect
  class it guards: an unquoted `description:` whose value embeds `: ` (colon-space)
  is a YAML mapping-indicator and fails a standard parser (the Claude Code loader),
  even though the lenient regex parser tolerates it.
- `check_body_token_estimate` — the 5,000-token body cap (4-char/token heuristic).
  The ≥5,000 band ships at Warning (BODY_TOKEN_CAP_SEVERITY) until the pre-existing
  over-cap skills are split; this test locks the band boundaries and the rule ids.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import validate_skills as v  # noqa: E402


def _rules(findings):
    return {f.rule for f in findings}


# --- T1: strict-YAML parse gate -------------------------------------------


def test_unquoted_colon_space_description_fails_yaml():
    # `Read-only: reports` — the colon-space makes the plain scalar a mapping.
    text = "---\nname: x\ndescription: Read-only: reports things\n---\nbody\n"
    findings = v.check_frontmatter_yaml(text, "x/SKILL.md", "skill")
    assert len(findings) == 1
    assert findings[0].severity == "Critical"
    assert findings[0].rule == "skill-management.frontmatter-yaml-invalid"


def test_double_quoted_description_passes_yaml():
    text = '---\nname: x\ndescription: "Read-only: reports things"\n---\nbody\n'
    assert v.check_frontmatter_yaml(text, "x/SKILL.md", "skill") == []


def test_single_quoted_description_with_escaped_apostrophe_passes():
    # The cookiecutter/api-error-check shape: embeds `"` and `'` -> single-quote wrap.
    text = "---\nname: x\ndescription: 'Manages a template: don''t use for Y'\n---\nb\n"
    assert v.check_frontmatter_yaml(text, "x/SKILL.md", "skill") == []


def test_yaml_gate_uses_kind_in_rule_id():
    text = "---\nname: x\ndescription: bad: value\n---\nb\n"
    findings = v.check_frontmatter_yaml(text, "x.md", "agent")
    assert findings[0].rule == "agent-management.frontmatter-yaml-invalid"


def test_yaml_gate_noop_without_frontmatter():
    assert v.check_frontmatter_yaml("no frontmatter here\n", "x/SKILL.md", "skill") == []


# --- T2: body token estimate ----------------------------------------------


def test_body_below_warn_is_clean():
    body = "x" * (v.BODY_TOKEN_WARN * 4 - 40)  # ~ (WARN - 10) tokens
    assert v.check_body_token_estimate(body, "x/SKILL.md", "skill") == []


def test_body_in_warn_band_flags_approaching():
    body = "x" * (v.BODY_TOKEN_WARN * 4)  # exactly WARN tokens
    findings = v.check_body_token_estimate(body, "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.body-token-approaching"}
    assert findings[0].severity == "Warning"


def test_body_over_cap_flags_cap_at_configured_severity():
    body = "x" * (v.BODY_TOKEN_CAP * 4)  # exactly CAP tokens
    findings = v.check_body_token_estimate(body, "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.body-token-cap"}
    # The cap is enforcing (Critical) now the T2 backlog is split; assert against
    # the constant so the test tracks BODY_TOKEN_CAP_SEVERITY.
    assert findings[0].severity == v.BODY_TOKEN_CAP_SEVERITY


def test_cap_band_beats_warn_band():
    # A body over the cap emits exactly one finding (cap), never both bands.
    body = "x" * (v.BODY_TOKEN_CAP * 4 + 4000)
    assert len(v.check_body_token_estimate(body, "x/SKILL.md", "skill")) == 1


# --- Use-case-metadata field caps (mirror gen_catalog.py, the docs/links gate) ---


def test_dont_use_when_situation_over_cap_flags_critical():
    # This is the exact class that reached the docs build past the fast validator.
    long = "y" * (v.DONT_USE_WHEN_SITUATION_MAX_LEN + 1)
    text = (
        f'---\nname: x\ndescription: ok\ndont_use_when:\n  - situation: "{long}"\n    alternative: other\n---\nbody\n'
    )
    findings = v.check_use_case_field_lengths(text, "x/SKILL.md", "skill")
    assert len(findings) == 1
    assert findings[0].severity == "Critical"
    assert findings[0].rule == "skill-management.frontmatter-use-case-field"


def test_use_when_and_summary_within_caps_are_clean():
    text = (
        "---\nname: x\ndescription: ok\n"
        'summary: "a short summary"\n'
        'use_when:\n  - "a reasonable trigger phrase"\n'
        "---\nbody\n"
    )
    assert v.check_use_case_field_lengths(text, "x/SKILL.md", "skill") == []


def test_use_when_over_length_flags_critical():
    long = "z" * (v.USE_WHEN_MAX_LEN + 1)
    text = f'---\nname: x\ndescription: ok\nuse_when:\n  - "{long}"\n---\nb\n'
    findings = v.check_use_case_field_lengths(text, "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.frontmatter-use-case-field"}


# --- R-9 / F-8: per-plugin agent-description budget guardrail ---------------


def test_description_budget_clean_at_frozen_baseline():
    # Every plugin with a recorded baseline sits at/under baseline+headroom, so
    # the gate is silent on the current tree (this is the durable-headroom claim).
    for key in v.AGENT_DESC_BASELINE_CHARS:
        assert v.check_agent_description_budget(v.REPO / key) == [], key


def test_description_budget_fires_on_regression(monkeypatch):
    # Shrink one plugin's frozen baseline so the current aggregate breaches it:
    # the value-verifier must fail on regression (F-8 acceptance-1).
    monkeypatch.setitem(v.AGENT_DESC_BASELINE_CHARS, "agents", 5000)
    findings = v.check_agent_description_budget(v.REPO / "agents")
    assert len(findings) == 1
    assert findings[0].severity == "Critical"
    assert findings[0].rule == "agent-management.description-budget-regression"


def test_description_budget_ungated_dir_noops(monkeypatch):
    # A plugin without a recorded baseline is not gated (no fail-closed on a new
    # plugin before its baseline is captured).
    monkeypatch.delitem(v.AGENT_DESC_BASELINE_CHARS, "agents", raising=False)
    assert v.check_agent_description_budget(v.REPO / "agents") == []


# --- WP-B6: 2026-07 audit guards ------------------------------------------


def test_rationale_heading_missing_is_critical():
    findings = v.check_rationale_heading("# T\n\n## Other\n", "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.rationale-heading-missing"}
    assert findings[0].severity == "Critical"


def test_rationale_heading_exact_wording_passes():
    body = "# T\n\n## Why this is a skill, not an agent\n\n- dimension\n"
    assert v.check_rationale_heading(body, "x/SKILL.md", "skill") == []
    body_a = "# T\n\n## Why this is an agent, not a skill\n\n- dimension\n"
    assert v.check_rationale_heading(body_a, "x.md", "agent") == []


def test_rationale_heading_variant_fails():
    body = "# T\n\n## Skill-vs-agent rationale\n\n- dimension\n"
    assert len(v.check_rationale_heading(body, "x.md", "agent")) == 1


def test_lead_voice_imperative_warns():
    findings = v.check_description_lead_voice("Audit the repo for drift.", "x.md", "skill")
    assert _rules(findings) == {"skill-management.frontmatter-description-lead-voice"}
    assert findings[0].severity == "Warning"


def test_lead_voice_third_person_and_nominal_pass():
    assert v.check_description_lead_voice("Audits the repo.", "x.md", "skill") == []
    assert v.check_description_lead_voice("Read-only scanner dispatched by x.", "x.md", "agent") == []
    assert v.check_description_lead_voice("Visually reviews an E2E run.", "x.md", "agent") == []
    assert v.check_description_lead_voice("Senior full-stack implementation agent.", "x.md", "agent") == []


def test_description_headroom_info_band():
    assert v.check_description_headroom("x" * 900, "x.md", "skill") == []
    findings = v.check_description_headroom("x" * 1000, "x.md", "skill")
    assert _rules(findings) == {"skill-management.frontmatter-description-headroom"}
    assert findings[0].severity == "Info"
    # over-cap is the cap check's job, not headroom's
    assert v.check_description_headroom("x" * 1030, "x.md", "skill") == []


def test_bash_justification_readonly_critical():
    findings = v.check_bash_justification("Read, Bash", "Read-only scanner over the tree.", "# A\n\nbody\n", "x.md")
    assert _rules(findings) == {"agent-management.bash-justification-missing"}
    assert findings[0].severity == "Critical"


def test_bash_justification_write_capable_warning_and_headings_pass():
    findings = v.check_bash_justification(
        ["Read", "Write", "Bash"], "Drafts docs and runs checks.", "# A\n\nbody\n", "x.md"
    )
    assert findings and findings[0].severity == "Warning"
    ok_ro = "# A\n\n## Read-only Bash justification\n\n- `git log`\n"
    assert v.check_bash_justification("Read, Bash", "Read-only scanner.", ok_ro, "x.md") == []
    ok_n = "# A\n\n## Bash justification\n\n- `task test`\n"
    assert v.check_bash_justification("Read, Write, Bash", "Drafts.", ok_n, "x.md") == []
    assert v.check_bash_justification("Read, Grep", "Read-only scanner.", "# A\n", "x.md") == []


# --- tool-enforced read-only claims (#758) ------------------------------------
# The pre-#758 wording: a `Bash`-holding agent said its missing Edit/Write tools
# enforce read-only "at the harness level". A shell can write any file, so only
# the instruction holds it.

_HARNESS_CLAIM = (
    "# A\n\n- **Tool restriction is load-bearing:** read-only tools only (`Read`, `Bash`). "
    "The absence of `Edit` and `Write` enforces the read-only requirement at the harness level.\n"
)


@pytest.mark.parametrize(
    "tools",
    [
        "Read, Bash",
        ["Read", "Edit"],
        "Read, Write",
        "Read, NotebookEdit",
        ["Read", "mcp__github__create_issue"],
    ],
)
def test_tool_enforcement_claim_with_write_capable_tool_is_critical(tools):
    findings = v.check_tool_enforcement_claim(tools, _HARNESS_CLAIM, "x.md")
    assert _rules(findings) == {"agent-management.tool-enforcement-claim"}
    assert findings[0].severity == "Critical"


@pytest.mark.parametrize(
    "claim",
    [
        "the absence of `Edit` enforces it at the harness level.",
        "the read-only contract is also enforced at the harness level.",
        "so the harness enforces that it cannot mutate the tree.",
        "Declaring `Read`, `Bash` only is read-only by tool-set construction.",
        "a strict read-only surface (`Read, Bash`) enforces that run review never mutates anything.",
        "a harness-level guarantee.",
    ],
)
def test_tool_enforcement_claim_vocabulary_each_phrase_fires(claim):
    findings = v.check_tool_enforcement_claim("Read, Bash", f"# A\n\n{claim}\n", "x.md")
    assert _rules(findings) == {"agent-management.tool-enforcement-claim"}


def test_tool_enforcement_claim_holds_without_write_capable_tool():
    tools = [
        "Read",
        "Grep",
        "Glob",
        "mcp__github__get_file_contents",
        "mcp__github__list_issues",
        "mcp__github__issue_read",
    ]
    assert v.check_tool_enforcement_claim(tools, _HARNESS_CLAIM, "x.md") == []


def test_tool_enforcement_reworded_instruction_level_claim_passes():
    body = (
        "# A\n\n- **Tool restriction is load-bearing:** `Read`, `Bash`, with no `Edit` or "
        "`Write`. `Bash` can still write, so read-only holds by instruction "
        "(§Read-only Bash justification), not by the tool set. Neither bound is a "
        "harness guarantee.\n"
    )
    assert v.check_tool_enforcement_claim("Read, Bash", body, "x.md") == []


def test_tool_enforcement_claim_inside_fence_is_ignored():
    body = "# A\n\n```text\nenforced at the harness level\n```\n"
    assert v.check_tool_enforcement_claim("Read, Bash", body, "x.md") == []


@pytest.mark.parametrize(
    "tools_line",
    [
        "tools: [Bash, mcp__github__get_file_contents]",
        "tools: ['Read', \"Bash\"]",
        "tools:\n  - Read\n  - Bash",
        "tools: Read, Glob, Bash",
    ],
)
def test_check_agent_parses_every_tools_shape_and_flags_the_claim(tmp_path, tools_line):
    """End to end through `parse_frontmatter`: a flow list once yielded `[Bash`."""
    agent = tmp_path / "agents" / "x-scanner.md"
    agent.parent.mkdir()
    agent.write_text(
        '---\nname: x-scanner\ndescription: "Read-only scanner."\n' + tools_line + "\n---\n" + _HARNESS_CLAIM,
        encoding="utf-8",
    )
    assert "Bash" in v.parse_frontmatter(agent.read_text())["tools"]
    rules = _rules(v.check_agent(agent))
    assert "agent-management.tool-enforcement-claim" in rules


def test_flow_list_tools_parse_without_brackets():
    fm = v.parse_frontmatter("---\nname: a\ntools: [Bash, mcp__x__list_y]\n---\n")
    assert fm["tools"] == ["Bash", "mcp__x__list_y"]
    assert v._tools_list("[Read, 'Bash']") == ["Read", "Bash"]


def test_missing_tools_field_inherits_write_tools_and_fires():
    assert "tools" not in v.parse_frontmatter("---\nname: a\n---\n")
    findings = v.check_tool_enforcement_claim(None, _HARNESS_CLAIM, "x.md")
    assert _rules(findings) == {"agent-management.tool-enforcement-claim"}
    # an explicit empty list grants nothing, so the claim holds
    assert v.check_tool_enforcement_claim([], _HARNESS_CLAIM, "x.md") == []


_SKILL_CLAIM = "# S\n\n- Never POST. The underlying agent enforces this at the harness level.\n"


def test_skill_claim_naming_no_agent_is_critical():
    findings = v.check_skill_tool_enforcement_claim(_SKILL_CLAIM, "s.md", {"x-scanner": ["Read"]})
    assert _rules(findings) == {"skill-management.tool-enforcement-claim"}
    assert findings[0].severity == "Critical"


@pytest.mark.parametrize("tools", [["Read", "Bash"], None])
def test_skill_claim_naming_write_capable_agent_is_critical(tools):
    body = "# S\n\n`x-scanner` is read-only at the harness level.\n"
    findings = v.check_skill_tool_enforcement_claim(body, "s.md", {"x-scanner": tools})
    assert _rules(findings) == {"skill-management.tool-enforcement-claim"}


def test_skill_claim_backed_by_read_only_agent_passes():
    body = "# S\n\n`x-reviewer` is read-only at the harness level.\n"
    assert v.check_skill_tool_enforcement_claim(body, "s.md", {"x-reviewer": ["Read", "Grep", "Glob"]}) == []
    reworded = "# S\n\n- Never POST. The collector refuses these by instruction, not by tool set.\n"
    assert v.check_skill_tool_enforcement_claim(reworded, "s.md", {}) == []


def test_tool_enforcement_claim_absent_from_every_shipped_skill():
    paths = sorted((v.REPO / "skills").glob("*/SKILL.md")) + sorted(v.REPO.glob("plugins/*/skills/*/SKILL.md"))
    assert paths
    offenders = [
        f.target for p in paths for f in v.check_skill(p) if f.rule == "skill-management.tool-enforcement-claim"
    ]
    assert offenders == []


def test_tool_enforcement_claim_absent_from_every_shipped_agent():
    """Selector-level guard: every agent the validator discovers, no opt-in list."""
    paths = sorted((v.REPO / "agents").glob("*.md")) + sorted(v.REPO.glob("plugins/*/agents/*.md"))
    assert paths
    offenders = [
        f.target for p in paths for f in v.check_agent(p) if f.rule == "agent-management.tool-enforcement-claim"
    ]
    assert offenders == []


# --- checks added by the 2026-08-22 skills-agents sweep, wave W1 -------------
# Both guard a defect class that shipped to `develop` with CI green, so the tests
# pin the exact boundary each check turned out to need rather than only the happy
# path: the plural lookahead, the fenced-code exclusion, and the difference
# between a *declared* resume opt-out and silence.


def test_operations_heading_singular_is_critical():
    body = "# T\n\n## Operation: `generate` (default)\n\nsteps\n"
    findings = v.check_operations_heading(body, "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.operations-heading-singular"}
    assert findings[0].severity == "Critical"


def test_operations_heading_plural_passes():
    body = "# T\n\n## Operations\n\n### 1. `generate` (default)\n\nsteps\n"
    assert v.check_operations_heading(body, "x/SKILL.md", "skill") == []


def test_operations_heading_does_not_match_operational_prose():
    # `(?!s)\b` must reject `## Operations` and any longer word starting with
    # "Operation", not just the bare singular.
    body = "# T\n\n## Operational boundaries\n\ntext\n"
    assert v.check_operations_heading(body, "x/SKILL.md", "skill") == []


def test_operations_heading_ignores_fenced_code_blocks():
    # Skill bodies embed report templates in fenced blocks, and those templates
    # legitimately carry level-2 headings. A heading inside a fence is sample
    # output, not this document's own structure.
    body = "# T\n\n## Operations\n\n```markdown\n## Operation performed\n```\n"
    assert v.check_operations_heading(body, "x/SKILL.md", "skill") == []


def test_resumable_flag_missing_when_body_wires_resume():
    body = "# T\n\n## Resumability\n\nState is persisted to `.resume/foo/<run-id>.yml`.\n"
    findings = v.check_resumable_wiring(None, "Does things.", "foo", body, "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.resumable-flag-missing"}
    assert findings[0].severity == "Critical"


def test_resumable_flag_missing_cites_the_artifact_kind():
    body = "# T\n\nState is persisted to `.resume/foo/<run-id>.yml`.\n"
    findings = v.check_resumable_wiring(None, "Does things.", "foo", body, "x.md", "agent")
    assert _rules(findings) == {"agent-management.resumable-flag-missing"}
    assert "agent-management" in findings[0].message


def test_resumable_heading_alone_is_not_wiring():
    # The section is also where a skill documents a deliberate opt-out, so the
    # heading on its own proves nothing. Only a concrete `.resume/` path does.
    body = (
        "# T\n\n## Resumability\n\nThis skill is deliberately **not** `resumable`: "
        "it is a single cheap-to-restart pass.\n"
    )
    assert v.check_resumable_wiring(None, "Does things.", "foo", body, "x/SKILL.md", "skill") == []


def test_declared_resumable_false_is_an_opt_out_not_a_finding():
    # An opt-out whose rationale names the `.resume/` path it deliberately avoids
    # must not raise an unsuppressable Critical.
    body = "# T\n\n## Resumability\n\nDeliberately not resumable; nothing is written to `.resume/foo/`.\n"
    assert v.check_resumable_wiring("false", "Does things.", "foo", body, "x/SKILL.md", "skill") == []


# --- research-plan-implement binding, adoption-keyed ratchet ---------------
#
# spec/claude/research-plan-implement/ §"Binding on skill and agent authoring"
# binds a write-bearing skill to three statements: the citation, the tier, and
# the write gate. The whole corpus predates the spec, so the baseline is
# aggregated into one Info finding and the per-skill rules only bite once a
# skill has adopted the citation. These tests pin that asymmetry — it is the
# whole design, and inverting it would either break CI on 65 skills or leave
# the gate permanently off.


def _fresh_backlog():
    v.RPI_UNADOPTED.clear()


def test_rpi_uncited_skill_emits_no_file_finding_but_is_counted():
    _fresh_backlog()
    assert v.check_rpi_binding("a body with no citation", "x/SKILL.md", "skill") == []
    assert v.RPI_UNADOPTED == ["x/SKILL.md"]


def test_rpi_backlog_is_one_aggregate_info_finding():
    _fresh_backlog()
    v.check_rpi_binding("no citation", "a/SKILL.md", "skill")
    v.check_rpi_binding("no citation", "b/SKILL.md", "skill")
    findings = v.check_rpi_backlog(total_skills=2)
    assert len(findings) == 1
    assert findings[0].severity == "Info"
    assert findings[0].rule == "skill-management.rpi-adoption-backlog"
    assert "2 of 2" in findings[0].message


def test_rpi_backlog_silent_when_every_skill_adopted():
    _fresh_backlog()
    assert v.check_rpi_backlog(total_skills=3) == []


def test_rpi_citation_without_tier_or_gate_is_critical():
    _fresh_backlog()
    findings = v.check_rpi_binding("governed by spec/claude/research-plan-implement/", "x/SKILL.md", "skill")
    assert _rules(findings) == {
        "skill-management.rpi-tier-missing",
        "skill-management.rpi-write-gate-missing",
    }
    assert {f.severity for f in findings} == {"Critical"}
    # Adopting must not also count the skill into the backlog.
    assert v.RPI_UNADOPTED == []


def test_rpi_citation_with_tier_and_gate_is_clean():
    _fresh_backlog()
    body = "per spec/claude/research-plan-implement/ this skill targets Tier 1; the write gate is operation 3"
    assert v.check_rpi_binding(body, "x/SKILL.md", "skill") == []


def test_rpi_tier_range_satisfies_the_tier_rule():
    _fresh_backlog()
    body = (
        "spec/claude/research-plan-implement/ — Tier 1 to Tier 2 depending on scope; the write gate is the first patch"
    )
    assert v.check_rpi_binding(body, "x/SKILL.md", "skill") == []


def test_rpi_citation_inside_a_fence_does_not_count_as_adoption():
    # A skill that only shows the path in an example block hasn't adopted it;
    # counting it would silently promote its rules to Critical.
    _fresh_backlog()
    body = "```\nspec/claude/research-plan-implement/\n```\n"
    assert v.check_rpi_binding(body, "x/SKILL.md", "skill") == []
    assert v.RPI_UNADOPTED == ["x/SKILL.md"]


# --- agent-management §Runtime location: spec fallback backlog (#592) ---
def test_agent_reading_spec_without_fallback_counts_in_backlog(monkeypatch):
    monkeypatch.setattr(v, "SPEC_FALLBACK_UNSTATED", [])
    monkeypatch.setattr(v, "AGENTS_CHECKED", [])
    v.check_spec_fallback("Read `spec/project/test-tier-unit/` before reviewing.", "agents/a.md")
    v.check_spec_fallback(
        "Read `spec/project/x/` first; when the spec tree is absent, apply the inlined checklist.", "agents/b.md"
    )
    v.check_spec_fallback("No spec input here.", "agents/c.md")
    [finding] = v.check_spec_fallback_backlog()
    assert finding.severity == "Info" and "1 of 3 agents" in finding.message


def test_spec_fallback_backlog_is_silent_when_every_agent_states_it(monkeypatch):
    monkeypatch.setattr(v, "SPEC_FALLBACK_UNSTATED", [])
    monkeypatch.setattr(v, "AGENTS_CHECKED", ["agents/b.md"])
    assert v.check_spec_fallback_backlog() == []


def test_a_stray_absent_or_fallback_word_is_no_spec_fallback(monkeypatch):
    monkeypatch.setattr(v, "SPEC_FALLBACK_UNSTATED", [])
    monkeypatch.setattr(v, "AGENTS_CHECKED", [])
    v.check_spec_fallback(
        "Read `spec/project/x/` first. The absent `Write` tool is intentional; use gh as fallback.", "agents/d.md"
    )
    [finding] = v.check_spec_fallback_backlog()
    assert "1 of 1 agents" in finding.message


def test_version_flag_prints_the_recorded_validator_version(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["validate_skills.py", "--version"])
    assert v.main() == 0
    assert capsys.readouterr().out.strip() == f"validate_skills.py {v.VALIDATOR_VERSION}"
    assert v.VALIDATOR_VERSION.count(".") == 2


# --- #667: targets and reported paths follow the caller's working directory ---
# A consumer's pre-commit hook runs the validator from the consumer's repository
# root and passes consumer-relative filenames, so neither may resolve against
# this repository.

_VALID_SKILL = (
    "---\nname: report-create\n"
    "description: Creates a short status report from the open issues. "
    "Use when the user asks for a status report.\nphase: build\n---\n\n"
    "# Report create\n\n## Why this is a skill, not an agent\n\n"
    "- Interactive: the user reviews the draft inline.\n"
)


def _consumer_run(monkeypatch, tmp_path, rel, text, *args):
    target = tmp_path / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(v, "RPI_UNADOPTED", [])
    monkeypatch.setattr(v, "SPEC_FALLBACK_UNSTATED", [])
    monkeypatch.setattr(v, "AGENTS_CHECKED", [])
    monkeypatch.setattr(sys, "argv", ["validate_skills.py", *(args or (rel,))])
    return v.main()


def test_consumer_broken_skill_fails_and_names_the_cwd_relative_path(monkeypatch, tmp_path, capsys):
    broken = "---\nname: x\ndescription: Read-only: reports things\n---\nbody\n"
    assert _consumer_run(monkeypatch, tmp_path, "skills/x/SKILL.md", broken) == 1
    critical = [line for line in capsys.readouterr().out.splitlines() if line.startswith("Critical")]
    assert critical
    for line in critical:
        assert line.split()[1] == "skills/x/SKILL.md"


def test_consumer_valid_skill_passes(monkeypatch, tmp_path):
    assert _consumer_run(monkeypatch, tmp_path, "skills/report-create/SKILL.md", _VALID_SKILL) == 0


def test_consumer_agents_tree_is_not_gated_by_the_hub_budget(monkeypatch, tmp_path):
    # The consumer's `agents/` shares the key of the nolte-shared baseline; it must
    # not be measured against that ceiling, however heavy its descriptions are.
    monkeypatch.setitem(v.AGENT_DESC_BASELINE_CHARS, "agents", 1)
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "a.md").write_text("---\nname: a\ndescription: long\n---\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert v.check_agent_description_budget(tmp_path / "agents") == []


def test_path_outside_the_working_directory_is_reported_absolute(monkeypatch, tmp_path):
    inside = tmp_path / "work"
    inside.mkdir()
    monkeypatch.chdir(inside)
    outside = tmp_path / "elsewhere" / "SKILL.md"
    assert v._display(outside) == outside.as_posix()
    assert v._display(inside / "skills" / "x" / "SKILL.md") == "skills/x/SKILL.md"


def test_default_targets_are_discovered_in_the_working_directory(monkeypatch, tmp_path):
    # A consumer shipping only a root agents/ plus one plugin's agents/: the
    # absent root skills/ must not be returned (it would abort with exit 2).
    (tmp_path / "agents").mkdir()
    (tmp_path / "plugins" / "p" / "agents").mkdir(parents=True)
    (tmp_path / "plugins" / "q").mkdir()
    monkeypatch.chdir(tmp_path)
    assert v.discover_default_targets() == ["agents/", "plugins/p/agents/"]


def test_no_targets_and_nothing_discovered_is_a_usage_error(monkeypatch, tmp_path, capsys):
    # An empty run would otherwise report "0 artifacts checked, no findings".
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["validate_skills.py"])
    assert v.main() == 2
    err = capsys.readouterr().err
    assert err.startswith("ERROR: no targets given")
    assert str(tmp_path) in err


_BROKEN_AGENT = "---\nname: a\ndescription: Read-only: reports things\n---\nbody\n"


def test_consumer_under_a_skills_named_ancestor_still_checks_agents(monkeypatch, tmp_path, capsys):
    # Classification must use the cwd-relative segments: the absolute path of
    # this consumer contains a `skills` segment above its agents/ tree.
    repo = tmp_path / "skills" / "repo"
    assert _consumer_run(monkeypatch, repo, "agents/a.md", _BROKEN_AGENT, "agents/") == 1
    critical = [line for line in capsys.readouterr().out.splitlines() if line.startswith("Critical")]
    assert critical
    assert all(line.split()[1] == "agents/a.md" for line in critical)


def test_nested_agent_markdown_file_target_triggers_the_tree_scan(monkeypatch, tmp_path, capsys):
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "ok.md").write_text(_BROKEN_AGENT.replace("Read-only: r", "R"), encoding="utf-8")
    rel = "agents/reviewer/notes.md"
    assert _consumer_run(monkeypatch, tmp_path, rel, "# Notes\n") == 1
    out = capsys.readouterr().out
    hits = [line for line in out.splitlines() if "agent-management.nested-companion-markdown" in line]
    assert len(hits) == 1
    assert rel in hits[0]


def test_agent_tree_scan_runs_once_for_several_file_targets(monkeypatch, tmp_path, capsys):
    (tmp_path / "agents" / "reviewer").mkdir(parents=True)
    (tmp_path / "agents" / "reviewer" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    assert (
        _consumer_run(
            monkeypatch,
            tmp_path,
            "agents/b.md",
            "---\nname: b\ndescription: Reports.\n---\n",
            "agents/b.md",
            "agents/reviewer/notes.md",
            "agents/",
        )
        == 1
    )
    out = capsys.readouterr().out
    assert out.count("agent-management.nested-companion-markdown") == 1


# --- spec precondition without a plugin-copy fallback (#690/#691) ----------

_NO_FALLBACK = "skill-management.spec-precondition-no-fallback"
_UNRESOLVABLE = "skill-management.spec-fallback-unresolvable"

# The pre-fix shapes of the class, one per phrasing found in the tree (#691).
_STOPPING_SHAPES = {
    "verify-that-reachable": (
        "## Precondition\n\nBefore any operation, verify that "
        "`spec/project/audience-identification/<canonical_language>.md` is reachable in the "
        "current project. If the spec is missing, stop and tell the user.\n"
    ),
    "bare-list-under-lead-in": (
        "## Precondition\n\nVerify that all three canonical spec files are reachable:\n\n"
        "- `spec/project/continuous-integration/<canonical_language>.md`\n\n"
        "If any is missing, stop and say so.\n"
    ),
    "is-present-stop-if-missing": (
        "## Preconditions\n\n2. `spec/project/spec-drift-audit/<canonical_language>.md` is "
        "present — this is the governing spec; stop if missing.\n"
    ),
    "carries-if-absent": (
        "## Preconditions\n\n- The current repository carries "
        "`spec/project/feature/<canonical_language>.md`. If absent, stop.\n"
    ),
    "confirm-that-exists": (
        "## Preconditions\n\n2. Confirm that `spec/project/cookiecutter-template-authoring/` "
        "exists in the caller's repository. If it is absent, stop and report.\n"
    ),
    "spec-claude-confirm": (
        "## Preconditions\n\n- Confirm `spec/claude/permission-allowlist/<canonical_language>.md` "
        "is reachable. If missing, stop and report.\n"
    ),
}


@pytest.mark.parametrize("shape", sorted(_STOPPING_SHAPES))
@pytest.mark.parametrize("subdirectory_plugin", [False, True])
def test_stop_on_missing_shipped_spec_without_fallback_fires(shape, subdirectory_plugin):
    findings = v.check_spec_precondition_fallback(_STOPPING_SHAPES[shape], "x/SKILL.md", subdirectory_plugin)
    assert _rules(findings) == {_NO_FALLBACK}
    assert findings[0].severity == "Critical"


def test_root_plugin_root_fallback_passes():
    body = _STOPPING_SHAPES["is-present-stop-if-missing"].replace(
        "stop if missing",
        "else read `${CLAUDE_PLUGIN_ROOT}/spec/project/spec-drift-audit/en.md`; stop if neither is reachable",
    )
    assert v.check_spec_precondition_fallback(body, "skills/x/SKILL.md", False) == []


def test_installed_shared_plugin_fallback_passes_in_both_roots():
    body = _STOPPING_SHAPES["carries-if-absent"].replace(
        "If absent, stop.",
        "When it doesn't, read it from the installed `nolte-shared` plugin. If neither has it, stop.",
    )
    for nested in (False, True):
        assert v.check_spec_precondition_fallback(body, "x/SKILL.md", nested) == []


def test_plugin_root_spec_path_is_unresolvable_in_a_subdirectory_plugin():
    # plugins/<name>/ carries no spec/, so ${CLAUDE_PLUGIN_ROOT}/spec/ can't resolve there
    # and doesn't count as the fallback either.
    body = _STOPPING_SHAPES["carries-if-absent"].replace(
        "If absent, stop.", "Else read `${CLAUDE_PLUGIN_ROOT}/spec/project/feature/en.md`. If neither has it, stop."
    )
    assert _rules(v.check_spec_precondition_fallback(body, "x/SKILL.md", True)) == {_UNRESOLVABLE, _NO_FALLBACK}


def test_deliberate_no_fallback_statement_passes():
    body = _STOPPING_SHAPES["confirm-that-exists"] + (
        "The skill deliberately has no plugin-copy fallback: the caller's repo is the source.\n"
    )
    assert v.check_spec_precondition_fallback(body, "x/SKILL.md", False) == []


def test_spec_the_plugin_doesnt_ship_is_out_of_class():
    # A consumer's own spec has no plugin copy to fall back to; stopping is correct.
    body = "## Preconditions\n\n- Confirm `spec/project/no-such-local-topic/en.md` is reachable. If missing, stop.\n"
    assert v.check_spec_precondition_fallback(body, "x/SKILL.md", False) == []


def test_citing_a_spec_without_a_stop_is_out_of_class():
    body = (
        "## Precondition\n\nCreates a PR that conforms to "
        "`spec/project/pull-request-workflow/<canonical_language>.md` when present; "
        "otherwise the embedded baseline applies.\n"
    )
    assert v.check_spec_precondition_fallback(body, "x/SKILL.md", False) == []


def test_unrelated_stop_beside_a_cited_spec_is_out_of_class():
    # The spec is cited, not presence-checked; the stop is about a project artefact.
    body = (
        "## Preconditions\n\n- `project/sprints/` holds the shape declared by "
        "`spec/project/sprint/`. When the directory is missing, stop and report.\n"
    )
    assert v.check_spec_precondition_fallback(body, "x/SKILL.md", False) == []


@pytest.mark.parametrize(
    "rel, expected",
    [
        ("plugins/nolte-planning/skills/feature-decompose/SKILL.md", True),
        ("plugins/nolte-linux/skills/image-boot-verify/SKILL.md", True),
        ("skills/audience-identify/SKILL.md", False),
    ],
)
def test_subdirectory_plugin_classification(monkeypatch, tmp_path, rel, expected):
    monkeypatch.chdir(tmp_path)
    assert v._in_subdirectory_plugin(tmp_path / rel) is expected


def test_no_shipped_skill_stops_on_a_spec_without_a_fallback(monkeypatch):
    # The class sweep's regression guard over the real tree (#691).
    monkeypatch.chdir(v.REPO)
    paths = sorted(v.REPO.glob("skills/*/SKILL.md")) + sorted(v.REPO.glob("plugins/*/skills/*/SKILL.md"))
    assert len(paths) > 50
    offenders = [
        str(f)
        for p in paths
        for f in v.check_spec_precondition_fallback(
            v._split_body(p.read_text(encoding="utf-8")), str(p), v._in_subdirectory_plugin(p)
        )
    ]
    assert offenders == []


# Review of #717: the selector has to be as wide as the property (G6).
_P = "`spec/project/feature/en.md`"
_WIDER_SHAPES = {
    "abort": f"## Preconditions\n\n- Verify {_P} exists. If missing, abort.\n",
    "halt": f"## Preconditions\n\n- Verify {_P} exists. If missing, halt.\n",
    "refuse-to-run": f"## Preconditions\n\n- Verify {_P} exists. If missing, refuse to run.\n",
    "do-not-proceed": f"## Preconditions\n\n- Verify {_P} exists; otherwise do not proceed.\n",
    "stops-otherwise": f"## Preconditions\n\n- Verify {_P} exists; the skill stops otherwise.\n",
    "check-that": f"## Preconditions\n\n- Check that {_P} exists. If missing, stop.\n",
    "ensure": f"## Preconditions\n\n- Ensure {_P} exists. If missing, stop.\n",
    "must-exist": f"## Preconditions\n\n- {_P} must exist. If missing, stop.\n",
    "is-not-present": f"## Preconditions\n\n- If {_P} is not present, stop.\n",
    "doesnt-exist": f"## Preconditions\n\n- If {_P} doesn't exist, stop.\n",
    "no-backticks": "## Preconditions\n\n- Verify spec/project/feature/en.md exists. If missing, stop.\n",
    "list-item-trailing-text": (
        f"## Preconditions\n\nThese must exist:\n\n- {_P} (governing spec)\n\nIf any is missing, stop.\n"
    ),
    "numbered-list": f"## Preconditions\n\nThese must exist:\n\n1. {_P}\n\nIf any is missing, stop.\n",
    "stop-in-subsection": f"## Preconditions\n\n- Verify {_P} exists.\n\n### Failure\n\nIf missing, stop.\n",
    "heading-in-code-fence": (
        f"## Preconditions\n\nThese must exist:\n\n- {_P}\n\n```bash\n## not a heading\nls spec/\n```\n\n"
        "If any is missing, stop.\n"
    ),
    "fallback-in-other-section": (
        f"## Preconditions\n\n- Verify {_P} exists. If missing, stop.\n\n## Notes\n\n"
        "Read it from the installed `nolte-shared` plugin.\n"
    ),
    "owner-mention-isnt-a-fallback": (
        f"## Preconditions\n\n- Verify {_P} exists. If missing, stop. "
        "This skill is part of the `nolte-shared` plugin.\n"
    ),
}


@pytest.mark.parametrize("shape", sorted(_WIDER_SHAPES))
@pytest.mark.parametrize("subdirectory_plugin", [False, True])
def test_wider_stop_and_presence_forms_fire(shape, subdirectory_plugin):
    findings = v.check_spec_precondition_fallback(_WIDER_SHAPES[shape], "x/SKILL.md", subdirectory_plugin)
    assert _rules(findings) == {_NO_FALLBACK}


@pytest.mark.parametrize(
    "body",
    [
        f"## Steps\n\nRead {_P} for the rules. Stop the server afterwards.\n",
        f"## Preconditions\n\n- Verify {_P} exists. Stop the server afterwards.\n",
        f"## Preconditions\n\n- Verify {_P} exists.\n- If `cookiecutter` is missing: stop and report.\n",
    ],
)
def test_a_stop_not_bound_to_the_spec_check_is_silent(body):
    assert v.check_spec_precondition_fallback(body, "x/SKILL.md", False) == []


@pytest.mark.parametrize(
    "located",
    ["via the `nolte-shared` plugin", "in the nolte-shared plugin", "from the installed `nolte-shared` plugin"],
)
def test_located_shared_plugin_copy_counts_as_fallback(located):
    body = f"## Preconditions\n\n- Verify {_P} exists in the project or {located}. If neither, stop.\n"
    assert v.check_spec_precondition_fallback(body, "x/SKILL.md", True) == []


def test_check_is_inert_without_the_hub_spec_tree(monkeypatch, tmp_path):
    # A pip-installed validator has no spec/ beside it, so nothing counts as shipped.
    monkeypatch.setattr(v, "SHIPPED_SPEC", tmp_path / "spec")
    assert v.check_spec_precondition_fallback(_WIDER_SHAPES["must-exist"], "x/SKILL.md", False) == []


# --- name form: `implement` is a mirrored action token (#696) ---------------
# spec/claude/skill-agent-naming/ treats SKILL_ACTION_TOKENS as a surface mirror
# of the portfolio's real tokens; `recipe-implement` (nolte-goose) is one.


def test_implement_is_an_action_token():
    assert v.check_name_form("recipe-implement", "x/SKILL.md", "skill") == []


def test_unmirrored_trailing_token_still_suggests():
    findings = v.check_name_form("recipe-implementation", "x/SKILL.md", "skill")
    assert _rules(findings) == {"skill-management.name-form"}
    assert findings[0].severity == "Suggestion"


# --- spec-anchor scope override can't apply inside claude-shared (#696) ----
# spec/claude/skill-review/ §"Checks derived from spec-driven-development" honours
# the override for skills, and spec/claude/agent-review/ §"Checks derived from
# spec-driven-development" applies the same conditions to agents, in both cases
# only when neither the plugin root nor its repository
# (`git -C <plugin-root> rev-parse --show-toplevel`) has a top-level `spec/`, and
# fails it for a plugin root outside any git working tree. The validator runs no
# spec-anchor check (the review procedure does), so this guard pins the
# precondition for every plugin of this repository: the root plugin and each
# plugins/<name>/ root resolve to this repository, which carries spec/.


def _plugin_roots():
    roots = [v.REPO] + sorted(m.parent.parent for m in (v.REPO / "plugins").glob("*/.claude-plugin/plugin.json"))
    return roots


def test_override_precondition_excludes_every_plugin_of_this_repository():
    import subprocess

    roots = _plugin_roots()
    assert len(roots) >= 2  # the root plugin plus at least one plugins/<name>/
    assert (v.REPO / "spec").is_dir()
    for root in roots:
        assert (root / ".claude-plugin" / "plugin.json").is_file()
        toplevel = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
        ).stdout.strip()
        assert Path(toplevel).resolve() == v.REPO.resolve(), root
        assert (Path(toplevel) / "spec").is_dir(), root


# --- #814: an undecodable artifact is a per-file Critical, not a crash ------
# A skill/agent file that is not valid UTF-8 must be named as a finding while
# every other artifact keeps being validated; exit codes stay 1 (Critical).

_UNDECODABLE = b"---\nname: foo-apply\ndescription: caf\xe9 reports things\n---\nbody\n"


def _write_bytes(root, rel, data):
    target = root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def test_undecodable_skill_is_critical_and_siblings_still_validate(monkeypatch, tmp_path, capsys):
    # The undecodable skill sorts first, so a run that stopped at it would miss zed-apply.
    _write_bytes(tmp_path, "skills/foo-apply/SKILL.md", _UNDECODABLE)
    broken = "---\nname: zed-apply\ndescription: Read-only: reports things\n---\nbody\n"
    _write_bytes(tmp_path, "skills/zed-apply/SKILL.md", broken.encode("utf-8"))
    assert _consumer_run(monkeypatch, tmp_path, "skills/zed-apply/SKILL.md", broken, "skills/") == 1
    out = capsys.readouterr().out
    unreadable = [line for line in out.splitlines() if "skill-management.unreadable" in line]
    assert len(unreadable) == 1
    assert unreadable[0].startswith("Critical")
    assert unreadable[0].split()[1] == "skills/foo-apply/SKILL.md"
    assert "position 36" in unreadable[0]
    assert any("skills/zed-apply/SKILL.md" in line and "frontmatter-yaml-invalid" in line for line in out.splitlines())


def test_undecodable_skill_yields_exactly_one_finding(monkeypatch, tmp_path):
    path = _write_bytes(tmp_path, "skills/foo-apply/SKILL.md", _UNDECODABLE)
    monkeypatch.chdir(tmp_path)
    findings = v.check_skill(path)
    assert [(f.severity, f.target, f.rule) for f in findings] == [
        ("Critical", "skills/foo-apply/SKILL.md", "skill-management.unreadable")
    ]


def test_undecodable_agent_is_critical(monkeypatch, tmp_path):
    path = _write_bytes(tmp_path, "agents/foo-scanner.md", _UNDECODABLE)
    monkeypatch.chdir(tmp_path)
    findings = v.check_agent(path)
    assert [(f.severity, f.target, f.rule) for f in findings] == [
        ("Critical", "agents/foo-scanner.md", "agent-management.unreadable")
    ]
    assert "position 36" in findings[0].message


def test_agent_tools_index_records_undecodable_agent_as_absent(tmp_path):
    _write_bytes(tmp_path, "agents/foo-scanner.md", _UNDECODABLE)
    _write_bytes(tmp_path, "agents/bar-reviewer.md", b"---\nname: bar-reviewer\ntools: Read\n---\n")
    index = v._agent_tools_in(tmp_path / "agents")
    assert "foo-scanner" in index
    assert index["foo-scanner"] is None
    assert index["bar-reviewer"] == ["Read"]


def test_description_budget_flags_undecodable_agent(monkeypatch, tmp_path):
    monkeypatch.setattr(v, "REPO", tmp_path)
    monkeypatch.setitem(v.AGENT_DESC_BASELINE_CHARS, "agents", 10_000)
    monkeypatch.chdir(tmp_path)
    _write_bytes(tmp_path, "agents/foo-scanner.md", _UNDECODABLE)
    _write_bytes(tmp_path, "agents/bar-reviewer.md", b"---\nname: bar-reviewer\ndescription: Reviews.\n---\n")
    findings = v.check_agent_description_budget(tmp_path / "agents")
    assert [(f.severity, f.target, f.rule) for f in findings] == [
        ("Critical", "agents/foo-scanner.md", "agent-management.unreadable")
    ]


def test_edit_hook_surfaces_undecodable_skill_by_path(tmp_path):
    # End to end through the PostToolUse hook: it runs <project>/scripts/validate_skills.py
    # and surfaces exit 1 as exit 2. The symlink keeps the validator under test the
    # real one while the fixture lives outside this repository.
    import json
    import subprocess

    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "validate_skills.py").symlink_to(SCRIPTS / "validate_skills.py")
    target = _write_bytes(tmp_path, "skills/foo-apply/SKILL.md", _UNDECODABLE)
    payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(target)}})
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "validate_edited_artifact.py")],
        input=payload,
        capture_output=True,
        text=True,
        timeout=60,
        cwd=tmp_path,
        env={**__import__("os").environ, "CLAUDE_PROJECT_DIR": str(tmp_path)},
    )
    assert result.returncode == 2
    assert "skills/foo-apply/SKILL.md" in result.stderr
    assert "skill-management.unreadable" in result.stderr
    assert "Traceback" not in result.stderr


# --- #816: an unreadable artifact (OSError) is a per-file Critical, not a crash --


def test_directory_named_skill_md_is_critical_and_siblings_still_validate(monkeypatch, tmp_path, capsys):
    (tmp_path / "skills" / "foo-apply" / "SKILL.md").mkdir(parents=True)
    broken = "---\nname: zed-apply\ndescription: Read-only: reports things\n---\nbody\n"
    _write_bytes(tmp_path, "skills/zed-apply/SKILL.md", broken.encode("utf-8"))
    assert _consumer_run(monkeypatch, tmp_path, "skills/zed-apply/SKILL.md", broken, "skills/") == 1
    out = capsys.readouterr().out
    unreadable = [line for line in out.splitlines() if "skill-management.unreadable" in line]
    assert len(unreadable) == 1
    assert unreadable[0].startswith("Critical")
    assert unreadable[0].split()[1] == "skills/foo-apply/SKILL.md"
    assert "can't be read" in unreadable[0]
    assert any("skills/zed-apply/SKILL.md" in line and "frontmatter-yaml-invalid" in line for line in out.splitlines())


def test_unreadable_agent_is_critical(monkeypatch, tmp_path):
    path = tmp_path / "agents" / "foo-scanner.md"
    path.mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    findings = v.check_agent(path)
    assert [(f.severity, f.target, f.rule) for f in findings] == [
        ("Critical", "agents/foo-scanner.md", "agent-management.unreadable")
    ]


def test_agent_tools_index_records_unreadable_agent_as_absent(tmp_path):
    (tmp_path / "agents" / "foo-scanner.md").mkdir(parents=True)
    index = v._agent_tools_in(tmp_path / "agents")
    assert index["foo-scanner"] is None
