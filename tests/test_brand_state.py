"""The session shows whether the company's brand is a placeholder, a draft or approved."""
import datetime, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import brand_state
TOOL = os.path.join(ROOT, "tools", "brand_state.py")

def brand(tmp_path, text):
    b = tmp_path / "brand"; b.mkdir(exist_ok=True)
    if text is not None: (b / "brand.md").write_text(text)
    return str(b)

def cli(b):
    return subprocess.run([sys.executable, TOOL, b], capture_output=True, text=True).stdout.strip()

def test_missing_brand_is_placeholder(tmp_path):
    assert brand_state.state(brand(tmp_path, None)) == "placeholder"

def test_example_brand_is_placeholder(tmp_path):
    shipped = open(os.path.join(ROOT, "examples", "brand", "brand.md")).read()
    assert brand_state.state(brand(tmp_path, shipped)) == "placeholder"

def test_filled_brand_without_approval_is_draft(tmp_path):
    assert brand_state.state(brand(tmp_path, "# Acme\n- **Name:** Acme Ltd\n")) == "draft"

def test_approved_brand(tmp_path):
    b = brand(tmp_path, "# Acme\n\nApproved: 2026-12-20 by the owner\n")
    assert brand_state.state(b) == "approved"
    assert brand_state.approved_on(b) == datetime.date(2026, 12, 20)
    assert cli(b).startswith("Brand: approved, approved 2026-12-20") is False
    assert cli(b).startswith("Brand: approved 2026-12-20")

def test_old_approval_suggests_refresh(tmp_path):
    old = (datetime.date.today() - datetime.timedelta(days=200)).isoformat()
    out = cli(brand(tmp_path, f"# Acme\nApproved: {old} by the owner\n"))
    assert "time to refresh" in out and "/hookline:onboard" in out

def test_placeholder_line_says_to_onboard(tmp_path):
    out = cli(brand(tmp_path, None))
    assert out.startswith("Brand: placeholder") and "/hookline:onboard" in out
