"""Replays pull-request states against skills/backlog-delivery-orchestrate/scripts/merge-train.sh.

Demonstrates the merge-train semantics of spec/project/pull-request-workflow/
§"Serial pull-request flow": ``BEHIND``, ``CLEAN``, ``DIRTY``, a cancelled and a
failed required check, for an own head and for a dependency-bot head.

The real script and the real watch.py run; only ``gh`` is a double, placed first
on PATH. The payload shapes (field names, the ``app/renovate`` login, the rebase
checkbox line) were read from nolte/claude-shared#951 and #965 with gh 2.96.0. A
pull request is a small state machine: a state answers the reads until an event
moves it on (``poll``, the train's own state read; ``merge``; ``rebase``, a branch
update). The double refuses a merge of a head that isn't ``CLEAN``, and any call
it doesn't know, which fails the test. The poll interval is 0, so nothing waits.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MERGE_TRAIN = ROOT / "skills" / "backlog-delivery-orchestrate" / "scripts" / "merge-train.sh"
BOT = "app/renovate"
OPEN_BOX = " - [ ] <!-- rebase-check -->If you want to rebase/retry this PR, check this box"
TICKED_BOX = OPEN_BOX.replace("[ ]", "[x]")
MERGED = {"state": "MERGED", "merge_state": "UNKNOWN"}

GH = (
    textwrap.dedent(
        f"""\
    #!{sys.executable} -IS
    import json, os, re, subprocess, sys
    from pathlib import Path

    home = Path(os.environ["TRAIN_TEST_HOME"])
    data = json.loads((home / "scenario.json").read_text())
    args = sys.argv[1:]
    call = " ".join(args)


    def log(name, text):
        with open(home / name, "a") as handle:
            handle.write(text + "\\n")


    def fail(message):
        sys.stderr.write(message + "\\n")
        sys.exit(1)


    def option(name):
        return args[args.index(name) + 1] if name in args else None


    def emit(value):
        text = json.dumps(value)
        if option("--jq"):
            text = subprocess.run(
                ["jq", "-r", option("--jq")], input=text, capture_output=True, text=True, check=True
            ).stdout.rstrip("\\n")
        if text:
            print(text)
        sys.exit(0)


    def current(number):
        marker = home / f"state-{{number}}"
        name = marker.read_text() if marker.exists() else "start"
        return name, data["prs"][number]["states"][name]


    def advance(number, event):
        target = current(number)[1].get("on", {{}}).get(event)
        if target:
            (home / f"state-{{number}}").write_text(target)


    if args[:2] == ["pr", "view"]:
        number, pr = args[2], data["prs"][args[2]]
        state = current(number)[1]
        values = {{
            "headRefName": pr["branch"],
            "author": {{"is_bot": pr["login"].startswith("app/"), "login": pr["login"]}},
            "isCrossRepository": pr.get("cross", False),
            "baseRefName": pr.get("base", "develop"),
            "state": state.get("state", "OPEN"),
            "mergeStateStatus": state.get("merge_state", "BLOCKED"),
            "mergeCommit": {{"oid": "f" * 40}} if state.get("state") == "MERGED" else None,
            "headRefOid": state.get("head", "a" * 40),
            "isDraft": False,
        }}
        fields = option("--json").split(",")
        if "headRefOid" in fields:
            advance(number, "poll")
        emit({{f: values[f] for f in fields}})
    if args[:2] == ["pr", "checks"]:
        checks = current(args[2])[1].get("checks", [["test", "pass", True]])
        required = "--required" in args
        shown = [{{"name": n, "bucket": b, "link": ""}} for n, b, req in checks if req or not required]
        if not shown:
            fail(f"no {{'required ' if required else ''}}checks reported on the 'x' branch")
        emit([{{f: c[f] for f in option("--json").split(",")}} for c in shown])
    if args[:2] == ["pr", "merge"]:
        log("writes", call)
        if current(args[2])[1].get("merge_state") != "CLEAN":
            fail("Pull request is not mergeable: the base branch policy prohibits the merge.")
        advance(args[2], "merge")
        sys.exit(0)
    if args[:2] == ["pr", "update-branch"]:
        log("writes", call)
        advance(args[2], "rebase")
        sys.exit(0)
    if args[:2] == ["run", "cancel"]:
        log("writes", call)
        sys.exit(0)
    pull = re.fullmatch(r"repos/{{owner}}/{{repo}}/pulls/([0-9]+)", args[-1] if "PATCH" not in args else args[3])
    if args[:3] == ["api", "-X", "PATCH"] and pull:
        body = option("-F").removeprefix("body=@")
        log("writes", f"tick {{pull[1]}}")
        (home / f"body-{{pull[1]}}").write_text(Path(body).read_text())
        sys.exit(0)
    pull = re.fullmatch(r"repos/{{owner}}/{{repo}}/pulls/([0-9]+)", args[1])
    if args[0] == "api" and pull:
        emit({{"body": data["prs"][pull[1]].get("body", "")}})
    runs = re.fullmatch(r"repos/{{owner}}/{{repo}}/actions/runs[?]status=([a-z_]+)&per_page=100", args[1])
    if args[0] == "api" and runs:
        emit({{"workflow_runs": [r for r in data["runs"] if r["status"] == runs[1]]}})
    log("unknown", call)
    fail(f"unknown call: {{call}}")
    """
    )
    .replace("{{", "{")
    .replace("}}", "}")
)


@pytest.fixture
def train(tmp_path):
    """Run the script over ``prs``; return (exit code, output lines, write calls, home directory)."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text(GH)
    gh.chmod(0o755)
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)

    def _run(prs: dict, queue: list[str] | None = None, runs: list[dict] | None = None, **env: str):
        (tmp_path / "scenario.json").write_text(json.dumps({"prs": prs, "runs": runs or []}))
        clean = {k: v for k, v in os.environ.items() if not k.startswith(("TRAIN_", "GIT_", "GH_"))}
        res = subprocess.run(
            ["bash", str(MERGE_TRAIN), *(queue or list(prs))],
            cwd=repo,
            env=clean
            | {
                "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
                "TRAIN_TEST_HOME": str(tmp_path),
                "TRAIN_POLL_SECONDS": "0",
                **env,
            },
            capture_output=True,
            text=True,
            timeout=120,  # a scenario whose state never ends would otherwise poll until the wait cap
            check=False,
        )
        assert not (tmp_path / "unknown").exists(), (tmp_path / "unknown").read_text()
        writes = tmp_path / "writes"
        return res, res.stdout.splitlines(), writes.read_text().splitlines() if writes.exists() else []

    return _run


def own(states: dict, **extra) -> dict:
    return {"branch": "feat/own", "login": "nolte", "states": states | {"merged": MERGED}, **extra}


def bot(states: dict, **extra) -> dict:
    return {
        "branch": "renovate/mkdocs",
        "login": BOT,
        "body": f"Release notes\n\n{OPEN_BOX}\n",
        "states": states | {"merged": MERGED},
        **extra,
    }


def test_behind_own_head_is_updated_by_rebase(train):
    behind = {"merge_state": "BEHIND", "on": {"rebase": "rebased"}}
    rebased = {"merge_state": "BLOCKED", "head": "b" * 40, "on": {"poll": "merged"}}
    res, out, writes = train({"7": own({"start": behind, "rebased": rebased})})
    assert writes == ["pr update-branch 7 --rebase"]
    assert "#7 behind -> branch rebased onto develop" in out
    assert out[-2:] == ["#7 MERGED fffffffff", "train done"]
    assert res.returncode == 0


def test_behind_bot_head_is_ticked_once_per_head_commit_and_never_updated(train, tmp_path):
    """The box stays open and the head unchanged over two reads: one tick. A new head that lags again: one more."""
    states = {
        "start": {"merge_state": "BEHIND", "on": {"poll": "same-head"}},
        "same-head": {"merge_state": "BEHIND", "on": {"poll": "new-head"}},
        "new-head": {"merge_state": "BEHIND", "head": "b" * 40, "on": {"poll": "merged"}},
    }
    res, out, writes = train({"8": bot(states)})
    assert writes == ["tick 8", "tick 8"]
    assert out.count("#8 behind -> bot rebase requested") == 2
    assert (tmp_path / "body-8").read_text().splitlines() == ["Release notes", "", TICKED_BOX]
    assert res.returncode == 0


def test_clean_allowlisted_bot_head_is_squash_merged_only_once_it_is_clean(train):
    states = {
        "start": {"merge_state": "BLOCKED", "checks": [["test", "pending", True]], "on": {"poll": "clean"}},
        "clean": {"merge_state": "CLEAN", "on": {"merge": "merged"}},
    }
    res, out, writes = train({"8": bot(states)})
    assert out[0] == "train: head is #8 (renovate/mkdocs) [dependency bot]"
    assert writes == ["pr merge 8 --squash"]
    assert out[-3:] == ["#8 clean -> squash merge requested", "#8 MERGED fffffffff", "train done"]
    assert res.returncode == 0


def test_clean_head_of_an_unlisted_author_is_not_merged_despite_a_bot_branch_name(train):
    clean = {"merge_state": "CLEAN", "on": {"poll": "merged"}}
    res, out, writes = train({"9": own({"start": clean}, branch="renovate/mkdocs", login="mallory")})
    assert out[0] == "train: head is #9 (renovate/mkdocs)"
    assert writes == []
    assert out[-1] == "train done"
    assert res.returncode == 0


def test_clean_bot_head_from_another_repository_is_refused(train):
    clean = {"merge_state": "CLEAN", "on": {"merge": "merged"}}
    res, out, writes = train({"9": bot({"start": clean}, cross=True)})
    assert res.returncode == 2
    assert "#9 is a cross-repository PR; not a train member" in res.stderr
    assert (out, writes) == ([], [])


@pytest.mark.parametrize("pull", [own, bot])
def test_dirty_head_stops_the_train_and_names_the_pull_request(train, pull):
    waiting = own({"start": {"merge_state": "CLEAN", "on": {"poll": "merged"}}}, branch="feat/next")
    res, out, writes = train({"7": pull({"start": {"merge_state": "DIRTY"}}), "10": waiting})
    assert res.returncode == 1
    assert out[-1] == "#7 DIRTY (merge conflict with develop) - train stops"
    assert writes == []


def test_cancelled_required_check_does_not_stop_the_train(train):
    states = {
        "start": {"checks": [["lint", "pass", True], ["test", "cancel", True]], "on": {"poll": "still"}},
        "still": {"checks": [["lint", "pass", True], ["test", "cancel", True]], "on": {"poll": "merged"}},
    }
    res, out, _ = train({"7": own(states)})
    assert res.returncode == 0
    assert out == ["train: head is #7 (feat/own)", "#7 MERGED fffffffff", "train done"]


def test_failed_required_check_stops_the_train(train):
    red = {"checks": [["lint", "pass", True], ["test", "fail", True], ["docs", "cancel", True]]}
    res, out, writes = train({"7": own({"start": red})})
    assert res.returncode == 1
    assert out[-1] == "#7 FAIL test - train stops"
    assert writes == []


def test_unstable_bot_head_stops_unmerged_and_names_the_red_optional_check(train):
    unstable = {"merge_state": "UNSTABLE", "checks": [["test", "pass", True], ["preview", "fail", False]]}
    res, out, writes = train({"8": bot({"start": unstable})})
    assert res.returncode == 4
    assert out[-1] == "#8 UNSTABLE non-required red: preview - bot PR not merged, train stops"
    assert writes == []


def test_closed_head_stops_the_train(train):
    res, out, _ = train({"7": own({"start": {"state": "CLOSED"}})})
    assert res.returncode == 1
    assert out[-1] == "#7 CLOSED without merge - train stops"


def test_wait_cap_reports_the_head_as_pending(train):
    res, out, _ = train({"7": own({"start": {}})}, TRAIN_MAX_MINUTES="0")
    assert res.returncode == 3
    assert out[-1] == "#7 PENDING after 0m - wait cap reached"


def test_only_runs_of_waiting_and_bot_branches_are_cancelled(train):
    def run(number: int, branch: str, event: str = "pull_request", path: str = "ci.yml", status: str = "queued"):
        return {
            "id": number,
            "head_branch": branch,
            "event": event,
            "path": f".github/workflows/{path}",
            "status": status,
        }

    runs = [
        run(1, "feat/next"),
        run(2, "renovate/mkdocs", status="in_progress"),
        run(3, "feat/own"),
        run(4, "develop"),
        run(5, "feat/foreign"),
        run(6, "feat/next", event="push"),
        run(7, "feat/next", path="release-publish.yml"),
        run(8, "feat/next", status="completed"),
    ]
    head = own({"start": {"on": {"poll": "merged"}}})
    waiting = own({"start": MERGED}, branch="feat/next")
    res, out, writes = train({"7": head, "10": waiting}, runs=runs)
    assert writes == ["run cancel 1", "run cancel 2"]
    assert "cancelled run 1 (feat/next)" in out
    assert "cancelled run 2 (renovate/mkdocs)" in out
    assert out[-1] == "train done"
    assert res.returncode == 0
