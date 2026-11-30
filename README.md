# NextGenPeps Intent Atlas Deliverable

Static Vercel project. One self-contained `index.html`, deployed as-is.

## What is in here

| File | Purpose |
| --- | --- |
| `index.html` | The standalone deliverable. 430 KB, embedded CSS and JS, no build step. |
| `vercel.json` | Static routing, SPA fallback to `/index.html`, no-cache header on the entry file. |
| `README.md` | This file. |

## Format preservation rules

Do not refactor this into Next.js, React components or multi-page routes. The
deliverable is one self-contained HTML file so it can be deployed, emailed or
archived without a toolchain. Keep it that way.

Every deliverable keeps the same four tabs:

1. **What Changed & Why** - executive summary, before/after upgrade plan, head
   keyword and aliases, `<title>` and `<h1>`, live baseline rank check, search
   lanes stacked bar and table, the Pages 1 and 2 competitor workbench, buyer
   situations, and the section-by-section page plan with expandable tail tables.
2. **Finished Page Copy** - Dark Studio / Daylight Reader toggle, sticky section
   outline, markdown and file downloads, full page copy.
3. **Fact Check (COA)** - KPI strip, errors caught before delivery, verified
   external facts and citations, verified calculations and table math, and the
   client facts and claims audit table.
4. **Publish with Your Agent** - copyable coding-agent prompt, numbered workflow
   steps, layout and fact checklist.

Design tokens, unchanged:

- Dark Studio: `#090b10`, `#11151f`, `#161b27`
- Daylight Reader: `#f6f8fa`, `#ffffff`

Theme choice persists in `localStorage` under `ia.panel.theme`, and can be forced
with `?theme=light` or `?theme=dark`.

Tone stays research-oriented but readable, covering the mixed intents the page
serves: ordering, receptor and molecular explanation, COA and authenticity
checks, reconstitution and IU math, storage, and compliance.

## Self-containment check

- 0 external scripts
- 0 external images
- 1 external stylesheet (Google Fonts: Inter, JetBrains Mono) which falls back to
  system fonts if blocked
- 86 outbound citation links in the body, which are references, not assets

## Deploy with the CLI

```bash
npm i -g vercel          # once
cd <this directory>
vercel login             # once, opens a browser
vercel                   # preview deployment, prints a URL
vercel deploy --prod     # promote to production
```

`vercel` run in a fresh directory will ask to link or create a project. Accept the
defaults: no framework, no build command, no output directory. It is a static
site, so Vercel just serves the files.

## Deploy from Git

1. Create a repository and push these three files:
   ```bash
   git init
   git add index.html vercel.json README.md
   git commit -m "Intent Atlas deliverable, static Vercel project"
   git branch -M main
   git remote add origin git@github.com:<owner>/<repo>.git
   git push -u origin main
   ```
2. In Vercel, choose **Add New > Project** and import the repository.
3. Framework preset: **Other**. Leave build command, output directory and install
   command empty. Root directory stays `./`.
4. Deploy. Every later push to `main` redeploys production; pushes to other
   branches get preview URLs.

## Notes

- `cleanUrls` strips `.html` from URLs.
- The rewrite sends any path without a file extension to `/index.html`, while
  leaving `/api/*`, `/assets/*` and anything with an extension alone.
- `index.html` is served with `max-age=0, must-revalidate` so a redeploy is picked
  up immediately rather than served from a stale cache.
- A `.vercel.app` URL is public to anyone who has it. If this should not be, turn
  on Deployment Protection in the project's settings before sharing the link.
