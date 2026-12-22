"""Repository checks: the knowledge base and skills stay consistent as people add to them."""
import glob, os, re
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = [p for p in glob.glob(os.path.join(ROOT, "knowledge", "**", "*.md"), recursive=True)
         if not os.path.basename(p).startswith(("_", "README", "INDEX")) and "/inbox/" not in p]
TYPES = {"principle", "framework", "playbook", "format", "checklist", "source", "term", "swipe", "market", "learning", "company"}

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

# Cards name their options, so the tools can check a draft was built from them.
HOOK_TYPES = ["identity-framing", "problem-and-solution", "contrarian-take", "percentile-ladder", "a-versus-b",
              "vulnerability", "relevant-question", "curiosity-gap", "credibility", "borrowed-authority"]
CARD_IDS = {os.path.basename(p)[:-3] for p in CARDS}

def id_list(value):
    return [x.strip() for x in (value or "").strip().strip("[]").split(",") if x.strip()]

def test_hook_types_card_lists_its_options():
    f = front(os.path.join(ROOT, "knowledge", "frameworks", "founder-hook-types.md"))
    assert id_list(f.get("options")) == HOOK_TYPES

def test_every_playbook_names_its_structures_and_formats():
    for p in glob.glob(os.path.join(ROOT, "knowledge", "playbooks", "*.md")):
        f = front(p)
        assert "structures" in f and "formats" in f, os.path.basename(p)
        missing = [i for i in id_list(f["structures"]) + id_list(f["formats"]) if i not in CARD_IDS]
        assert not missing, (os.path.basename(p), missing)

def test_logged_hook_values_are_known_options():
    log = os.path.join(ROOT, "learnings", "events.jsonl")
    if not os.path.exists(log): return
    hooks = set(re.findall(r'"hook": *"([^"]*)"', open(log).read()))
    assert hooks <= set(HOOK_TYPES), hooks - set(HOOK_TYPES)

# Every role works from the knowledge base and proves it.
def skill(name):
    return open(os.path.join(ROOT, ".claude", "skills", name, "SKILL.md")).read()

MAKERS = ["copywriter", "scriptwriter", "designer", "planner", "strategist"]

def test_makers_require_the_built_from_block():
    for name in MAKERS:
        s = skill(name)
        assert "Built from" in s and "kb_check.py" in s, name

def test_only_the_researcher_may_go_outside():
    r = skill("researcher")
    assert "gap research" in r and "status: proposed" in r
    for name in MAKERS + ["critic", "planner", "analyst", "marketing-team"]:
        assert "only from the knowledge base" in skill(name), name

def test_scriptwriter_headings_are_the_structure_beats():
    assert "beats" in skill("scriptwriter")

def test_scorecard_checks_the_knowledge_base_first():
    s = open(os.path.join(ROOT, "knowledge", "checklists", "critic-scorecard.md")).read()
    first = re.search(r"^## (.*)$", s, re.M).group(1)
    assert first == "Built from the knowledge base"
    for cid in ("kb-playbook", "kb-structure", "kb-hook-type"):
        assert cid in s and cid in skill("critic")

def test_follow_ups_go_through_the_front_door():
    assert "follow-up" in open(os.path.join(ROOT, "CLAUDE.md")).read()
    front_door = skill("marketing-team")
    assert "follow-up" in front_door and "gap" in front_door and "job_pdf.py" in front_door

def test_index_lists_company_and_added_cards(tmp_path):
    import shutil, subprocess, sys
    k = tmp_path / "knowledge"
    for folder, cid in (("company", "acme-overview"), ("added", "how-to-list")):
        (k / folder).mkdir(parents=True)
        (k / folder / f"{cid}.md").write_text(f"---\nid: {cid}\ntype: company\ntitle: {cid} title\nstatus: approved\nconfidence: high\nupdated: 2026-12-22\n---\n")
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "index.py"), str(tmp_path)], check=True, capture_output=True)
    index = (k / "INDEX.md").read_text()
    assert "## company (1)" in index and "## added (1)" in index and "acme-overview title" in index

def test_docs_mention_onboarding_and_the_approval_pdf():
    site = os.path.join("public", "site") if os.path.isdir(os.path.join(ROOT, "public", "site")) else "site"
    for doc in ("README.md", os.path.join("docs", "USER-GUIDE.md"), os.path.join(site, "docs.html"), os.path.join(site, "index.html")):
        text = open(os.path.join(ROOT, doc)).read()
        assert "/hookline:onboard" in text and "for-approval.pdf" in text, doc
        assert "knowledge base" in text, doc

def test_hand_off_paths_and_stripping_work_in_the_plugin_edition():
    s = skill("marketing-team")
    assert '"${MT_ROOT:-.}/work/<job>"' in s and "--strip" in s
    assert "Verdict: PASS" in skill("critic")

def test_playbooks_say_what_a_draft_must_name():
    for name in ("short-video-script", "linkedin-post", "carousel"):
        f = front(os.path.join(ROOT, "knowledge", "playbooks", name + ".md"))
        assert "hook" in id_list(f.get("needs")), name
