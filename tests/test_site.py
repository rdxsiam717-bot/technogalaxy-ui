#!/usr/bin/env python3
"""TechnoGalaxy UI v0.3.4 checks. Stdlib only. Run: python3 tests/test_site.py"""
import json, os, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"index.html": "", "news/index.html": "news/",
         "student-offers/index.html": "student-offers/",
         "about/index.html": "about/", "contact/index.html": "contact/",
         "404.html": "404.html"}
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
                   "Evidence checked", "Sources linked", "In this story",
                   "More perspective", "No Card", "Free Tier",
                   "game-verse.live", "unibuddy-bd.vercel.app",
                   "site update pending approval", "planned structure",
                   "Premium Technology Publication"]:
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
    names = re.findall(r'<p class="offer-rank">Rank \d+ of 34</p><h3>(.*?)</h3>', offers)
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
    for route in ["", "news/", "student-offers/", "about/", "contact/"]:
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
    check("hero natural height no cap", ".hero{display:grid" in css and "max-height:none" in css and "max-height:580px" not in css)
    check("hero artwork fade mask", ".hero-art::before" in css and "linear-gradient(90deg" in css)
    check("duo panels balanced stretch", ".duo-grid{display:grid" in css and "align-items:stretch" in css)
    check("segmented filter distinct", ".segmented" in css and 'chip-row segmented' in home)
    check("footer network columns", "network-links" in css and 'class="net-name"' in home)
    check("dark surface separation tokens", "--surface:#132f22" in tok_all and "--border:#3d7057" in tok_all)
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
    check("offers last card spans row", ".offers-grid .offer-card:last-child" in css)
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
    check("hero checklist not in fixed-height container", "max-height:none" in hero_css and "overflow:visible" in hero_css and "height:" not in hero_css.replace("min-height:0","").replace("max-height:none",""))
    check("hero proof measure widened", ".hero .proof-lines" in css and "max-width:54ch" in css)
    def dark_token(name):
        dark = tok_all.split('[data-theme="dark"]')[1]
        return re.search(re.escape(name) + r":(#[0-9a-f]{6})", dark).group(1)
    steps = [luminance(dark_token(n)) for n in ("--bg", "--panel", "--surface", "--surface-2")]
    check("dark surface steps rise bg panel surface surface-2", steps == sorted(steps) and steps[1] > steps[0] * 2 and steps[2] > steps[1] * 1.5 and steps[3] > steps[2] * 1.4, steps)
    check("dark border clearer than surface", luminance(dark_token("--border")) > luminance(dark_token("--surface")) * 1.8)
    check("horizontal scroll guard", "overflow-x:clip" in css)
    check("subnav consistent gap rhythm", ".subnav .chip-row{flex:0 1 auto;justify-content:flex-start;gap:8px}" in css)
    check("footer network nowrap rows desktop", ".network-links .net-name{white-space:nowrap}" in css and "grid-template-columns:minmax(0,172px)" in css)
    check("footer columns rebalanced", "grid-template-columns:minmax(0,1.05fr) minmax(0,.62fr) minmax(0,1.45fr)" in css)
    check("promise artwork saturated", "saturate(1.3)" in css and "opacity:.92" in css)
    check("rank 34 two-column inner layout", 'offer-card offer-final' in offers and ".offer-final{display:grid" in css)
    check("free panel tops aligned", ".free-panel{display:grid" in css and "align-items:start" in css.split(".free-panel{display:grid")[1].split("}")[0])
    for rel in ("about/index.html", "contact/index.html"):
        check("two-column panels " + rel, read(rel).count('class="two-col') >= 1)
    check("contact side content steps", 'class="steps"' in contact_html and "What happens next" in contact_html)
    check("evidence cards carry foot badges", news.count("card-badge") == 4)
    check("hero panel distributes content", "align-content:space-evenly" in css)
    check("no fixed section heights", "max-height:580px" not in css and "height:540px" not in css)

    # ---- v0.3.2 final polish checks ----
    check("about ownership columns balanced class", 'class="two-col ownership-cols"' in read("about/index.html"))
    check("ownership network copy in left column", read("about/index.html").index("Network neighbours today") < read("about/index.html").index("Mizan holds two percent"))
    check("ownership badges pin column bottom", "ownership-badges" in read("about/index.html") and ".ownership-cols>div{justify-content:space-between" in css)
    check("inner hero intro centres vertically", ".page-hero>div:first-child{display:flex;flex-direction:column;justify-content:center" in css)
    check("panel closing lines tight", ".panel-close{margin:16px 0 0}" in css and ".card-panel>p:last-child{margin-bottom:0}" in css)
    check("evidence cards distribute rows", "#evidence-standard .card{justify-content:space-between}" in css)
    check("free panel columns stretch plus distribute", ".free-panel{align-items:stretch}" in css and ".free-badges{margin:auto 0 0" in css)
    check("offer cards distribute rows", ".offers-grid .offer-card{justify-content:space-between}" in css)
    check("rank 34 columns share bottom baseline", ".offer-final{align-items:stretch}" in css and ".offer-final-badges{margin:auto 0 0" in css and "Closed programme" in offers)
    check("newsletter actions inside left column", 'class="hero-actions newsletter-actions"' in contact_html and ".newsletter-actions{margin:auto 0 0" in css)
    check("tool cards fill rows tags at bottom", ".tool-card{display:flex;flex-direction:column;justify-content:space-between" in css and "grid-auto-rows:1fr" in css)
    check("tool limits stated honestly", "Idle clusters pause after thirty days" in home and "Commercial use stays outside the hobby tier" in home)
    check("light promise soft panel overlay", '[data-theme="light"] .promise-copy{background:linear-gradient' in css and "backdrop-filter:blur(3px)" in css)
    check("promise artwork still visible rule kept", "saturate(1.3)" in css and "opacity:.92" in css)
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
    check("footer names wrap under tablet",
          "@media (max-width:768px)" in css
          and ".network-links .net-name{white-space:normal}" in css
          and ".network-links .muted{white-space:normal}" in css)
    check("footer stacks full width mobile",
          ".footer-grid{grid-template-columns:minmax(0,1fr);gap:24px}" in css)
    check("footer network spans tablet row no blank column",
          ".footer-grid>*:nth-child(3){grid-column:1/-1}" in css)
    check("footer columns shrink safely", ".footer-grid>*{min-width:0}" in css)
    min_widths = [int(x) for x in re.findall(r"(?<!\()min-width:(\d+)px", css)]
    check("no min-width above 320px", all(x <= 320 for x in min_widths), min_widths)
    minmax_floors = [int(x) for x in re.findall(r"minmax\((\d+)px", css)]
    check("no grid minmax floor above 320px", all(x <= 320 for x in minmax_floors), minmax_floors)
    check("page hero side panel floor removed", "minmax(340px" not in css and "minmax(0,440px)" in css)
    check("search pill shrinks full row mobile",
          ".search-pill{flex:1 1 100%;order:6}" in css and ".search-pill{min-width:0}" in css)
    check("nav wraps own row mobile", ".main-nav{order:5;flex:1 1 100%;flex-wrap:wrap" in css)
    check("live line wraps mobile", ".live-line{white-space:normal;flex-wrap:wrap" in css)
    check("brand tag spacing shrinks mobile", ".brand-tag{letter-spacing:.16em}" in css)
    check("controls wrap safeguards", ".btn,.chip,.badge,.mini-chip{max-width:100%;white-space:normal" in css)
    check("long words wrap safeguard", "overflow-wrap:break-word" in css)
    check("footer links wrap anywhere", ".footer-links a{overflow-wrap:anywhere}" in css)
    check("dark promise copy panel mobile", '[data-theme="dark"] .promise-copy{background:linear-gradient' in css)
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


    failed = [n for n, ok in RESULTS if not ok]
    print("\n%d/%d checks passed" % (len(RESULTS) - len(failed), len(RESULTS)))
    if failed:
        print("FAILED:", ", ".join(failed))
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
