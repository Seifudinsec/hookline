import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from brief_check import check

GOOD = """# Video brief
## Goal
Get Tier 2 banks to take the AI readiness test.
## Audience
Heads of IT at Tier 2 Kenyan banks.
## Key message
Start AI where the data is already clean.
## Call to action
Take the free five-minute test.
## Channels
LinkedIn feed.
## Presenter
Winnie.
## Deadline
2027-01-20
## Facts and sources
- 6.3 million LinkedIn members in Kenya (DataReportal, 2025-11, https://datareportal.com/reports/digital-2026-kenya)
## Recommended style
talking-head-series
"""

def test_complete_brief_passes():
    assert check(GOOD) == []

def test_missing_section_is_named():
    probs = check(GOOD.replace("## Call to action\nTake the free five-minute test.\n", ""))
    assert any("Call to action" in p for p in probs)

def test_empty_section_is_named():
    assert any("Presenter" in p for p in check(GOOD.replace("Winnie.", "")))

def test_fact_without_source_or_date_fails():
    bad = GOOD.replace("(DataReportal, 2025-11, https://datareportal.com/reports/digital-2026-kenya)", "")
    assert any("source" in p.lower() for p in check(bad))

def test_unknown_style_fails():
    assert any("style" in p.lower() for p in check(GOOD.replace("talking-head-series", "tiktok dance")))

def test_ai_voice_is_refused():
    assert any("real person" in p for p in check(GOOD.replace("Winnie.", "AI voice (ElevenLabs)")))
