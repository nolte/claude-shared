# The license-verdict gate

Read this when operation 3 reaches the "License verdict Pass" gate, or when a
`release-publish.yml` run failed in its `license-verdict` job.

## What the workflow enforces

This repository's `release-publish.yml` runs a `license-verdict` job before `publish`.
The job lives in the caller workflow, not in the reusable publish workflow and not in
`spec/project/release-automation/`, so an adopter's `release-publish.yml` may not carry
it. The gate applies only where the job exists. Where it does, the job checks out
the dispatched ref, takes the newest `.audits/license-check/license-*.md` by file name,
and reads the first non-empty line under that record's `## Verdict` heading. The publish
proceeds only when that line starts with `**Pass`. `spec/project/license-check/`
§"Triggers, cadence, and CI" owns the rule: a full check precedes every release tag.

A dispatch that skips this gate is accepted by GitHub and then refused by the job, so
the operator sees a landed dispatch followed by a failed run. This gate exists to catch
that locally.

## Commands

Run them after the reachability gate's `git fetch origin develop`. Read the tree of
`origin/develop`, which is the ref the dispatch names and the commit the job checks
out. Never read the working tree: a record that exists only locally, or on a feature
branch, isn't the record the job sees.

```bash
if ! workflow=$(git show origin/develop:.github/workflows/release-publish.yml \
    2>/dev/null); then
  echo "FAIL: can't read release-publish.yml on origin/develop"
elif ! printf '%s\n' "$workflow" \
    | grep -Eq "^ +[\"']?license-verdict[\"']?:"; then
  echo "N/A: workflow carries no license gate"
else
  latest=$(git -c core.quotePath=false ls-tree --name-only origin/develop \
    .audits/license-check/ 2>/dev/null \
    | grep -E '/license-[^/]*\.md$' | sort | tail -1)
  if [ -z "$latest" ]; then
    echo "FAIL: no license-check record"
  else
    line=$(git show "origin/develop:$latest" 2>/dev/null \
      | awk '/^## Verdict/{f=1;next} f && NF {print; exit}')
    if printf '%s\n' "$line" | grep -q '^\*\*Pass'; then
      echo "PASS: $latest: $line"
    else
      echo "FAIL: $latest: ${line:-no line under ## Verdict}"
    fi
  fi
fi
```

The block prints exactly one line, and its first word is the result:

- `N/A`: the workflow was read and has no `license-verdict` job. Report the gate as not applicable
  ("workflow carries no license gate") and continue to operation 4. Don't ask for a
  record and don't ask for the `license-check` skill; the workflow won't refuse the
  publish.
- `PASS`: the verdict line starts with the literal `**Pass`, decided by the job's own
  `grep` expression.
- `FAIL`: stop, per the failure modes below. A workflow that can't be read is a `FAIL`,
  never `N/A`: an unread workflow says nothing about whether the job exists.
- Before acting on `PASS` or `FAIL`: the detection matches any indented
  `license-verdict:` key, bare or quoted. Confirm the key sits directly under `jobs:`.
  When it turns out not to be a job, report the gate as
  `N/A: workflow carries no license gate` and continue, the same as for an absent job.

Copy the printed line verbatim into the operation 4 disclosure.

When the draft's resolved target SHA differs from the `origin/develop` tip, name both
in the report. The job judges the tip, so the tip decides this gate.

## Failure modes

| Finding | Meaning |
| --- | --- |
| `FAIL: can't read release-publish.yml on origin/develop` | The ref or the file is missing. Run `git fetch origin develop` and retry; when the file is absent there, the repository hasn't adopted `release-automation`, and the "Workflow file present" gate's remediation applies. |
| No `license-*.md` under `.audits/license-check/` | No full check was ever recorded on `develop`. |
| Newest record has no `## Verdict` heading | The record isn't in the form the job reads. |
| First line under `## Verdict` doesn't start with `**Pass` | A blocked verdict, another spelling (`**pass**`, `Pass` without bold), or a list item. |
| Newest record is a delta record | A record covering one identifier opens its verdict with a list item, and it hides the older full record behind it. |

The job reads only the newest file. An older record with a passing verdict doesn't
count once a newer record sorts after it.

## Remediation

- Stop. Don't dispatch, and don't route to `workflow-health`: no check is red.
- Ask the operator to run the `license-check` skill, which ships in the
  `nolte-engineering` plugin, and to land its record on `develop` through a pull
  request. Then re-run operation 3 from the first gate.
- Never edit an existing record to make it pass. A record is the evidence of the check
  that produced it; rewriting its verdict line fabricates a check that didn't run.
- Never propose weakening the job's expression or skipping the job to unblock a publish.
