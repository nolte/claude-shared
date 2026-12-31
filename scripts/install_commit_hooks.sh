#!/usr/bin/env bash
# Install the pre-commit hook from the project-local .venv, in the primary
# checkout only. Wired in Taskfile.yml as the last step of `task setup`.
#
# All worktrees share one hooks directory (<primary>/.git/hooks), and
# `pre-commit install` writes the path of the environment it runs from into the
# hook. Installed from a linked worktree, the shared hook would name that
# worktree's .venv and break once the worktree is retired.
#
# A linked worktree is recognised as in scripts/guard_primary_checkout.sh: its
# git-dir (.git/worktrees/<name>) differs from the shared git-common-dir.
set -euo pipefail

# Assign first, resolve second: a failing git inside `cd "$(...)"` can go
# unnoticed, because `cd ""` succeeds in older bash versions.
git_dir="$(git rev-parse --git-dir)"
common_dir="$(git rev-parse --git-common-dir)"
git_dir="$(cd "$git_dir" && pwd -P)"
common_dir="$(cd "$common_dir" && pwd -P)"

if [ "$git_dir" != "$common_dir" ]; then
  echo "→ Linked worktree: skipped the pre-commit hook installation."
  echo "  All worktrees share the hook in $common_dir/hooks."
  echo "  If it's missing or broken, run 'task setup' in the primary checkout."
  # Only the ordinary layout keeps the git directory inside the checkout; a
  # separate git directory or a submodule doesn't.
  if [ "$(basename "$common_dir")" = ".git" ]; then
    echo "    $(dirname "$common_dir")"
  fi
  exit 0
fi

exec .venv/bin/pre-commit install
