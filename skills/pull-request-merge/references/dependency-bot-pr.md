# Dependency-bot pull request

Read when the skill is invoked with the number of a non-draft pull request that a dependency bot (Renovate) opened, or when deciding whether a non-draft PR qualifies for that path.

A dependency-bot PR is non-draft from the start and has no local branch, so the own-branch preconditions can't hold for it. This reference replaces exactly those preconditions; every other gate of the skill runs unchanged.

## Identification

Read the PR by number from any checkout of the repository (the primary checkout on `develop` is fine):

```sh
gh pr view <n> --json number,title,author,isCrossRepository,state,isDraft,baseRefName,headRefName,headRefOid,labels,url,mergeable,mergeStateStatus
```

The PR qualifies only when both hold:

- `author.login` is on the dependency-bot allowlist. The allowlist of `spec/project/pull-request-workflow/<canonical_language>.md` §PR preconditions lives in the linter (Renovate's entry is `renovate[bot]`); `gh` can report the same account as `app/renovate`, which is why the merge train's defaults (`TRAIN_BOT_LOGINS` in `${CLAUDE_PLUGIN_ROOT}/skills/backlog-delivery-orchestrate/scripts/merge-train.sh`) list `app/renovate`, `renovate[bot]`, and `renovate`. Matching is exact, never on the account type.
- `isCrossRepository` is `false`: the head branch lives in this repository, not in a fork.

A branch name alone (`renovate/...`) never qualifies. An unlisted bot or a fork PR gets no exemption: it falls under the normal preconditions, and a non-draft PR that isn't on the current branch is refused as before.

## Preconditions that still apply

- `gh` is authenticated and the remote resolves to a GitHub repository.
- The PR is **open** and targets **`develop`**; already merged, closed, or another base stops the skill.
- `mergeable` is `MERGEABLE`; `CONFLICTING` stops and hands back.

The current-branch, draft, clean-tree, and associated-branch preconditions don't apply: the skill never checks out or edits the branch the bot owns.

## Freshness

Fetch the head and check that it contains `develop`'s tip:

```sh
git fetch origin develop
git fetch origin pull/<n>/head
git rev-parse FETCH_HEAD            # must equal headRefOid
git merge-base --is-ancestor origin/develop <head-sha>
```

A fetched SHA that differs from `headRefOid` means the bot pushed in between: re-read the PR and start over. A non-zero exit from the ancestry check (or `mergeStateStatus` `BEHIND`) means the head lags. Report the lag and hand back. **Never** update a lagging bot head with `gh pr update-branch` or a push: a bot stops maintaining a branch someone else pushed to (§"Serial pull-request flow" in `spec/project/pull-request-workflow/<canonical_language>.md`). The operator may tick Renovate's rebase checkbox in the PR body; re-invoke once the rebased head's required checks are green.

## Review source (step 2)

With no local branch, the gate's diff is the fetched head against `develop`:

```sh
git diff origin/develop...<head-sha>
git diff --stat origin/develop...<head-sha>
```

- Lane (a): `code-review <n>` still runs from a checkout of the repository; the leftover `pr-<N>` cleanup is the lane (a) gotcha in `references/pre-merge-review.md`.
- Lane (b): brief the read-only agent with the checkout's absolute path, the range `origin/develop...<head-sha>`, the head SHA, and the `--stat` file list.
- The security lanes follow the same substitution; the built-in `security-review` doesn't apply, because no session cwd holds the branch the bot owns.

The failed-gate rule is unchanged: a clean result over an empty diff, or over a file list that doesn't match the `--stat` output, fails the gate.

## Later steps

- Steps 3, 4, 6, 7, and 8 run as written, addressing the PR by `<n>` in every `gh` call; non-required red checks still need a classification, and step 8 runs only if the body carries closing references.
- Step 5 is a no-op: the PR is already ready, so skip `gh pr ready`.
- Step 9: there's no local feature branch to delete; only the `develop` update and the open-PR report apply.
