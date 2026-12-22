"""First run: Hookline gets to know the company before anyone writes."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, ".claude", "skills", "onboard", "SKILL.md")

def onboard():
    return open(SKILL).read()

def test_onboard_skill_asks_the_five_things():
    s = onboard()
    for word in ("website", "LinkedIn", "brand book", "logos", "proud of", "avoid", "at most three"):
        assert word in s, word

def test_onboard_researches_only_public_material_with_dated_sources():
    s = onboard()
    assert "competitors" in s and "dated source" in s and "public" in s

def test_onboard_writes_brand_files_tokens_and_company_cards():
    s = onboard()
    for f in ("brand.md", "brand-book-summary.md", "offers.md", "proof.md", "message-bank.md", "contacts.md",
              "tokens.json", "knowledge/company/", "status: proposed", "type: company"):
        assert f in s, f

def test_onboard_ends_with_the_profile_pdf_and_approval():
    s = onboard()
    assert "job_pdf.py" in s and "Company profile" in s and "Approved: <yyyy-mm-dd> by <name>" in s and "status: approved" in s

def test_onboard_reviews_a_filled_brand_without_an_interview():
    s = onboard()
    assert "draft" in s and "review" in s and "no interview" in s

def test_front_door_onboards_before_the_first_job():
    s = open(os.path.join(ROOT, ".claude", "skills", "marketing-team", "SKILL.md")).read()
    assert "brand_state.py" in s and "placeholder" in s and "draft" in s and "onboard" in s

def test_example_tokens_match_the_schema():
    t = json.load(open(os.path.join(ROOT, "examples", "brand", "tokens.json")))
    assert set(t) == {"logo", "ink", "background", "accent", "heading_font", "body_font"}
