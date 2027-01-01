# Test report — TechnoGalaxy UI v0.3.0 concept-exact correction cycle

Date: 1 January 2027
Command: `python3 tests/test_site.py`
Final result: 632/632 checks passed, 0 failed.

Limit stated plainly: no screenshots were taken or faked in this cycle. Visual proof rests on the parent live browser inspection after push. Local proof rests on token maths, grid maths, hook tests, contrast computation, image crop verification by eye plus local server responses.

## Exact concept artwork

Five JPG crops were extracted with PIL directly from the approved refined merged concept file, dark panel side, at clean boundaries with zero UI text, buttons or captions inside the crops. Each crop was opened and verified by eye. Zero living creatures appear in any crop.

- `assets/hero-chip-circuit.jpg` — TG-1 chip circuit artwork, 476x588, 69,531 bytes.
- `assets/pick-chips-circuit.jpg` — chip artwork, 384x204, 18,709 bytes.
- `assets/pick-security-lock.jpg` — padlock artwork, 396x204, 18,842 bytes.
- `assets/pick-web-laptop.jpg` — laptop code artwork, 402x204, 13,518 bytes.
- `assets/less-noise-circuit.jpg` — circuit traces artwork, 364x256, 14,003 bytes.

SVG remains only for icons plus the logo mark. Tests verify every crop exists, carries alt text, resolves from every referencing page plus renders with object-fit cover and focal positioning.

## Cycle 1 — defect correction, test, fix

First full run: 620/623 passed. Three defects found plus fixed: decorative promise artwork carried empty alt text on home, student offers plus about. Each image now carries descriptive alt text.

Homepage defects fixed in this cycle:

- Header rebuilt compact: 44px single row plus 36px slim subnav, 104px total from header tokens, under the 110px ceiling. Brand, nav, search, theme plus Subscribe share one optically centred row with zero dead gap. Search gained a magnifier icon, a bordered shortcut pill plus a 300px balanced width. Theme glyph became a 20px stroke SVG sun and moon pair. Subscribe shrank to a calmer 40px pill.
- Subnav chips became uniform 36px pills spread across the row with the live date line anchored right. The 45 percent cluster plus huge gap is gone.
- Hero capped at 540 to 580px desktop height with balanced columns. Headline lines balance with matched serif weights. Exact TG-1 crop fills the artwork side behind a gradient fade mask, so the hard seam is gone. The AI CHIPS badge sits inside safe margins. One Listen pill remains in the hero. Evidence badges plus proof lines hold a 48ch measure clear of the artwork.
- Rail widened to 368px with tighter type, so titles hold two lines. Date column widened to 54px. View all links calmed. Rail rows stretch so the rail ends aligned with Editor's Picks. The blank block under picks is gone.
- Editor's Picks artwork became 16/9 exact crops with numeral overlays aligned to card padding. Save control became an emerald SVG bookmark. Listen became the same outline pill everywhere.
- Topic tiles align icon plus text on one centred grid with zero indent strip. The stray green dot left the heading.
- Less noise, Student Advantage plus Free Tools Finder now hold natural height with zero forced equal-height empty bottoms. Less noise gained the exact circuit crop behind a fade mask. Warning bars share one inset, border plus radius. Tool cards tightened. Tool filters became a segmented control distinct from header chips.
- Footer rebuilt as proper columns with hairline separators. Network names plus descriptors sit in aligned columns. Brand column measure capped.

Inner page defects fixed:

- News, student offers, about, contact plus 404 heroes became two-column layouts with honest side panels filling the right side. Heading scale steps down gently. Breadcrumbs align on one baseline. Desk card links bottom-align through flex. Evidence grid runs four across with zero orphan cells. Closing panels hold natural height.
- Student offers: free-badge panel gained a two-column checklist with a capped measure. Duplicate filter language merged into one labelled segmented control with one result count. Warning pills share one style. The repeated verification line shortened to Checked 21 Dec 2026 with a check mark. Rank hierarchy strengthened with top-three accent borders. The final card spans the full row, so zero empty cells remain. Closing panel gained artwork plus natural height.
- About: coverage cards fill evenly. Standards checklist runs two columns. Panel spacing holds one 26px rhythm. Ownership copy capped at 72ch. Closing panel gained artwork.
- Contact: route grid runs four across with zero orphan. Links bottom-align. Email card gained a real Message the Page action. Full-width panels capped at 72ch. Newsletter panel holds natural height.

Dark theme defects fixed: surface steps deepened with clearer borders, mint buttons toned to a deep emerald with white text, search placeholder holds full muted contrast, warning pills gained readable amber on dark brown with borders, hero seam faded through the mask, footer headings carry accent colour above calmer links, theme toggle glyph grew to 20px.

After fixes: 623/623 passed.

## Cycle 2 — polish, audit, fix

Second full pass found plus fixed: emoji heading glyphs replaced with stroke SVG icons for Editor's Picks, Student Advantage, Free Tools Finder plus the offers eyebrow. The 404 hero gained the exact chip crop in a two-column layout. Tests extended with image source resolution from every page plus an emoji glyph ban.

Grid maths audit: offers 34 cards equal eleven full rows of three plus one full-width closing card. Evidence four cards fill four columns. Contact four cards fill four columns. News nine desks fill three rows of three. About six pillars fill two rows of three. Zero orphan cells at desktop width.

Contrast computed from tokens: light text on panel 16.41, muted on surface 7.49, button 6.27, warning 7.65. Dark text on panel 17.63, muted on surface 10.50, accent on panel 11.30, button 5.34, warning 9.77. Every pairing clears WCAG AA 4.5.

Server smoke test: home, news, student offers, about, contact, 404, hero crop, sitemap plus robots all returned HTTP 200.

Config switch proof stays inside the suite: a temporary copy with a changed baseUrl regenerates canonical tags, Open Graph URLs, structured data, sitemap, robots plus site-config.js from the single site.config.json value, with zero old base left behind.

After fixes: 632/632 passed.
