# Test report — TechnoGalaxy UI v0.3.2 final polish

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
