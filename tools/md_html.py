"""A small Markdown to HTML converter for the approval PDF (standard library only).

Covers what the team writes: headings, paragraphs, lists (with task boxes), tables,
fenced code, blockquotes, rules, bold, italic, inline code and links. Front matter is dropped.
"""
import html, re

_INLINE_CODE = re.compile(r"`([^`]+)`")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")
_WIKI = re.compile(r"\[\[([a-z0-9-]+)\]\]")


def inline(text):
    codes = []
    def keep(m):
        codes.append(m.group(1)); return f"\x00{len(codes) - 1}\x00"
    text = _INLINE_CODE.sub(keep, text)
    text = html.escape(text, quote=False)
    def link(m):
        label, url = m.group(1), html.unescape(m.group(2))
        if not re.match(r"(https?:|mailto:|#|\.{0,2}/|[\w.-]+(/|\.\w+))", url):
            return label
        return f'<a href="{html.escape(url)}">{label}</a>'
    text = _LINK.sub(link, text)
    text = _WIKI.sub(r'<span class="card">\1</span>', text)
    text = _BOLD.sub(r"<strong>\1</strong>", text)
    text = _ITALIC.sub(r"<em>\1</em>", text)
    return re.sub("\x00(\\d+)\x00", lambda m: f"<code>{html.escape(codes[int(m.group(1))], quote=False)}</code>", text)


def _cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def _item(text):
    m = re.match(r"\[([ xX])\]\s+(.*)", text)
    if m:
        return ("☑ " if m.group(1).lower() == "x" else "☐ ") + inline(m.group(2))
    return inline(text)


def to_html(md):
    md = md.replace("\r\n", "\n")
    md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    lines, out, i = md.split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1; continue
        if line.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j]), quote=False) + "</code></pre>")
            i = j + 1; continue
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            n = min(len(m.group(1)), 4)
            out.append(f"<h{n}>{inline(m.group(2).strip())}</h{n}>"); i += 1; continue
        if re.match(r"\s*([-*_])(\s*\1){2,}\s*$", line):
            out.append("<hr>"); i += 1; continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|?\s*:?-{2,}", lines[i + 1]):
            head = "".join(f"<th>{inline(c)}</th>" for c in _cells(line))
            rows, j = [], i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in _cells(lines[j])) + "</tr>"); j += 1
            out.append(f"<table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>")
            i = j; continue
        if line.startswith(">"):
            j, quote = i, []
            while j < len(lines) and lines[j].startswith(">"):
                quote.append(lines[j][1:].strip()); j += 1
            out.append(f"<blockquote><p>{inline(' '.join(quote))}</p></blockquote>")
            i = j; continue
        m = re.match(r"\s*([-*+]|\d+[.)])\s+(.*)", line)
        if m:
            tag = "ol" if m.group(1)[0].isdigit() else "ul"
            pat = r"\s*\d+[.)]\s+(.*)" if tag == "ol" else r"\s*[-*+]\s+(.*)"
            items, j = [], i
            while j < len(lines):
                mm = re.match(pat, lines[j])
                if mm:
                    items.append(mm.group(1)); j += 1
                elif lines[j].startswith(("  ", "\t")) and lines[j].strip() and items:
                    items[-1] += " " + lines[j].strip(); j += 1
                else:
                    break
            out.append(f"<{tag}>\n" + "\n".join(f"<li>{_item(t)}</li>" for t in items) + f"\n</{tag}>")
            i = j; continue
        para, j = [], i
        while j < len(lines) and lines[j].strip() and not re.match(r"(#{1,6}\s|```|>|\s*([-*+]|\d+[.)])\s|\s*\|)", lines[j]):
            para.append(lines[j]); j += 1
        if not para:
            para, j = [line], i + 1
        out.append("<p>" + inline("\n".join(para)) + "</p>")
        i = j
    return "\n".join(out)
