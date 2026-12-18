"""Repository checks: the knowledge base and skills stay consistent as people add to them."""
import glob, os, re
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = [p for p in glob.glob(os.path.join(ROOT, "knowledge", "**", "*.md"), recursive=True)
         if not os.path.basename(p).startswith(("_", "README", "INDEX")) and "/inbox/" not in p]
TYPES = {"principle", "framework", "playbook", "format", "checklist", "source", "term", "swipe", "market", "learning"}

def front(p):
    m = re.match(r"---\n(.*?)\n---\n", open(p).read(), re.S)
    return dict(re.findall(r"^(\w+): (.*)$", m.group(1), re.M)) if m else None

@pytest.mark.parametrize("p", CARDS, ids=lambda p: os.path.relpath(p, ROOT))
def test_card_front_matter(p):
    f = front(p)
    assert f, "no front matter"
    assert f.get("id") == os.path.basename(p)[:-3], "id must equal the file name"
    assert f.get("type") in TYPES
    assert f.get("confidence") in {"high", "medium", "low"}
    assert f.get("title") and f.get("updated")

def test_card_ids_unique():
    ids = [os.path.basename(p)[:-3] for p in CARDS]
    assert len(ids) == len(set(ids))

def test_every_link_resolves():
    ids = {os.path.basename(p)[:-3] for p in CARDS}
    files = CARDS + glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))
    bad = [(os.path.relpath(p, ROOT), l) for p in files for l in re.findall(r"\[\[([a-z0-9-]+)\]\]", open(p).read()) if l not in ids]
    assert not bad

@pytest.mark.parametrize("p", glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md")), ids=lambda p: p.split("/")[-2])
def test_skill_has_name_and_description(p):
    f = front(p)
    assert f and f.get("name") == p.split("/")[-2] and len(f.get("description", "")) > 40

def test_no_dashes_in_people_facing_text():
    files = glob.glob(os.path.join(ROOT, "*.md")) + glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True) + CARDS + glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))
    bad = [os.path.relpath(p, ROOT) for p in files if re.search("[–—]", open(p).read())]
    assert not bad

def test_index_is_current():
    import subprocess, sys
    before = open(os.path.join(ROOT, "knowledge", "INDEX.md")).read()
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "index.py")], check=True, capture_output=True)
    assert open(os.path.join(ROOT, "knowledge", "INDEX.md")).read() == before, "run tools/index.py"
