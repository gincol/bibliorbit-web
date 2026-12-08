#!/usr/bin/env bash
# Everything a change must pass: the built site is current, its HTML valid, its links whole,
# and the Python that builds it formatted, linted and strictly typed.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 build.py
# Against what is staged or committed: a build that changes docs/ means it was not rebuilt.
if ! git diff --quiet -- docs || [[ -n "$(git ls-files --others --exclude-standard -- docs)" ]]; then
  git status --short -- docs
  echo "docs/ is out of date: run python3 build.py and commit it." >&2
  exit 1
fi
python3 scripts/check_links.py
npx --yes html-validate@11.27.0 "docs/**/*.html"
uvx ruff@0.17.6 format --check .
uvx ruff@0.17.6 check .
uvx mypy@2.4.1 --strict build.py scripts/check_links.py
echo "All checks passed."
