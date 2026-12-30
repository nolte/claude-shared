#!/usr/bin/env bash
# Prints `relevant=true` when HEAD changes a file the named audit gate looks at,
# else `relevant=false`. Used by .github/workflows/audit-gates.yml.
#
# `cve-scan` and `license-drift` are required checks, so they report on every
# pull request, but they only have to scan when a dependency file or the gates
# themselves changed, and `license-drift` also for the LICENSE, its baseline, or
# an AI-generated artifact
# (spec/project/dependency-audit/, spec/project/license-check/ §Triggers).
#
# On a pull request HEAD is the merge commit and HEAD^1 the tip of `develop`. Any
# error, such as a missing parent, ends the script non-zero: the job fails
# instead of skipping the scan.
set -euo pipefail

inputs=(
  ':(glob)**/requirements*.txt'
  ':(glob)**/*.lock.txt'
  'pyproject.toml'
  'scripts/audit_gates_relevant.sh'
  '.github/workflows/audit-gates.yml'
)
case "${1:-}" in
  cve-scan) ;;
  license-drift)
    inputs+=(
      'LICENSE'
      'design/'
      '.audits/license-check/license-baseline.json'
      'scripts/check_licenses.py'
    )
    ;;
  *)
    echo "usage: $0 cve-scan|license-drift" >&2
    exit 2
    ;;
esac

rc=0
git diff --quiet HEAD^1 HEAD -- "${inputs[@]}" || rc=$?
case "$rc" in
  0) echo "relevant=false" ;;
  1) echo "relevant=true" ;;
  *) exit "$rc" ;;
esac
