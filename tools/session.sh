#!/usr/bin/env bash
# Status block for the start of every Claude Code session.
# Folder edition: tools, knowledge and your data are all in this folder.
# Plugin edition (CLAUDE_PLUGIN_ROOT set): tools and knowledge come from the plugin;
# your own data (brand, work, results, lessons, inbox) lives in <project>/hookline.
HOOKLINE="$(cd "$(dirname "$0")/.." && pwd)"
if [ -n "$CLAUDE_PLUGIN_ROOT" ]; then
  WS="${CLAUDE_PROJECT_DIR:-$PWD}/hookline"; VENV="${HL_VENV:-$HOME/.hookline/venv}"; MODE=plugin
else
  WS="${MT_ROOT:-$HOOKLINE}"; VENV="${HL_VENV:-$HOOKLINE/.venv}"; MODE=folder
fi
PY=python3; [ -x "$VENV/bin/python" ] && PY="$VENV/bin/python"
if [ -n "$CLAUDE_ENV_FILE" ]; then
  { echo "export HOOKLINE=\"$HOOKLINE\""; echo "export MT_ROOT=\"$WS\""; echo "export HL_VENV=\"$VENV\""; echo "export HL_PY=\"$PY\""; } >> "$CLAUDE_ENV_FILE"
fi
export MT_ROOT="$WS"
echo "== Hookline marketing team status =="
echo "Tools and knowledge: $HOOKLINE"
echo "Your data: $WS"
if [ -f "$VENV/.setup-ok" ] && [ -d "$WS/brand" ]; then echo "Setup: ready"
else echo "Setup: not set up yet. Offer to run: MT_ROOT=\"$WS\" HL_VENV=\"$VENV\" bash \"$HOOKLINE/setup.sh\""; fi
if [ "$MODE" = plugin ]; then
  echo "Hard rules: never publish, post, send or upload anything (a person does). Video voices are always a real person, never AI. No claim without a dated source; no client named without consent. Our own words only, never copied or pirated material. brand/ wins; changes to it need the person's yes. Start every job, and every follow-up, at the front door (the hookline:marketing-team skill). Work only from the knowledge base; when no card covers a job, stop and run gap research."
fi
"$PY" "$HOOKLINE/tools/learn.py" brief 2>/dev/null | head -14
n=$("$PY" "$HOOKLINE/tools/ingest.py" --list 2>/dev/null | grep -vc "Inbox is empty")
command -v python3 >/dev/null 2>&1 && python3 "$HOOKLINE/tools/brand_state.py" "$WS/brand"
echo "Inbox: ${n:-0} item(s) waiting to be distilled"
for v in "$HOME/video-studio" "$HOME/video-studio"; do [ -d "$v" ] && { echo "Video studio: found at $v"; break; }; done
exit 0
