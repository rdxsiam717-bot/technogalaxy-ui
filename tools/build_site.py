#!/usr/bin/env python3
"""Regenerate every public URL from the single central configuration.

Reads site.config.json (baseUrl) and rewrites, in place:
  - canonical link, og:url and og:image in every page head
  - url and logo values inside JSON-LD structured data
  - sitemap.xml and robots.txt
  - assets/site-config.js (runtime mirror of the config)

Internal links stay clean and relative, so nothing else changes.
Usage: python3 tools/build_site.py [--root PATH]
"""
import argparse
import json
import os
import re
import sys

PAGES = {
    "index.html": "",
    "news/index.html": "news/",
    "student-offers/index.html": "student-offers/",
    "about/index.html": "about/",
    "contact/index.html": "contact/",
    "corrections-policy/index.html": "corrections-policy/",
    "privacy/index.html": "privacy/",
    "404.html": "404.html",
}
ROUTES = ["", "news/", "student-offers/", "about/", "contact/",
          "corrections-policy/", "privacy/"]
SUFFIXES = ["news/", "student-offers/", "about/", "contact/",
            "corrections-policy/", "privacy/", "404.html",
            "assets/technogalaxy-logo.svg"]


def load_config(root):
    with open(os.path.join(root, "site.config.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)
    base = cfg["baseUrl"].strip()
    if not base.endswith("/"):
        base += "/"
    cfg["baseUrl"] = base
    return cfg


def fix_ld(value, base):
    if isinstance(value, dict):
        return {k: (rewrite_url(v, base) if k in ("url", "logo", "@id")
                    and isinstance(v, str) else fix_ld(v, base))
                for k, v in value.items()}
    if isinstance(value, list):
        return [fix_ld(v, base) for v in value]
    return value


def rewrite_url(url, base):
    for suffix in SUFFIXES:
        if url.endswith(suffix):
            return base + suffix
    return base


def build(root):
    cfg = load_config(root)
    base = cfg["baseUrl"]
    changed = []
    for rel, route in PAGES.items():
        path = os.path.join(root, rel)
        with open(path, encoding="utf-8") as fh:
            html = fh.read()
        original = html
        html = re.sub(r'(<link rel="canonical" href=")[^"]*(")',
                      r"\g<1>" + base + route + r"\g<2>", html)
        html = re.sub(r'(<meta property="og:url" content=")[^"]*(")',
                      r"\g<1>" + base + route + r"\g<2>", html)
        html = re.sub(r'(<meta property="og:image" content=")[^"]*(")',
                      r"\g<1>" + base + "assets/technogalaxy-logo.svg" + r"\g<2>", html)

        def fix_block(match):
            data = json.loads(match.group(1))
            data = fix_ld(data, base)
            return ('<script type="application/ld+json">'
                    + json.dumps(data) + "</script>")

        html = re.sub(r'<script type="application/ld\+json">(.*?)</script>',
                      fix_block, html, flags=re.S)
        if html != original:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(html)
            changed.append(rel)
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join("  <url><loc>%s%s</loc></url>\n" % (base, r) for r in ROUTES)
               + "</urlset>\n")
    robots = "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % base
    site_config_js = ("window.TG_SITE_CONFIG = "
                      + json.dumps({"siteName": cfg.get("siteName", "TechnoGalaxy"),
                                    "baseUrl": base}) + ";\n")
    for rel, text in (("sitemap.xml", sitemap), ("robots.txt", robots),
                      ("assets/site-config.js", site_config_js)):
        path = os.path.join(root, rel)
        old = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                old = fh.read()
        if old != text:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            changed.append(rel)
    return base, changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    args = parser.parse_args()
    base, changed = build(args.root)
    print("baseUrl:", base)
    print("updated:", ", ".join(changed) if changed else "nothing (already consistent)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
