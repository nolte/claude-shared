"""Class guard: the license verdict form satisfies the publish gate that parses it (#937).

Guard origin (spec/project/defect-class-guards/ G5): #937. The ``license-verdict``
job of ``release-publish.yml`` accepts a record only when the first non-empty line
under ``## Verdict`` starts with ``**Pass``. The ``license-check`` skill prescribed
``<pass | blocked> — ...`` for that line, so a passing check blocked the release,
and ``release-publish-trigger`` didn't know the gate, so its pre-flight was green.
The class is "a workflow gate parses a document whose producer prescribes a
different form, and the pre-flight doesn't know the gate".

Selector (G6). Fixed, because the coupling is between four named files: the
workflow job (consumer), the ``license-check`` SKILL.md (producer), and the
``release-publish-trigger`` SKILL.md with its gate reference (pre-flight).

Predicate (G3). ``verdict_line`` and ``passes`` mirror the job's awk/grep
pipeline. The guard refuses when:

1. the job doesn't gate the publish. Its script is executed on fixture records and
   has to exit 0 only when the newest record passes; ``publish`` has to need the
   job and not run past its failure; neither the job nor a step may set ``if`` or
   ``continue-on-error``; and the script has to contain the mirrored pipeline;
2. the producer's Report shape or operation 6 form for Pass doesn't pass the
   mirror, or the form for Blocked does, or the Report shape section has more
   than one ``## Verdict`` line;
3. the pre-flight doesn't predict the job. Operation 3 has to name the gate and link
   its reference, and the reference's one bash block has to feed a record from
   ``origin/develop:`` to the same awk program. The block is also executed in a
   scratch repository: it has to print exactly one line starting with ``PASS``,
   ``FAIL`` or ``N/A``, judge ``origin/develop`` and never the working tree, fail when
   the workflow can't be read, and agree with the job's script on the same records.

The mirror itself is checked against a table, and the table against the real
``awk`` and ``grep``. The tests that need a shell are skipped where the tools are
missing; the textual and structural ones still run.

Not covered (check these by hand):

- the records under ``.audits/license-check/``. This is a recorded decision: a
  delta record for a single identifier carries no overall verdict and is allowed
  on a pull request, so the newest record isn't asserted to pass.
- the reference's prose: how an operator acts on the printed line, and the by-hand
  check that the detected key sits under ``jobs:``.
- record names outside ``license-YYYY-MM-DD.md``, such as non-ASCII ones.
- which ref the job checks out, and a publish path outside the ``publish`` job.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]

WORKFLOW = ".github/workflows/release-publish.yml"
JOB = "license-verdict"
PRODUCER = "plugins/nolte-engineering/skills/license-check/SKILL.md"
PREFLIGHT = "skills/release-publish-trigger/SKILL.md"
REFERENCE_LINK = "references/license-verdict-gate.md"
REFERENCE = f"skills/release-publish-trigger/{REFERENCE_LINK}"

AWK_PROGRAM = "/^## Verdict/{f=1;next} f && NF {print; exit}"
GREP_PATTERN = r"^\*\*Pass"
PIPELINE = f"awk '{AWK_PROGRAM}' \"$latest\" | grep -q '{GREP_PATTERN}'"

# (id, record text, line the gate reads, gate passes)
CASES = [
    ("pass-form", "## Verdict\n\n**Pass.** x\n", "**Pass.** x", True),
    ("blocked-form", "## Verdict\n\n**Blocked.** x\n", "**Blocked.** x", False),
    ("lower-case", "## Verdict\n\n**pass** — x\n", "**pass** — x", False),
    ("unbolded", "## Verdict\n\nPass. x\n", "Pass. x", False),
    ("indented", "## Verdict\n\n  **Pass.** x\n", "  **Pass.** x", False),
    (
        "delta-list-item",
        "## Verdict\n\n- `0BSD`: **allow**\n",
        "- `0BSD`: **allow**",
        False,
    ),
    ("no-blank-line", "## Verdict\n**Pass.** x\n", "**Pass.** x", True),
    ("blank-lines", "## Verdict\n\n \t \n\n**Pass.** x\n", "**Pass.** x", True),
    ("no-heading", "# License Check\n\n**Pass.** x\n", None, False),
    ("nothing-after-heading", "**Pass.** x\n\n## Verdict\n\n", None, False),
    (
        "pass-after-other-line",
        "## Verdict\n\nSee below.\n\n**Pass.** x\n",
        "See below.",
        False,
    ),
    # awk's /^## Verdict/ is a prefix match, so a longer heading switches it on too.
    ("heading-prefix", "## Verdict notes\n\n**Pass.** x\n", "**Pass.** x", True),
    # `next` runs for every matching heading, so a repeated one is never the verdict.
    ("repeated-heading", "## Verdict\n## Verdict\n**Pass.** x\n", "**Pass.** x", True),
    ("deeper-heading", "### Verdict\n\n**Pass.** x\n", None, False),
    # A lone carriage return is a field to awk, so a CRLF record is refused.
    ("crlf", "## Verdict\r\n\r\n**Pass.** x\r\n", "\r", False),
]
CASE_IDS = [case[0] for case in CASES]


def verdict_line(text: str) -> str | None:
    """The line the job's awk program prints, or None when it prints nothing."""
    seen = False
    for line in text.split("\n"):
        if line.startswith("## Verdict"):
            seen = True
        elif seen and line.strip(" \t"):  # NF: at least one blank-separated field
            return line
    return None


def passes(text: str) -> bool:
    """Whether the job's awk/grep pipeline accepts the record."""
    line = verdict_line(text)
    return line is not None and line.startswith("**Pass")


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def section(path: str, heading: str) -> str:
    """Text below the one heading matching the regex, up to the next of its level or higher."""
    text = read(path)
    found = list(re.finditer(rf"^(#+) {heading}$", text, re.MULTILINE))
    assert len(found) == 1, (
        f"{path}: expected exactly one heading matching {heading!r}, found {len(found)}. "
        "Restore the heading, or update this guard if it was renamed on purpose"
    )
    rest = text[found[0].end() :]
    end = re.search(rf"^#{{1,{len(found[0][1])}}} ", rest, re.MULTILINE)
    return rest[: end.start()] if end else rest


def report_shape() -> str:
    """The one fenced block of the producer's Report shape section."""
    # Not section(): the block's own `## ...` lines would end the section early.
    lines: list[str] = []
    inside = fenced = False
    for line in read(PRODUCER).splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            inside = line == "## Report shape"
            continue
        if inside:
            lines.append(line)
    verdicts = lines.count("## Verdict")
    assert verdicts == 1, (
        f"{PRODUCER}: the Report shape section has {verdicts} `## Verdict` lines, expected one. "
        "Keep a single report template, so there's a single prescribed verdict form"
    )
    found = re.findall(
        r"^```text\n(.*?)^```$", "\n".join(lines) + "\n", re.MULTILINE | re.DOTALL
    )
    assert len(found) == 1, (
        f"{PRODUCER}: the Report shape section has {len(found)} fenced `text` blocks, expected one"
    )
    return found[0]


def by_outcome(forms: list[str], where: str) -> dict[str, str]:
    """Map 'pass' and 'blocked' to their form; fails unless there's one of each."""
    named = {
        word: [form for form in forms if word in form.lower()]
        for word in ("pass", "blocked")
    }
    assert len(forms) == 2 and all(len(found) == 1 for found in named.values()), (
        f"{PRODUCER}: {where} has to spell one Pass and one Blocked verdict form, found {forms}"
    )
    return {word: found[0] for word, found in named.items()}


def assert_forms_match_gate(records: dict[str, str], where: str) -> None:
    assert passes(records["pass"]), (
        f"{PRODUCER}: the Pass form in {where} reads {verdict_line(records['pass'])!r}, which the "
        f"`{JOB}` job of {WORKFLOW} refuses. Write it so that the line starts with `**Pass`"
    )
    assert not passes(records["blocked"]), (
        f"{PRODUCER}: the Blocked form in {where} reads {verdict_line(records['blocked'])!r}, which "
        f"the `{JOB}` job of {WORKFLOW} would accept. It must not start with `**Pass`"
    )


def workflow_jobs() -> dict:
    jobs = yaml.safe_load(read(WORKFLOW))["jobs"]
    assert JOB in jobs, f"{WORKFLOW}: job `{JOB}` is gone, so nothing gates the publish"
    return jobs


def gate_scripts() -> list[str]:
    """The `run` scripts of the gate job, in order."""
    scripts = [step["run"] for step in workflow_jobs()[JOB]["steps"] if "run" in step]
    assert scripts, f"{WORKFLOW}: job `{JOB}` runs no script"
    return scripts


def test_workflow_job_carries_the_mirrored_pipeline() -> None:
    code = [
        line
        for script in gate_scripts()
        for line in script.splitlines()
        if not line.lstrip().startswith("#")
    ]
    assert any(PIPELINE in line for line in code), (
        f"{WORKFLOW}: job `{JOB}` no longer runs `{PIPELINE}`. If the gate changed on purpose, "
        f"update verdict_line/passes and the constants here, {PRODUCER} and {REFERENCE} with it"
    )


def test_workflow_publish_depends_on_an_unconditional_gate() -> None:
    jobs = workflow_jobs()
    needs = jobs["publish"].get("needs", [])
    assert JOB in ([needs] if isinstance(needs, str) else needs), (
        f"{WORKFLOW}: `publish` doesn't need `{JOB}`, so it runs whatever the verdict is"
    )
    condition = str(jobs["publish"].get("if", ""))
    assert not re.search(r"\b(always|failure|cancelled)\s*\(", condition), (
        f"{WORKFLOW}: `publish` has `if: {condition}`, which runs it after `{JOB}` failed"
    )
    for name, node in [
        ("the job", jobs[JOB]),
        *((f"step {n}", step) for n, step in enumerate(jobs[JOB]["steps"], 1)),
    ]:
        switches = {"if", "continue-on-error"} & node.keys()
        assert not switches, (
            f"{WORKFLOW}: `{JOB}`: {name} sets {sorted(switches)}, which can skip the gate or "
            "swallow its failure. Remove it"
        )


PASSING = "# License Check\n\n## Verdict\n\n**Pass.** x\n"
BLOCKED = "# License Check\n\n## Verdict\n\n**Blocked.** x\n"
DELTA = "# License Check\n\n## Verdict\n\n- `0BSD`: **allow**\n"
UNBOLDED = "# License Check\n\n## Verdict\n\nPass. x\n"


def needs_tools(*tools: str) -> pytest.MarkDecorator:
    return pytest.mark.skipif(
        not all(map(shutil.which, tools)), reason=f"needs {', '.join(tools)}"
    )


def write_records(root: Path, records: list[str]) -> None:
    """Write dated records, oldest first, beside the folder's undated files."""
    folder = root / ".audits" / "license-check"
    folder.mkdir(parents=True)
    (folder / ".gitkeep").touch()
    # Sorts after every dated record, so a loosened file pattern picks it as newest.
    (folder / "license-baseline.json").write_text("{}\n", encoding="utf-8")
    for day, text in enumerate(records, 1):
        (folder / f"license-2026-01-{day:02}.md").write_text(text, encoding="utf-8")


def run_gate_job(root: Path) -> subprocess.CompletedProcess[str]:
    """Run the job's scripts in `root`; the result of the last one that ran."""
    # `bash -e` is the runner's default shell; the job stops at its first failing step.
    for script in gate_scripts():
        result = subprocess.run(
            ["bash", "-e", "-c", script],
            cwd=root,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        if result.returncode:
            break
    return result


@needs_tools("bash", "awk", "grep", "ls", "sort", "tail")
@pytest.mark.parametrize(
    ("records", "accepted"),
    [
        pytest.param([PASSING], True, id="only-record-passes"),
        pytest.param([BLOCKED, PASSING], True, id="newest-passes-older-blocked"),
        pytest.param([PASSING, BLOCKED], False, id="newest-blocked-older-passes"),
        pytest.param([PASSING, DELTA], False, id="newest-is-delta-older-passes"),
        pytest.param([PASSING, UNBOLDED], False, id="newest-unbolded-older-passes"),
        pytest.param([], False, id="no-record"),
    ],
)
def test_workflow_script_accepts_only_a_passing_newest_record(
    tmp_path: Path, records: list[str], accepted: bool
) -> None:
    write_records(tmp_path, records)
    result = run_gate_job(tmp_path)
    assert (result.returncode == 0) == accepted, (
        f"{WORKFLOW}: job `{JOB}` exits {result.returncode}, but has to "
        f"{'accept' if accepted else 'refuse'} these records. Output: "
        f"{result.stdout}{result.stderr}"
    )


def test_report_shape_forms_match_the_gate() -> None:
    shape = report_shape()
    line = verdict_line(shape)
    assert line is not None, f"{PRODUCER}: Report shape has no line under `## Verdict`"
    placeholder = re.search(r"<([^<>|]+(?:\|[^<>|]+)+)>", line)
    assert placeholder, (
        f"{PRODUCER}: Report shape verdict line {line!r} has no `<a | b>` placeholder"
    )
    forms = by_outcome(
        [form.strip() for form in placeholder[1].split("|")], "Report shape"
    )
    records = {
        word: shape.replace(line, line.replace(placeholder[0], form))
        for word, form in forms.items()
    }
    assert_forms_match_gate(records, "Report shape")


def test_operation_6_forms_match_the_gate() -> None:
    text = section(PRODUCER, r"6\. Gate result and CI")
    forms = by_outcome(
        re.findall(r"`([^`\n]*<one-line rationale>)`", text), "operation 6"
    )
    records = {word: f"## Verdict\n\n{form}\n" for word, form in forms.items()}
    assert_forms_match_gate(records, "operation 6")


def test_preflight_names_the_gate_and_links_its_reference() -> None:
    operation = section(PREFLIGHT, r"3\. Validate every pre-publish gate")
    gate = re.search(
        r"^#### \d+\. License verdict Pass$(.*?)(?=^#### |\Z)",
        operation,
        re.MULTILINE | re.DOTALL,
    )
    assert gate, (
        f"{PREFLIGHT}: operation 3 has no `#### <n>. License verdict Pass` gate, so a dispatch the "
        f"`{JOB}` job of {WORKFLOW} refuses passes the pre-flight. Restore the gate"
    )
    assert REFERENCE_LINK in gate[1], (
        f"{PREFLIGHT}: the License verdict gate doesn't point at `{REFERENCE_LINK}`"
    )


def preflight_block() -> str:
    """The one bash block of the pre-flight's gate reference."""
    assert (ROOT / REFERENCE).is_file(), (
        f"{REFERENCE} is missing, but {PREFLIGHT} links it"
    )
    found = re.findall(
        r"^```bash\n(.*?)^```$", read(REFERENCE), re.MULTILINE | re.DOTALL
    )
    assert len(found) == 1, (
        f"{REFERENCE}: has {len(found)} bash blocks, expected the one that evaluates the gate"
    )
    return found[0]


def test_preflight_reference_carries_the_gate_expression() -> None:
    code = "\n".join(
        re.sub(r"\s#.*", "", line)
        for line in preflight_block().splitlines()
        if not line.lstrip().startswith("#")
    )
    commands = code.replace("\\\n", " ").splitlines()
    gate = [command for command in commands if f"awk '{AWK_PROGRAM}'" in command]
    assert gate, (
        f"{REFERENCE}: no bash block runs `awk '{AWK_PROGRAM}'`, the expression the `{JOB}` job of "
        f"{WORKFLOW} uses. Copy it from the job"
    )
    # Same command, not same block: another command may read `origin/develop:` too.
    assert all("origin/develop:" in command for command in gate), (
        f"{REFERENCE}: the awk command doesn't read its record from `origin/develop:`. The job "
        "judges that tree, never the working tree"
    )
    assert "`**Pass`" in read(REFERENCE), (
        f"{REFERENCE}: doesn't name the literal `**Pass` the verdict line has to start with"
    )


# Names the job in a comment and in another key, but doesn't define it.
WORKFLOW_WITHOUT_JOB = """\
jobs:
  # license-verdict: dropped, see the license scan
  license-scan:
    runs-on: ubuntu-latest
  publish:
    needs: license-scan
"""


def workflow_fixture(kind: str) -> str | None:
    """The workflow text on `origin/develop`; None when the file is absent there."""
    if kind == "absent":
        return None
    if kind == "without-job":
        return WORKFLOW_WITHOUT_JOB
    text, key = read(WORKFLOW), f"\n  {JOB}:\n"
    assert text.count(key) == 1, f"{WORKFLOW}: expected one unquoted `{JOB}:` job key"
    quote = {"with-job": "", "single-quoted": "'", "double-quoted": '"'}[kind]
    return text.replace(key, f"\n  {quote}{JOB}{quote}:\n")


def write_tree(root: Path, workflow: str | None, records: list[str]) -> None:
    write_records(root, records)
    if workflow is not None:
        (root / WORKFLOW).parent.mkdir(parents=True)
        (root / WORKFLOW).write_text(workflow, encoding="utf-8")


@needs_tools("bash", "git", "awk", "grep", "ls", "sort", "tail")
@pytest.mark.parametrize(
    ("workflow", "records", "local", "word"),
    [
        # records: on origin/develop, None without that ref. local: in the working tree.
        pytest.param("with-job", [PASSING], None, "PASS", id="passes"),
        pytest.param("with-job", [BLOCKED, PASSING], None, "PASS", id="newest-passes"),
        pytest.param("with-job", [PASSING, BLOCKED], None, "FAIL", id="newest-blocked"),
        pytest.param("with-job", [PASSING, DELTA], None, "FAIL", id="newest-delta"),
        pytest.param(
            "with-job", [PASSING, UNBOLDED], None, "FAIL", id="newest-unbolded"
        ),
        pytest.param("with-job", [], None, "FAIL", id="no-record"),
        pytest.param("single-quoted", [PASSING], None, "PASS", id="single-quoted-key"),
        pytest.param("double-quoted", [PASSING], None, "PASS", id="double-quoted-key"),
        pytest.param("without-job", [PASSING], None, "N/A", id="no-job"),
        pytest.param("absent", [PASSING], [PASSING], "FAIL", id="no-workflow"),
        pytest.param("absent", None, [PASSING], "FAIL", id="no-ref"),
        pytest.param("with-job", [], [PASSING], "FAIL", id="record-only-local"),
        pytest.param("with-job", [BLOCKED], [PASSING], "FAIL", id="pass-only-local"),
    ],
)
def test_preflight_block_predicts_the_job(
    tmp_path: Path,
    workflow: str,
    records: list[str] | None,
    local: list[str] | None,
    word: str,
) -> None:
    # No inherited GIT_*: under a git hook, GIT_DIR would aim this at the real repository.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "guard",
        "GIT_AUTHOR_EMAIL": "guard@example.invalid",
        "GIT_COMMITTER_NAME": "guard",
        "GIT_COMMITTER_EMAIL": "guard@example.invalid",
    }

    repo, published = tmp_path / "repo", tmp_path / "published"

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", f"--git-dir={repo / '.git'}", f"--work-tree={published}", *args],
            cwd=tmp_path,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    repo.mkdir()
    published.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
    if records is not None:
        # The tree is committed to origin/develop only: HEAD, the index and the working
        # tree don't have it, so a block that reads any of those gets another answer.
        write_tree(published, workflow_fixture(workflow), records)
        git("add", "--all", "--force")
        commit = git("commit-tree", "-m", "develop", git("write-tree"))
        git("update-ref", "refs/remotes/origin/develop", commit)
        git("read-tree", "--empty")
    if local is not None:
        write_tree(repo, workflow_fixture("with-job"), local)

    result = subprocess.run(
        ["bash", "-c", preflight_block()],
        cwd=repo,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert (result.returncode, result.stderr) == (0, "")
    assert result.stdout.count("\n") == 1 and result.stdout.endswith("\n"), (
        f"{REFERENCE}: the block has to print exactly one line, got {result.stdout!r}"
    )
    assert result.stdout.split(":")[0] == word, (
        f"{REFERENCE}: the block has to report {word} here, got {result.stdout!r}"
    )
    if records is not None and workflow not in ("absent", "without-job"):
        job = run_gate_job(published)
        assert (job.returncode == 0) == (word == "PASS"), (
            f"the pre-flight reports {word}, but job `{JOB}` of {WORKFLOW} exits "
            f"{job.returncode} on the same records: {job.stdout}{job.stderr}"
        )


@pytest.mark.parametrize(
    ("text", "line", "accepted"), [case[1:] for case in CASES], ids=CASE_IDS
)
def test_mirror_reads_the_expected_verdict(
    text: str, line: str | None, accepted: bool
) -> None:
    assert (verdict_line(text), passes(text)) == (line, accepted)


@needs_tools("sh", "awk", "grep")
@pytest.mark.parametrize("text", [case[1] for case in CASES], ids=CASE_IDS)
def test_mirror_agrees_with_the_shell_pipeline(tmp_path: Path, text: str) -> None:
    record = tmp_path / "license-2026-01-01.md"
    record.write_text(text, encoding="utf-8")
    printed = subprocess.run(
        ["awk", AWK_PROGRAM, str(record)], check=True, capture_output=True
    ).stdout.decode("utf-8")
    line = verdict_line(text)
    assert printed == ("" if line is None else f"{line}\n")

    gate = subprocess.run(
        ["sh", "-c", PIPELINE],
        env={**os.environ, "latest": str(record)},
        capture_output=True,
        check=False,
    )
    assert gate.returncode in (0, 1), (
        f"the pipeline itself broke: {gate.stderr.decode()}"
    )
    assert (gate.returncode == 0) == passes(text)
