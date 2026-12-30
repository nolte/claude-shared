#!/usr/bin/env python3
"""Watch a pull request or a dispatched workflow run and print one status line per state change.

The single background observer of wait mode (references/wait-mode.md). It prints a line only when
the watched state changes, never once per poll, and each line names the change, the next expected
event, and an estimated remaining time: the median duration, queue wait included, of the last
ESTIMATE_WINDOW successful runs of the same workflow (from queueing to the last job's completion),
minus the time the current run has already taken. Without such runs the line says that no estimate is available.

Usage:
  watch.py pr <number> [--until green|merged] [--interval S] [--max-minutes M]
  watch.py run <run-id> [--until started|completed] [--interval S] [--max-minutes M]
  watch.py line --pr <number> [--last-key KEY]

`line` is the one-shot form for merge-train.sh: it prints the state key on the first line and, when
the key differs from --last-key, the status line on the second.

Exit codes:
  0  the target state was reached (pr: merged, or all checks green with --until green;
     run: started, or completed with success)
  1  stopped: a required check failed, a merge conflict, the PR closed unmerged, or the run ended
     without success; with --until started, a run cancelled before it started (superseded)
  2  usage or environment error, or ERROR_LIMIT consecutive failed reads (gh unreachable, not
     authenticated, run outside a git checkout)
  3  wait cap reached with the target state not reached
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

ESTIMATE_WINDOW = 10
MIN_INTERVAL = 60
DEFAULT_MAX_MINUTES = 30
MAX_MAX_MINUTES = 120
ERROR_LIMIT = 3
# gh 2.96: "no checks reported on the '<branch>' branch", with --required "no required checks reported …".
NO_CHECKS = re.compile(r"no (required )?checks reported")
RUN_ID = re.compile(r"/actions/runs/(\d+)")


class GhError(RuntimeError):
    """A gh call failed; the watcher treats it as transient."""


def run_gh(args: list[str], ok_codes: tuple[int, ...] = (0,)) -> str:
    try:
        proc = subprocess.run(["gh", *args], capture_output=True, text=True, check=False)
    except UnicodeDecodeError as exc:
        raise GhError(f"gh {' '.join(args)} returned undecodable output: {exc}") from exc
    if proc.returncode not in ok_codes:
        raise GhError(proc.stderr.strip() or f"gh {' '.join(args)} exited {proc.returncode}")
    return proc.stdout


Gh = Callable[[list[str], tuple[int, ...]], str]


def load_json(raw: str, kind: type) -> dict | list:
    """Parse gh's JSON output and check its top-level shape.

    A wrong shape raises ValueError, which the watcher treats like any failed read.
    """
    value = json.loads(raw)
    if not isinstance(value, kind):
        raise ValueError(f"gh returned {type(value).__name__}, expected {kind.__name__}")
    return value


def parse_time(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def median_seconds(durations: list[float]) -> float | None:
    """Median of the given durations, or None without history."""
    return statistics.median(durations) if durations else None


def remaining_seconds(median: float, elapsed: float) -> float:
    return max(0.0, median - elapsed)


def format_eta(seconds: float | None) -> str:
    if seconds is None:
        return "no estimate available"
    return f"~{max(1, math.ceil(seconds / 60))} min"


@dataclass
class Estimator:
    """Median duration per workflow from its last successful runs; cached for one watcher's life."""

    gh: Gh
    window: int = ESTIMATE_WINDOW
    _medians: dict[int, float | None] = field(default_factory=dict)
    _runs: dict[int, dict] = field(default_factory=dict)

    def median(self, workflow_id: int, exclude_run: int | None = None) -> float | None:
        """Median for the workflow, or None without history or when the history can't be read now.

        A failed read is not cached, so the next line tries again; it never stops the watcher.
        """
        try:
            return self._median(workflow_id, exclude_run)
        except (GhError, ValueError, KeyError):
            return None

    def _median(self, workflow_id: int, exclude_run: int | None) -> float | None:
        if workflow_id not in self._medians:
            raw = self.gh(
                [
                    "api",
                    f"repos/{{owner}}/{{repo}}/actions/workflows/{workflow_id}/runs"
                    f"?status=success&per_page={self.window + 1}",
                ],
                (0,),
            )
            runs = [r for r in load_json(raw, dict).get("workflow_runs", []) if r.get("id") != exclude_run]
            durations = []
            for r in runs[: self.window]:
                finished = self.finished_at(int(r["id"]))
                if finished is not None:
                    durations.append(finished - parse_time(r["created_at"]))
            self._medians[workflow_id] = median_seconds(durations)
        return self._medians[workflow_id]

    def finished_at(self, run_id: int) -> float | None:
        """When the run's last job completed.

        A run's updated_at moves on any later change to the run (months later, in practice), so it
        doesn't measure completion; the jobs' completed_at does.
        """
        raw = self.gh(["api", f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}/jobs?per_page=100"], (0,))
        done = [parse_time(j["completed_at"]) for j in load_json(raw, dict).get("jobs", []) if j.get("completed_at")]
        return max(done) if done else None

    def run(self, run_id: int) -> dict:
        if run_id not in self._runs:
            self._runs[run_id] = load_json(
                self.gh(["api", f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}"], (0,)), dict
            )
        return self._runs[run_id]

    def remaining_for_runs(self, run_ids: list[int], now: float) -> tuple[float | None, str | None]:
        """Longest remaining time over the given runs and the workflow it belongs to.

        Returns (None, name) when any of the runs' workflows has no successful history.
        """
        longest, slowest = 0.0, None
        for run_id in run_ids:
            try:
                info = self.run(run_id)
            except (GhError, ValueError, KeyError):
                return None, None
            name = info.get("name") or str(run_id)
            median = self.median(int(info["workflow_id"]), exclude_run=run_id)
            if median is None:
                return None, name
            left = remaining_seconds(median, now - parse_time(info["created_at"]))
            if slowest is None or left > longest:
                longest, slowest = left, name
        return longest, slowest


@dataclass(frozen=True)
class PrSnapshot:
    number: int
    state: str
    merge_state: str
    merge_commit: str
    is_draft: bool
    green: tuple[str, ...]
    pending: tuple[str, ...]
    failed: tuple[str, ...]
    required_failed: tuple[str, ...]
    required_cancelled: tuple[str, ...]
    pending_runs: tuple[int, ...]
    registered: bool = True  # any check at all, skipped and cancelled ones included

    def key(self) -> str:
        """The fields the status line shows; a merge-state move the line doesn't show is no change."""
        return "|".join(
            [
                self.state,
                self.merge_state if self.merge_state in ("BEHIND", "DIRTY") else "",
                "draft" if self.is_draft else "ready",
                ",".join(self.green),
                ",".join(self.pending),
                ",".join(self.failed),
                ",".join(self.required_failed),
                ",".join(self.required_cancelled),
                "registered" if self.registered else "none",
            ]
        )

    @property
    def no_checks(self) -> bool:
        return not self.registered


def read_checks(gh: Gh, args: list[str]) -> list[dict]:
    """Checks of a PR; none registered yet is an empty list, any other gh failure raises.

    gh pr checks exits 8 while a check is pending and 1 both for "no checks reported" and for a
    real failure (network, auth), so exit 1 is accepted only with that message.
    """
    try:
        raw = gh(args, (0, 8))
    except GhError as exc:
        if NO_CHECKS.search(str(exc)):
            return []
        raise
    return load_json(raw or "[]", list)


def read_pr(gh: Gh, number: int) -> PrSnapshot:
    view = load_json(
        gh(["pr", "view", str(number), "--json", "state,mergeStateStatus,mergeCommit,isDraft"], (0,)), dict
    )
    checks = read_checks(gh, ["pr", "checks", str(number), "--json", "name,bucket,link"])
    required = read_checks(gh, ["pr", "checks", str(number), "--required", "--json", "name,bucket"])
    green, pending, failed, runs = [], [], [], []
    for check in checks:
        bucket, name = check.get("bucket"), check.get("name", "")
        if bucket == "pass":
            green.append(name)
        elif bucket == "pending":
            pending.append(name)
            match = RUN_ID.search(check.get("link") or "")
            if match and int(match.group(1)) not in runs:
                runs.append(int(match.group(1)))
        elif bucket == "fail":
            failed.append(name)
    return PrSnapshot(
        number=number,
        state=view.get("state", ""),
        merge_state=view.get("mergeStateStatus", ""),
        merge_commit=(view.get("mergeCommit") or {}).get("oid", ""),
        is_draft=bool(view.get("isDraft")),
        green=tuple(sorted(green)),
        pending=tuple(sorted(pending)),
        failed=tuple(sorted(failed)),
        required_failed=tuple(sorted(c.get("name", "") for c in required if c.get("bucket") == "fail")),
        required_cancelled=tuple(sorted(c.get("name", "") for c in required if c.get("bucket") == "cancel")),
        pending_runs=tuple(runs),
        registered=bool(checks),
    )


def describe_pr(snap: PrSnapshot, estimator: Estimator, now: float) -> str:
    head = f"#{snap.number}"
    if snap.state == "MERGED":
        return f"{head} merged as {snap.merge_commit[:9]}; next: none"
    if snap.state == "CLOSED":
        return f"{head} closed without merge; next: none"
    if snap.required_failed:
        return f"{head} required check failed: {', '.join(snap.required_failed)}; next: classify with workflow-health-triage"
    if snap.merge_state == "DIRTY":
        return f"{head} merge conflict with develop; next: the operator resolves it"
    if snap.required_cancelled:
        return f"{head} required check cancelled: {', '.join(snap.required_cancelled)}; next: rerun it"
    if snap.no_checks:
        return f"{head} no checks reported yet; next: checks register"
    total = len(snap.green) + len(snap.pending) + len(snap.failed)
    progress = f"{len(snap.green)}/{total} checks green"
    red = f", non-required red: {', '.join(snap.failed)}" if snap.failed else ""
    if snap.pending:
        shown = ", ".join(snap.pending[:3]) + (", …" if len(snap.pending) > 3 else "")
        left, slowest = (
            estimator.remaining_for_runs(list(snap.pending_runs), now) if snap.pending_runs else (None, None)
        )
        what = f"{slowest} finishes" if slowest else "the running checks finish"
        return f"{head} {progress}, {len(snap.pending)} running ({shown}){red}; next: {what}, {format_eta(left)}"
    if snap.merge_state == "BEHIND":
        nxt = "branch update onto develop"
    elif snap.is_draft:
        nxt = "flip to ready"
    else:
        nxt = "merge"
    return f"{head} {progress}{red}; next: {nxt}"


def decide_pr(snap: PrSnapshot, until: str) -> int | None:
    if snap.state == "MERGED":
        return 0
    if snap.state == "CLOSED" or snap.required_failed or snap.merge_state == "DIRTY" or snap.required_cancelled:
        return 1
    if until == "green" and not snap.pending and not snap.no_checks:
        return 0
    return None


@dataclass(frozen=True)
class RunSnapshot:
    run_id: int
    name: str
    status: str
    conclusion: str
    started: bool
    workflow_id: int
    created_at: float
    url: str

    def key(self) -> str:
        return f"{self.status}|{self.conclusion}"


def run_started(status: str, conclusion: str, jobs: list[dict] | None) -> bool:
    """Whether the run left the queue.

    A run cancelled while queued has no job that executed a step (measured: 26 of 40 cancelled
    runs had no job at all, 8 had jobs without steps, 6 had run steps); run_started_at doesn't
    tell, since GitHub keeps it equal to created_at even for runs that ran. `jobs` is read only for
    a cancelled run.
    """
    if status == "in_progress":
        return True
    if status != "completed":
        return False
    if conclusion != "cancelled":
        return True
    return any(job.get("steps") for job in jobs or [])


def read_run(gh: Gh, run_id: int) -> RunSnapshot:
    info = load_json(gh(["api", f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}"], (0,)), dict)
    created = info.get("created_at", "")
    status, conclusion = info.get("status", ""), info.get("conclusion") or ""
    jobs = None
    if status == "completed" and conclusion == "cancelled":
        raw = gh(["api", f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}/jobs?per_page=100"], (0,))
        jobs = load_json(raw, dict).get("jobs", [])
    return RunSnapshot(
        run_id=run_id,
        name=info.get("name") or str(run_id),
        status=status,
        conclusion=conclusion,
        started=run_started(status, conclusion, jobs),
        workflow_id=int(info.get("workflow_id") or 0),
        created_at=parse_time(created) if created else 0.0,
        url=info.get("html_url", ""),
    )


def describe_run(snap: RunSnapshot, estimator: Estimator, now: float) -> str:
    head = f"run {snap.run_id} ({snap.name})"
    if snap.status == "completed":
        if snap.conclusion == "cancelled" and not snap.started:
            return f"{head} cancelled before it started (superseded); next: re-dispatch decision"
        nxt = "none" if snap.conclusion == "success" else "classify with workflow-health-triage"
        return f"{head} completed: {snap.conclusion}; next: {nxt}"
    median = estimator.median(snap.workflow_id, exclude_run=snap.run_id) if snap.workflow_id else None
    eta = format_eta(None if median is None else remaining_seconds(median, now - snap.created_at))
    nxt = "start" if snap.status in ("queued", "waiting", "pending", "requested") else "completion"
    return f"{head} {snap.status}; next: {nxt}, {eta} to completion"


def decide_run(snap: RunSnapshot, until: str) -> int | None:
    if until == "started" and snap.started:
        return 0
    if snap.status == "completed":
        return 0 if snap.conclusion == "success" else 1
    return None


def watch(
    read: Callable[[], object],
    describe: Callable[[object], str],
    decide: Callable[[object], int | None],
    *,
    interval: float,
    max_minutes: float,
    out: Callable[[str], None],
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.time,
) -> int:
    """Poll quietly; print one line per state change; return the exit code of the first decision."""
    deadline = clock() + max_minutes * 60
    last_key, errors = None, 0
    while True:
        try:
            snap = read()
            errors = 0
        except (GhError, ValueError, KeyError) as exc:
            snap, errors = None, errors + 1
            if errors >= ERROR_LIMIT:
                first = str(exc).splitlines()[0] if str(exc) else type(exc).__name__
                out(
                    f"cannot read the watched state ({errors} reads in a row failed: {first}); next: fix gh and re-invoke"
                )
                return 2
        if snap is not None:
            key = snap.key()
            if key != last_key:
                try:
                    line = describe(snap)
                except (GhError, ValueError, KeyError):
                    line = None  # retried on the next read, since last_key stays
                if line is not None:
                    out(line)
                    last_key = key
            code = decide(snap)
            if code is not None:
                return code
        if clock() >= deadline:
            out(f"wait cap of {max_minutes:g} min reached; next: re-invoke or report the pending state")
            return 3
        sleep(interval)


def main(argv: list[str] | None = None, gh: Gh = run_gh) -> int:
    parser = argparse.ArgumentParser(prog="watch.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode, untils, default in (
        ("pr", ("green", "merged"), "merged"),
        ("run", ("started", "completed"), "completed"),
    ):
        p = sub.add_parser(mode)
        p.add_argument("target", type=int)
        p.add_argument("--until", choices=untils, default=default)
        p.add_argument("--interval", type=int, default=MIN_INTERVAL)
        p.add_argument("--max-minutes", type=float, default=DEFAULT_MAX_MINUTES)
    line = sub.add_parser("line")
    line.add_argument("--pr", type=int, required=True)
    line.add_argument("--last-key", default="")
    args = parser.parse_args(argv)

    if shutil.which("gh") is None and gh is run_gh:
        print("gh is required", file=sys.stderr)
        return 2
    estimator = Estimator(gh)

    def out(text: str) -> None:
        print(text, flush=True)

    if args.mode == "line":
        try:
            snap = read_pr(gh, args.pr)
        except (GhError, ValueError, KeyError) as exc:
            print(f"cannot read #{args.pr}: {exc}", file=sys.stderr)
            return 2
        out(snap.key())
        if snap.key() != args.last_key:
            out(describe_pr(snap, estimator, time.time()))
        return 0

    if args.interval < MIN_INTERVAL:
        print(f"--interval must be at least {MIN_INTERVAL} seconds", file=sys.stderr)
        return 2
    if not 0 < args.max_minutes <= MAX_MAX_MINUTES:
        print(f"--max-minutes must be above 0 and at most {MAX_MAX_MINUTES}", file=sys.stderr)
        return 2
    if args.mode == "pr":
        return watch(
            lambda: read_pr(gh, args.target),
            lambda s: describe_pr(s, estimator, time.time()),
            lambda s: decide_pr(s, args.until),
            interval=args.interval,
            max_minutes=args.max_minutes,
            out=out,
        )
    return watch(
        lambda: read_run(gh, args.target),
        lambda s: describe_run(s, estimator, time.time()),
        lambda s: decide_run(s, args.until),
        interval=args.interval,
        max_minutes=args.max_minutes,
        out=out,
    )


if __name__ == "__main__":
    sys.exit(main())
