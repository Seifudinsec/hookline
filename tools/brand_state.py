"""Is the company's brand a placeholder, a draft or approved? Prints one line for the session status.

Run: python3 tools/brand_state.py <brand folder>
Approval is a line in brand/brand.md:  Approved: 2026-12-22 by <name>
"""
import datetime, os, re, sys

REFRESH_DAYS = 183
_APPROVED = re.compile(r"^\W*Approved:\W*(\d{4}-\d{2}-\d{2})\s+by\s+(.+?)\W*$", re.M)


def _text(brand_dir):
    p = os.path.join(brand_dir, "brand.md")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else None


def state(brand_dir):
    text = _text(brand_dir)
    if text is None or "Example Co" in text:
        return "placeholder"
    return "approved" if _APPROVED.search(text) else "draft"


def approved_on(brand_dir):
    m = _APPROVED.search(_text(brand_dir) or "")
    return datetime.date.fromisoformat(m.group(1)) if m else None


def line(brand_dir):
    s = state(brand_dir)
    if s == "placeholder":
        return "Brand: placeholder (still the example). Run /hookline:onboard before the first job."
    if s == "draft":
        return "Brand: draft, not approved yet. Run /hookline:onboard to review and approve it."
    m = _APPROVED.search(_text(brand_dir))
    out = f"Brand: approved {m.group(1)} by {m.group(2)}"
    if (datetime.date.today() - approved_on(brand_dir)).days > REFRESH_DAYS:
        out += "; time to refresh: run /hookline:onboard"
    return out


if __name__ == "__main__":
    print(line(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand")))
