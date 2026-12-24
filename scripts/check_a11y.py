#!/usr/bin/env python3
"""Accessibility scan: runs axe on each built page at 1440 and 390 wide and fails on any violation.

Serves dist/ itself, so build first (python3 build.py).
Needs: pip install playwright axe-playwright-python && playwright install chromium
(or set CHROMIUM_PATH to a Chromium binary).
"""
import functools
import http.server
import os
import sys
import threading
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

DIST = Path(__file__).resolve().parent.parent / "dist"
PAGES = ["/", "/work/", "/play/", "/reference/", "/style/", "/work/vizchitra-editorial/"]
WIDTHS = [(1440, 900), (390, 844)]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    handler = functools.partial(Quiet, directory=str(DIST))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    found = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
        for width, height in WIDTHS:
            for path in PAGES:
                page = browser.new_page(viewport={"width": width, "height": height})
                # nothing from other sites: the run stays local and quick
                page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
                page.goto(base + path, wait_until="load")
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(500)  # let transitions settle: axe misjudges a half-faded element
                for v in Axe().run(page).response["violations"]:
                    found.append(f"{path} at {width}: {v['id']} ({len(v['nodes'])}): {v['nodes'][0]['target'][0]}")
                page.close()
        browser.close()
    server.shutdown()
    if found:
        print("\n".join(found), file=sys.stderr)
        sys.exit(1)
    print(f"axe: no violations on {len(PAGES)} pages at {' and '.join(str(w) for w, _ in WIDTHS)}")


if __name__ == "__main__":
    main()
