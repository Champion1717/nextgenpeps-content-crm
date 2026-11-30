"""Builds the four deliverable panels from content + verified facts.

Panel 1 and 4 come from frontmatter. Panel 2 is the page copy. Panel 3 is
emitted by the citation verifier, never written by hand, so the fact-check
tab reports what was actually checked rather than what someone claimed.
"""
import html, re
from render import render_blocks, slugify, word_count

E = lambda s: html.escape(str(s), quote=True).replace("&#x27;", "'")


def _kv_rows(pairs):
    return "".join(
        f'<div class="charter-kv-row">\n'
        f'                <div class="charter-kv-key">{E(k)}</div>\n'
        f'                <div class="charter-kv-val">{v}</div>\n'
        f'              </div>' for k, v in pairs)


def panel_strategy(meta, blocks, para_html):
    aliases = meta.get("aliases") or []
    chips = "".join(f'<span class="blueprint-topic-chip">{E(a)}</span>' for a in aliases)
    wins = [(k, E(v)) for k, v in (
        ("Page Format", meta.get("page_format", "")),
        ("Who This Page Serves", meta.get("audience", "")),
        ("Main Page Goal", meta.get("goal", "")),
        ("How This Page Wins", meta.get("edge", "")),
    ) if v]
    return f'''<section role="tabpanel" id="panel-strategy" aria-labelledby="tab-strategy" class="tab-panel"><div class="glass-surface exec-summary-card">
      <div class="strategy-card-kicker"><i class="status-dot dot-emerald"></i>Executive Summary</div>
      <div class="exec-summary-body">
{para_html}
      </div>
    </div><div class="glass-surface strategy-card" style="margin-bottom:20px">
            <div class="strategy-card-kicker">Page Upgrade Plan &middot; <code>{E(meta.get("product_url",""))}</code></div>
            <div class="situations-grid" style="margin:8px 0 0">
              <div class="seo-meta-item">
                <div class="seo-meta-label">Before: What Held the Old URL Back</div>
                <div class="charter-kv-val">{E(meta.get("before",""))}</div>
              </div>
              <div class="seo-meta-item">
                <div class="seo-meta-label">After: What We Upgraded on the New Page</div>
                <div class="charter-kv-val">{E(meta.get("after",""))}</div>
              </div>
            </div>
          </div><div class="strategy-stage-grid">
      <div class="glass-surface strategy-card">
        <div class="strategy-card-kicker">Head Keyword, Head Aliases, Title &amp; H1</div>
        <div class="seo-meta-pair">
          <div class="seo-meta-item" style="border-color:rgba(52, 211, 153, 0.35);background:rgba(16, 185, 129, 0.06)">
            <div class="seo-meta-label">Head Keyword (Primary Target Search)</div>
            <div class="seo-meta-val"><i class="status-dot dot-emerald"></i>{E(meta.get("head_keyword",""))}</div>
          </div>
          <div>
            <div class="seo-meta-label" style="margin-bottom:6px">Head Aliases ({len(aliases)} Exact-Meaning Variations)</div>
            <div class="blueprint-topics-preview">{chips}</div>
          </div>
          <div class="seo-meta-item">
            <div class="seo-meta-label">Final Page Title (<code>&lt;title&gt;</code>)</div>
            <div class="seo-meta-val">{E(meta.get("title",""))}</div>
          </div>
          <div class="seo-meta-item">
            <div class="seo-meta-label">Final Main Heading (<code>&lt;h1&gt;</code>)</div>
            <div class="seo-meta-val">{E(meta.get("h1",""))}</div>
          </div>
        </div>
      </div>
      <div class="glass-surface strategy-card">
        <div class="strategy-card-kicker">How This Page Wins for nextgenpeps.com</div>
        <div class="charter-kv-list">
          {_kv_rows(wins)}
        </div>
      </div>
    </div></section>'''


def panel_copy(meta, blocks, markdown_src):
    toc = "".join(
        f'<li><a href="#{slugify(b["text"])}">{b["text"]}</a></li>'
        for b in blocks if b["type"] == "h2")
    body = "\n".join(render_blocks(blocks))
    return f'''<section role="tabpanel" id="panel-copy" aria-labelledby="tab-copy" class="tab-panel" hidden><div class="reader-stage" id="reader-stage" data-reader-theme="dark">
  <div class="copy-toolbar glass-surface">
    <div class="copy-toolbar-meta">
      <span class="copy-toolbar-title">{E(meta.get("h1",""))}</span>
      <span class="word-badge"><i class="status-dot dot-emerald"></i>{word_count(blocks):,} words</span>
    </div>
    <div class="copy-toolbar-actions">
      <div class="reader-theme-toggle" role="group" aria-label="Reader Surface Mode">
        <button type="button" class="surface-toggle-btn active" data-reader-theme-set="dark">Dark Studio</button>
        <button type="button" class="surface-toggle-btn" data-reader-theme-set="daylight">Daylight Reader</button>
      </div>
      <button type="button" class="btn-copy" data-copy-target="raw-page-copy-md" data-copy-label="Copy Page Copy (Markdown)">Copy Page Copy (Markdown)</button>
    </div>
    <textarea id="raw-page-copy-md" hidden readonly>{html.escape(markdown_src)}</textarea>
  </div>
  <div class="reader-layout">
    <nav class="reader-toc-rail glass-surface" aria-label="Page Sections">
      <div class="reader-toc-heading">On This Page</div>
      <ol class="reader-toc-list">{toc}</ol>
    </nav>
    <article class="prose-reading reader-sheet">
{body}
</article>
  </div>
</div></section>'''


def panel_coa(report):
    """report: list of dicts from checks/citations.py"""
    rows = ""
    for r in report:
        ok = r["status"] == "verified"
        dot = "dot-emerald" if ok else "dot-amber"
        rows += (f'<tr><td><i class="status-dot {dot}"></i>{E(r["status"])}</td>'
                 f'<td><a href="https://pubmed.ncbi.nlm.nih.gov/{E(r["pmid"])}/">'
                 f'<code>{E(r["pmid"])}</code></a></td>'
                 f'<td>{E(r.get("claim",""))}</td>'
                 f'<td>{E(r.get("title","(no record returned)"))} &mdash; '
                 f'{E(r.get("journal",""))} {E(r.get("year",""))}</td></tr>')
    n_ok = sum(1 for r in report if r["status"] == "verified")
    return f'''<section role="tabpanel" id="panel-coa" aria-labelledby="tab-coa" class="tab-panel" hidden><div class="coa-shell">
    <section class="coa-section">
      <div class="strategy-card-kicker"><i class="status-dot dot-emerald"></i>Citation Verification</div>
      <p>{n_ok} of {len(report)} citations resolved against PubMed at build time. Every PMID below was fetched and its record compared with the claim made in the page copy. This panel is produced by the verifier, not written by hand.</p>
      <div class="tablewrap"><table><thead><tr><th>Status</th><th>PMID</th><th>Claim It Supports</th><th>PubMed Record</th></tr></thead><tbody>{rows}</tbody></table></div>
    </section>
  </div></section>'''


def panel_publish(meta, markdown_src):
    return f'''<section role="tabpanel" id="panel-publish" aria-labelledby="tab-publish" class="tab-panel" hidden><section class="agent-publish-header">
  <div class="strategy-card-kicker">Publish with Your Agent</div>
  <p>Target page: <code>{E(meta.get("product_url",""))}</code></p>
  <p>Set the page title to <strong>{E(meta.get("title",""))}</strong> and the H1 to <strong>{E(meta.get("h1",""))}</strong>, then replace the page body with the markdown from tab 2. Keep every heading level as written; the H2 order is the section order.</p>
  <p>Publish as a draft first. Do not push live until Henry has reviewed it.</p>
</section></section>'''
