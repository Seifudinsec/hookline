"""The small Markdown to HTML converter behind the approval PDF."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from md_html import to_html

def test_headings():
    out = to_html("# One\n## Two\n### Three\n#### Four")
    assert "<h1>One</h1>" in out and "<h2>Two</h2>" in out and "<h3>Three</h3>" in out and "<h4>Four</h4>" in out

def test_paragraph_joins_lines():
    assert to_html("first line\nsecond line\n\nnext") == "<p>first line\nsecond line</p>\n<p>next</p>"

def test_bullet_and_numbered_lists():
    out = to_html("- a\n- b\n\n1. one\n2. two")
    assert "<ul>\n<li>a</li>\n<li>b</li>\n</ul>" in out and "<ol>\n<li>one</li>\n<li>two</li>\n</ol>" in out

def test_task_list_boxes():
    out = to_html("- [ ] open\n- [x] done")
    assert "<li>☐ open</li>" in out and "<li>☑ done</li>" in out

def test_table():
    out = to_html("| a | b |\n|---|---|\n| 1 | 2 |")
    assert "<table>" in out and "<th>a</th>" in out and "<td>1</td>" in out and "<td>2</td>" in out

def test_fenced_code_is_kept_as_is():
    out = to_html("```\nBuilt from:\n- playbook: x <y>\n```")
    assert "<pre><code>Built from:\n- playbook: x &lt;y&gt;</code></pre>" in out

def test_inline_marks():
    out = to_html("**bold** and *italic* and `code` and [link](https://example.com)")
    assert "<strong>bold</strong>" in out and "<em>italic</em>" in out and "<code>code</code>" in out
    assert '<a href="https://example.com">link</a>' in out

def test_blockquote_and_rule():
    out = to_html("> said\n\n---\n\nafter")
    assert "<blockquote><p>said</p></blockquote>" in out and "<hr>" in out

def test_front_matter_is_dropped():
    out = to_html("---\nid: x\nstatus: proposed\n---\n\n# Card")
    assert "status" not in out and "<h1>Card</h1>" in out

def test_escapes_and_keeps_unicode():
    out = to_html("Price < KSh 5,000 & Zoë 🚀")
    assert "&lt;" in out and "&amp;" in out and "KSh" in out and "Zoë" in out and "🚀" in out

def test_unsafe_link_targets_are_dropped():
    out = to_html("[x](javascript:alert(1))")
    assert "javascript" not in out and "x" in out
