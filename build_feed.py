#!/usr/bin/env python3
"""Build an RSS feed of Racing Post news with real article titles.

Source: the public Google News sitemap listed in racingpost.com/robots.txt.
One HTTP request per run, so the site is not overloaded.
"""
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

SITEMAP = "https://www.racingpost.com/sitemaps/news-sitemap.xml"
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/feed.xml"
NS = {
    "s": "http://www.sitemaps.org/schemas/sitemap/0.9",
    "news": "http://www.google.com/schemas/sitemap-news/0.9",
    "image": "http://www.google.com/schemas/sitemap-image/1.1",
}


def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept": "application/xml,text/xml;q=0.9,*/*;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def parse_date(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return datetime.now(timezone.utc)


def section(url):
    # e.g. https://www.racingpost.com/news/people/trainers/... -> "news / people"
    parts = url.split("racingpost.com/")[-1].split("/")
    return " / ".join(p for p in parts[:2] if p)


# Only horse racing; no other sports, bookmaker offers or generic tip lists.
ALLOW_PREFIXES = (
    "news/",
    "bloodstock/",
    "horse-racing-tips/premium-tips/",
    "horse-racing-tips/free-tips/",
    "horse-racing-tips/play-of-the-day/",
)
BLOCK_PREFIXES = (
    "news/betting-offers/",
    "news/industry/betting-industry/",
)
BLOCK_TITLE_WORDS = (
    "free bet", "betting offer", "bookmaker promotion", "sign-up offer",
    "bet builder", "football", "premier league",
)


def wanted(link, title):
    path = link.split("racingpost.com/", 1)[-1]
    if not path.startswith(ALLOW_PREFIXES) or path.startswith(BLOCK_PREFIXES):
        return False
    t = title.lower()
    return not any(w in t for w in BLOCK_TITLE_WORDS)


def main():
    root = ET.fromstring(fetch(SITEMAP))
    items = []
    for u in root.findall("s:url", NS):
        link = (u.findtext("s:loc", "", NS) or "").strip()
        title = (u.findtext("news:news/news:title", "", NS) or "").strip()
        date = u.findtext("news:news/news:publication_date", "", NS) or ""
        img = (u.findtext("image:image/image:loc", "", NS) or "").strip()
        if not link or not wanted(link, title):
            continue
        items.append((parse_date(date), title or link, link, img))

    if not items:
        sys.exit("No items found in sitemap - not overwriting feed.")

    items.sort(key=lambda x: x[0], reverse=True)
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">',
        "<channel>",
        "<title>Racing Post News</title>",
        "<link>https://www.racingpost.com/news/</link>",
        "<description>Racing Post news with real headlines</description>",
        "<language>en</language>",
        "<ttl>30</ttl>",
    ]
    for dt, title, link, img in items:
        desc = f'<p><a href="{escape(link)}">{escape(title)}</a></p>'
        if img:
            desc = f'<p><img src="{escape(img)}" /></p>' + desc
        out += [
            "<item>",
            f"<title>{escape(title)}</title>",
            f"<link>{escape(link)}</link>",
            f'<guid isPermaLink="true">{escape(link)}</guid>',
            f"<pubDate>{format_datetime(dt)}</pubDate>",
            f"<category>{escape(section(link))}</category>",
            f"<description>{escape(desc)}</description>",
        ]
        if img:
            out.append(f'<media:content url="{escape(img)}" medium="image" />')
        out.append("</item>")
    out += ["</channel>", "</rss>", ""]

    import os
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Wrote {len(items)} items to {OUT}")


if __name__ == "__main__":
    main()
