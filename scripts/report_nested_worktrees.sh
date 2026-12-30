#!/usr/bin/env bash
# Reports every worktree registered inside the primary checkout's directory tree.
#
# spec/project/parallel-working-copies/ §Path layout forbids nested worktrees and
# wants the drift noticed. `git status` alone can't promise that: a local
# `.git/info/exclude` or `core.excludesFile` may hide the path, and tools write
# such entries. `git worktree list` reads Git's own records, so no ignore rule
# hides anything from it.
#
# A finding exits 0, only a failing git call doesn't; wired as a verbose pre-commit hook. The list is the same
# from every linked worktree, and its first entry is the primary checkout. A
# worktree path with a newline in it is not handled.
set -euo pipefail

worktrees="$(git worktree list --porcelain)"
primary=""
nested=()
while IFS= read -r line; do
  case "$line" in
    "worktree "*)
      path="${line#worktree }"
      if [ -z "$primary" ]; then
        primary="$path"
      elif [[ "$path" == "$primary"/* ]]; then
        nested+=("$path")
      fi
      ;;
  esac
done <<<"$worktrees"

if [ "${#nested[@]}" -gt 0 ]; then
  echo "Worktrees nested in the primary checkout $primary:"
  printf '  %s\n' "${nested[@]}"
  echo "Move each one out with: git worktree move <path> <new path outside the checkout>"
  echo "If its directory is already gone, run: git worktree prune"
fi
