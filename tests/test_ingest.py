import os, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ingest, learn

@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(ingest, "ROOT", str(tmp_path)); monkeypatch.setattr(learn, "ROOT", str(tmp_path))
    return tmp_path

def test_text_file_becomes_inbox_item_and_logs_a_source_event(home):
    f = home / "notes on hooks.txt"; f.write_text("Hooks should name the reader. " * 20)
    p = ingest.ingest(str(f))
    s = open(p).read()
    assert "inbox" in p and "status: to-distil" in s and "Hooks should name the reader" in s
    assert any(e["type"] == "source" for e in learn.events())

def test_url_becomes_inbox_item_for_the_researcher(home):
    p = ingest.ingest("https://example.com/post")
    assert "https://example.com/post" in open(p).read() and "fetch" in open(p).read().lower()

def test_pasted_text_is_accepted(home):
    p = ingest.ingest("A competitor post: we cut onboarding to 2 weeks.", kind="text")
    assert "cut onboarding" in open(p).read()

def test_video_without_speech_tools_explains_what_to_do(home, monkeypatch):
    f = home / "reel.mp4"; f.write_bytes(b"0")
    monkeypatch.setattr(ingest, "transcribe", lambda p: (_ for _ in ()).throw(RuntimeError("no speech model")))
    with pytest.raises(SystemExit) as e:
        ingest.ingest(str(f))
    assert "setup" in str(e.value).lower()

def test_missing_file_is_a_clear_error(home):
    with pytest.raises(SystemExit) as e:
        ingest.ingest(str(home / "nope.pdf"))
    assert "not found" in str(e.value).lower()

def test_inbox_lists_pending(home):
    ingest.ingest("one idea", kind="text"); ingest.ingest("two idea", kind="text")
    assert len(ingest.pending()) == 2

def test_audio_is_decoded_by_ffmpeg_not_pyav(tmp_path):
    import shutil, subprocess
    if not shutil.which("ffmpeg"): pytest.skip("ffmpeg not installed")
    wav = tmp_path / "tone.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=1", str(wav)], check=True)
    a = ingest.decode_audio(str(wav))
    assert a.dtype.name == "float32" and 15000 < len(a) < 17000
