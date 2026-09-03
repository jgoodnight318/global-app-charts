#!/bin/bash
# Daily refresh: refetch Apple's charts feed, rebuild the static site,
# commit, and push. Safe to run manually too.
set -euo pipefail
cd "$(dirname "$0")"
python3 fetch.py
python3 build.py
if ! git diff --quiet -- charts.json docs; then
  git add charts.json docs
  git commit -m "Daily refresh: $(date -u +%Y-%m-%d)

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01K5JEkZvMXSZ1eZKs82eYw7"
  git push
  echo "$(date -u) pushed update"
else
  echo "$(date -u) no changes"
fi
