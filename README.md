# TechnoGalaxy UI (technogalaxy-ui)

Non-UI update v0.5.1. Dated 2 January 2027. Hriduan order: no UI or design change. tokens.css plus site.css untouched. Honest content expanded on every header page. Corrections policy plus privacy pages added reusing existing template classes exactly for AdSense readiness. No publisher ID exists in project files, so no ads.txt plus no ad loader were invented. Stylesheet stamp v=051. Parent pushes after this checkpoint. Custom domain connection skipped by Hriduan order. One central baseUrl switch in site.config.json drives every public URL.

## Purpose

Premium technology publication front end for TechnoGalaxy. Evidence-led journalism across AI, computing, security, connected tech, web plus EEE. Student offers ranked honestly with card traps, region walls plus closed programmes labelled in plain sight.

## Locked design

- Full width editorial layout, max 1440px. No outer shell. Hairline rules plus whitespace instead of nested boxes.
- Light theme: clean white plus soft graphite surfaces. Emerald reserved for primary actions plus key markers. Amber only for genuine warnings.
- Dark theme: true graphite near black with clear surface steps plus toned emerald accent. No green swamp.
- Slim header at 94px total on desktop. Topic line uses quiet text links with dividers.
- Picks artwork displays landscape 16/9 capped near 180px. Hero artwork sits in a contained panel with a clean edge.
- Identical modules in identical order in both themes. One DOM. Theme swaps design tokens only.
- Serif display headlines. Sans body text. System font stacks only. Zero external requests.

## Structure

- `index.html` — home: hero lead story, Live Briefing rail, Latest rail, Editor's Picks 01 to 03, Follow your curiosity, Less noise More perspective, Student Advantage top five, Free Tools Finder, coverage depth table, verification steps, top-five benefit plus catch table, reading paths.
- `news/index.html` — topic index, evidence standard, every desk in depth table, latest verified headlines.
- `student-offers/index.html` — all 34 offers in final live order with search plus filters, ranking method table, category counts, eligibility checklist, card trap glossary, renewal notes.
- `about/index.html` — mission, pillars, editorial standards table, corrections process, interconnected websites, planned structure stated plainly.
- `contact/index.html` — real routes only, routes compared table, correction checklist, tip guidance. Email Not stated. No fake form.
- `corrections-policy/index.html` — how to report errors, recheck process plus visible correction notes.
- `privacy/index.html` — static-site data honesty, hosting logs, external links plus advertising cookie disclosure.
- `404.html`, `robots.txt`, `sitemap.xml` — generated public-URL files.
- `assets/tokens.css` — dark plus light design tokens.
- `assets/site.css` — layout plus responsive rules for 360, 430, 768, 1024, 1440 plus 1920 widths.
- `assets/site.js` — theme toggle, live date, search, filters, bookmarks, Listen.
- `assets/site-config.js` — runtime mirror of the central configuration. Generated. Never edit by hand.
- `assets/technogalaxy-logo.svg` — logo artwork.
- `assets/hero-chip-circuit.jpg` plus `assets/pick-chips-circuit.jpg` plus `assets/pick-security-lock.jpg` plus `assets/pick-web-laptop.jpg` plus `assets/less-noise-circuit.jpg` — exact artwork crops from the approved concept at higher resolution, verified by eye, zero UI text inside crops, zero living creatures. No map image exists on this site. Bangladesh appears in text only, so no map needed replacing. Binary files upload through the signed-in GitHub browser route after the text push.
- `site.config.json` — the single central configuration for every public URL.
- `tools/build_site.py` — regenerates canonical tags, Open Graph URLs, structured data, sitemap, robots plus `assets/site-config.js` from `site.config.json`.
- `tests/test_site.py` — full check suite. Stdlib only.

## Central configuration plus the future custom domain

Every public URL comes from one value: `baseUrl` inside `site.config.json`. Today it holds the GitHub Pages address `https://hriduan-workspace.github.io/technogalaxy-ui/`. Internal links stay clean plus relative, so routes work under any base path.

Exact one-place change for Hriduan later, when the custom domain plus hosting are ready:

1. Open `site.config.json`.
2. Change `baseUrl` to the new https address with a trailing slash, for example `https://technogalaxy.tech/`.
3. Run `python3 tools/build_site.py`.
4. Commit plus push. Redeployment updates canonical tags, Open Graph URLs, sitemap, robots, structured data plus share URLs everywhere at once.

No other file needs editing for the switch. The test suite proves this path on every run by switching a temporary copy to a test domain plus verifying every output moved together.

## Local run

```bash
python3 -m http.server 8000
```

Open `http://127.0.0.1:8000/`. Clean directory routes resolve locally exactly as they do on GitHub Pages.

## Tests

```bash
python3 tests/test_site.py
```

Covers routes, relative link resolution, canonical plus Open Graph generation from config, unique metadata, heading order, alt plus ARIA references, home module order, 34 offers, filter plus theme hooks, comma rule across visible copy, placeholder scan, contrast ratios in both themes, breakpoints, JSON-LD parsing plus the full domain switch path. Cycle evidence lives in `tests/TEST-REPORT.md`.

## Deployment boundary

- Parent handles push plus live verification for this v0.5.1 non-UI update cycle. Live address: https://hriduan-workspace.github.io/technogalaxy-ui/ after push. Text files push first. The five JPG crops follow through the signed-in GitHub browser route.
- Custom domain connection skipped today. No CNAME file. No DNS change.
- Visible URLs stay professional plus simple with clean routes only. No file-name links anywhere in navigation.

## Interlink map

- Omor Consortium hub: https://hriduan-workspace.github.io/omor-consortium/ — planned parent structure hub.
- TechnoGalaxy journal: https://technogalaxy.tech/ — live journal plus student directory.
- GameVerse: https://game-verse.live/ — sister publication, live.
- UniBuddy: https://unibuddy-bd.vercel.app/ — university platform preview.
- Own social channels only: TechnoGalaxy Facebook Page plus Instagram @thetechnogalaxy.
- Farzana Foundation: planned independent charity named in about copy only. No link until genuine interconnection exists.
- Nothing else earns an outbound link. Offer cards link to the live student directory only.

## Acceptance gates

- Tests pass in full.
- Dark plus light module parity holds through token swap only.
- Contrast stays above WCAG AA 4.5 for every text pairing in both themes.
- No invented articles, authors, dates, scores, prices or statistics.
- Comma rule clean across all visible copy.
- Visual proof rests on live browser inspection after push. Zero screenshots were faked in this cycle.
