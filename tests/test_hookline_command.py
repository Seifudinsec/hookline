"""/hookline: the plugin's own front page. It names every role and every tool command."""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, ".claude", "skills")
CARD = os.path.join(SKILLS, "hookline", "SKILL.md")


def card():
    return open(CARD).read()


def test_the_command_exists_and_only_a_person_starts_it():
    text = card()
    front = text.split("---")[1]
    assert re.search(r"^name: hookline$", front, re.M)
    assert re.search(r"^disable-model-invocation: true$", front, re.M)


def test_it_lists_every_role():
    roles = [d for d in os.listdir(SKILLS) if d not in ("hookline", "onboard") and os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))]
    assert len(roles) == 9
    for r in roles:
        assert f"/hookline:{r}" in card(), r


def test_it_lists_every_tool_command():
    for cmd in ["tools/learn.py log", "tools/learn.py evaluate", "tools/learn.py brief",
                "tools/ingest.py", "tools/brief_check.py", "tools/index.py", "setup.sh"]:
        assert cmd in card(), cmd


def test_it_follows_the_house_style():
    assert "—" not in card() and "–" not in card()


def test_it_offers_onboarding_and_the_new_tools():
    for cmd in ["/hookline:onboard", "tools/job_pdf.py", "tools/kb_check.py", "tools/brand_state.py"]:
        assert cmd in card(), cmd
