# Test report — TechnoGalaxy UI v0.2.0 rebuild

Date: 1 January 2027
Command: `python3 tests/test_site.py`
Final result: 583/583 checks passed, 0 failed.

Limit stated plainly: no headless browser exists on this machine. Chromium, google-chrome plus playwright were checked in the v0.1.0 cycle with none found plus nothing installed. No screenshots were faked. Responsive proof rests on breakpoint rules, fluid grids, code audits plus local server responses. Interaction proof rests on hook tests, syntax checks plus code inspection.

## Cycle 1 — build, test, fix

First full run: 580/583 passed. Three defects found plus fixed:

1. News page heading skip. Topic cards used h3 with no h2 before them. Fixed with a Topic desks h2.
2. Contact page heading skip. Route cards used h3 with no h2 before them. Fixed with a Real routes only h2.
3. Home DOM order differed from visual concept order. Editor's Picks sat before the briefing rail in the DOM while the concept reads hero, briefing, latest, then picks. Fixed by moving picks after the rail in the DOM plus placing hero, picks plus rail with CSS grid areas so visual layout stays exact while reading order matches the concept. The module-order test now checks stable heading ids.

After fixes: 583/583 passed.

## Cycle 2 — serve, audit, fix

Local server check: every route plus asset returned HTTP 200 with correct sizes. Home 26,699 bytes at first serve. News, student offers, about, contact, 404, robots, sitemap, CSS, JS, site-config, tokens, logo SVG, config JSON plus build script all served clean. A subpath simulation under `/technogalaxy-ui/` also returned 200 for home, news, student offers plus CSS, proving relative links survive the GitHub Pages project path.

Note: the first curl attempt hit a stale server already listening on the chosen port plus returned wrong sizes with false 404s. Re-serving on a fresh port with a content marker check proved the real build clean. Recorded here so the false alarm stays visible.

CSS overlap audit: absolute positioning limited to skip link, screen-reader-only text, hero artwork, artwork chip plus bookmark buttons. Fixed pixel widths limited to icons, avatar, live dot plus rank badge. No fixed heights clipping cards. Minmax grids throughout. No long unbreakable words in visible copy.

Click-path audit: zero broken anchors across all six pages. Every button carries an explicit type. External links limited to GameVerse, UniBuddy, the live journal, the live student directory, Facebook, Instagram plus generated canonical addresses.

Defect found plus fixed: header topic chips could hide Free Tools Finder cards plus student offer cards, plus search plus filter state could fight each other. Visibility logic rewritten as one combined pass. Topic chips now skip tool plus offer cards. Search plus active filters apply together. Result counts plus the empty state stay truthful. JS syntax verified with node --check.

After fixes: 583/583 passed.

## Cycle 3 — copy, parity, widths

Copy read-through: comma rule clean on all six pages. Word counts: home 820, news 453, student offers 1,813, about 423, contact 279, 404 page 140. Duplicate ids: none. Missing ARIA references: none.

Parity audit: one DOM for both themes. The only theme selector in site.css adjusts the primary button hover colour. Everything else swaps through tokens. Contrast computed from tokens stays above 4.5 for every pairing in both themes. Lowest pairings sit near 6.9 in light mode plus higher in dark mode.

Width audit at 360, 430, 768, 1024, 1440 plus 1920: breakpoints exist at every width. Grids collapse 3 to 2 to 1 columns. Topic tiles collapse at 430. Search takes a full row at 768. Shell widens at 1920 for TV. Tap targets hold 44px minimums.

Defects found plus fixed:

1. Hero badge grammar read Evidence checked before publish. Fixed to before publishing.
2. Hero plus pick SVG artwork could letterbox inside its frame. Fixed with slice preservation so artwork fills cleanly.
3. Sticky header grows taller when navigation wraps at tablet plus phone widths, so anchor scroll-margin was too small. Raised to 270px at 1024, 360px at 768 plus 420px at 430.

After fixes: 583/583 passed. Final serve check returned HTTP 200 for all six pages.

## Domain switch proof

Every test run copies the site to a temporary folder, changes only `baseUrl` inside `site.config.json` to a test domain, runs `tools/build_site.py`, then verifies canonical tags, Open Graph URLs, JSON-LD, sitemap, robots plus `assets/site-config.js` all moved together with zero old base left in any page. Relative internal links stay untouched. No domain was connected.
