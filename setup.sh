#!/usr/bin/env bash
# One-time setup. Safe to run again. Mac, Linux, or Git Bash on Windows.
# Folder edition: everything stays in this folder.
# Plugin edition: the session hook sets MT_ROOT to <your project>/hookline, where your own data lives.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
WS="${MT_ROOT:-$HERE}"
VENV="${HL_VENV:-$HERE/.venv}"
echo "[1/5] Python"
PY=$(command -v python3 || command -v python || true)
[ -z "$PY" ] && { echo "NEEDS YOU: install Python 3.10+ (Mac: brew install python; Windows: winget install Python.Python.3.12), then run setup again."; exit 1; }
echo "[2/5] Private Python environment"
[ -d "$VENV" ] || "$PY" -m venv "$VENV"
VPY="$VENV/bin/python"; [ -x "$VPY" ] || VPY="$VENV/Scripts/python.exe"
"$VPY" -m pip install -q --upgrade pip >/dev/null
"$VPY" -m pip install -q pytest
echo "[3/5] Speech tools for learning from videos (optional, about 500 MB)"
if [ -n "$HL_SKIP_SPEECH" ]; then echo "  skipped on request"
elif "$VPY" -m pip install -q faster-whisper; then echo "  speech tools ready"
else echo "  skipped: videos can't be transcribed until this installs"; fi
command -v ffmpeg >/dev/null || echo "  NOTE: ffmpeg not found. Mac: brew install ffmpeg. Windows: winget install Gyan.FFmpeg. Needed only for video files."
echo "[4/5] Your workspace: $WS"
mkdir -p "$WS/work" "$WS/learnings" "$WS/knowledge/inbox" "$WS/knowledge/learnings"
if [ ! -e "$WS/brand" ]; then
  if [ -d "$HERE/examples/brand" ]; then cp -R "$HERE/examples/brand" "$WS/brand"; else mkdir -p "$WS/brand"; fi
  echo "  brand/ created from the example: the first job runs onboarding (/hookline:onboard) to fill it in with your company"
fi
echo "[5/5] Self-test"
(cd "$HERE" && HL_IN_SETUP=1 "$VPY" -m pytest -q -p no:cacheprovider tests >/dev/null) && echo "  all checks pass" || echo "  WARNING: some checks failed; run: $VPY -m pytest -q in $HERE"
touch "$VENV/.setup-ok"
echo "SETUP: READY"
