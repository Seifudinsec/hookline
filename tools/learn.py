"""The learning engine: the team gets better from everything it does.

Every job logs events to learnings/events.jsonl:
  draft     a piece the team produced (job, tags such as hook/format/topic, frameworks used)
  critique  the critic's pass or fail on each check
  feedback  what a person said: approved, edited or rejected, and why
  result    how a published piece did (impressions, reactions, comments, shares, clicks, enquiries)
  source    something new studied (a video, article, book, competitor post)
  note      anything else worth remembering

`evaluate` turns the evidence into lesson cards in knowledge/learnings/:
  - a tag value (e.g. hook=question on linkedin-post) that beats or trails the rest by 20%+
    over at least 3 results becomes a lesson; confidence grows with evidence (3 low, 6 medium, 12 high)
  - the same feedback reason 3+ times becomes a house rule candidate for a person to approve
  - critic checks that fail often are listed, so the writers know where they slip
`brief` prints the lessons in under 15 lines; the session hook shows it at the start of every session.

Usage:
  python3 tools/learn.py log '{"type":"result","job":"linkedin-post","tags":{"hook":"question"},"metrics":{"impressions":1200,"reactions":40}}'
  python3 tools/learn.py evaluate
  python3 tools/learn.py brief
"""
import datetime, json, os, re, statistics, sys
from collections import Counter, defaultdict

ROOT = os.environ.get("MT_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {"draft", "critique", "feedback", "result", "source", "note"}
MIN_N, LIFT = 3, 0.20
STOP = {"the", "a", "an", "is", "it", "this", "for", "to", "of", "and", "again", "too", "very", "was", "be", "on", "in", "i", "we", "our"}


def _events_path(): return os.path.join(ROOT, "learnings", "events.jsonl")
def _lessons_dir(): return os.path.join(ROOT, "knowledge", "learnings")


def log(event):
    if event.get("type") not in TYPES:
        raise ValueError(f"type must be one of {sorted(TYPES)}")
    event = dict(event, when=event.get("when") or datetime.datetime.now().isoformat(timespec="seconds"))
    os.makedirs(os.path.dirname(_events_path()), exist_ok=True)
    with open(_events_path(), "a") as f: f.write(json.dumps(event) + "\n")
    return event


def events():
    if not os.path.exists(_events_path()): return []
    return [json.loads(l) for l in open(_events_path()) if l.strip()]


def engagement(m):
    """Weighted engagement per 1,000 impressions: comments and shares count more than reactions."""
    imp = m.get("impressions") or m.get("views") or 0
    if not imp: return None
    score = m.get("reactions", 0) + 3 * m.get("comments", 0) + 4 * m.get("shares", 0) + 2 * m.get("clicks", 0) + 50 * m.get("enquiries", 0)
    return 1000 * score / imp


def confidence(n): return "high" if n >= 12 else "medium" if n >= 6 else "low"


def _card(slug, title, tags, confidence_, body):
    os.makedirs(_lessons_dir(), exist_ok=True)
    today = datetime.date.today().isoformat()
    with open(os.path.join(_lessons_dir(), slug + ".md"), "w") as f:
        f.write(f"---\nid: {slug}\ntype: learning\ntitle: {title}\ntags: [{', '.join(tags)}]\nused_by: [strategist, copywriter, scriptwriter, critic, planner]\nsources:\n  - name: Our own results (learnings/events.jsonl)\n    url: learnings/events.jsonl\n    date: {today[:7]}\nconfidence: {confidence_}\nupdated: {today}\n---\n\n# {title}\n\n{body.strip()}\n")


def _lessons_from_results(evs):
    by_job = defaultdict(list)
    for e in evs:
        if e["type"] == "result":
            s = engagement(e.get("metrics", {}))
            if s is not None: by_job[e.get("job", "any")].append((e.get("tags", {}), s))
    made = []
    for job, rows in by_job.items():
        keys = {k for tags, _ in rows for k in tags if k != "format"}
        for key in keys:
            groups = defaultdict(list)
            for tags, s in rows:
                if key in tags: groups[str(tags[key])].append(s)
            for value, scores in groups.items():
                rest = [s for v, ss in groups.items() if v != value for s in ss]
                if len(scores) < MIN_N or len(rest) < MIN_N: continue
                mine, theirs = statistics.median(scores), statistics.median(rest)
                if theirs == 0: continue
                lift = (mine - theirs) / theirs
                if abs(lift) < LIFT: continue
                word = "better" if lift > 0 else "worse"
                slug = re.sub(r"[^a-z0-9]+", "-", f"{job}-{key}-{value}".lower()).strip("-")
                _card(slug, f"{job}: {key} = {value} does {abs(lift):.0%} {word}", [job, key, "learning"], confidence(len(scores)), f"""
On {job}, pieces with **{key} = {value}** scored a median of {mine:.1f} against {theirs:.1f} for the other {key} values: **{abs(lift):.0%} {word}** (n={len(scores)} against n={len(rest)}).

Score = weighted engagement per 1,000 impressions (comments x3, shares x4, clicks x2, enquiries x50, reactions x1).

## What to do
{"Use this more, and keep testing it against one alternative." if lift > 0 else "Use this less. Try it again only with a clear reason, and log the result."}

## Watch out
Correlation from our own small sample. The topic, timing and author also matter. Confidence rises as results come in.
""")
                made.append(slug)
    return made


def _feedback_patterns(evs):
    reasons = [e.get("reason", "") for e in evs if e["type"] == "feedback" and e.get("verdict") in ("rejected", "edited")]
    phrases = Counter()
    for r in reasons:
        words = [w for w in re.findall(r"[a-z']+", r.lower()) if w not in STOP]
        grams = set(words) | {" ".join(p) for p in zip(words, words[1:])}
        phrases.update(grams)
    low = " ".join(reasons).lower()
    repeated = [(p, n) for p, n in phrases.most_common() if n >= MIN_N]
    if not repeated: return False
    lines = "\n".join(f"- \"{('too ' + p) if 'too ' + p in low else p}\": said {n} times. Proposed rule: avoid this. A person approves it before it goes into `brand/` or `RULES.md`." for p, n in repeated[:10])
    _card("feedback-patterns", "What people keep telling us to change", ["feedback", "learning"], confidence(max(n for _, n in repeated)), f"Feedback reasons that came up {MIN_N} or more times. These are house rule candidates.\n\n{lines}\n")
    return True


def _critic_stats(evs):
    tally = defaultdict(lambda: [0, 0])
    for e in evs:
        if e["type"] == "critique":
            for check, ok in e.get("checks", {}).items():
                tally[check][0] += 0 if ok else 1; tally[check][1] += 1
    if not tally: return False
    rows = sorted(((f / t, c, f, t) for c, (f, t) in tally.items()), reverse=True)
    table = "\n".join(f"| {c} | {f} of {t} | {r:.0%} |" for r, c, f, t in rows)
    _card("critic-stats", "Where our drafts fail the critic", ["critic", "learning"], confidence(sum(t for *_, t in rows) // max(len(rows), 1)), f"| Check | Failed | Fail rate |\n|---|---|---|\n{table}\n\nWriters: read the top two before drafting.\n")
    return True


def evaluate():
    evs = events()
    made = _lessons_from_results(evs)
    fb, cs = _feedback_patterns(evs), _critic_stats(evs)
    return {"lessons": made, "feedback_patterns": fb, "critic_stats": cs, "events": len(evs)}


def brief():
    d = _lessons_dir()
    if not os.path.isdir(d): return "No lessons yet. Log results with tools/learn.py."
    titles = []
    for f in sorted(os.listdir(d)):
        if f.endswith(".md") and f != "README.md":
            s = open(os.path.join(d, f)).read()
            t = re.search(r"^title: (.*)$", s, re.M); c = re.search(r"^confidence: (.*)$", s, re.M)
            if t: titles.append(f"- {t.group(1)} ({c.group(1) if c else 'low'} confidence)")
    if not titles: return "No lessons yet. Log results with tools/learn.py."
    return "What the team has learned so far:\n" + "\n".join(titles[:12])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "brief"
    if cmd == "log": print(json.dumps(log(json.loads(sys.argv[2]))))
    elif cmd == "evaluate": print(json.dumps(evaluate()))
    elif cmd == "brief": print(brief())
    else: sys.exit(__doc__)
