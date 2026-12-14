#!/usr/bin/env python3
"""Add EN/RU alternates (hreflang) and missing lastmod dates to public/sitemap.xml.

  python3 tools/sitemap_fix.py

Safe to run again after new URLs were appended to the sitemap.
"""
import datetime
import os
import re

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "sitemap.xml")
SITE = "https://hrme.ae/"


def main():
    s = open(PATH, encoding="utf-8").read()
    today = datetime.date.today().isoformat()
    entries = re.findall(r"<url>(.*?)</url>", s, re.S)
    rows = []
    for e in entries:
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", e).group(1)
        lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", e)
        rows.append((loc, lm.group(1) if lm else today))
    locs = {loc for loc, _ in rows}
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for loc, lm in rows:
        path = loc[len(SITE):]
        en = SITE + (path[3:] if path.startswith("ru/") else path)
        ru = SITE + "ru/" + en[len(SITE):]
        alt = ""
        if en in locs and ru in locs:
            alt = ('<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
                   '<xhtml:link rel="alternate" hreflang="ru" href="%s"/>'
                   '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (en, ru, en))
        out.append("  <url><loc>%s</loc><lastmod>%s</lastmod>%s</url>" % (loc, lm, alt))
    out.append("</urlset>")
    open(PATH, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("%d urls" % len(rows))


if __name__ == "__main__":
    main()
