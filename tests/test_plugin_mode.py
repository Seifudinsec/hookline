"""Plugin mode: code and knowledge come from the plugin folder; each user's own data lives in their project."""
import glob, json, os, re, subprocess
import pytest
slow_setup = pytest.mark.skipif(bool(os.environ.get("HL_IN_SETUP")), reason="setup is running this suite")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SESSION = os.path.join(ROOT, "tools", "session.sh")

def session(tmp_path, plugin=True):
    project = tmp_path / "project"; project.mkdir(exist_ok=True)
    envfile = tmp_path / "env"; envfile.write_text("")
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project), CLAUDE_ENV_FILE=str(envfile), HOME=str(tmp_path))
    env.pop("MT_ROOT", None); env.pop("CLAUDE_PLUGIN_ROOT", None)
    if plugin: env["CLAUDE_PLUGIN_ROOT"] = ROOT
    out = subprocess.run(["bash", SESSION], env=env, capture_output=True, text=True, timeout=60).stdout
    return out, envfile.read_text(), project

def test_plugin_session_points_tools_at_plugin_and_data_at_project(tmp_path):
    out, envs, project = session(tmp_path)
    assert f'export HOOKLINE="{ROOT}"' in envs
    assert f'export MT_ROOT="{project}/hookline"' in envs

def test_plugin_session_says_how_to_start_when_project_is_new(tmp_path):
    out, _, _ = session(tmp_path)
    assert "not set up" in out.lower() and "setup.sh" in out

def test_plugin_session_carries_the_hard_rules(tmp_path):
    out, _, _ = session(tmp_path)
    assert "never publish" in out.lower() and "real person" in out.lower()

def test_folder_mode_keeps_everything_in_the_repo(tmp_path):
    out, envs, _ = session(tmp_path, plugin=False)
    assert f'export HOOKLINE="{ROOT}"' in envs and f'export MT_ROOT="{ROOT}"' in envs

@slow_setup
def test_setup_makes_a_workspace_with_an_example_brand(tmp_path):
    ws = tmp_path / "project" / "hookline"
    env = dict(os.environ, MT_ROOT=str(ws), HL_VENV=str(tmp_path / "venv"), HL_SKIP_SPEECH="1")
    r = subprocess.run(["bash", os.path.join(ROOT, "setup.sh")], env=env, capture_output=True, text=True, timeout=600)
    assert "SETUP: READY" in r.stdout, r.stdout + r.stderr
    for d in ["brand/brand.md", "work", "learnings", "knowledge/inbox", "knowledge/learnings"]:
        assert (ws / d).exists(), d
    assert (tmp_path / "venv" / ".setup-ok").exists()

@slow_setup
def test_setup_never_overwrites_an_existing_brand(tmp_path):
    ws = tmp_path / "ws"; (ws / "brand").mkdir(parents=True); (ws / "brand" / "brand.md").write_text("OURS")
    env = dict(os.environ, MT_ROOT=str(ws), HL_VENV=str(tmp_path / "venv"), HL_SKIP_SPEECH="1")
    subprocess.run(["bash", os.path.join(ROOT, "setup.sh")], env=env, capture_output=True, text=True, timeout=600)
    assert (ws / "brand" / "brand.md").read_text() == "OURS"

def test_skills_call_tools_through_the_hookline_path():
    bare = [p for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "*", "SKILL.md"))
            if re.search(r"python3? tools/", open(p).read())]
    assert not bare, bare

def test_session_sends_follow_ups_through_the_front_door(tmp_path):
    out, _, _ = session(tmp_path)
    assert "front door" in out.lower() and "follow-up" in out.lower()

def test_session_reports_brand_state(tmp_path):
    out, _, _ = session(tmp_path)
    assert "Brand: placeholder" in out
