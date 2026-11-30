"""Deterministic markdown -> Intent Atlas deliverable HTML.

The block vocabulary is closed: paragraph, h2, h3, ul, ol, table, hr.
Anything the parser cannot place raises, so content can never smuggle
raw HTML into the page and drift the format.
"""
import re, html, yaml

WIDE_TABLE_MAX_CELL = 25   # tables whose longest cell is shorter than this stretch full width


class ContentError(Exception):
    pass


def slugify(text: str) -> str:
    plain = re.sub(r"<[^>]+>", "", text)
    plain = html.unescape(plain).lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", plain)).strip("-")


def inline(text: str) -> str:
    """Markdown inline -> HTML. Escapes first, so no raw HTML survives."""
    out = html.escape(text, quote=True).replace("&#x27;", "'")
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*]+?)\*(?![\w*])", r"<em>\1</em>", out)
    out = re.sub(r"`([^`]+?)`", r"<code>\1</code>", out)
    out = re.sub(r"\[([^\]]+?)\]\((https?://[^)\s]+?)\)", r'<a href="\2">\1</a>', out)
    return out


def split_frontmatter(src: str):
    """YAML frontmatter between --- fences, then the markdown body."""
    if not src.startswith("---\n"):
        raise ContentError("file must open with a --- frontmatter fence")
    try:
        end = src.index("\n---\n", 3)
    except ValueError:
        raise ContentError("frontmatter fence is never closed")
    meta = yaml.safe_load(src[4:end]) or {}
    if not isinstance(meta, dict):
        raise ContentError("frontmatter must be a mapping of keys to values")
    return meta, src[end + 5:]


def parse_markdown(body: str):
    blocks, lines, i = [], body.split("\n"), 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", ln.strip()):
            blocks.append({"type": "hr"}); i += 1; continue
        m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if m:
            lvl = len(m.group(1))
            blocks.append({"type": f"h{lvl}", "text": inline(m.group(2).strip())})
            i += 1; continue
        if ln.lstrip().startswith("|"):
            tbl, = [[]]
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                tbl.append(lines[i].strip()); i += 1
            if len(tbl) < 2:
                raise ContentError("table needs a header row and a separator row")
            cut = lambda r: [c.strip() for c in r.strip("|").split("|")]
            headers = [inline(c) for c in cut(tbl[0])]
            if not re.fullmatch(r"[\s|:-]+", tbl[1]):
                raise ContentError(f"second table row must be the separator, got {tbl[1]!r}")
            rows = [[inline(c) for c in cut(r)] for r in tbl[2:]]
            for r in rows:
                if len(r) != len(headers):
                    raise ContentError(f"table row has {len(r)} cells, header has {len(headers)}")
            blocks.append({"type": "table", "headers": headers, "rows": rows}); continue
        if re.match(r"^\s*[*+-]\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*[*+-]\s+", lines[i]):
                items.append(inline(re.sub(r"^\s*[*+-]\s+", "", lines[i].rstrip()))); i += 1
            blocks.append({"type": "ul", "items": items}); continue
        if re.match(r"^\s*\d+[.)]\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+[.)]\s+", lines[i]):
                items.append(inline(re.sub(r"^\s*\d+[.)]\s+", "", lines[i].rstrip()))); i += 1
            blocks.append({"type": "ol", "items": items}); continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#{1,4}\s|\s*[*+-]\s|\s*\d+[.)]\s|\|)", lines[i]) and not re.fullmatch(
                r"-{3,}|\*{3,}|_{3,}", lines[i].strip()):
            para.append(lines[i].strip()); i += 1
        blocks.append({"type": "p", "text": inline(" ".join(para))})
    return blocks


def render_blocks(blocks, heading_ids=True):
    out = []
    for b in blocks:
        t = b["type"]
        if t == "hr":
            out.append("<hr>")
        elif re.fullmatch(r"h[1-4]", t):
            idattr = f' id="{slugify(b["text"])}"' if heading_ids else ""
            out.append(f"<{t}{idattr}>{b['text']}</{t}>")
        elif t == "p":
            out.append(f"<p>{b['text']}</p>")
        elif t in ("ul", "ol"):
            out.append(f"<{t}>" + "".join(f"<li>{x}</li>" for x in b["items"]) + f"</{t}>")
        elif t == "table":
            cells = b["headers"] + [c for r in b["rows"] for c in r]
            longest = max((len(re.sub(r"<[^>]+>", "", c)) for c in cells), default=0)
            cls = ' class="wide"' if longest < WIDE_TABLE_MAX_CELL else ""
            th = "".join(f"<th>{h}</th>" for h in b["headers"])
            tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in b["rows"])
            out.append(f'<div class="tablewrap"><table{cls}>'
                       f"<thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>")
        else:
            raise ContentError(f"unknown block type {t!r}")
    return out


def word_count(blocks):
    words = 0
    for b in blocks:
        txt = b.get("text", "") or " ".join(b.get("items", [])) or " ".join(
            b.get("headers", []) + [c for r in b.get("rows", []) for c in r])
        words += len(re.sub(r"<[^>]+>", "", txt).split())
    return words
