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
        where the verdict is ``pull-request`` (a workflow triggered by a pull
        request runs it), ``dispatch`` (only a ``workflow_dispatch`` workflow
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


def triggers(workflow: dict) -> set[str]:
    # PyYAML reads the bare key `on` as the boolean True.
    on = workflow.get("on", workflow.get(True))
    if isinstance(on, str):
        return {on}
    if isinstance(on, list):
        return {str(event) for event in on}
    if isinstance(on, dict):
        return {str(event) for event in on}
    return set()


def run_texts(workflow: dict) -> list[str]:
    texts = []
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        return texts
    for job in jobs.values():
        steps = job.get("steps") if isinstance(job, dict) else None
        if not isinstance(steps, list):
            continue
        for step in steps:
            if isinstance(step, dict) and isinstance(step.get("run"), str):
                texts.append(step["run"])
    return texts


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
            if not any(found(text) for text in run_texts(workflow)):
                continue
            events = triggers(workflow)
            if events & set(PR_EVENTS):
                on_pr.append(name)
            elif "workflow_dispatch" in events:
                on_dispatch.append(name)
        if on_pr:
            rows.append((command, "pull-request", on_pr))
        elif on_dispatch:
            rows.append((command, "dispatch", on_dispatch))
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
