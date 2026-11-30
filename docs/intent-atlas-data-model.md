# Intent Atlas data model

What the platform collects and produces, field by field, so a deliverable can be
reconstructed without it. Captured 2026-11-30 from the live client app and from
the `/shop/hcg` Page Atlas pack (run Nov 19, 2026).

This is a structural record. It holds no audit data, only the shape of it.

---

## Surface 0: account level

Six pages above any single site. Captured 2026-11-30.

### All websites (`/overview`)
Roll-up across every site. Credits balance with the pay-as-you-go rate and a
12-month expiry, website count, project and client counts, how many Checker and
Planner reports exist, and how many Page Atlases are in progress. The table
carries: Website, Client, Project, Site Checker state, Site Planner state, Page
Atlases (n of n), Last activity. A project page (`/projects/<id>`) is the same
view scoped to one project.

### Approvals (`/approvals`)
Every credit spend an agent requests lands here first.

| Field | Shape |
| --- | --- |
| Waiting | count of jobs pending a decision |
| Balance | shown at decision time |
| Approval rule | e.g. "Ask twice before spending" |
| History entry | job type and tier, site, keyword, requesting agent, age, credit cost |
| History state | Approved / Cancelled / Expired |

An unanswered request **expires**. That is the mechanism, not a failure.

### Agent setup (`/agent`)
An agent code to paste into Claude Code, Cursor, Codex or Antigravity; the
approval rules; a list of connected agents plus disconnected history; and a
manual API-key path for servers and CI.

### Team (`/team`)
Users with email, name, role, and date added. Roles: User (read-only), Manager,
Admin. Actions: send login link, remove.

### Credits (`/credits`)
Balance, purchasable packs, Stripe receipts, and the price list.

| Product | Scope | Cost |
| --- | --- | --- |
| Site Checker | whole site | 100 cr |
| Site Planner · T1 Core Cleanup | up to 65 pages, 3–6 months | — |
| Site Planner · T2 Growth Plan | up to 125 pages, 6–12 months | 200 cr |
| Site Planner · T3 Expansion | up to 250 pages, 12–18 months | — |
| Site Planner · T4 Enterprise | up to 500 pages, 12–24 months | 2,000 cr |
| Page Atlas · Premium | per page | 50 cr |
| Page Atlas · Standard | service, comparison, local area pages | 30 cr |
| Guest Post Atlas · Premium | per post | 15 cr |
| Guest Post Atlas · Standard | supporting post with links back | 5 cr |

Packs: $500 → 500 cr ($1.00/cr); $1,000 → 1,100 cr (~$0.91/cr); $5,000 → 6,250 cr
($0.80/cr). Credits valid 12 months.

A Page Atlas **Ultra** tier also appears in approval history, above Premium.

---

## Surface 1: site level (`clients.intentatlas.ai`)

Set once per site and reused by every page run.

### Live Site
The standing audit of what already exists.

| Field | Shape | Example value |
| --- | --- | --- |
| Trajectory | enum | Declining / Flat / Growing |
| Penalty flags | enum + score | Core Update Hit, Core 2/5, Spam 3/5 |
| Task tracker | fraction + % | 0 / 66 tasks |
| Page inventory | counts | 60 pages, 0 verified, 0 needs fix |
| Verification state | enum | Not verified yet |
| Decisions | count | 7 pending |
| Decision buckets | named groups | Leaves & Duplicates, Archives & Pagination |
| Per-URL decision | path + action + target + rationale | `/blog/what-is-hcg-peptide` → 301 → `/shop/hcg` |
| Per-URL traffic | clicks, impressions, referring domains (90d) | 2 clicks, 23 impr, no backlinks |
| Decision state | enum | Pending / Prune / Keep |

Traffic bands used to sort decisions: 0 clicks, 1–9, 10–30, 30+.

### Business Facts
Saved once per site, reused on every Page Atlas run. Covers pricing, guarantees,
refunds, integrations, and **what you do not sell**. Left unset on this account,
which is why the HCG run shipped with seven unresolved placeholders.

### E-Commerce Checker / Site Planner
Separate runs with their own credit cost. Not yet run on this account, so only
their entry points were observable.

---

## Surface 2: the Page Atlas deliverable

One per URL. Premium tier, 50 credits. Four tabs.

### Tab 1: What Changed & Why
| Field | Shape |
| --- | --- |
| Executive summary | 2 paragraphs |
| Target URL | url |
| Before | what held the old URL back: position, word count, named weaknesses |
| After | word count, section count, verified fact count, fixes applied |
| Head keyword | string |
| Head aliases | list of exact-meaning variants |
| Final page title | string |
| Final H1 | string |
| Page format | one line |
| Who this page serves | one line |
| Main page goal | one line |
| How this page wins | one line |

### Tab 2: Finished Page Copy
Markdown with a title in frontmatter, an H1, then H2 sections. Carries a word
count and a copy-to-clipboard of the raw markdown. This is the only tab whose
output goes on the live site.

### Tab 3: Fact Check (COA)
| Field | Shape |
| --- | --- |
| Error ledger | `E01`…`En`, each tagged Verified or Corrected & Verified |
| Per-entry section | which page section the claim sits in |
| Per-entry claim | the sentence being checked |
| Per-entry source | citation, usually PubMed, PMC, DailyMed, FDA, UniProt, USP |
| Errors caught before delivery | separate list, with what was wrong and what it became |

### Tab 4: Publish with Your Agent
Instructions for an agent to apply the copy to the target URL.

---

## Surface 3: the underlying files

Downloadable with every completed run. Richer than the tabs.

### `report.md` — the strategy
| Section | What it holds |
| --- | --- |
| Current Google Rankings | top-100 baseline for the head keyword |
| Page Strategy Snapshot | the one-paragraph thesis |
| **Search Lanes** | every lane splitting the SERP: lane name, intent type (Provider / Educational), result count and share, positions held, representative competitors, what that kind of page does. Plus which lane is yours, and a cross-lane note on what belongs on *other* pages. |
| **Ranking Competitors & Gaps We Fill** | every live result, Page 1 and 2. Rank, page, domain, lane type, lane, word count, domain authority and referring domains, what they cover, and the gap your page fills. Uncrawlable competitors are marked rather than guessed. |
| **Buyer Situations Answered** | numbered. Each has *what triggered their search* and *what our page delivers*. |
| **Section-by-Section Page Plan** | per section: a target word count, a format label, a role-on-the-page line, and a tail table of keyword → format → how it is resolved |
| All Tails Resolved | every long-tail query the page answers |

### `build_guide.md` — the build
Head metadata and JSON-LD schema, an audit of the existing page with a
keep/replace/remove disposition per legacy block, a section-by-section build map,
an internal links checklist, a facts-to-verify list, a pre-publish DOM checklist,
and **Business Facts & Placeholders to Verify Before Publishing**.

### `coa.md` — the fact check
The full error ledger behind tab 3.

### `content.md` — the finished copy
Byte-identical to the markdown embedded in the deliverable. This is the source of
truth for the page; the HTML is rendered from it.

---

## What actually feeds a good article

Ranked by how much each changes the output:

1. **Search lanes.** Tells you what kind of page Google is rewarding and, just as
   usefully, which topics belong on a different URL. This is what stops a product
   page from drifting into a guide.
2. **Buyer situations.** Each one is a section that has to exist. Written as
   trigger plus answer, so they convert directly into headings.
3. **The tail table per section.** Each tail gets one format and one resolution,
   which is what prevents the same point being made four times.
4. **Competitor gaps.** Not for copying. For the "what they skip" column, which is
   the argument for your page existing.
5. **Word count per section.** The HCG plan budgets every section, totalling about
   2,370 words against the old page's 3,288.
6. **Business Facts.** The cheapest and most neglected input. Unset here, which
   produced seven placeholders the copy had to work around.

---

## Known gap this record exposes

`build_guide.md` flagged "conflicting COA test date, missing potency assay, and
missing lot number / COA link" as an unresolved placeholder on Nov 19. The same
conflict was still live on `/shop/hcg` on Nov 29, with the prose citing one lot
and the COA widget showing another. The platform caught it; nothing downstream
enforced it. That is the gap `checks/` is meant to close.
