#!/usr/bin/env python3
"""Tells Bing (and the other IndexNow engines) which noorania.org pages are new or changed.

Run after the site is pushed and live:
  python3 indexnow.py            every URL in docs/sitemap.xml
  python3 indexnow.py URL ...    only these URLs
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build import INDEXNOW_KEY, SITE  # noqa: E402

HOST = SITE.split("://", 1)[1]


def main():
    urls = sys.argv[1:]
    if not urls:
        sitemap = (Path(__file__).parent / "docs" / "sitemap.xml").read_text(encoding="utf-8")
        urls = re.findall(r"<loc>(.*?)</loc>", sitemap)
    body = json.dumps({"host": HOST, "key": INDEXNOW_KEY,
                       "keyLocation": f"{SITE}/{INDEXNOW_KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"{r.status}: sent {len(urls)} URLs")
    except urllib.error.HTTPError as e:
        print(f"{e.code}: {e.read().decode(errors='replace')[:300]}")
        sys.exit(1)


if __name__ == "__main__":
    main()
