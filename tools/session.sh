#!/usr/bin/env bash
# Status block for the start of every Claude Code session.
cd "$(dirname "$0")/.." || exit 0
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
echo "== Marketing team status =="
if [ -f .venv/.setup-ok ]; then echo "Setup: ready"; else echo "Setup: NOT DONE (run ./setup.sh)"; fi
$PY tools/learn.py brief 2>/dev/null | head -14
n=$($PY tools/ingest.py --list 2>/dev/null | grep -vc "Inbox is empty")
echo "Inbox: $n item(s) waiting to be distilled"
[ -d "$HOME/video-studio" ] && echo "Video Studio: found at ~/video-studio" || echo "Video Studio: not found (videos will stop at BRIEF.md)"
