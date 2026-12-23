#!/bin/bash
# Re-fetch the QOBLIB Maximum Independent Set instances, pinned to the commit recorded
# in data/qoblib-07-independentset/PROVENANCE.md. Not carried in git history (87MB);
# this script is the reproducibility path instead.
#
# Requires: gh CLI, authenticated (gh auth login) or under GitHub's unauthenticated
# rate limit. Uses raw.githubusercontent.com for the larger instance files, since
# GitHub's Contents API silently truncates anything over ~1MB (see notes/01-data-check.md).
set -e

SHA=f0d8095d71e8b22fb89b9803fbd62e4b31505c3e
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/data/qoblib-07-independentset"

mkdir -p "$BASE/instances" "$BASE/solutions"

echo "fetching instances..."
cd "$BASE/instances"
for f in $(gh api "repos/ZIB-AOPT/QOBLIB/contents/07-independentset/instances?ref=$SHA" --jq '.[].name' | grep -v README); do
  size=$(gh api "repos/ZIB-AOPT/QOBLIB/contents/07-independentset/instances/$f?ref=$SHA" --jq '.size')
  if [ "$size" -gt 900000 ]; then
    curl -sL "https://raw.githubusercontent.com/ZIB-AOPT/QOBLIB/$SHA/07-independentset/instances/$f" -o "$f"
  else
    gh api "repos/ZIB-AOPT/QOBLIB/contents/07-independentset/instances/$f?ref=$SHA" --jq '.content' | base64 -d > "$f"
  fi
done
echo "  $(ls | wc -l) instance files"

echo "fetching solutions..."
cd "$BASE/solutions"
for f in $(gh api "repos/ZIB-AOPT/QOBLIB/contents/07-independentset/solutions?ref=$SHA" --jq '.[].name' | grep -v README); do
  gh api "repos/ZIB-AOPT/QOBLIB/contents/07-independentset/solutions/$f?ref=$SHA" --jq '.content' | base64 -d > "$f"
done
echo "  $(ls | wc -l) solution files"

echo "done. Run scripts/verify_data.py to confirm (Gate 0)."
