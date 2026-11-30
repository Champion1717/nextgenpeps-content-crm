# NextGenPeps Content CRM

This repo turns one markdown file per keyword into an Intent Atlas style
deliverable. You write the markdown. You never write HTML.

## What you are doing

Given a head keyword, write `content/<slug>.md`. A build script turns it into
`d/<slug>/index.html` using a frozen template. If you edit the template, the
HTML, or anything under `build/`, the change will be rejected.

Read `content/hcg-peptide.md` first. It is the reference for depth, structure
and tone. Match it.

## The loop

```
git checkout -b content/<slug>
# write content/<slug>.md
python build.py <slug>                    # renders and verifies citations
python checks/houserules.py content/<slug>.md
git add content/<slug>.md d/<slug>
git commit -m "content: <head keyword>"
gh pr create --fill
```

Both commands must pass before you open the PR. If `build.py` reports an
unverified citation, remove or replace that citation. Do not open a PR with one.

## File format

YAML frontmatter, then the page copy as markdown.

Required frontmatter: `slug` (must equal the filename), `head_keyword`,
`intent` (`buyer` or `informational`), `product_url`, `title`, `h1`,
`citations`.

Also expected: `aliases`, `summary`, `before`, `after`, `page_format`,
`audience`, `goal`, `edge`, `lede`.

`citations` is a list, and every entry needs a real PubMed ID plus the claim it
supports:

```yaml
citations:
  - pmid: 15713727
    claim: Low-dose HCG maintained intratesticular testosterone during suppression.
```

Every PMID is fetched from PubMed at build time and the record is printed into
the deliverable's fact-check tab. **Never guess a PMID.** If you cannot confirm
a paper exists, leave the claim out. A citation that does not resolve fails the
build, and a fabricated one is worse than a missing one.

## Allowed markdown

Only these. There is no raw HTML escape hatch; anything else fails the build.

- `##` section heading, `###` subsection heading
- paragraphs
- `*` bullet list, `1.` numbered list
- pipe tables, with a header row and a separator row
- `---` horizontal rule
- inline `**bold**`, `*italic*`, `` `code` ``, `[text](https://url)`

The body opens with `# <h1>`, then the intro paragraphs, then `##` sections.
H2 order is the section order on the live page.

## House rules

These are not style preferences. Breaking one means the content cannot ship.

1. **No em dashes or en dashes.** Anywhere. Use a comma, a colon or a full stop.
2. **Never name a testing laboratory.** Write "independent labs" or "an
   independent third party analytical laboratory". Never a company name.
3. **No competitor or third-party supplier references.** No competitor brand
   names, and no "vendors supply" or "other suppliers" framing either.
4. **No human framing.** An effect in an animal or an organism is fine. Framing
   in terms of humans, people, patients, the body, appetite, side effects or
   weight loss is not. The compound's own name, human chorionic gonadotropin,
   is obviously fine.
5. **No dosing or injection guidance.** Pharmacokinetic specifications are fine
   ("subcutaneous in published research models"). Telling a reader what to take
   or how to administer it is not.
6. **Research use only wording on every page.** The copy must state that
   material is supplied for laboratory research use only.
7. **Shipping copy is fixed.** "Ships within 24 hours from the United States"
   and "free US shipping on orders over $150". Never "same day".
8. **GLP products by code name only.** GLP-S, GLP-TZ, GLP-RT. Never the drug or
   brand names.

`checks/houserules.py` enforces these. FAIL blocks the merge. WARN is for a
human to read, so leave warnings in the PR description rather than hiding them.

## Product facts

Prices, purity figures, test dates and concentrations must match the live store.
Do not invent them and do not carry them over from the reference file. If you
need a number you cannot confirm, write the sentence without it and say so in
the PR description.

## Out of scope

Do not touch: `template/`, `build/`, `checks/`, `build.py`, `vercel.json`,
`index.html`, `.github/`. Those are maintained separately. If the format needs
to change to say something, say so in the PR instead of changing it.
