"""Make one approval PDF for a job: every Markdown file in it, in order, in the company's brand.

Run: python3 tools/job_pdf.py work/<job> [--title "..."]
Writes work/<job>/<job>-for-approval.pdf through a headless Chrome, Edge or Chromium.
With no browser it writes <job>-for-approval.html instead: open it and print to PDF.
The Markdown files are never changed.
"""
import base64, datetime, html, json, mimetypes, os, re, shutil, string, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from md_html import to_html, inline
from kb_check import parse_built_from

DRAFTS = ["post", "script", "carousel", "lead-magnet", "client-story", "calendar", "email"]
FIXED = {"angle": 0, "package": 3, "brief": 4, "sources": 5, "critique": 6}
EARLIER = re.compile(r"-v\d", re.I)
DEFAULTS = {"logo": None, "ink": "#161616", "background": "#ffffff", "accent": "#3b3b3b",
            "heading_font": "'Helvetica Neue', Arial, sans-serif", "body_font": "'Helvetica Neue', Arial, sans-serif"}


def _rank(name):
    stem = name[:-3].lower()
    if EARLIER.search(stem):
        return (9, 0, stem)
    if stem in FIXED:
        return (FIXED[stem], 0, stem)
    if stem.endswith("-extras"):
        return (2, 0, stem)
    for i, d in enumerate(DRAFTS):
        if stem == d or stem.startswith(d + "-"):
            return (1, i, stem)
    return (7, 0, stem)


LABELS = {"angle": "Angle", "post": "LinkedIn post", "script": "Video script", "carousel": "Carousel",
          "post-extras": "Other hooks and extras", "package": "Package", "brief": "Video brief",
          "sources": "Sources", "critique": "Critique", "calendar": "Calendar"}


def label(path):
    stem = os.path.basename(path)[:-3]
    if stem.lower() in LABELS:
        return LABELS[stem.lower()]
    m = re.search(r"^# +(.+)$", open(path, encoding="utf-8").read(), re.M)
    return m.group(1).strip() if m else stem.replace("-", " ").capitalize()


def order_files(folder):
    names = [n for n in os.listdir(folder) if n.lower().endswith(".md") and not n.startswith((".", "_"))]
    return [os.path.join(folder, n) for n in sorted(names, key=_rank)]


def verdict(folder):
    path = os.path.join(folder, "critique.md")
    if not os.path.exists(path):
        return ("Not checked yet", [])
    text = open(path, encoding="utf-8").read()
    lines, state = text.splitlines(), None
    for i, l in enumerate(lines):
        m = re.match(r"^[\W_]*verdict[\W_]*:?[\W_]*(PASS|REWRITE)\b", l, re.I)
        if not m and re.match(r"^[\W_]*verdict[\W_]*$", l, re.I):
            nxt = next((x for x in lines[i + 1:] if x.strip()), "")
            m = re.match(r"^[\W_]*(PASS|REWRITE)\b", nxt, re.I)
        if m:
            state = m.group(1).upper()
    if state is None:
        return ("Not checked yet", [])
    fails = []
    if state == "REWRITE":
        for row in text.splitlines():
            if not row.lstrip().startswith("|"):
                continue
            cells = [c.strip().replace("**", "") for c in row.strip().strip("|").split("|")]
            for c in cells[1:]:
                if "FAIL" in c:
                    m = re.search(r"FAIL[^:]*:\s*(.*)", c)
                    why = (m.group(1) if m else c.replace("FAIL", "")).strip()
                    fails.append(f"{cells[0]}: {why}" if why else cells[0])
                    break
    return (state, fails)


def load_tokens(brand_dir):
    t = dict(DEFAULTS)
    path = os.path.join(brand_dir, "tokens.json")
    if os.path.exists(path):
        try:
            data = json.load(open(path, encoding="utf-8"))
        except ValueError:
            data = {}
        t.update({k: v for k, v in data.items() if k in DEFAULTS and v})
    if t["logo"]:
        logo = os.path.join(brand_dir, t["logo"])
        t["logo"] = logo if os.path.exists(logo) else None
    return t


def _font_faces(brand_dir, t):
    fonts = os.path.join(brand_dir, "assets", "fonts")
    if not os.path.isdir(fonts):
        return ""
    faces = []
    for f in sorted(os.listdir(fonts)):
        if f.lower().endswith((".ttf", ".otf", ".woff", ".woff2")):
            fam = t["heading_font"].split(",")[0].strip("'\" ")
            if fam.replace(" ", "").lower() not in f.replace(" ", "").replace("-", "").lower():
                fam = t["body_font"].split(",")[0].strip("'\" ")
            weight = "700" if re.search(r"bold|black|heavy", f, re.I) else "400"
            url = "file://" + os.path.abspath(os.path.join(fonts, f))
            faces.append(f"@font-face {{ font-family: '{fam}'; src: url('{url}'); font-weight: {weight}; }}")
    return "\n".join(faces)


def _logo(t):
    if not t["logo"]:
        return ""
    mime = mimetypes.guess_type(t["logo"])[0] or "image/png"
    data = base64.b64encode(open(t["logo"], "rb").read()).decode()
    return f'<img class="logo" src="data:{mime};base64,{data}" alt="Logo">'


def _title(folder):
    name = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", os.path.basename(os.path.normpath(folder)))
    return name.replace("-", " ").capitalize()


def render_html(folder, brand_dir, title=None):
    t = load_tokens(brand_dir)
    files = order_files(folder)
    state, fails = verdict(folder)
    cls = {"PASS": "pass", "REWRITE": "rewrite"}.get(state, "unchecked")
    v = f'<div class="verdict {cls}"><p>Critic\'s verdict: <strong>{html.escape(state)}</strong></p>'
    if fails:
        v += "<p>Still failing:</p><ul>" + "".join(f"<li>{inline(f)}</li>" for f in fails) + "</ul>"
    v += "</div>"
    built = []
    for p in files:
        if EARLIER.search(os.path.basename(p)):
            continue
        block = parse_built_from(open(p, encoding="utf-8").read())
        if block:
            parts = "; ".join(f"{k} {', '.join(ids)}" for k, ids in block.items())
            built.append(f"<li><code>{html.escape(os.path.basename(p))}</code>: {html.escape(parts)}</li>")
    built_html = f'<div class="built"><h3>Built from</h3><ul>{"".join(built)}</ul></div>' if built else ""
    contents, docs, earlier_started = [], [], False
    for i, p in enumerate(files):
        name = os.path.basename(p)
        body = to_html(open(p, encoding="utf-8").read())
        if EARLIER.search(name) and not earlier_started:
            earlier_started = True
            docs.append('<h2 class="part">Earlier versions</h2>')
            contents.append('<li style="list-style:none;margin-top:.5em"><em>Earlier versions</em></li>')
        title_i = html.escape(label(p))
        contents.append(f'<li><a href="#d{i}">{title_i}</a> <span class="file">{html.escape(name)}</span></li>')
        cls_doc = "doc" if not (earlier_started and docs[-1].startswith('<h2 class="part">')) else ""
        docs.append(f'<section class="{cls_doc}" id="d{i}"><p class="file">{html.escape(name)}</p>\n{"" if body.startswith("<h1>") else f'<h1 class="doc-title">{title_i}</h1>'}\n{body}\n</section>')
    page = string.Template(open(os.path.join(HERE, "pdf_template.html"), encoding="utf-8").read())
    return page.safe_substitute(
        title=html.escape(title or _title(folder)), date=datetime.date.today().strftime("%-d %B %Y") if os.name != "nt" else datetime.date.today().strftime("%d %B %Y"),
        logo=_logo(t), verdict=v, built=built_html, contents="".join(contents), documents="\n".join(docs),
        fontfaces=_font_faces(brand_dir, t), ink=t["ink"], background=t["background"], accent=t["accent"],
        heading_font=t["heading_font"], body_font=t["body_font"])


def find_browser():
    env = os.environ.get("HL_BROWSER")
    if env:
        if env.lower() == "none":
            return None
        return env if os.path.exists(env) else shutil.which(env)
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            candidates += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                           os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    for c in candidates:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def make_pdf(folder, brand_dir, title=None, timeout=60):
    folder = os.path.abspath(folder)
    base = os.path.join(folder, os.path.basename(folder) + "-for-approval")
    page = render_html(folder, brand_dir, title)
    browser = find_browser()
    if browser:
        tmp = tempfile.mkdtemp(prefix="hookline-pdf-")
        try:
            src, out = os.path.join(tmp, "page.html"), os.path.join(tmp, "out.pdf")
            open(src, "w", encoding="utf-8").write(page)
            cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                   "--no-pdf-header-footer", f"--user-data-dir={os.path.join(tmp, 'profile')}",
                   f"--print-to-pdf={out}", "file://" + src]
            subprocess.run(cmd, capture_output=True, timeout=timeout)
            if os.path.exists(out) and open(out, "rb").read(5) == b"%PDF-":
                shutil.move(out, base + ".pdf")
                if os.path.exists(base + ".html"):
                    os.remove(base + ".html")
                return base + ".pdf"
        except (subprocess.TimeoutExpired, OSError):
            pass
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    if os.path.exists(base + ".pdf"):
        os.remove(base + ".pdf")
    open(base + ".html", "w", encoding="utf-8").write(page)
    return base + ".html"


def main(argv):
    args = argv[1:]
    title = None
    if "--title" in args:
        i = args.index("--title"); title = args[i + 1]; del args[i:i + 2]
    if len(args) != 1 or not os.path.isdir(args[0]):
        print('Run: python3 tools/job_pdf.py work/<job> [--title "..."]'); return 2
    root = os.environ.get("MT_ROOT") or os.path.dirname(HERE)
    out = make_pdf(args[0], os.path.join(root, "brand"), title)
    print(out)
    if out.endswith(".html"):
        print("No Chrome, Edge or Chromium found (or printing failed). Open it and print to PDF.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
