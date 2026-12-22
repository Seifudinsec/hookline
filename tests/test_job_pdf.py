"""One approval PDF per job: every document in one readable file, in the company's brand."""
import json, os, stat, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import job_pdf
TOOL = os.path.join(ROOT, "tools", "job_pdf.py")

@pytest.fixture
def job(tmp_path):
    d = tmp_path / "2026-12-22-test-job"; d.mkdir()
    files = {
        "notes.md": "# Notes\nloose ends",
        "critique.md": "# Critique\n\n| Check | Result |\n|---|---|\n| Swap test | pass |\n| Dated source for every claim | **FAIL**: CBK draft not read |\n\n**Verdict: REWRITE (one line fails).**",
        "sources.md": "# Sources",
        "BRIEF.md": "# Brief",
        "package.md": "# Package",
        "post-extras.md": "# Other hooks",
        "script.md": "Built from:\n- playbook: short-video-script\n- structure: short-form-skeleton\n- hook: relevant-question\n\n# Hook\nCould you list it today?",
        "post.md": "# Post\nPrice < KSh 5,000 & Zoë 🚀",
        "angle.md": "# Angle",
        "script-v1-five-beats.md": "# Old script",
        "references.md": "# References",
    }
    for name, text in files.items():
        (d / name).write_text(text, encoding="utf-8")
    (d / "image.png").write_bytes(b"x")
    return d

@pytest.fixture
def brand(tmp_path):
    b = tmp_path / "brand"; b.mkdir(); return b

def names(paths):
    return [os.path.basename(p) for p in paths]

def test_order_follows_the_spec(job):
    assert names(job_pdf.order_files(str(job))) == [
        "angle.md", "post.md", "script.md", "post-extras.md", "package.md", "BRIEF.md",
        "sources.md", "critique.md", "notes.md", "references.md", "script-v1-five-beats.md"]

def test_earlier_versions_go_last(job):
    (job / "post-v2.md").write_text("# v2")
    assert names(job_pdf.order_files(str(job)))[-2:] == ["post-v2.md", "script-v1-five-beats.md"]

def test_cover_shows_verdict_and_open_fails(job, brand):
    assert job_pdf.verdict(str(job)) == ("REWRITE", ["Dated source for every claim: CBK draft not read"])
    page = job_pdf.render_html(str(job), str(brand))
    assert "For approval" in page and "REWRITE" in page and "CBK draft not read" in page
    assert "short-form-skeleton" in page and "Earlier versions" in page

def test_no_critique_says_not_checked_yet(job, brand):
    (job / "critique.md").unlink()
    assert job_pdf.verdict(str(job)) == ("Not checked yet", [])
    assert "Not checked yet" in job_pdf.render_html(str(job), str(brand))

def test_pass_verdict(job):
    (job / "critique.md").write_text("# Critique\n| Hook | pass |\n\nVerdict: PASS")
    assert job_pdf.verdict(str(job)) == ("PASS", [])

def test_page_keeps_unicode_and_escapes(job, brand):
    page = job_pdf.render_html(str(job), str(brand))
    assert "KSh 5,000 &amp; Zoë 🚀" in page and "Price &lt;" in page and 'charset="utf-8"' in page

def test_tokens_default_when_missing(brand):
    t = job_pdf.load_tokens(str(brand))
    assert set(t) == {"logo", "ink", "background", "accent", "heading_font", "body_font"} and t["logo"] is None

def test_tokens_used_when_present(job, brand):
    (brand / "assets").mkdir(); (brand / "assets" / "logo.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
    (brand / "tokens.json").write_text(json.dumps({"logo": "assets/logo.svg", "accent": "#DE1217", "heading_font": "Montserrat"}))
    t = job_pdf.load_tokens(str(brand))
    assert t["accent"] == "#DE1217" and t["heading_font"] == "Montserrat" and t["ink"] and t["logo"].endswith("logo.svg")
    page = job_pdf.render_html(str(job), str(brand))
    assert "#DE1217" in page and "Montserrat" in page and "<img" in page

def test_falls_back_to_html_without_browser(job, brand, monkeypatch):
    monkeypatch.setenv("HL_BROWSER", "none")
    out = job_pdf.make_pdf(str(job), str(brand))
    assert out.endswith("2026-12-22-test-job-for-approval.html") and os.path.exists(out)

def test_falls_back_when_browser_fails(job, brand, monkeypatch, tmp_path):
    slow = tmp_path / "slow-browser"
    slow.write_text("#!/bin/sh\nsleep 10\n"); slow.chmod(slow.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("HL_BROWSER", str(slow))
    out = job_pdf.make_pdf(str(job), str(brand), timeout=2)
    assert out.endswith(".html") and os.path.exists(out)

def test_cli_says_how_to_print_the_fallback(job, brand):
    env = dict(os.environ, HL_BROWSER="none", MT_ROOT=str(brand.parent))
    r = subprocess.run([sys.executable, TOOL, str(job)], env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "for-approval.html" in r.stdout and "Open it and print to PDF." in r.stdout

def test_old_pdf_is_not_counted_as_a_document(job, brand, monkeypatch):
    monkeypatch.setenv("HL_BROWSER", "none")
    job_pdf.make_pdf(str(job), str(brand))
    assert not any(n.endswith(".html") for n in names(job_pdf.order_files(str(job))))

@pytest.mark.skipif(job_pdf.find_browser() is None, reason="no Chrome, Edge or Chromium here")
def test_makes_a_pdf_when_a_browser_exists(job, brand, monkeypatch):
    monkeypatch.delenv("HL_BROWSER", raising=False)
    out = job_pdf.make_pdf(str(job), str(brand))
    assert out.endswith("2026-12-22-test-job-for-approval.pdf")
    assert open(out, "rb").read(5) == b"%PDF-"

def test_each_document_gets_a_readable_title(job, brand):
    (job / "post.md").write_text("No heading here, just the post.")
    page = job_pdf.render_html(str(job), str(brand))
    assert job_pdf.label(str(job / "post.md")) == "LinkedIn post"
    assert job_pdf.label(str(job / "angle.md")) == "Angle"
    assert job_pdf.label(str(job / "notes.md")) == "Notes"
    assert ">LinkedIn post<" in page and ">Video brief<" in page

def test_verdict_on_the_line_after_a_heading(job):
    (job / "critique.md").write_text("# Critique\n\n## Verdict\n\nPASS\n")
    assert job_pdf.verdict(str(job))[0] == "PASS"

def test_verdict_mentioning_an_earlier_round_reads_the_current_one(job):
    (job / "critique.md").write_text("# Critique\nVerdict: PASS (was REWRITE in round 1)\n")
    assert job_pdf.verdict(str(job))[0] == "PASS"
