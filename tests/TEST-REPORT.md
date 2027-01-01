# Test report — TechnoGalaxy UI

## v0.5.1 non-UI update cycle — 2 January 2027

Hriduan order: no UI or design change. tokens.css plus site.css untouched by this cycle. Existing template classes reused exactly for two new pages.

Measured verifications:

- Images exact dimensions: hero-chip-circuit.jpg 1500x1788 at 349139 bytes, pick-chips-circuit.jpg 1170x684 at 110588 bytes, pick-security-lock.jpg 1140x722 at 108161 bytes, pick-web-laptop.jpg 1178x722 at 77966 bytes, less-noise-circuit.jpg 1140x864 at 83247 bytes. Locked in tests.
- Bangladesh map images: zero. No img source names a map. No map asset file exists.
- Sister-brand logo mentions: zero on every page. Nothing added.
- Farzana Foundation named once in about copy. Both former foundation names zero across all site files.
- Link allowlist green: technogalaxy.tech, game-verse.live, hriduan-workspace.github.io, unibuddy-bd.vercel.app, www.facebook.com plus www.instagram.com only.
- Visible words before to after: home 1340 to 1492, news 802 to 935, student offers 2332 to 2433, about 838 to 951, contact 633 to 761, 404 216 to 219. New pages: corrections policy 388 words, privacy 426 words.
- Header completeness, six criteria each: primary nav link present, destination resolves, named destination heading, depth coverage present, evidence reference reachable, footer Publication plus Interconnected present. AI 6/6, Computing 6/6, Security 6/6, Connected Tech 6/6, Web 6/6, EEE 6/6, Students 6/6. Each reads 100 percent.
- AdSense readiness: corrections policy plus privacy pages live in sitemap with config canonicals. Footer Publication links on all eight pages. About plus contact link both pages. No publisher ID in project files, so ads.txt plus ad loader honestly absent, enforced by tests.

Tests extended for new page content, footer links, about plus contact links, no invented advertising artefacts, expansions, sister-brand zero, map zero, exact image dimensions plus header completeness. One self-counting sister-brand test corrected during the cycle. Final run: 1559/1559 checks passed.

Limit stated plainly: AdSense earning cannot start from this build alone. Publisher ID plus ads.txt authorisation must come from Hriduan AdSense account. Width proof rests on prior CSS audit since design files stayed untouched.

---

Date: 2 January 2027
Command: `python3 tests/test_site.py`
Final result: 832/832 checks passed, 0 failed.

Limit stated plainly: width proof rests on CSS audit across 360, 430, 768, 1024, 1440 plus 1920 in dark plus light. No screenshots were taken or faked here. Live visual proof rests on parent browser inspection after push plus Hriduan phone retest.

## Cycle 1 — design system overhaul plus copy cleanup

- tokens.css rewritten: light clean white and graphite, dark true graphite, emerald sparing, amber warning only, radius capped at 12px, header tokens total 94px.
- site.css rewritten: no outer shell, flat rule sections, slim header with text topic line, contained hero artwork, picks landscape capped at 180px, rail hairline list, numbered topic index, ranked student rows, compact tool rows, news index cells, offers ranked rows with big serif numerals, compact footer, one pill button system.
- HTML copy cleanup on all six pages: strapline removed, internal language removed, hero evidence stated once, rail metadata cleaned, redundant desk labels removed, footer pending items plus developer note removed, offer rank markup rebuilt for big numerals.
- First test run: 706/747. Every failure traced to an obsolete v0.3.x assertion or removed copy. Test suite updated to the v0.4.0 contract. Rerun 832/832 passed.

## Cycle 2 — audit plus refinement

- Rank 34 grid conflict caught by inspection: final offer row now uses its own two-column grid with no inherited grid areas.
- Section heading styles unified: serif display for module plus panel headings, evidence heading carries the section rule.
- Contrast measured: light text on white 17.76, light muted 7.92, light emerald 7.68, dark text 17.5, dark muted 10.4, dark emerald 9.16, primary button 6.27 light and 5.34 dark, promise panel text 13.38. Every pair clears WCAG AA.
- Local serve smoke: home, news, student offers, about, contact, 404, stylesheet, tokens plus hero artwork all HTTP 200.
- Radius audit: only 4px focus, 8px small plus 999px pill values remain. No 19px to 26px box radii survive.
- Internal copy grep across all pages returns zero hits for command centre, lead slot, verified draft, research draft, draft dated, pending approval, developer targets note, reading aside plus strapline.
- Final rerun 832/832 checks passed.

---

# Test report — TechnoGalaxy UI v0.3.4 higher resolution images

Date: 2 January 2027
Command: `python3 tests/test_site.py`
Final result: 750/750 checks passed, 0 failed.

Limit stated plainly: native concept crops are small. Upscaling adds pixels without inventing detail, so full-size viewing shows acceptable softness, strongest on the three Editor's Picks. Display sizes downscale every file. Width proof rests on CSS audit across 360, 430, 768, 1024, 1440 plus 1920 in dark plus light. No screenshots were taken or faked here. Hriduan phone retest after push stays the visual gate.

## Cycle — higher resolution exact artwork

- Source: approved concept 2048x1152. Largest clean crop boundaries located by template matching plus visual boundary checks. Expanded trial crops that caught carousel dots, headline fragments plus panel text were rejected and tightened.
- Native crops: hero 250x298, pick chips 130x76, pick security 120x76, pick web 124x76, Less noise 190x144.
- Processing: PIL Lanczos upscale, contrast 1.04, colour 1.05, unsharp mask radius 2.0 percent 80 threshold 2, quality 92 progressive JPG, same filenames.
- Results: hero 1500x1788 at 349,139 bytes. Pick chips 1170x684 at 110,588 bytes. Pick security 1140x722 at 108,161 bytes. Pick web 1178x722 at 77,966 bytes. Less noise 1140x864 at 83,247 bytes.
- Every output opened and verified by eye: exact subject, zero UI text inside crops, zero living creatures. TG-1 lettering on the chip is part of the artwork itself.
- HTML: width plus height attributes match files exactly on all eight image tags. Hero eager. Picks plus Less noise lazy. Alt text unchanged. Layout shift prevented through reserved aspect ratios.
- Bangladesh map check: searched every page. No map image exists. Bangladesh appears in text only.
- Tests extended: minimum dimensions per image, attribute match against parsed JPEG headers, loading mode plus alt text per tag. Twenty-nine new checks. Full suite 750/750 passed first run.

---

## Cycle — renamed host, footer special audit, full section audit

- Host: site.config.json baseUrl moved to https://hriduan-workspace.github.io/technogalaxy-ui/ plus tools/build_site.py regenerated canonical tags, Open Graph URLs, structured data, sitemap, robots plus assets/site-config.js. Tests scan every site file plus README plus tests for zero old host references. Relative internal links unchanged plus test-proven.
- Footer special audit: desktop keeps three separated columns with network name plus descriptor rows. At tablet width brand plus Publication share row one plus Network spans the full row beneath, removing the blank column. Under 768px the footer stacks full width, network names plus descriptors wrap with white-space normal, footer links wrap anywhere, footer base stacks. Footer columns carry min-width zero so nothing squeezes past the panel edge.
- Header: search pill min-width floor removed, search takes its own full row under 768px, navigation wraps on its own row, live date line wraps, brand tag letter spacing shrinks at 560px plus 430px, Subscribe plus theme controls fit beside the wordmark at 360px.
- Sections: page hero side panel grid floor minmax(340px,440px) replaced with minmax(0,440px). Buttons, chips, badges plus segmented filters wrap within max-width 100 percent. Long words wrap. Dark promise copy gains a soft panel on mobile matching the light treatment. Cards, tiles, rail plus hero panel carry min-width zero.
- Grid floors: tests prove zero min-width declarations above 320px plus zero grid minmax floors above 320px across the stylesheet. Media query widths excluded from that scan.
- First run: 720/721 passed. One failure from the min-width scan matching the 1920px TV media query itself. Scan corrected to exclude media queries. Rerun: 721/721 passed.
- Local smoke test: home, news, student offers, about, contact, 404, stylesheet plus hero artwork all returned HTTP 200.

---

## Previous cycle — v0.3.2 final polish

Date: 2 January 2027
Command: `python3 tests/test_site.py`
Final result: 685/685 checks passed, 0 failed.

Limit stated plainly: proof in this cycle rests on CSS audit plus the parent live visual verification at 1920x959 that listed these defects. No screenshots were taken or faked here. Live re-inspection after push remains the visual gate.

## Cycle — remaining low defects, fix, test

- News evidence panel: closing line gained the tight panel-close rule. Default paragraph bottom margin removed inside panels. Panel bottom padding trimmed.
- News hero: intro column centres vertically against the side panel. Side panel padding plus list gap tightened. Dead space under the intro removed.
- Student offers free-badge panel: columns stretch. Badges pin to the left column bottom. Checklist rows distribute through the full column height.
- Student offers closing promise panel: vertical padding trimmed. Copy margins tightened.
- Rank 34: columns stretch. Left column gained honest Closed programme badges pinned to the bottom. Footer pins to the right column bottom. Both columns end on one baseline.
- Offer cards: rows distribute through justify space-between. Concentrated gap above footers removed.
- About ownership panel: network paragraph moved into the left column. Both columns hold two blocks plus distribute to a shared bottom. Standards panel closing line tightened.
- Contact newsletter: actions moved inside the left column plus pin to its bottom. Checklist distributes through the right column. Empty bottom strip removed.
- Home Free Tools: grid rows equalise. Cards run flex column with tags ending each card. Honest limit lines added to every tool description.
- Light theme Less noise: copy rests on a soft translucent ivory panel with blur plus hairline border. Circuit artwork stays visible around the panel. Dark theme unchanged.

First run after fixes: 669/670 passed. One failure: the two-column count check matched the exact old class string after About gained its ownership modifier class. Check widened plus fifteen v0.3.2 checks added. Rerun: 685/685 passed.

Width audit by CSS inspection across 360, 430, 768, 1024, 1440 plus 1920: zero fixed section heights, zero new overflow clipping, horizontal scroll guard kept, mobile overrides reset column distribution to natural stacking. Filtered tool grids keep equal rows with hidden cards removed from flow.

---

## Previous cycle — v0.3.1 fix cycle

Date: 1 January 2027
Command: `python3 tests/test_site.py`
Final result: 670/670 checks passed, 0 failed.

Limit stated plainly: mobile, tablet, laptop plus TV widths cannot be screenshot-tested in this environment. No screenshots were taken or faked. Width proof rests on CSS audit only. Live visual proof rests on parent browser inspection after push.

## Cycle 1 — defect fixes, test, fix

Every defect from live visual re-inspection at 1920px was fixed:

- Home hero: fixed height cap removed. Hero uses natural height, overflow visible, wider 54ch proof measure, deeper bottom padding plus artwork corner radius without clipping copy. Checklist second item can wrap freely.
- Dark theme: surface steps strengthened. Luminance rises bg 0.00198, panel 0.01102, surface 0.02287, surface-2 0.04113, border 0.13269. Card shadows added. Contrast stays strong: dark text on surface 13.81, muted on surface 9.27, accent on surface 7.92, muted on surface-2 7.41.
- Subnav: chips hold one 8px gap rhythm from the left. Date line stays anchored right through margin-left auto.
- Less noise: panel stretches with its row, copy centres vertically, artwork opacity rises to .92 with saturate(1.3) plus contrast(1.06). Empty bottom removed.
- Free Tools tags: labels now read No card, Free tier, Students, Developers with spaces. Capitalise transform removed.
- Footer: columns rebalanced to 1.05fr, .62fr, 1.45fr with hairline separators. Network names plus descriptors hold nowrap rows on shared baselines.
- News: hero side panel capped at 440px with distributed checklist rows. Evidence cards gained foot badges. Unconfirmed card gained a closing sentence. Content distributes to card bottoms.
- Student offers: rank 34 became a two-column closing card with honest side copy. Free-badge panel tops align with equal columns, badge row fills the left column, checklist offset matches heading height. Closing artwork saturated with balanced copy.
- About: ownership panel split into two columns. Coverage cards gained desk links pinned to card bottoms. Standards plus closing panels hold natural height with saturated artwork.
- Contact: corrections panel gained numbered next-step side content. Newsletter panel gained an honest checklist side column. Both panels cap at natural height.
- General: horizontal scroll guard through overflow-x clip on html plus body. Rail rows hold natural height. Duo panels distribute inner rows across stretched height.

First full run: 669/670 passed. One failure: the 34-offer count check matched the old exact class string after rank 34 gained its offer-final class. Check corrected to count every offer-card prefix. Rerun: 670/670 passed.

## Cycle 2 — clipping plus empty-bottom audit

CSS audit across 360, 430, 768, 1024, 1440 plus 1920 widths by inspection:

- Fixed heights: zero section height caps remain. Remaining min-heights cover touch targets, hero artwork plus topic tiles only. None can clip copy.
- Overflow hidden: sr-only helper, hero artwork frame, promise artwork frame only. Copy containers stay visible.
- Absolute positioning: skip link, proof check marks, artwork chips, pick numerals, bookmarks, promise artwork only. None overlays body copy.
- Breakpoints verified in CSS: 1920 shell growth, 1240 nav tightening, 1024 single-column grids, 768 stacked hero, 560 single-column cards, 430 compact type, 360 tight padding.
- Empty-bottom audit: hero panel rows distribute, evidence badges pin to bottoms, coverage links pin to bottoms, duo inner rows distribute, rail cards hold natural height, closing panels centre copy beside saturated artwork.

Tests extended for tag labels with spaces, hero checklist outside any fixed-height container, dark token surface step differences, subnav gap rhythm, footer nowrap rows, rank 34 layout, two-column panels plus horizontal scroll guard.

Server smoke test: home, news, student offers, about, contact, 404, stylesheet plus hero artwork all returned HTTP 200.

Final run: 670/670 passed.


## v0.4.2 defect fix cycle — 2 January 2027

Live browser verdict on v0.4.0 confirmed the premium direction. Five remaining defects fixed: All topic tab clipping plus green on black contrast, rank 34 grid break, news plus student offers hero dead centre, search placeholder truncation, minor polish on evidence pills, free tool cards plus footer planned items.

First run after fixes: 852/854. Two failures from a 340px grid floor in the widened hero panel column. Floor removed to minmax(0,460px) keeping the balance without overflow risk. Rerun: 854/854 checks passed, 0 failed.

Tests extended for All tab left padding rule, active tab transparent background, placeholder text plus length on every page, v=042 stamp, rank 34 standard row structure, hero column balance, search width, evidence badge spacing, tool card borders plus footer planned styling.

Limit stated plainly: width proof rests on CSS audit. Live visual proof rests on parent browser inspection after push.

## v0.5.0 link discipline plus content deepening cycle — 2 January 2027

Hriduan order: website only brings people to interconnected websites plus Omor Consortium, nothing else. Add more and more honest content throughout. Footer Network replaced by Interconnected on all six pages. Non-interconnected sister names removed from footer plus about copy. Farzana Foundation named once in about copy with no outbound link. Both former foundation names enforced at zero across all site files.

Link audit measured: external hosts across all six pages are technogalaxy.tech, game-verse.live, hriduan-workspace.github.io, unibuddy-bd.vercel.app, www.facebook.com plus www.instagram.com only. Offer cards link only to https://technogalaxy.tech/students/ directory. No third-party offer domains were present. Social links are own TechnoGalaxy channels only.

Content measured by visible words: home 744 to 1340, news 460 to 802, student offers 1736 to 2332, about 465 to 838, contact 370 to 633, 404 127 to 216. Tables added: home 2, news 1, offers 4, about 2, contact 1. Exact artwork figures added to home, news, offers plus contact with lazy loading plus alt text.

Tests extended for link allowlist per page, consortium hub presence, interconnected footer, banned non-interconnected names, both old foundation names at zero, social discipline, offer directory boundary, deep content needles, table counts, responsive table CSS plus figure bands. First run 1146/1147 from a table expectation on 404. Expectation corrected since 404 carries cards instead of a table. Final run: 1147/1147 checks passed.

Local smoke test: home, news, student offers, about, contact, 404, stylesheet plus artwork all returned HTTP 200.

Limit stated plainly: width proof rests on CSS audit mobile to TV in dark plus light. Live visual proof rests on parent browser inspection after push. Email plus newsletter remain Not stated with no fake form. Direct official offer claim links remain behind the live directory.
