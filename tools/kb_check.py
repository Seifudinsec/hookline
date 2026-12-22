"""Check that a draft was built from the knowledge base.

Every draft starts with a block like this:

    Built from:
    - playbook: short-video-script
    - structure: short-form-skeleton
    - hook: relevant-question
    - format: short-video-format
    - cards: re-hooks, but-therefore
    - lessons: linkedin-post-hook-question

Run: python3 tools/kb_check.py <draft.md>   prints "KB: OK" or one line per problem.
     python3 tools/kb_check.py --strip <draft.md>   prints the draft without the block, for posting.
"""
import os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ("playbook", "structure", "hook", "format", "cards", "lessons")


_HEAD = re.compile(r"^[\s#*_>]*built from[\s*_]*:?[\s*_]*$", re.I)
_ITEM = re.compile(r"^\s*[-*+]\s*[*_]*([A-Za-z]+)[*_]*\s*:[*_]*\s*(.*)$")


def _clean(raw):
    i = raw.strip().strip("`*_").strip()
    i = re.sub(r"^\[\[(.*)\]\]$", r"\1", i)
    i = re.sub(r"\.md$", "", i.strip("`"))
    return os.path.basename(i).lower()


def _block(lines):
    """Index of the heading line and the index after the block's last bullet, or None."""
    start = next((i for i, l in enumerate(lines) if _HEAD.match(l)), None)
    if start is None:
        return None
    j, end = start + 1, start + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    while j < len(lines) and _ITEM.match(lines[j]):
        j += 1; end = j
    return start, end


def parse_built_from(text):
    lines = text.splitlines()
    span = _block(lines)
    if span is None:
        return {}
    out = {}
    for line in lines[span[0] + 1:span[1]]:
        m = _ITEM.match(line)
        if not m:
            continue
        key = m.group(1).lower()
        if key in KEYS:
            ids = [_clean(i) for i in re.split(r"[,\s]+", m.group(2).strip()) if _clean(i)]
            if ids:
                out[key] = ids
    return out


def strip_built_from(text):
    """The text without its Built from block, for the files a person posts."""
    lines = text.splitlines(keepends=True)
    span = _block([l.rstrip("\n") for l in lines])
    if span is None:
        return text
    rest = lines[:span[0]] + lines[span[1]:]
    while rest and not rest[0].strip():
        rest.pop(0)
    return "".join(rest)


def roots():
    found = []
    for base in (os.environ.get("HOOKLINE"), os.environ.get("MT_ROOT"), HERE):
        if base:
            k = os.path.realpath(os.path.join(base, "knowledge"))
            if os.path.isdir(k) and k not in found:
                found.append(k)
    return found


def find_card(card_id, roots):
    for root in roots:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x != "inbox"]
            if card_id + ".md" in files:
                return os.path.join(d, card_id + ".md")
    return None


def front(path):
    m = re.match(r"---\n(.*?)\n---\n", open(path, encoding="utf-8").read(), re.S)
    return dict(re.findall(r"^(\w+): *(.*?) *(?:#.*)?$", m.group(1), re.M)) if m else {}


def id_list(value):
    return [x.strip().lower() for x in (value or "").strip().strip("[]").split(",") if x.strip()]


def usable(path, roots=None):
    """Company and gap cards count only once approved. Judged from the path inside its knowledge root."""
    path = os.path.realpath(path)
    for root in roots or [os.path.dirname(os.path.dirname(path))]:
        root = os.path.realpath(root)
        if path.startswith(root + os.sep):
            if os.path.relpath(path, root).split(os.sep)[0] in ("company", "added"):
                return front(path).get("status") == "approved"
            return True
    return True


def hook_options(roots):
    opts = set()
    for root in roots:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x != "inbox"]
            for f in files:
                if f.endswith(".md"):
                    p = os.path.join(d, f)
                    if usable(p, roots):
                        opts.update(id_list(front(p).get("options")))
    return opts


def check(text, roots):
    block = parse_built_from(text)
    if not block:
        return ["No Built from block: start the draft with the playbook, structure, hook, format and cards it was built from."]
    problems = []
    if "playbook" not in block:
        problems.append("No playbook named in the Built from block.")
    for key in ("playbook", "structure", "format", "cards", "lessons"):
        for cid in block.get(key, []):
            path = find_card(cid, roots)
            if not path:
                problems.append(f"{key}: no card called {cid} in the knowledge base.")
            elif not usable(path, roots):
                problems.append(f"{key}: {cid} is not approved yet, so it can't be used.")
    playbook = find_card(block["playbook"][0], roots) if block.get("playbook") else None
    if playbook and front(playbook).get("type") != "playbook":
        problems.append(f"playbook: {block['playbook'][0]} is not a playbook; name the playbook for the job.")
        playbook = None
    if playbook:
        pf, name = front(playbook), block["playbook"][0]
        for key, field in (("structure", "structures"), ("format", "formats")):
            allowed = id_list(pf.get(field))
            for cid in block.get(key, []):
                if allowed and cid not in allowed and find_card(cid, roots):
                    problems.append(f"{key}: {cid} is not one the {name} playbook allows ({', '.join(allowed)}).")
        if id_list(pf.get("structures")) and not block.get("structure"):
            problems.append(f"structure: the {name} playbook needs one of {', '.join(id_list(pf.get('structures')))}; name it.")
        if "hook" in id_list(pf.get("needs")) and not block.get("hook"):
            problems.append(f"hook: the {name} playbook needs a named hook type; name it.")
    if block.get("hook"):
        options = hook_options(roots)
        for h in block["hook"]:
            if h not in options:
                problems.append(f"hook: {h} is not a named hook type in the knowledge base.")
    return problems


def main(argv):
    if len(argv) == 3 and argv[1] == "--strip":
        print(strip_built_from(open(argv[2], encoding="utf-8").read()), end=""); return 0
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1]); return 2
    problems = check(open(argv[1], encoding="utf-8").read(), roots())
    print("KB: OK" if not problems else "\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
