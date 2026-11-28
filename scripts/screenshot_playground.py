#!/usr/bin/env python3
"""Refresh playground card thumbnails: screenshot each site in content/play/playground.md.

Each card line is `[name](url) | image.webp | description | year`. The page at `url` is
captured at the card's 16:10 ratio and written to assets/playground/<image.webp>.

Usage: python3 scripts/screenshot_playground.py [playground.md] [--only image.webp]
Needs: pip install playwright pillow && playwright install chromium (or set CHROMIUM_PATH)
"""

import io
import os
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets/playground'
VIEWPORT = {'width': 1146, 'height': 716}  # 16:10, matches the card image ratio
CARD_RE = re.compile(r'\((https?://[^)\s]+)\)\s*\|\s*(\S+\.webp)\s*\|')


def cards(md_path):
    return CARD_RE.findall(Path(md_path).read_text())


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
            png = page.screenshot()
            Image.open(io.BytesIO(png)).convert('RGB').save(
                ASSETS / img, 'WEBP', quality=85, method=6)
            print(f'{img}: {url}')
        browser.close()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
