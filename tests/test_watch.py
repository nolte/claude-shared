"""Tests for skills/pull-request-merge/scripts/watch.py, the single background watcher of wait mode.

F-20 (project/features/visible-waiting-status-lines.md): one line per state change, none while the
state holds, each line naming the next expected event with a median-based estimate.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "pull-request-merge" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import watch as w  # noqa: E402

T0 = "2026-12-10T10:00:00Z"


def iso(minutes: float) -> str:
    return f"2026-12-10T{10 + int(minutes // 60):02d}:{int(minutes % 60):02d}:{int(round((minutes % 1) * 60)):02d}Z"


class Exit:
    """A gh process outcome: the fake applies the caller's accepted exit codes like run_gh does."""

    def __init__(self, code: int, stdout: str = "", stderr: str = ""):
        self.code, self.stdout, self.stderr = code, stdout, stderr


# What gh 2.96 prints for a PR without registered checks (exit 1, empty stdout).
NO_CHECKS_EXIT = Exit(1, "", "no checks reported on the 'feat/x' branch")


class FakeGh:
    """Answers gh calls from a routing table of exact argument tuples; records every call."""

    def __init__(self, routes: dict[tuple[str, ...], object]):
        self.routes = routes
        self.calls: list[tuple[str, ...]] = []

    def __call__(self, args: list[str], ok_codes: tuple[int, ...] = (0,)) -> str:
        key = tuple(args)
        self.calls.append(key)
        if key not in self.routes:
            raise w.GhError(f"unrouted: {key}")
        value = self.routes[key]
        if isinstance(value, Exception):
            raise value
        if isinstance(value, Exit):
            if value.code not in ok_codes:
                raise w.GhError(value.stderr or f"exit {value.code}")
            return value.stdout
        return value if isinstance(value, str) else json.dumps(value)


def history(workflow_id: int, runs: list[tuple[int, float]]) -> dict[tuple[str, ...], object]:
    """Routes for a workflow's successful runs: (run id, minutes from queueing to last job)."""
    routes: dict[tuple[str, ...], object] = {
        (
            "api",
            f"repos/{{owner}}/{{repo}}/actions/workflows/{workflow_id}/runs"
            f"?status=success&per_page={w.ESTIMATE_WINDOW + 1}",
        ): {"workflow_runs": [{"id": rid, "created_at": T0, "updated_at": "2027-05-01T00:00:00Z"} for rid, _ in runs]},
    }
    for rid, minutes in runs:
        routes[("api", f"repos/{{owner}}/{{repo}}/actions/runs/{rid}/jobs?per_page=100")] = {
            "jobs": [{"completed_at": iso(minutes / 2)}, {"completed_at": iso(minutes)}]
        }
    return routes


# --- estimate -----------------------------------------------------------------------------------


def test_median_and_eta_formatting():
    assert w.median_seconds([]) is None
    assert w.median_seconds([60, 600, 120]) == 120
    assert w.format_eta(None) == "no estimate available"
    assert w.format_eta(0) == "~1 min"
    assert w.format_eta(61) == "~2 min"
    assert w.remaining_seconds(300, 400) == 0.0


def test_estimator_measures_queue_to_last_job_not_updated_at():
    # updated_at sits months later on every run; the median must come from the jobs.
    gh = FakeGh(history(7, [(1, 4), (2, 6), (3, 8)]))
    assert w.Estimator(gh).median(7) == pytest.approx(6 * 60)


def test_estimator_excludes_the_watched_run_and_caches():
    gh = FakeGh(history(7, [(1, 4), (2, 6), (3, 100)]))
    est = w.Estimator(gh)
    assert est.median(7, exclude_run=3) == pytest.approx(5 * 60)
    calls = len(gh.calls)
    est.median(7, exclude_run=3)
    assert len(gh.calls) == calls


def test_estimator_without_history_is_none():
    gh = FakeGh(history(7, []))
    assert w.Estimator(gh).median(7) is None


# --- pull request -------------------------------------------------------------------------------


def pr_routes(
    number: int, *, state="OPEN", merge_state="BLOCKED", draft=False, checks=(), required=(), merge_commit=""
) -> dict[tuple[str, ...], object]:
    return {
        ("pr", "view", str(number), "--json", "state,mergeStateStatus,mergeCommit,isDraft"): {
            "state": state,
            "mergeStateStatus": merge_state,
            "isDraft": draft,
            "mergeCommit": {"oid": merge_commit} if merge_commit else None,
        },
        ("pr", "checks", str(number), "--json", "name,bucket,link"): list(checks),
        ("pr", "checks", str(number), "--required", "--json", "name,bucket"): list(required),
    }


def check(name: str, bucket: str, run: int = 0) -> dict:
    return {"name": name, "bucket": bucket, "link": f"https://github.com/o/r/actions/runs/{run}/job/1" if run else ""}


def test_pending_line_names_slowest_workflow_and_estimate():
    routes = pr_routes(5, checks=[check("lint", "pass"), check("test", "pending", 900), check("docs", "pending", 901)])
    routes[("api", "repos/{owner}/{repo}/actions/runs/900")] = {"name": "ci", "workflow_id": 7, "created_at": T0}
    routes[("api", "repos/{owner}/{repo}/actions/runs/901")] = {"name": "docs", "workflow_id": 8, "created_at": T0}
    routes.update(history(7, [(1, 10), (2, 10)]))
    routes.update(history(8, [(3, 2), (4, 2)]))
    gh = FakeGh(routes)
    snap = w.read_pr(gh, 5)
    now = w.parse_time(iso(4))
    line = w.describe_pr(snap, w.Estimator(gh), now)
    assert line == "#5 1/3 checks green, 2 running (docs, test); next: ci finishes, ~6 min"
    assert w.decide_pr(snap, "merged") is None


def test_pending_without_history_says_no_estimate():
    routes = pr_routes(5, checks=[check("test", "pending", 900)])
    routes[("api", "repos/{owner}/{repo}/actions/runs/900")] = {"name": "ci", "workflow_id": 7, "created_at": T0}
    routes.update(history(7, []))
    gh = FakeGh(routes)
    line = w.describe_pr(w.read_pr(gh, 5), w.Estimator(gh), w.parse_time(iso(1)))
    assert line.endswith("next: ci finishes, no estimate available")


@pytest.mark.parametrize(
    ("kwargs", "line", "code_merged", "code_green"),
    [
        (
            dict(state="MERGED", merge_state="UNKNOWN", merge_commit="abcdef1234567"),
            "#5 merged as abcdef123; next: none",
            0,
            0,
        ),
        (dict(state="CLOSED"), "#5 closed without merge; next: none", 1, 1),
        (
            dict(checks=[check("test", "fail")], required=[{"name": "test", "bucket": "fail"}]),
            "#5 required check failed: test; next: classify with workflow-health-triage",
            1,
            1,
        ),
        (dict(merge_state="DIRTY"), "#5 merge conflict with develop; next: the operator resolves it", 1, 1),
        (
            dict(merge_state="CLEAN", draft=True, checks=[check("test", "pass")]),
            "#5 1/1 checks green; next: flip to ready",
            None,
            0,
        ),
        (
            dict(merge_state="BEHIND", checks=[check("test", "pass")]),
            "#5 1/1 checks green; next: branch update onto develop",
            None,
            0,
        ),
        (
            dict(merge_state="UNSTABLE", checks=[check("test", "pass"), check("audit", "fail")]),
            "#5 1/2 checks green, non-required red: audit; next: merge",
            None,
            0,
        ),
    ],
)
def test_pr_terminal_and_ready_states(kwargs, line, code_merged, code_green):
    gh = FakeGh(pr_routes(5, **kwargs))
    snap = w.read_pr(gh, 5)
    assert w.describe_pr(snap, w.Estimator(gh), 0) == line
    assert w.decide_pr(snap, "merged") == code_merged
    assert w.decide_pr(snap, "green") == code_green


def test_no_checks_reported_yet_is_waiting_not_green():
    routes = pr_routes(5, merge_state="BLOCKED")
    routes[("pr", "checks", "5", "--json", "name,bucket,link")] = NO_CHECKS_EXIT
    routes[("pr", "checks", "5", "--required", "--json", "name,bucket")] = NO_CHECKS_EXIT
    gh = FakeGh(routes)
    snap = w.read_pr(gh, 5)
    assert w.describe_pr(snap, w.Estimator(gh), 0) == "#5 no checks reported yet; next: checks register"
    assert w.decide_pr(snap, "green") is None


def test_repo_without_required_checks_is_not_a_read_error():
    # gh 2.96 wording for --required when the branch has no required check.
    routes = pr_routes(5, merge_state="CLEAN", checks=[check("lint", "pass")])
    routes[("pr", "checks", "5", "--required", "--json", "name,bucket")] = Exit(
        1, "", "no required checks reported on the 'feat/x' branch"
    )
    gh = FakeGh(routes)
    snap = w.read_pr(gh, 5)
    assert w.describe_pr(snap, w.Estimator(gh), 0) == "#5 1/1 checks green; next: merge"
    assert w.decide_pr(snap, "green") == 0


def test_only_skipped_checks_count_as_registered():
    gh = FakeGh(pr_routes(5, merge_state="CLEAN", checks=[check("docs", "skipping")]))
    snap = w.read_pr(gh, 5)
    assert not snap.no_checks
    assert w.decide_pr(snap, "green") == 0
    routes = pr_routes(5, merge_state="CLEAN")
    routes[("pr", "checks", "5", "--json", "name,bucket,link")] = NO_CHECKS_EXIT
    routes[("pr", "checks", "5", "--required", "--json", "name,bucket")] = NO_CHECKS_EXIT
    assert w.read_pr(FakeGh(routes), 5).key() != snap.key()  # the line changes, so the key must


def test_other_checks_failure_is_a_read_error_not_an_empty_list():
    routes = pr_routes(5)
    routes[("pr", "checks", "5", "--json", "name,bucket,link")] = Exit(1, "", "HTTP 502: Bad Gateway")
    with pytest.raises(w.GhError):
        w.read_pr(FakeGh(routes), 5)


def test_cancelled_required_check_is_not_green():
    gh = FakeGh(pr_routes(5, checks=[check("test", "cancel")], required=[{"name": "test", "bucket": "cancel"}]))
    snap = w.read_pr(gh, 5)
    assert w.describe_pr(snap, w.Estimator(gh), 0) == "#5 required check cancelled: test; next: rerun it"
    assert w.decide_pr(snap, "green") == 1


def test_merge_state_move_the_line_does_not_show_is_no_change():
    keys = {
        w.read_pr(FakeGh(pr_routes(5, merge_state=ms, checks=[check("test", "pending")])), 5).key()
        for ms in ("BLOCKED", "UNKNOWN", "UNSTABLE")
    }
    assert len(keys) == 1
    behind = w.read_pr(FakeGh(pr_routes(5, merge_state="BEHIND", checks=[check("test", "pending")])), 5).key()
    assert behind not in keys


def test_estimator_read_failure_gives_no_estimate_and_is_retried():
    routes = pr_routes(5, checks=[check("test", "pending", 900)])
    routes[("api", "repos/{owner}/{repo}/actions/runs/900")] = w.GhError("HTTP 502")
    gh = FakeGh(routes)
    est = w.Estimator(gh)
    line = w.describe_pr(w.read_pr(gh, 5), est, 0)
    assert line.endswith("next: the running checks finish, no estimate available")
    gh.routes[("api", "repos/{owner}/{repo}/actions/workflows/7/runs?status=success&per_page=11")] = w.GhError("502")
    assert est.median(7) is None
    gh.routes.update(history(7, [(1, 4)]))
    assert est.median(7) == pytest.approx(4 * 60)  # the failure wasn't cached


def test_wrong_json_shape_is_a_read_error():
    routes = pr_routes(5)
    routes[("pr", "view", "5", "--json", "state,mergeStateStatus,mergeCommit,isDraft")] = "[]"
    with pytest.raises(ValueError, match="expected dict"):
        w.read_pr(FakeGh(routes), 5)


# --- the loop: one line per change, none while the state holds ------------------------------------


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


class Snap:
    def __init__(self, key: str):
        self._key = key

    def key(self) -> str:
        return self._key


def run_loop(sequence, decide=lambda s: 0 if s.key() == "done" else None, max_minutes=60):
    states = iter(sequence)
    clock, lines = Clock(), []

    def read():
        item = next(states)
        if isinstance(item, Exception):
            raise item
        return Snap(item)

    code = w.watch(
        read,
        lambda s: f"line {s.key()}",
        decide,
        interval=60,
        max_minutes=max_minutes,
        out=lines.append,
        sleep=clock.sleep,
        clock=clock,
    )
    return code, lines


def test_unchanged_state_prints_nothing_and_each_change_one_line():
    code, lines = run_loop(["a", "a", "a", "b", "b", "a", "done"])
    assert code == 0
    assert lines == ["line a", "line b", "line a", "line done"]


def test_transient_gh_error_prints_nothing_and_keeps_watching():
    code, lines = run_loop(["a", w.GhError("502"), "a", "done"])
    assert (code, lines) == (0, ["line a", "line done"])


def test_cap_reached_returns_3_with_one_line():
    code, lines = run_loop(["a"] * 10, decide=lambda s: None, max_minutes=3)
    assert code == 3
    assert lines[0] == "line a"
    assert lines[-1].startswith("wait cap of 3 min reached")
    assert len(lines) == 2


def test_persistent_read_failure_exits_2_after_error_limit():
    code, lines = run_loop([w.GhError("unable to expand placeholder in path")] * 10, decide=lambda s: None)
    assert code == 2
    assert len(lines) == 1 and lines[0].startswith(
        f"cannot read the watched state ({w.ERROR_LIMIT} reads in a row failed"
    )


def test_describe_failure_prints_nothing_and_retries_next_read():
    calls = []

    def describe(s):
        calls.append(s.key())
        if len(calls) == 1:
            raise w.GhError("502")
        return f"line {s.key()}"

    states = iter(["a", "a", "done"])
    clock, lines = Clock(), []
    code = w.watch(
        lambda: Snap(next(states)),
        describe,
        lambda s: 0 if s.key() == "done" else None,
        interval=60,
        max_minutes=60,
        out=lines.append,
        sleep=clock.sleep,
        clock=clock,
    )
    assert (code, lines) == (0, ["line a", "line done"])


def test_pr_loop_against_fake_gh_reports_each_transition_once():
    pending = pr_routes(5, checks=[check("test", "pending", 900)])
    pending[("api", "repos/{owner}/{repo}/actions/runs/900")] = {"name": "ci", "workflow_id": 7, "created_at": T0}
    pending.update(history(7, [(1, 10)]))
    green = pr_routes(5, merge_state="CLEAN", checks=[check("test", "pass")])
    merged = pr_routes(5, state="MERGED", merge_state="UNKNOWN", checks=[check("test", "pass")], merge_commit="f" * 40)
    script = [pending, pending, pending, green, green, merged]
    gh = FakeGh({})
    est = w.Estimator(gh)
    clock, lines = Clock(), []

    def read():
        gh.routes = script.pop(0) if len(script) > 1 else script[0]
        return w.read_pr(gh, 5)

    code = w.watch(
        read,
        lambda s: w.describe_pr(s, est, w.parse_time(iso(2))),
        lambda s: w.decide_pr(s, "merged"),
        interval=60,
        max_minutes=60,
        out=lines.append,
        sleep=clock.sleep,
        clock=clock,
    )
    assert code == 0
    assert lines == [
        "#5 0/1 checks green, 1 running (test); next: ci finishes, ~8 min",
        "#5 1/1 checks green; next: merge",
        "#5 merged as fffffffff; next: none",
    ]
    foreground = [c for c in gh.calls if c[:2] == ("pr", "checks")]
    assert len(foreground) == 2 * 6  # every read is the watcher's own; nothing else polls


# --- dispatched workflow run --------------------------------------------------------------------


def run_route(run_id: int, status: str, conclusion: str | None = None, started: str = T0, created: str = T0):
    return {
        ("api", f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}"): {
            "name": "release-publish",
            "status": status,
            "conclusion": conclusion,
            "workflow_id": 9,
            "created_at": created,
            "run_started_at": started,
            "html_url": "u",
        }
    }


def test_run_queued_then_started_until_started():
    gh = FakeGh({**run_route(42, "queued"), **history(9, [(1, 6)])})
    snap = w.read_run(gh, 42)
    assert (
        w.describe_run(snap, w.Estimator(gh), w.parse_time(iso(1)))
        == "run 42 (release-publish) queued; next: start, ~5 min to completion"
    )
    assert w.decide_run(snap, "started") is None
    gh.routes.update(run_route(42, "in_progress", started=iso(1)))
    assert w.decide_run(w.read_run(gh, 42), "started") == 0
    assert w.decide_run(w.read_run(gh, 42), "completed") is None


def jobs_route(run_id: int, jobs: list[dict]):
    return {("api", f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}/jobs?per_page=100"): {"jobs": jobs}}


# GitHub keeps run_started_at equal to created_at for every run (measured on 200 runs), so the
# fixtures below keep them equal too; only the jobs tell whether the run ran.
@pytest.mark.parametrize("jobs", [[], [{"name": "publish", "steps": []}]])
def test_run_cancelled_in_queue_is_superseded(jobs):
    gh = FakeGh({**run_route(42, "completed", "cancelled"), **jobs_route(42, jobs)})
    snap = w.read_run(gh, 42)
    assert not snap.started
    assert (
        w.describe_run(snap, w.Estimator(gh), 0)
        == "run 42 (release-publish) cancelled before it started (superseded); next: re-dispatch decision"
    )
    assert w.decide_run(snap, "started") == 1
    assert w.decide_run(snap, "completed") == 1


def test_run_cancelled_after_start_is_not_superseded():
    gh = FakeGh(
        {
            **run_route(42, "completed", "cancelled"),
            **jobs_route(42, [{"name": "publish", "steps": [{"name": "Set up job"}]}]),
        }
    )
    snap = w.read_run(gh, 42)
    assert snap.started
    assert w.describe_run(snap, w.Estimator(gh), 0).endswith(
        "completed: cancelled; next: classify with workflow-health-triage"
    )
    assert w.decide_run(snap, "started") == 0  # it left the queue; the line carries the conclusion
    assert w.decide_run(snap, "completed") == 1


def test_run_completed_success_and_failure():
    assert w.decide_run(w.read_run(FakeGh(run_route(1, "completed", "success")), 1), "completed") == 0
    assert w.decide_run(w.read_run(FakeGh(run_route(1, "completed", "failure")), 1), "completed") == 1


# --- CLI ----------------------------------------------------------------------------------------


def test_line_mode_prints_key_and_line_only_on_change(capsys):
    gh = FakeGh(pr_routes(5, merge_state="CLEAN", checks=[check("test", "pass")]))
    assert w.main(["line", "--pr", "5"], gh=gh) == 0
    key, line = capsys.readouterr().out.splitlines()
    assert line == "#5 1/1 checks green; next: merge"
    assert w.main(["line", "--pr", "5", "--last-key", key], gh=gh) == 0
    assert capsys.readouterr().out.splitlines() == [key]


def test_interval_below_floor_is_refused(capsys):
    assert w.main(["pr", "5", "--interval", "10"], gh=FakeGh({})) == 2
    assert "at least 60" in capsys.readouterr().err


@pytest.mark.parametrize("minutes", ["0", "-5", "121"])
def test_max_minutes_outside_range_is_refused(minutes, capsys):
    assert w.main(["pr", "5", "--max-minutes", minutes], gh=FakeGh({})) == 2
    assert "at most 120" in capsys.readouterr().err


def test_default_cap_fits_a_30_minute_background_monitor():
    assert w.DEFAULT_MAX_MINUTES == 30


# --- merge-train.sh: the train is the one watcher and prints one line per change ---------------

REPO_ROOT = Path(__file__).resolve().parents[1]
MERGE_TRAIN = REPO_ROOT / "skills" / "backlog-delivery-orchestrate" / "scripts" / "merge-train.sh"

FAKE_GH = r"""#!/usr/bin/env python3
import json, os, sys
d = os.environ["FAKE_GH_DIR"]
args = sys.argv[1:]
with open(os.path.join(d, "log"), "a") as fh:
    fh.write(" ".join(args) + "\n")
states = json.load(open(os.path.join(d, "states.json")))
step_file = os.path.join(d, "step")
step = int(open(step_file).read()) if os.path.exists(step_file) else 0
is_train_read = "state,mergeStateStatus,mergeCommit,headRefOid" in args
cur = states[min(step if is_train_read else max(step - 1, 0), len(states) - 1)]
def out(obj):
    print(obj if isinstance(obj, str) else json.dumps(obj))
    sys.exit(0)
if args[:2] == ["pr", "view"] and "headRefName,author,isCrossRepository,baseRefName" in args:
    out({"headRefName": "feat/x", "author": {"login": "nolte"}, "isCrossRepository": False, "baseRefName": "develop"})
if args[:2] == ["pr", "view"] and "state,mergeStateStatus,mergeCommit,headRefOid" in args:
    # The train's own read advances the scenario; the watcher's reads in the same poll see the same state.
    open(step_file, "w").write(str(step + 1))
    out({"state": cur["state"], "mergeStateStatus": cur["ms"], "headRefOid": "a" * 40,
         "mergeCommit": {"oid": "f" * 40} if cur["state"] == "MERGED" else None})
if args[:2] == ["pr", "view"]:
    out({"state": cur["state"], "mergeStateStatus": cur["ms"], "isDraft": False,
         "mergeCommit": {"oid": "f" * 40} if cur["state"] == "MERGED" else None})
if args[:2] == ["pr", "checks"]:
    if "--jq" in args:
        out("")                                   # no failing checks
    if "--required" in args:
        out([{"name": c["name"], "bucket": c["bucket"]} for c in cur["checks"]])
    out(cur["checks"])
if args[:1] == ["api"] and "--jq" in args:
    out("")                                       # cancel_waiting finds no runs
if args[:1] == ["api"] and args[1].endswith("/actions/runs/900"):
    out({"name": "ci", "workflow_id": 7, "created_at": "2026-12-10T10:00:00Z"})
if args[:1] == ["api"] and "/actions/workflows/7/runs" in args[1]:
    out({"workflow_runs": []})
sys.stderr.write("unrouted: " + " ".join(args) + "\n")
sys.exit(1)
"""


def test_merge_train_prints_one_progress_line_per_state_change(tmp_path):
    import os
    import subprocess

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text(FAKE_GH)
    gh.chmod(0o755)
    pending = {
        "state": "OPEN",
        "ms": "BLOCKED",
        "checks": [{"name": "test", "bucket": "pending", "link": "https://x/actions/runs/900/job/1"}],
    }
    green = {"state": "OPEN", "ms": "CLEAN", "checks": [{"name": "test", "bucket": "pass", "link": ""}]}
    merged = {"state": "MERGED", "ms": "UNKNOWN", "checks": [{"name": "test", "bucket": "pass", "link": ""}]}
    (tmp_path / "states.json").write_text(json.dumps([pending, pending, pending, green, green, merged]))
    env = {
        **os.environ,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "FAKE_GH_DIR": str(tmp_path),
        "TRAIN_POLL_SECONDS": "0",
        "TRAIN_MAX_MINUTES": "1",
    }
    proc = subprocess.run(
        ["bash", str(MERGE_TRAIN), "5"], cwd=REPO_ROOT, env=env, capture_output=True, text=True, timeout=60, check=False
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines() == [
        "train: head is #5 (feat/x)",
        "#5 0/1 checks green, 1 running (test); next: ci finishes, no estimate available",
        "#5 1/1 checks green; next: merge",
        "#5 MERGED fffffffff",
        "train done",
    ]
