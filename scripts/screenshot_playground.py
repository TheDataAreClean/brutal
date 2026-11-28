#!/usr/bin/env python3
"""Refresh playground card thumbnails: screenshot each site in content/play/playground.md.

Each card line is `[name](url) | image.webp | description | year`. The page at `url` is
captured at the card's 16:10 ratio and written to assets/playground/<image.webp>.

A site is skipped (its current thumbnail kept) when its RSS/Atom feed shows no new
item in the last STALE_DAYS days. Sites without a findable feed are always retaken.

Usage: python3 scripts/screenshot_playground.py [playground.md] [--only image.webp]
Needs: pip install playwright pillow && playwright install chromium (or set CHROMIUM_PATH)
"""

import io
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urljoin

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets/playground'
VIEWPORT = {'width': 1146, 'height': 716}  # 16:10, matches the card image ratio
STALE_DAYS = 30
FEED_PATHS = ('feed.xml', 'rss.xml', 'index.xml', 'feed', 'rss')
FEED_LINK_RE = re.compile(r'<link[^>]+type=["\']application/(?:rss|atom)\+xml["\'][^>]*>', re.I)
HREF_RE = re.compile(r'href=["\']([^"\']+)["\']', re.I)
CARD_RE = re.compile(r'\((https?://[^)\s]+)\)\s*\|\s*(\S+\.webp)\s*\|')


def cards(md_path):
    return CARD_RE.findall(Path(md_path).read_text())


def _fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'playground-screenshots'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def _parse_date(text):
    text = (text or '').strip()
    try:
        d = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(text.replace('Z', '+00:00'))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def latest_item_date(feed_xml):
    """Newest date on an <item> (RSS) or <entry> (Atom) in a feed, or None.

    Channel-level dates (lastBuildDate, feed <updated>) are ignored: they change on
    every site rebuild even when nothing new was posted.
    """
    root = ET.fromstring(feed_xml)
    dates = []
    for item in root.iter():
        if item.tag.rsplit('}', 1)[-1] not in ('item', 'entry'):
            continue
        for el in item:
            if el.tag.rsplit('}', 1)[-1] in ('pubDate', 'published', 'updated', 'date') and el.text:
                d = _parse_date(el.text)
                if d:
                    dates.append(d)
    return max(dates) if dates else None


def site_latest_post(url, html):
    """Date of the newest feed item for a site, or None when no feed is found."""
    candidates = []
    for tag in FEED_LINK_RE.findall(html):
        m = HREF_RE.search(tag)
        if m:
            candidates.append(urljoin(url, m.group(1)))
    candidates += [urljoin(url, path) for path in FEED_PATHS]
    for feed_url in candidates:
        try:
            date = latest_item_date(_fetch(feed_url))
        except Exception:
            continue
        if date:
            return date
    return None


def main(argv):
    md = ROOT / 'content/play/playground.md'
    only = None
    args = iter(argv)
    for a in args:
        if a == '--only':
            only = next(args)
        else:
            md = Path(a)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None)
        page = browser.new_page(viewport=VIEWPORT, device_scale_factor=1)
        for url, img in cards(md):
            if only and img != only:
                continue
            try:
                page.goto(url, wait_until='networkidle', timeout=45000)
            except Exception:
                page.goto(url, wait_until='load', timeout=45000)
            page.wait_for_timeout(2000)
            latest = site_latest_post(url, page.content())
            cutoff = datetime.now(timezone.utc) - timedelta(days=STALE_DAYS)
            if latest and latest < cutoff and (ASSETS / img).exists():
                print(f'{img}: skipped, last feed item {latest.date()}')
                continue
            png = page.screenshot()
            Image.open(io.BytesIO(png)).convert('RGB').save(
                ASSETS / img, 'WEBP', quality=85, method=6)
            print(f'{img}: {url}')
        browser.close()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
