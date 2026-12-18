import json, os, subprocess, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import learn

@pytest.fixture
def home(tmp_path, monkeypatch):
    (tmp_path / "knowledge" / "learnings").mkdir(parents=True)
    monkeypatch.setattr(learn, "ROOT", str(tmp_path))
    return tmp_path

def result(hook, impressions, reactions, comments=0, fmt="linkedin-post"):
    return {"type": "result", "job": fmt, "tags": {"hook": hook, "format": fmt}, "metrics": {"impressions": impressions, "reactions": reactions, "comments": comments}}

def test_log_appends_event_with_timestamp(home):
    learn.log({"type": "note", "text": "hi"})
    lines = (home / "learnings" / "events.jsonl").read_text().splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["when"]

def test_log_rejects_unknown_type(home):
    with pytest.raises(ValueError):
        learn.log({"type": "gossip"})

def test_pattern_needs_three_results_before_it_becomes_a_lesson(home):
    for _ in range(2): learn.log(result("question", 1000, 80))
    for _ in range(4): learn.log(result("statistic", 1000, 20))
    learn.evaluate()
    assert not (home / "knowledge" / "learnings" / "linkedin-post-hook-question.md").exists()

def test_strong_pattern_becomes_a_lesson_card_with_evidence(home):
    for _ in range(3): learn.log(result("question", 1000, 80, 10))
    for _ in range(4): learn.log(result("statistic", 1000, 20))
    learn.evaluate()
    card = (home / "knowledge" / "learnings" / "linkedin-post-hook-question.md").read_text()
    assert "type: learning" in card and "confidence: low" in card and "n=3" in card and "better" in card

def test_weak_pattern_is_recorded_as_worse(home):
    for _ in range(3): learn.log(result("question", 1000, 80))
    for _ in range(3): learn.log(result("statistic", 1000, 10))
    learn.evaluate()
    assert "worse" in (home / "knowledge" / "learnings" / "linkedin-post-hook-statistic.md").read_text()

def test_confidence_grows_with_evidence(home):
    for _ in range(12): learn.log(result("question", 1000, 80))
    for _ in range(12): learn.log(result("statistic", 1000, 10))
    learn.evaluate()
    assert "confidence: high" in (home / "knowledge" / "learnings" / "linkedin-post-hook-question.md").read_text()

def test_repeated_feedback_becomes_a_house_rule_candidate(home):
    for t in ["too salesy", "this is too salesy for banks", "Too salesy again"]:
        learn.log({"type": "feedback", "verdict": "rejected", "reason": t})
    learn.evaluate()
    txt = (home / "knowledge" / "learnings" / "feedback-patterns.md").read_text()
    assert "too salesy" in txt.lower() and "3" in txt

def test_critic_fail_rate_is_tracked_per_check(home):
    for ok in [False, False, True]:
        learn.log({"type": "critique", "job": "linkedin-post", "checks": {"swap-test": ok, "hook-clear": True}})
    learn.evaluate()
    txt = (home / "knowledge" / "learnings" / "critic-stats.md").read_text()
    assert "swap-test" in txt and "67%" in txt

def test_brief_lists_lessons_shortly(home):
    for _ in range(3): learn.log(result("question", 1000, 80))
    for _ in range(3): learn.log(result("statistic", 1000, 10))
    learn.evaluate()
    out = learn.brief()
    assert "question" in out and len(out.splitlines()) <= 15

def test_cli_logs_from_json_argument(home):
    env = dict(os.environ, MT_ROOT=str(home))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "learn.py"), "log", '{"type":"note","text":"x"}'], capture_output=True, text=True, env=env)
    assert r.returncode == 0 and (home / "learnings" / "events.jsonl").exists()
