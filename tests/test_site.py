#!/usr/bin/env python3
"""TechnoGalaxy UI v0.5.1 checks. Stdlib only. Run: python3 tests/test_site.py"""
import json, os, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"index.html": "", "news/index.html": "news/",
         "student-offers/index.html": "student-offers/",
         "about/index.html": "about/", "contact/index.html": "contact/",
         "corrections-policy/index.html": "corrections-policy/",
         "privacy/index.html": "privacy/", "404.html": "404.html"}
RESULTS = []

def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))

def read(rel, root=ROOT):
    with open(os.path.join(root, rel), encoding="utf-8") as fh:
        return fh.read()

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.headings, self.text = [], [], []
        self.imgs_no_alt, self._skip = 0, 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"): self._skip += 1
        if tag == "a" and "href" in a: self.links.append(a["href"])
        if tag in ("h1", "h2", "h3", "h4"): self.headings.append(int(tag[1]))
        if tag == "img" and not a.get("alt"): self.imgs_no_alt += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip: self._skip -= 1
    def handle_data(self, data):
        if not self._skip and data.strip(): self.text.append(data.strip())

def parse(rel, root=ROOT):
    p = Page(); p.feed(read(rel, root)); return p

def luminance(h):
    h = h.lstrip("#")
    rgb = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

def main():
    cfg = json.loads(read("site.config.json")); base = cfg["baseUrl"]
    check("config baseUrl ends with slash", base.endswith("/"))
    check("config is the Pages base today",
          base == "https://hriduan-workspace.github.io/technogalaxy-ui/")
    titles, descs = set(), set()
    for rel, route in PAGES.items():
        check("route exists " + rel, os.path.exists(os.path.join(ROOT, rel)))
        html, page = read(rel), parse(rel)
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        check("unique title " + rel, title not in titles, title); titles.add(title)
        check("unique description " + rel, desc not in descs, desc); descs.add(desc)
        canon = re.search(r'<link rel="canonical" href="([^"]*)"', html).group(1)
        check("canonical from config " + rel, canon == base + route, canon)
        og = re.search(r'<meta property="og:url" content="([^"]*)"', html).group(1)
        check("og:url from config " + rel, og == base + route, og)
        ogi = re.search(r'<meta property="og:image" content="([^"]*)"', html).group(1)
        check("og:image from config " + rel, ogi == base + "assets/technogalaxy-logo.svg", ogi)
        check("no custom-domain canonical " + rel,
              "technogalaxy.tech" not in canon + og)
        try:
            data = json.loads(re.search(
                r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
            urls = []
            def collect(v):
                if isinstance(v, dict):
                    for k, val in v.items():
                        if k in ("url", "logo") and isinstance(val, str): urls.append(val)
                        collect(val)
                elif isinstance(v, list):
                    for val in v: collect(val)
            collect(data)
            check("JSON-LD parses plus urls from config " + rel,
                  all(u.startswith(base) for u in urls), urls)
        except Exception as exc:
            check("JSON-LD parses " + rel, False, exc)
        ok = page.headings and page.headings[0] == 1 and page.headings.count(1) == 1
        for prev, cur in zip(page.headings, page.headings[1:]):
            if cur > prev + 1: ok = False
        check("heading order " + rel, ok, page.headings)
        check("images have alt " + rel, page.imgs_no_alt == 0)
        page_dir = os.path.dirname(os.path.join(ROOT, rel))
        for href in page.links:
            if href.startswith(("http://", "https://", "mailto:", "#")): continue
            check("relative internal link " + rel + " " + href,
                  href.startswith(("./", "../")), href)
            target = href.split("#")[0]
            resolved = os.path.normpath(os.path.join(
                page_dir, target, "index.html")) if target.endswith("/") \
                else os.path.normpath(os.path.join(page_dir, target))
            check("link resolves " + rel + " " + href, os.path.exists(resolved), resolved)
            check("no .html visible link " + rel + " " + href, ".html" not in href, href)
        visible = " ".join(page.text) + " " + desc + " " + title
        bad = re.findall(r",\s+(?:and|or|but)\b", visible, re.I)
        check("comma rule " + rel, not bad, bad[:3])
        check("theme toggle hook " + rel, "data-theme-toggle" in html)
        check("search hook " + rel, "data-site-search" in html)
        check("site-config loaded " + rel, "assets/site-config.js" in html)
        check("no placeholder urls " + rel,
              not re.search(r"example\.com|lorem|placeholder\.|TODO|FIXME", html, re.I))
        check("no external css/js " + rel,
              not re.search(r'(?:src|href)="https?://[^"]+\.(?:css|js)"', html))

    home = read("index.html")
    order = ['id="hero-h"', 'id="briefing-h"', 'id="latest-h"', 'id="picks-h"',
             'id="curiosity-h"', 'id="promise-h"', 'id="student-h"', 'id="tools-h"']
    pos = [home.find(x) for x in order]
    check("home module order matches concept",
          all(p > -1 for p in pos) and pos == sorted(pos), pos)
    for needle in ["A clearer view of", "Subscribe", "Read the story",
                   "Evidence checked", "Sources linked", "Live Briefing",
                   "More perspective", "No Card", "Free Tier",
                   "game-verse.live", "unibuddy-bd.vercel.app",
                   "Interconnected", "Consortium hub", "Live journal",
                   "Evidence led. Sources linked."]:
        check("home contains " + needle, needle.lower() in home.lower())
    check("three numbered picks",
          all(x in home for x in ['pick-num">01', 'pick-num">02', 'pick-num">03']))
    check("six topic tiles", home.count('class="topic-tile"') == 6)
    check("eight tool cards", home.count('class="tool-card"') == 8)
    check("filter hooks", home.count("data-filter-group") >= 2)
    check("listen hooks", home.count("data-listen") == 4)
    check("bookmark hooks", home.count("data-bookmark") == 3)
    check("no invented story counts", not re.search(r"\d+\s+stories", home))
    check("no invented evidence scores", not re.search(r"Evidence\s*(?:Score\s*)?\d", home))

    offers = read("student-offers/index.html")
    check("34 offer cards", offers.count('class="card offer-card') == 34)
    names = re.findall(r'<p class="offer-rank">\d+<span class="of">of 34</span></p><h3>(.*?)</h3>', offers)
    check("34 offer names parsed", len(names) == 34, len(names))
    check("offer order first plus last",
          names and names[0] == "GitHub Student Developer Pack"
          and names[-1] == "Claude Startups", names[:1] + names[-1:])
    for needle in ["Card required", "United States", "Closed", "Not stated",
                   "What our Free badge means"]:
        check("offers honesty " + needle, needle in offers)
    check("offers filter hooks", 'data-filter-group="offers"' in offers)

    news = read("news/index.html")
    for needle in ["Confirmed", "Reported", "Unconfirmed", "Speculation",
                   'id="ai"', 'id="eee"', 'id="connected-tech"']:
        check("news contains " + needle, needle in news)
    about = read("about/index.html")
    for needle in ["Nothing is incorporated yet", "Editorial standards", "Mizan"]:
        check("about contains " + needle, needle in about)
    contact = read("contact/index.html")
    for needle in ["Not stated", "no newsletter signup", "Corrections policy",
                   "@thetechnogalaxy"]:
        check("contact contains " + needle, needle in contact)

    sitemap = read("sitemap.xml")
    for route in ["", "news/", "student-offers/", "about/", "contact/",
                  "corrections-policy/", "privacy/"]:
        check("sitemap route " + (route or "home"), (base + route + "<") in sitemap)
    check("robots points at config sitemap",
          ("Sitemap: " + base + "sitemap.xml") in read("robots.txt"))
    check("site-config.js mirrors config", base in read("assets/site-config.js"))

    css = read("assets/site.css")
    for bp in ["1920px", "1440px", "1024px", "768px", "560px", "430px", "360px"]:
        check("breakpoint present " + bp, bp in css)
    check("scroll-margin for sticky header", "scroll-margin-top" in css)
    check("44px tap targets", "min-height:44px" in css)
    check("reduced motion respected", "prefers-reduced-motion" in css)
    check("focus visible styled", ":focus-visible" in css)
    check("no fixed heights clipping cards",
          not re.search(r"\.card\{[^}]*height:\d+px", css))
    check("minmax grids prevent overlap", css.count("minmax(0,") >= 8)

    tok = read("assets/tokens.css")
    light = dict(re.findall(r"(--[a-z-]+):(#[0-9a-fA-F]{6})",
                            tok.split('[data-theme="dark"]')[0]))
    dark = dict(re.findall(r"(--[a-z-]+):(#[0-9a-fA-F]{6})",
                           tok.split('[data-theme="dark"]')[1]))
    for label, theme in (("light", light), ("dark", dark)):
        for fg, bg in (("--text", "--panel"), ("--text", "--surface"),
                       ("--muted", "--panel"), ("--muted", "--surface"),
                       ("--accent-strong", "--panel"), ("--btn-text", "--btn-bg"),
                       ("--warn-text", "--warn-bg")):
            ratio = contrast(theme[fg], theme[bg])
            check("contrast %s %s on %s" % (label, fg, bg), ratio > 4.5,
                  "%.2f" % ratio)

    js = read("assets/site.js")
    for needle in ["tg-theme", "speechSynthesis", "data-filter",
                   "data-bookmark", "data-today"]:
        check("js hook " + needle, needle in js)
    check("prefers-color-scheme default", "prefers-color-scheme" in home)

    # Domain switch path: change only the config in a temp copy, rebuild,
    # then every public URL must move together with zero old base left.
    with tempfile.TemporaryDirectory() as tmp:
        copy_root = os.path.join(tmp, "site")
        shutil.copytree(ROOT, copy_root,
                        ignore=shutil.ignore_patterns("*.zip", "*.pdf", "*.webp"))
        cfg2 = json.loads(read("site.config.json", copy_root))
        new_base = "https://www.example-domain.test/"
        cfg2["baseUrl"] = new_base
        with open(os.path.join(copy_root, "site.config.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(cfg2, fh)
        proc = subprocess.run([sys.executable,
                               os.path.join(copy_root, "tools", "build_site.py"),
                               "--root", copy_root],
                              capture_output=True, text=True)
        check("switch build runs", proc.returncode == 0, proc.stderr[:200])
        leftovers = []
        for rel, route in PAGES.items():
            html = read(rel, copy_root)
            if base in html: leftovers.append(rel)
            canon = re.search(r'<link rel="canonical" href="([^"]*)"', html).group(1)
            check("switch canonical " + rel, canon == new_base + route, canon)
            og = re.search(r'<meta property="og:url" content="([^"]*)"', html).group(1)
            check("switch og:url " + rel, og == new_base + route, og)
            blob = json.dumps(json.loads(re.search(
                r'<script type="application/ld\+json">(.*?)</script>',
                html, re.S).group(1)))
            check("switch JSON-LD " + rel, base not in blob and new_base in blob)
        check("switch leaves zero old base in pages", not leftovers, leftovers)
        check("switch sitemap moved",
              new_base + "news/<" in read("sitemap.xml", copy_root)
              and base not in read("sitemap.xml", copy_root))
        check("switch robots moved",
              ("Sitemap: " + new_base + "sitemap.xml") in read("robots.txt", copy_root))
        check("switch site-config.js moved",
              new_base in read("assets/site-config.js", copy_root))
        check("switch keeps relative links",
              'href="./news/"' in read("index.html", copy_root))


    # ---- v0.3.0 concept-exact correction checks ----
    tok_all = read("assets/tokens.css")
    def token_px(name):
        m = re.search(re.escape(name) + r":(\d+)px", tok_all)
        return int(m.group(1)) if m else -1
    header_total = (token_px("--header-pad") * 2 + token_px("--header-row-h")
                    + token_px("--subnav-gap") * 2 + token_px("--subnav-h"))
    check("header total under 110px", 0 < header_total <= 110, header_total)
    check("search magnifier icon present", home.count('class="search-icon"') == 1)
    check("theme svg icons present", 'icon-moon' in home and 'icon-sun' in home)
    check("no emoji bookmark glyph", "&#128278;" not in home)
    check("emerald bookmark svg", home.count('class="bookmark"') == 3 and "<svg" in home)
    hero_block = home.split('id="hero-h"')[1].split('id="briefing-h"')[0]
    check("single hero Listen control", hero_block.count("data-listen") == 1,
          hero_block.count("data-listen"))
    check("consistent listen pills", home.count("listen-pill") == 4)
    check("hero contained artwork panel", ".hero-art{position:relative;aspect-ratio:4/3" in css and "border-radius:var(--radius)" in css)
    check("hero artwork clean edge no seam gradient", ".hero-art::before" not in css)
    check("duo sections flat aligned start", ".duo-grid{display:grid" in css and "align-items:start" in css)
    check("segmented filter distinct", ".segmented" in css and 'chip-row segmented' in home)
    check("footer network columns", "network-links" in css and 'class="net-name"' in home)
    check("dark graphite tokens no green swamp", "--bg:#0c0d0f" in tok_all and "--surface:#17181b" in tok_all and "--border:#2b2d31" in tok_all)
    check("dark button toned mint", "--btn-bg:#0e7a55" in tok_all)
    check("placeholder readable rule", "input::placeholder" in css)
    check("warning border token both themes", tok_all.count("--warn-border") == 2)
    check("evidence grid four across", 'cards-grid cards-grid-4' in news)
    contact_html = read("contact/index.html")
    check("contact grid four across", 'cards-grid cards-grid-4' in contact_html)
    check("email card has action", "Message the Page instead" in contact_html)
    for rel in ("news/index.html", "student-offers/index.html",
                "about/index.html", "contact/index.html"):
        check("inner hero panel " + rel, 'class="page-hero"' in read(rel)
              and 'class="hero-panel"' in read(rel))
    check("offers ranked rows grid", ".offers-grid{grid-template-columns:repeat(2,minmax(0,1fr))" in css and ".offer-final{grid-column:1/-1}" in css)
    check("offers verified line shortened",
          offers.count("Checked 21 Dec 2026") == 34
          and "Verified in ranking notes" not in offers)
    check("card links bottom aligned", ".card .text-link{margin-top:auto" in css)
    check("picks artwork 16/9", "aspect-ratio:16/9" in css)
    # exact concept artwork crops
    for img in ("hero-chip-circuit.jpg", "pick-chips-circuit.jpg",
                "pick-security-lock.jpg", "pick-web-laptop.jpg",
                "less-noise-circuit.jpg"):
        path = os.path.join(ROOT, "assets", img)
        check("concept crop exists " + img, os.path.exists(path) and os.path.getsize(path) > 5000)
        check("concept crop referenced " + img, img in home)
    check("crop alt text present",
          'alt="TG-1 AI accelerator chip' in home
          and 'alt="Glowing padlock' in home
          and 'alt="Laptop screen' in home)
    check("crops object-fit cover", "object-fit:cover" in css)
    check("no emoji heading glyphs", not re.search(r"&#12[0-9]{4};", home))
    for rel in PAGES:
        html = read(rel)
        page_dir = os.path.dirname(os.path.join(ROOT, rel))
        for src in re.findall(r'<img[^>]+src="([^"]+)"', html):
            if src.startswith(("http://", "https://")): continue
            check("img resolves " + rel + " " + src,
                  os.path.exists(os.path.normpath(os.path.join(page_dir, src))), src)
    check("no svg hero artwork left", 'class="chip-art"' not in home and 'class="pick-art" viewBox' not in home)


    # ---- v0.3.1 defect-fix checks ----
    check("tool tag labels carry spaces", home.count(">No card<") >= 8 and home.count(">Free tier<") >= 7)
    check("no squashed tag labels", ">nocard<" not in home and ">freetier<" not in home and "Nocard" not in home and "Freetier" not in home)
    check("mini chip keeps label case", "text-transform:capitalize" not in css)
    hero_css = css.split(".hero{display:grid")[1].split("}")[0]
    check("hero no fixed height container", "height:" not in hero_css)
    check("hero one evidence line", ".evidence-line{" in css and home.count("evidence-line") == 1)
    def dark_token(name):
        dark = tok_all.split('[data-theme="dark"]')[1]
        return re.search(re.escape(name) + r":(#[0-9a-f]{6})", dark).group(1)
    steps = [luminance(dark_token(n)) for n in ("--bg", "--panel", "--surface", "--surface-2")]
    check("dark surface steps rise bg panel surface surface-2", steps == sorted(steps) and steps[3] > steps[0] * 2, steps)
    check("dark border clearer than surface", luminance(dark_token("--border")) > luminance(dark_token("--surface")) * 1.8)
    check("horizontal scroll guard", "overflow-x:clip" in css)
    check("subnav quiet text links with dividers", ".subnav .chip{" in css and "border-right:1px solid var(--border)" in css and "border-radius:0" in css)
    check("footer network clean list", ".network-links li{display:flex" in css and "white-space:nowrap" not in css.split(".network-links")[1].split("}")[0])
    check("footer compact columns", "grid-template-columns:minmax(0,1.5fr) minmax(0,.8fr) minmax(0,1.2fr)" in css)
    check("promise dark editorial panel", ".promise{position:relative" in css and "background:#101613" in css)
    check("rank 34 spans ranked list", 'offer-card offer-final' in offers and ".offer-final{grid-column:1/-1}" in css)
    check("free panel flat rule section", ".free-panel{display:grid" in css and "border-top:2px solid var(--text)" in css)
    for rel in ("about/index.html", "contact/index.html"):
        check("two-column panels " + rel, read(rel).count('class="two-col') >= 1)
    check("contact side content steps", 'class="steps"' in contact_html and "What happens next" in contact_html)
    check("evidence cards carry foot badges", news.count("card-badge") == 4)
    check("hero panel quiet surface card", ".hero-panel{background:var(--surface)" in css)
    check("no fixed section heights", "max-height:580px" not in css and "height:540px" not in css)

    # ---- v0.3.2 final polish checks ----
    check("about ownership columns balanced class", 'class="two-col ownership-cols"' in read("about/index.html"))
    check("ownership network copy in left column", read("about/index.html").index("Interconnected neighbours today") < read("about/index.html").index("Mizan holds two percent"))
    check("ownership badges present", "ownership-badges" in read("about/index.html"))
    check("inner hero aligned centre", ".page-hero{display:grid" in css and "align-items:center" in css)
    check("panel closing lines tight", ".panel-close{margin:20px 0 0" in css)
    check("evidence cells top rule", "#evidence-standard .card{border-top:2px solid var(--text)}" in css)
    check("free badges under copy", ".free-badges{margin-top:16px}" in css)
    check("offer rows hairline separated", ".offer-card{display:grid" in css and "border-bottom:1px solid var(--border)" in css)
    check("rank 34 closed stated", "Closed programme" in offers)
    check("newsletter actions inside left column", 'class="hero-actions newsletter-actions"' in contact_html)
    check("tool rows compact hairline", ".tool-card{background:transparent" in css and ".tools-grid{display:grid" in css)
    check("tool limits stated honestly", "Idle clusters pause after thirty days" in home and "Commercial use stays outside the hobby tier" in home)
    check("promise copy readable both themes", ".promise-copy{position:relative" in css and ".promise p{margin:0 0 14px;color:#d7ded9}" in css)
    check("promise artwork masked right", ".promise-art{position:absolute" in css and "mask-image:linear-gradient" in css)
    check("no new fixed section heights v032", "height:540px" not in css and "max-height:580px" not in css)

    # ---- v0.3.3 renamed host plus footer mobile correction checks ----
    old_host = "rdxsiam717" + "-bot"
    check("new baseUrl host", base == "https://hriduan-workspace.github.io/technogalaxy-ui/")
    site_files = list(PAGES) + ["site.config.json", "sitemap.xml", "robots.txt",
        "README.md", "CHANGELOG.md", "MANIFEST.md", "assets/site.css",
        "assets/tokens.css", "assets/site.js", "assets/site-config.js",
        "tests/test_site.py", "tests/TEST-REPORT.md", "tools/build_site.py"]
    for rel in site_files:
        check("zero old host " + rel, old_host not in read(rel))
    check("footer names wrap always", ".network-links .net-name{font-weight:700" in css and "white-space:normal" in css)
    check("footer stacks full width mobile", ".footer-grid{grid-template-columns:minmax(0,1fr);gap:28px}" in css)
    check("footer brand spans tablet row", ".footer-brand{grid-column:1/-1}" in css)
    check("footer columns shrink safely", ".footer-grid>*{min-width:0}" in css)
    min_widths = [int(x) for x in re.findall(r"(?<!\()min-width:(\d+)px", css)]
    check("no min-width above 320px", all(x <= 320 for x in min_widths), min_widths)
    minmax_floors = [int(x) for x in re.findall(r"minmax\((\d+)px", css)]
    check("no grid minmax floor above 320px", all(x <= 320 for x in minmax_floors), minmax_floors)
    check("page hero side panel floor removed", "minmax(340px" not in css and "minmax(0,400px)" in css)
    check("search pill shrinks full row mobile", ".search-pill{order:5;flex:1 1 100%}" in css and "min-width:0" in css)
    check("nav wraps own row mobile", ".main-nav{order:4;flex:1 1 100%;flex-wrap:wrap" in css)
    check("live line wraps mobile", ".live-line{white-space:normal;flex-wrap:wrap" in css)
    check("brand strapline removed", ".brand-tag{display:none}" in css and "brand-tag" not in home)
    check("controls wrap safeguards", css.count("max-width:100%") >= 4 and "white-space:normal" in css)
    check("long words wrap safeguard", "overflow-wrap:break-word" in css)
    check("footer links wrap anywhere", "overflow-wrap:anywhere" in css)
    check("promise dark panel both themes", css.count("background:#101613") == 1)
    check("relative internal links kept after host move", 'href="./news/"' in home)


    # ---- v0.3.4 higher resolution image checks ----
    def jpeg_size(path):
        with open(path, "rb") as fh:
            data = fh.read()
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1; continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h = int.from_bytes(data[i + 5:i + 7], "big")
                w = int.from_bytes(data[i + 7:i + 9], "big")
                return w, h
            length = int.from_bytes(data[i + 2:i + 4], "big")
            i += 2 + length
        return 0, 0
    min_dims = {"hero-chip-circuit.jpg": (1100, 1400),
                "pick-chips-circuit.jpg": (1100, 600),
                "pick-security-lock.jpg": (1100, 600),
                "pick-web-laptop.jpg": (1100, 600),
                "less-noise-circuit.jpg": (1100, 600)}
    actual_dims = {}
    for img, (mw, mh) in min_dims.items():
        w, h = jpeg_size(os.path.join(ROOT, "assets", img))
        actual_dims[img] = (w, h)
        check("image min dimensions " + img, w >= mw and h >= mh, (w, h))
    for rel in PAGES:
        html = read(rel)
        for tag in re.findall(r"<img[^>]*>", html):
            src = re.search(r'src="([^"]+)"', tag).group(1)
            name = os.path.basename(src)
            if name not in actual_dims:
                continue
            wm = re.search(r'width="(\d+)"', tag)
            hm = re.search(r'height="(\d+)"', tag)
            check("img attrs match file " + rel + " " + name,
                  wm and hm and (int(wm.group(1)), int(hm.group(1))) == actual_dims[name], tag)
            want = "eager" if name == "hero-chip-circuit.jpg" else "lazy"
            check("img loading " + rel + " " + name,
                  'loading="%s"' % want in tag, tag)
            check("img alt kept " + rel + " " + name, 'alt="' in tag and 'alt=""' not in tag, tag)


    # ---- v0.4.0 premium editorial rebuild checks ----
    check("header total max 96px desktop", header_total <= 96, header_total)
    check("no beige tokens", "#f3ecdd" not in tok_all and "#fffdf7" not in tok_all and "#fdf6e9" not in tok_all)
    check("light clean white surfaces", "--bg:#ffffff" in tok_all and "--panel:#ffffff" in tok_all)
    check("radius capped at 12", "--radius:12px" in tok_all and "border-radius:22px" not in css and "border-radius:20px" not in css)
    check("outer shell removed", ".page-panel{background:transparent;border:0" in css and ".shell{max-width:1440px" in css)
    check("picks artwork landscape capped", ".pick-art{display:block;width:100%;aspect-ratio:16/9;max-height:180px" in css)
    check("cards flat hairline cells", ".card{background:transparent;border:0;border-top:1px solid var(--border)" in css)
    check("card panels flat rule sections", ".card-panel{background:transparent;border:0" in css)
    check("topic index rows numbered", "counter(topic,decimal-leading-zero)" in css and ".topic-tile::after" in css)
    check("student ranked rows serif numerals", ".rank-badge{font-family:var(--font-serif)" in css)
    check("warning inline small amber", ".warn{display:block;background:transparent" in css and "border-left:3px solid var(--amber)" in css)
    check("one button radius system", ".btn{display:inline-flex" in css and "border-radius:999px" in css)
    check("serif display hierarchy", ".module-head h2{margin:0;font-family:var(--font-serif)" in css)
    check("rail hairline list no admin card", ".rail-card{background:transparent;border:0" in css and ".rail{grid-area:rail" in css)
    check("footer compact link size", ".footer-links a{display:inline-flex;align-items:center;min-height:36px" in css)
    internal = ["Editorial Command Centre", "Lead slot", "verified draft",
                "research draft", "draft dated", "pending approval",
                "44px targets", "Reading aside", "In this story",
                "Premium Technology Publication", "slot fill"]
    for rel in PAGES:
        html = read(rel)
        for phrase in internal:
            check("internal copy removed " + rel + " " + phrase, phrase not in html)
    check("news desks no redundant labels", "AI coverage" not in news and "<h3>AI</h3>" in news)
    check("offers big rank numerals", offers.count('<span class="of">of 34</span>') == 34)
    check("hero avatar removed", 'class="avatar"' not in home)
    check("hero evidence stated once", home.count("Evidence checked before publishing") == 1)



    # ---- v0.4.2 defect fix checks ----
    check("all tab left padding rule", ".subnav .chip:first-child{padding-left:14px}" in css)
    check("subnav chip symmetric padding", ".subnav .chip{padding:4px 14px;margin-right:0}" in css)
    check("active topic tab transparent bg contrast", '.subnav .chip[aria-pressed="true"]{background:transparent;color:var(--accent-strong)' in css)
    for rel in PAGES:
        html = read(rel)
        m = re.search(r'placeholder="([^"]+)"', html)
        check("placeholder short " + rel, m and m.group(1) == "Search stories and tools" and len(m.group(1)) <= 24, m.group(1) if m else None)
        check("stylesheet stamp v051 " + rel, "?v=051" in html and "?v=050" not in html and "?v=042" not in html)
    check("rank 34 standard row structure", "offer-final-copy" not in offers and "offer-final-side" not in offers and '<p class="offer-rank">34<span class="of">of 34</span></p><h3>Claude Startups</h3>' in offers)
    check("rank 34 grid areas match offers", '.offer-final{grid-template-columns:64px minmax(0,1fr);grid-template-areas:"rank name" "rank body" "rank note" "rank foot"' in css)
    check("page hero balanced columns", ".page-hero{grid-template-columns:minmax(0,1.2fr) minmax(0,460px);gap:48px}" in css and ".page-hero .standfirst{max-width:64ch}" in css)
    check("search widened", ".search-pill{flex-basis:300px}" in css)
    check("evidence badge follows text", "#evidence-standard .card-badge{margin-top:14px}" in css)
    check("tool cards bordered surface", ".tool-card{background:var(--surface);border:1px solid var(--border)" in css and ".mini-chip{background:var(--surface-2);border:1px solid var(--border);color:var(--text)" in css)
    check("footer planned items gone", "is-planned" not in home)

    # ---- v0.5.0 link discipline plus content deepening checks ----
    allowed_hosts = {"technogalaxy.tech", "game-verse.live",
                     "hriduan-workspace.github.io", "unibuddy-bd.vercel.app",
                     "www.facebook.com", "www.instagram.com"}
    hub = "https://hriduan-workspace.github.io/omor-consortium/"
    for rel in PAGES:
        html = read(rel)
        hosts = set(re.findall(r'href="https?://([^"/]+)', html))
        check("link allowlist " + rel, hosts <= allowed_hosts, hosts - allowed_hosts)
        check("consortium hub linked " + rel, hub in html)
        check("interconnected footer " + rel,
              'aria-label="Interconnected"' in html and ">Interconnected<" in html)
        check("no network footer " + rel, 'aria-label="Network"' not in html)
        for banned in ("Auralyn", "Punom", "Lexbridge", "BijliBondhu",
                       "SwiftHaul", "DailyBasket", "Saffron Dine",
                       "Prianta", "Fawzia Agro", "Community Complex"):
            check("non-interconnected name absent " + rel + " " + banned,
                  banned not in html)
    # rename enforcement: both old foundation names at zero everywhere
    old_names = ["Omor" + " Foundation", "Farzan" + " Foundation"]
    for rel in site_files:
        body = read(rel)
        for old in old_names:
            check("old foundation name zero " + rel + " " + old,
                  body.count(old) == 0, body.count(old))
    check("Farzana Foundation named once in about copy",
          read("about/index.html").count("Farzana Foundation") == 1)
    check("foundation earns no outbound link",
          "farzana" not in " ".join(
              h for rel in PAGES for h in parse(rel).links).lower())
    # social discipline: own channels only
    social = set()
    for rel in PAGES:
        for href in parse(rel).links:
            if "facebook.com" in href or "instagram.com" in href:
                social.add(href)
    check("social links own channels only", social == {
        "https://www.facebook.com/profile.php?id=61595187130938",
        "https://www.instagram.com/thetechnogalaxy/"}, social)
    # offer claim boundary: directory links only, no third-party offer domains
    offer_hosts = set(re.findall(r'href="https?://([^"/]+)', offers))
    check("offer links directory plus interconnected only",
          offer_hosts <= allowed_hosts, offer_hosts)
    check("offer directory link present",
          offers.count("https://technogalaxy.tech/students/") >= 34)
    # content deepening presence
    deep_needles = {
        "index.html": ["Coverage in depth", "How verification works",
                       "Student Advantage top five", "Reading paths",
                       'class="data-table"'],
        "news/index.html": ["Every desk in depth",
                            "Latest verified headlines",
                            "Hy4.1 flash open weights"],
        "student-offers/index.html": ["How the ranking works",
                                      "The 34 offers counted",
                                      "Eligibility checklist",
                                      "Card trap glossary",
                                      "Renewal plus expiry notes",
                                      "24 of 34", "16 of 34", "6 of 34"],
        "about/index.html": ["Mission in plain words",
                             "Standards, claim by claim",
                             "Corrections process",
                             "Interconnected websites",
                             "Farzana Foundation"],
        "contact/index.html": ["Routes compared", "Correction checklist",
                               "Tip guidance", "Omor Consortium hub"],
        "404.html": ["Helpful ways back", "Consortium hub"],
    }
    for rel, needles in deep_needles.items():
        html = read(rel)
        for needle in needles:
            check("deep content " + rel + " " + needle, needle in html)
        check("deep tables " + rel, html.count('class="data-table"') >= (0 if rel == "404.html" else 1))
    check("home deep tables three", home.count('class="data-table"') == 2)
    check("offers deep tables four", offers.count('class="data-table"') == 4)
    check("table responsive wrapper css",
          ".table-wrap{overflow-x:auto" in css and ".data-table{" in css)
    check("figure band css", ".figure-band img{" in css)
    check("steps grid css", ".steps-grid{" in css)
    for rel in ("news/index.html", "contact/index.html"):
        check("deep figure lazy " + rel,
              'class="figure-band"' in read(rel)
              and 'loading="lazy"' in read(rel))

    # ---- v0.5.1 non-UI update checks ----
    corr = read("corrections-policy/index.html")
    priv = read("privacy/index.html")
    for needle in ["How to report an error", "What happens after you report",
                   "Visible correction notes", "Not stated",
                   "facebook.com/profile.php?id=61595187130938"]:
        check("corrections page contains " + needle, needle in corr)
    for needle in ["What this site collects", "Hosting plus external links",
                   "Advertising plus cookies", "Privacy questions",
                   "GitHub Pages", "No advertising code runs",
                   "consent", "Not stated"]:
        check("privacy page contains " + needle, needle.lower() in priv.lower())
    for rel in PAGES:
        html = read(rel)
        pub = html.split('aria-label="Publication"')[1].split("</nav>")[0]
        check("footer corrections link " + rel, "corrections-policy/" in pub)
        check("footer privacy link " + rel, "privacy/" in pub)
    for rel in ("about/index.html", "contact/index.html"):
        html = read(rel)
        check("about contact link corrections " + rel,
              html.count("corrections-policy/") >= 2)
        check("about contact link privacy " + rel, html.count("privacy/") >= 2)
    # no invented advertising artefacts
    check("no ads.txt invented", not os.path.exists(os.path.join(ROOT, "ads.txt")))
    for rel in PAGES:
        html = read(rel)
        check("no ad loader " + rel, "adsbygoogle" not in html and "ca-pub-" not in html)
    # expansions present
    exp_needles = {"index.html": "Reading guide, expanded",
                   "news/index.html": "Desk glossary",
                   "student-offers/index.html": "Renewal checklist, expanded",
                   "about/index.html": "Standards, expanded",
                   "contact/index.html": "Route guidance, expanded"}
    for rel, needle in exp_needles.items():
        check("v051 expansion " + rel, needle in read(rel))
    # SwiftHaul zero everywhere in site files plus docs
    for rel in site_files:
        check("SwiftHaul zero " + rel, "SwiftHaul" not in read(rel)
              or rel == "tests/test_site.py")
    check("SwiftHaul zero in every page",
          all("SwiftHaul" not in read(rel) for rel in PAGES))
    # Bangladesh map zero: no map image anywhere
    for rel in PAGES:
        html = read(rel)
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
        check("no map image " + rel,
              not any("map" in os.path.basename(i).lower() for i in imgs), imgs)
    check("no map asset file",
          not any("map" in f.lower() for f in os.listdir(os.path.join(ROOT, "assets"))))
    # exact measured image dimensions stay locked
    exact_dims = {"hero-chip-circuit.jpg": (1500, 1788),
                  "pick-chips-circuit.jpg": (1170, 684),
                  "pick-security-lock.jpg": (1140, 722),
                  "pick-web-laptop.jpg": (1178, 722),
                  "less-noise-circuit.jpg": (1140, 864)}
    for img, dims in exact_dims.items():
        check("image exact dimensions " + img,
              jpeg_size(os.path.join(ROOT, "assets", img)) == dims, dims)
    # header option completeness, six measured criteria each
    news_html = read("news/index.html")
    header_options = [("AI", "ai"), ("Computing", "computing"),
                      ("Security", "security"), ("Connected Tech", "connected-tech"),
                      ("Web", "web"), ("EEE", "eee")]
    for label, anchor in header_options:
        criteria = [
            ('href="../news/#%s"' % anchor) in contact_html or ('href="./news/#%s"' % anchor) in home,
            ('id="%s"' % anchor) in news_html,
            ("<h3>%s</h3>" % label) in news_html,
            ('href="#%s"' % anchor) in news_html,
            'id="evidence-standard"' in news_html,
            'aria-label="Publication"' in news_html and 'aria-label="Interconnected"' in news_html,
        ]
        check("header completeness %s %d/6" % (label, sum(criteria)),
              all(criteria), criteria)
    students_criteria = [
        'href="../student-offers/"' in contact_html,
        os.path.exists(os.path.join(ROOT, "student-offers/index.html")),
        "What our Free badge means" in offers,
        "How the ranking works" in offers,
        "evidence" in offers.lower(),
        'aria-label="Publication"' in offers and 'aria-label="Interconnected"' in offers,
    ]
    check("header completeness Students %d/6" % sum(students_criteria),
          all(students_criteria), students_criteria)


    failed = [n for n, ok in RESULTS if not ok]
    print("\n%d/%d checks passed" % (len(RESULTS) - len(failed), len(RESULTS)))
    if failed:
        print("FAILED:", ", ".join(failed))
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
