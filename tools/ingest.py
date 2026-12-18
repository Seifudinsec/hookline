"""Learn from anything: put a video, audio, PDF, text file, URL or pasted text into the inbox.

The inbox item holds the raw material (a transcript for video and audio, the text for files) and a
checklist. The researcher then distils it into knowledge cards: one idea per card, in our own words,
credited, with a Example Co example. Nothing in the inbox is used by the other agents until distilled.

Usage:
  python3 tools/ingest.py <file-or-url>          a file or link
  python3 tools/ingest.py --text "pasted text"   anything pasted
  python3 tools/ingest.py --list                 what is waiting
"""
import datetime, os, re, subprocess, sys

ROOT = os.environ.get("MT_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import learn

AV = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".mp3", ".m4a", ".wav", ".aac"}
TEXT = {".txt", ".md", ".csv", ".json", ".html", ".srt", ".vtt"}


def _inbox(): return os.path.join(ROOT, "knowledge", "inbox")


def decode_audio(path, rate=16000):
    """Decode any audio or video file to 16 kHz mono float32 with ffmpeg.
    We avoid faster-whisper's own decoder (PyAV), whose newer releases break it."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(rate), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def transcribe(path):
    """Speech to text with faster-whisper (installed by setup). Raises RuntimeError if unavailable."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        raise RuntimeError("faster-whisper is not installed") from e
    model = WhisperModel(os.environ.get("MT_WHISPER", "small.en"), device="cpu", compute_type="int8")
    try:
        audio = decode_audio(path)
    except (OSError, subprocess.CalledProcessError) as e:
        raise RuntimeError("ffmpeg could not read the file (is ffmpeg installed?)") from e
    segs, _ = model.transcribe(audio, vad_filter=True)
    return " ".join(s.text.strip() for s in segs)


def _pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        try:
            import pymupdf
            return "\n".join(p.get_text() for p in pymupdf.open(path))
        except ImportError:
            return ""


def _read(src, kind):
    if kind == "text": return "pasted text", src, "text"
    if re.match(r"https?://", src): return src, "", "url"
    if not os.path.exists(src): sys.exit(f"Not found: {src}. Check the path and try again.")
    ext = os.path.splitext(src)[1].lower()
    if ext in AV:
        try: return os.path.basename(src), transcribe(src), "video" if ext not in {".mp3", ".m4a", ".wav", ".aac"} else "audio"
        except RuntimeError as e: sys.exit(f"Can't transcribe {os.path.basename(src)}: {e}. Run the setup again (./setup.sh) to install the speech tools.")
    if ext == ".pdf":
        t = _pdf_text(src)
        return os.path.basename(src), t or "(no text layer: the researcher reads the pages as images)", "pdf"
    if ext in TEXT: return os.path.basename(src), open(src, errors="replace").read(), "file"
    return os.path.basename(src), "(binary file: the researcher opens it directly)", "file"


def ingest(src, kind=None):
    name, body, kind = _read(src, kind)
    os.makedirs(_inbox(), exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "item"
    path = os.path.join(_inbox(), f"{stamp}-{slug}.md")
    how = "Fetch the page (Exa or the web fetch tool) and read it." if kind == "url" else "Read the material below."
    excerpt = body if len(body) < 60000 else body[:60000] + "\n\n(cut at 60,000 characters)"
    with open(path, "w") as f:
        f.write(f"---\ntype: inbox\nsource: {src if kind != 'text' else 'pasted'}\nkind: {kind}\nadded: {datetime.date.today().isoformat()}\nstatus: to-distil\n---\n\n"
                f"# Inbox: {name}\n\n## Researcher checklist\n1. {how}\n2. Who made it? Credit them. Is it a claim, an opinion or research?\n"
                f"3. Pull out each distinct idea. For each: does a card already cover it? Then add this as a source and adjust confidence. If not, write a new card from `knowledge/_TEMPLATE.md`.\n"
                f"4. Our own words only; quotes under 12 words.\n5. Set `status: distilled` here and list the cards you touched.\n\n## Material\n\n{excerpt}\n")
    learn.log({"type": "source", "kind": kind, "source": src if kind != "text" else "pasted", "inbox": os.path.relpath(path, ROOT)})
    return path


def pending():
    d = _inbox()
    if not os.path.isdir(d): return []
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".md") and "status: to-distil" in open(os.path.join(d, f)).read())


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--list": print("\n".join(os.path.relpath(p, ROOT) for p in pending()) or "Inbox is empty.")
    elif a[0] == "--text": print(ingest(" ".join(a[1:]), kind="text"))
    else:
        for s in a: print(ingest(s))
