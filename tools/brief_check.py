"""Check a video BRIEF.md before it goes to the Video Studio.

Usage: python3 tools/brief_check.py work/<job>/BRIEF.md
Exit 0 and "BRIEF: READY" when it passes; otherwise each problem on its own line.
"""
import re, sys

SECTIONS = ["Goal", "Audience", "Key message", "Call to action", "Channels", "Presenter", "Deadline", "Facts and sources", "Recommended style"]
STYLES = {"explainer", "talking-head-series", "on-camera-film", "interview-story", "brand-film", "launch-film"}
AI_VOICE = re.compile(r"\b(ai voice|elevenlabs|text[- ]to[- ]speech|tts|synthetic voice)\b", re.I)


def sections(text):
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def check(text):
    s, probs = sections(text), []
    for name in SECTIONS:
        if name not in s: probs.append(f"Missing section: {name}")
        elif not s[name]: probs.append(f"Empty section: {name}")
    for line in s.get("Facts and sources", "").splitlines():
        line = line.strip("-* ").strip()
        if line and not (re.search(r"https?://", line) and re.search(r"\b(19|20)\d\d\b", line)):
            probs.append(f"Fact without a source link and date: {line[:80]}")
    style = s.get("Recommended style", "").split()[0].strip(".,").lower() if s.get("Recommended style") else ""
    if style and style not in STYLES: probs.append(f"Unknown video style '{style}'. Use one of: {', '.join(sorted(STYLES))}")
    if AI_VOICE.search(s.get("Presenter", "")): probs.append("Presenter must be a real person. The studio never uses AI voices.")
    return probs


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    p = check(open(sys.argv[1]).read())
    print("\n".join(p) if p else "BRIEF: READY"); sys.exit(1 if p else 0)
