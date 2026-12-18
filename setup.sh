#!/usr/bin/env bash
# One-time setup. Safe to run again. Mac, Linux, or Git Bash on Windows.
set -e
cd "$(dirname "$0")"
echo "[1/4] Python"
PY=$(command -v python3 || command -v python || true)
[ -z "$PY" ] && { echo "NEEDS YOU: install Python 3.10+ (Mac: brew install python; Windows: winget install Python.Python.3.12), then run ./setup.sh again."; exit 1; }
echo "[2/4] Private Python environment"
[ -d .venv ] || "$PY" -m venv .venv
VPY=.venv/bin/python; [ -x "$VPY" ] || VPY=.venv/Scripts/python.exe
"$VPY" -m pip install -q --upgrade pip >/dev/null
"$VPY" -m pip install -q pytest
echo "[3/4] Speech tools for learning from videos (optional, about 500 MB)"
if "$VPY" -m pip install -q faster-whisper; then echo "  speech tools ready"; else echo "  skipped: videos can't be transcribed until this installs"; fi
command -v ffmpeg >/dev/null || echo "  NOTE: ffmpeg not found. Mac: brew install ffmpeg. Windows: winget install Gyan.FFmpeg. Needed only for video files."
echo "[4/4] Self-test"
"$VPY" -m pytest -q tests >/dev/null && echo "  all checks pass"
mkdir -p work learnings knowledge/inbox; touch .venv/.setup-ok
echo "SETUP: READY"
