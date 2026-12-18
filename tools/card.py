"""Write knowledge cards in the house format. Used by the research importers."""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "knowledge")

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]

def card(folder, id, type, title, tags, used_by, sources, confidence, body, updated="2026-12-18"):
    src = "\n".join(f"  - name: {s[0]}\n    url: {s[1]}\n    date: {s[2] if len(s) > 2 else 'n.d.'}" for s in sources) or "  []"
    fm = f"---\nid: {id}\ntype: {type}\ntitle: {title}\ntags: [{', '.join(tags)}]\nused_by: [{', '.join(used_by)}]\nsources:\n{src}\nconfidence: {confidence}\nupdated: {updated}\n---\n\n# {title}\n\n{body.strip()}\n"
    p = os.path.join(ROOT, folder, id + ".md"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(fm.replace("—", ",").replace("–", "-")); return p
