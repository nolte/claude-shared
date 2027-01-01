#!/usr/bin/env python3
"""Read a repository's verification policy and check which heavy tiers CI covers.

Implements the read side of spec/portfolio/verification-policy/:

    verification_policy.py mode [--root DIR]
        Print ``local`` or ``remote``. A missing project/portfolio.yml or a
        missing ``verification`` key prints ``local``; any other value, or a
        manifest that can't be read, exits 2 with a message naming the file.

    verification_policy.py coverage [--root DIR] COMMAND [COMMAND ...]
        For each heavy-tier command (``task test``, ``task docs``, or any other
        command line), print one tab-separated line ``<command>\t<verdict>\t<workflows>``
        where the verdict is ``pull-request`` (a workflow job that runs on a
        draft pull request runs it; comments and draft-skipping jobs don't count), ``dispatch`` (only a ``workflow_dispatch`` workflow
        runs it), or ``uncovered``. Exits 3 when any command is uncovered, so
        the caller halts and asks (§Uncovered tier); exits 2 when a workflow
        file can't be read.

A ``task <target>`` command matches a workflow step that runs the same target,
with or without flags (``task --yes test``). Any other command matches as a
substring of a step's ``run:`` text.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

MANIFEST = Path("project/portfolio.yml")
WORKFLOWS = Path(".github/workflows")
MODES = ("local", "remote")
PR_EVENTS = ("pull_request", "pull_request_target")


class PolicyError(Exception):
    """A file the policy depends on can't be read or has the wrong shape."""


def load_yaml(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise PolicyError(f"{path}: not UTF-8 ({exc.reason})") from exc
    except OSError as exc:
        raise PolicyError(f"{path}: {exc.strerror}") from exc
    try:
        value = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise PolicyError(f"{path}: not valid YAML ({exc})") from exc
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise PolicyError(f"{path}: expected a mapping at the top level")
    return value


def read_mode(root: Path) -> str:
    path = root / MANIFEST
    if not path.is_file():
        return "local"
    value = load_yaml(path).get("verification", "local")
    if value not in MODES:
        raise PolicyError(f"{path}: verification must be one of {', '.join(MODES)}, got {value!r}")
    return value


def pr_config(workflow: dict) -> tuple[set[str], bool]:
    """Return the workflow's events and whether its pull-request trigger fires on a draft.

    PyYAML reads the bare key ``on`` as the boolean True. A ``pull_request``
    trigger narrowed by ``types:`` fires on a draft's pushes only when the list
    keeps ``opened`` or ``synchronize`` (``ready_for_review`` alone never does).
    """
    on = workflow.get("on", workflow.get(True))
    if isinstance(on, str):
        return {on}, on in PR_EVENTS
    if isinstance(on, list):
        events = {str(event) for event in on}
        return events, bool(events & set(PR_EVENTS))
    if not isinstance(on, dict):
        return set(), False
    events = {str(event) for event in on}
    on_draft = False
    for event in PR_EVENTS:
        if event not in on:
            continue
        config = on[event]
        types = config.get("types") if isinstance(config, dict) else None
        if types is None or (isinstance(types, list) and {"opened", "synchronize"} & set(map(str, types))):
            on_draft = True
    return events, on_draft


def strip_comments(text: str) -> str:
    # A shell comment never runs a tier: `# task docs later` is not coverage.
    return "\n".join(re.sub(r"(?:^|\s)#.*$", "", line) for line in text.splitlines())


def job_runs(workflow: dict) -> list[tuple[list[str], bool]]:
    """Per job: its ``run:`` texts without comments, and whether it can run on a draft.

    A job whose ``if:`` mentions ``draft`` is taken as skipped on a draft pull
    request, the usual ``github.event.pull_request.draft == false`` guard.
    """
    result = []
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        return result
    for job in jobs.values():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps")
        if not isinstance(steps, list):
            continue
        texts = [
            strip_comments(step["run"]) for step in steps if isinstance(step, dict) and isinstance(step.get("run"), str)
        ]
        result.append((texts, "draft" not in str(job.get("if", ""))))
    return result


def matcher(command: str):
    words = command.split()
    if len(words) == 2 and words[0] == "task":
        target = re.escape(words[1])
        pattern = re.compile(rf"(?:^|[\s;&|]|\$\()task(?:\s+-{{1,2}}[\w-]+)*\s+{target}(?=\s|$|[;&|)])", re.M)
        return pattern.search
    return lambda text: command in text


def coverage(root: Path, commands: list[str]) -> list[tuple[str, str, list[str]]]:
    workflows = []
    directory = root / WORKFLOWS
    if directory.is_dir():
        for path in sorted(directory.iterdir()):
            if path.suffix in (".yml", ".yaml") and path.is_file():
                workflows.append((path.name, load_yaml(path)))
    rows = []
    for command in commands:
        found = matcher(command)
        on_pr, on_dispatch = [], []
        for name, workflow in workflows:
            events, pr_on_draft = pr_config(workflow)
            for texts, job_on_draft in job_runs(workflow):
                if not any(found(text) for text in texts):
                    continue
                if pr_on_draft and job_on_draft:
                    on_pr.append(name)
                elif "workflow_dispatch" in events:
                    on_dispatch.append(name)
        if on_pr:
            rows.append((command, "pull-request", sorted(set(on_pr))))
        elif on_dispatch:
            rows.append((command, "dispatch", sorted(set(on_dispatch))))
        else:
            rows.append((command, "uncovered", []))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="op", required=True)
    mode_p = sub.add_parser("mode", help="print local or remote")
    mode_p.add_argument("--root", type=Path, default=Path("."))
    cov_p = sub.add_parser("coverage", help="check which commands a workflow runs")
    cov_p.add_argument("--root", type=Path, default=Path("."))
    cov_p.add_argument("commands", nargs="+")
    args = parser.parse_args(argv)
    try:
        if args.op == "mode":
            print(read_mode(args.root))
            return 0
        rows = coverage(args.root, [" ".join(c.split()) for c in args.commands])
    except PolicyError as exc:
        print(f"verification_policy: {exc}", file=sys.stderr)
        return 2
    for command, verdict, names in rows:
        print(f"{command}\t{verdict}\t{','.join(names) or '-'}")
    return 3 if any(verdict == "uncovered" for _, verdict, _ in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
