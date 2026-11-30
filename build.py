#!/usr/bin/env python3
"""Build deliverables from content files.

    python build.py                 # build every content/*.md
    python build.py hcg-peptide     # build one
    python build.py --check         # build and fail if committed output is stale

Content never becomes HTML by hand. The template is frozen; the markdown
supplies the words; the fact-check panel is emitted by the verifier.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "checks"))

import render, panels, citations                                    # noqa: E402

REQUIRED = ["slug", "head_keyword", "title", "h1", "intent", "product_url"]
OUT = ROOT / "d"


def build_one(path: pathlib.Path, offline=False):
    src = path.read_text(encoding="utf-8")
    meta, body = render.split_frontmatter(src)

    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        raise render.ContentError(f"{path.name}: frontmatter missing {', '.join(missing)}")
    if meta["intent"] not in ("buyer", "informational"):
        raise render.ContentError(f"{path.name}: intent must be buyer or informational")
    if meta["slug"] != path.stem:
        raise render.ContentError(f"{path.name}: slug '{meta['slug']}' does not match filename")

    blocks = render.parse_markdown(body)
    if blocks and blocks[0]["type"] == "h1":
        blocks.pop(0)                    # the H1 lives in the hero and toolbar
    if not any(b["type"] == "h2" for b in blocks):
        raise render.ContentError(f"{path.name}: page copy has no H2 sections")

    # executive summary: the paragraphs before the first heading of the body
    summary = meta.get("summary") or ""
    para_html = "\n".join(f"        <p>{render.inline(p.strip())}</p>"
                          for p in summary.strip().split("\n\n") if p.strip())

    cites = meta.get("citations") or []
    if not isinstance(cites, list):
        raise render.ContentError(f"{path.name}: citations must be a list")
    pm = []
    for c in cites:
        if not isinstance(c, dict) or "pmid" not in c or "claim" not in c:
            raise render.ContentError(
                f"{path.name}: every citation needs a pmid and a claim, got {c!r}")
        pm.append(str(c["pmid"]))
    if not pm:
        raise render.ContentError(
            f"{path.name}: no citations. Research claims need PubMed records.")
    report = [{"pmid": p, "status": "unchecked"} for p in pm] if offline else citations.verify(pm)
    claims = {str(c["pmid"]): c["claim"] for c in cites}
    for r in report:
        r["claim"] = claims.get(r["pmid"], "")

    page = (
        (ROOT / "template/chrome_head.html").read_text(encoding="utf-8")
        .replace("{{TITLE}}", meta["head_keyword"])
        .replace("{{HERO_H1}}", meta["head_keyword"])
        .replace("{{HERO_LEDE}}", meta.get("lede", "Page upgrade plan and ready-to-publish copy for nextgenpeps.com."))
        + panels.panel_strategy(meta, blocks, para_html)
        + panels.panel_copy(meta, blocks, src)
        + panels.panel_coa(report)
        + panels.panel_publish(meta, src)
        + (ROOT / "template/chrome_tail.html").read_text(encoding="utf-8")
    )

    dest = OUT / meta["slug"] / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    stale = dest.exists() and dest.read_text(encoding="utf-8") != page
    new = not dest.exists()
    dest.write_text(page, encoding="utf-8")

    bad = [r for r in report if r["status"] != "verified"]
    return {"slug": meta["slug"], "bytes": len(page), "blocks": len(blocks),
            "words": render.word_count(blocks), "pmids": len(pm),
            "unverified": len(bad), "changed": stale or new}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    offline = "--offline" in sys.argv
    files = ([ROOT / "content" / f"{a}.md" for a in args] if args
             else sorted((ROOT / "content").glob("*.md")))
    if not files:
        sys.exit("no content files found in content/")

    rc, changed = 0, []
    for f in files:
        if not f.exists():
            print(f"[MISSING] {f}"); rc = 1; continue
        try:
            r = build_one(f, offline=offline)
        except render.ContentError as e:
            print(f"[FAIL] {e}"); rc = 1; continue
        flag = "  *stale*" if r["changed"] else ""
        print(f"[ok] d/{r['slug']}/index.html  {r['bytes']:,} bytes  "
              f"{r['blocks']} blocks  {r['words']:,} words  "
              f"{r['pmids']} PMIDs ({r['unverified']} unverified){flag}")
        if r["unverified"]:
            print(f"       unverified citations in {f.name} -> build is not publishable")
            rc = 1
        if r["changed"]:
            changed.append(r["slug"])

    if check and changed:
        print(f"\nStale build output for: {', '.join(changed)}")
        print("Run `python build.py` and commit d/ alongside your content change.")
        rc = 1
    sys.exit(rc)
