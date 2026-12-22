"""kb_check proves a draft was built from the knowledge base."""
import os, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kb_check
KB = os.path.join(ROOT, "tools", "kb_check.py")

def card(path, cid, type_=None, **fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    extra = "".join(f"{k}: {v}\n" for k, v in fields.items())
    kind = type_ or ("playbook" if "structures" in fields else "framework")
    path.write_text(f"---\nid: {cid}\ntype: {kind}\ntitle: {cid}\n{extra}confidence: high\nupdated: 2026-12-22\n---\n\n# {cid}\n")

@pytest.fixture
def tree(tmp_path):
    plug, mine = tmp_path / "plugin" / "knowledge", tmp_path / "mine" / "knowledge"
    card(plug / "playbooks" / "short-video-script.md", "short-video-script", structures="[short-form-skeleton, professional-script]", formats="[short-video-format]", needs="[structure, hook]", type_="playbook")
    card(plug / "frameworks" / "short-form-skeleton.md", "short-form-skeleton")
    card(plug / "frameworks" / "professional-script.md", "professional-script")
    card(plug / "frameworks" / "triple-loop.md", "triple-loop")
    card(plug / "frameworks" / "re-hooks.md", "re-hooks")
    card(plug / "frameworks" / "but-therefore.md", "but-therefore")
    card(plug / "frameworks" / "sentence-rhythm.md", "sentence-rhythm")
    card(plug / "formats" / "short-video-format.md", "short-video-format")
    card(plug / "frameworks" / "founder-hook-types.md", "founder-hook-types", options="[contrarian-take, relevant-question]")
    card(plug / "inbox" / "secret.md", "secret")
    card(mine / "company" / "acme.md", "acme", status="proposed")
    card(mine / "added" / "how-to-list.md", "how-to-list", status="approved")
    card(mine / "learnings" / "linkedin-post-hook-question.md", "linkedin-post-hook-question")
    return [str(plug), str(mine)]

GOOD = """Built from:
- playbook: short-video-script
- structure: short-form-skeleton
- hook: relevant-question
- format: short-video-format
- cards: re-hooks, but-therefore, sentence-rhythm, how-to-list
- lessons: linkedin-post-hook-question

# Hook
"""

def test_valid_block_is_ok(tree):
    assert kb_check.check(GOOD, tree) == []

def test_missing_block(tree):
    problems = kb_check.check("# Just a script\n", tree)
    assert len(problems) == 1 and "Built from" in problems[0]

def test_unknown_card_id(tree):
    problems = kb_check.check(GOOD.replace("re-hooks", "five-beats"), tree)
    assert len(problems) == 1 and "five-beats" in problems[0]

def test_unapproved_company_card(tree):
    problems = kb_check.check(GOOD.replace("how-to-list", "acme"), tree)
    assert len(problems) == 1 and "acme" in problems[0] and "approved" in problems[0]

def test_structure_not_in_playbook(tree):
    problems = kb_check.check(GOOD.replace("structure: short-form-skeleton", "structure: triple-loop"), tree)
    assert len(problems) == 1 and "triple-loop" in problems[0]

def test_hook_not_an_option(tree):
    problems = kb_check.check(GOOD.replace("relevant-question", "shock-statistic"), tree)
    assert len(problems) == 1 and "shock-statistic" in problems[0]

def test_inbox_material_is_not_a_card(tree):
    problems = kb_check.check(GOOD.replace("how-to-list", "secret"), tree)
    assert len(problems) == 1 and "secret" in problems[0]

def test_loose_block_parses_like_tidy():
    loose = "Built From:\n- Playbook:  Short-Video-Script\n-  cards: re-hooks,but-therefore  sentence-rhythm\n"
    assert kb_check.parse_built_from(loose) == {"playbook": ["short-video-script"], "cards": ["re-hooks", "but-therefore", "sentence-rhythm"]}

def test_no_block_parses_empty():
    assert kb_check.parse_built_from("# Title\nNothing here\n") == {}

def run(tree, path):
    env = dict(os.environ, HOOKLINE=os.path.dirname(tree[0]), MT_ROOT=os.path.dirname(tree[1]))
    return subprocess.run([sys.executable, KB, str(path)], env=env, capture_output=True, text=True)

def test_cli_prints_kb_ok_and_exit_codes(tree, tmp_path):
    good, bad = tmp_path / "good.md", tmp_path / "bad.md"
    good.write_text(GOOD); bad.write_text("# no block\n")
    ok = run(tree, good)
    assert ok.returncode == 0 and ok.stdout.strip() == "KB: OK"
    no = run(tree, bad)
    assert no.returncode == 1 and "Built from" in no.stdout

# Final review fixes
def test_missing_structure_fails_when_the_playbook_has_structures(tree):
    problems = kb_check.check(GOOD.replace("- structure: short-form-skeleton\n", ""), tree)
    assert len(problems) == 1 and "structure" in problems[0]

def test_missing_hook_fails_when_the_playbook_needs_one(tree):
    problems = kb_check.check(GOOD.replace("- hook: relevant-question\n", ""), tree)
    assert len(problems) == 1 and "hook" in problems[0]

def test_a_card_that_is_not_a_playbook_cannot_be_the_playbook(tree):
    problems = kb_check.check(GOOD.replace("playbook: short-video-script", "playbook: re-hooks"), tree)
    assert any("re-hooks is not a playbook" in p for p in problems)

def test_format_must_be_one_the_playbook_names(tree):
    card(__import__("pathlib").Path(tree[0]) / "formats" / "linkedin-post-format.md", "linkedin-post-format")
    problems = kb_check.check(GOOD.replace("format: short-video-format", "format: linkedin-post-format"), tree)
    assert len(problems) == 1 and "linkedin-post-format" in problems[0]

def test_a_folder_called_company_above_the_knowledge_base_changes_nothing(tmp_path):
    import shutil
    plug = tmp_path / "company" / "plugin" / "knowledge"
    card(plug / "playbooks" / "p.md", "p", structures="[]", formats="[]")
    card(plug / "frameworks" / "x.md", "x")
    assert kb_check.check("Built from:\n- playbook: p\n- cards: x\n", [str(plug)]) == []

def test_markdown_styled_blocks_and_ids_parse(tree):
    styled = ("**Built from:**\n\n- playbook: [[short-video-script]]\n- structure: `short-form-skeleton`\n"
              "- hook: relevant-question\n- format: short-video-format.md\n- cards: [[re-hooks]], but-therefore\n")
    assert kb_check.check(styled, tree) == []
    assert kb_check.parse_built_from("## Built from\n- playbook: x\n") == {"playbook": ["x"]}

def test_strip_removes_the_block_for_posting():
    text = "Built from:\n- playbook: linkedin-post\n- hook: relevant-question\n\nThe post starts here.\n"
    assert kb_check.strip_built_from(text) == "The post starts here.\n"
    assert kb_check.strip_built_from("No block\n") == "No block\n"
