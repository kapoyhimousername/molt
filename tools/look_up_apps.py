"""Looks up apps on Google Play and writes what the store page says: name, category, developer. Runs on the build server.

    python tools/look_up_apps.py NAMES.txt OUT.json

An app without a page is listed as missing. Nothing is filled in from memory, so every entry that comes from OUT.json has a page that was opened.
"""
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request

PAGE = "https://play.google.com/store/apps/details?id=%s&hl=en&gl=US"
found, missing = {}, {}
with open(sys.argv[1], encoding="utf-8") as f:
    names = [x.strip() for x in f if x.strip() and not x.startswith("#")]
for name in names:
    try:
        with urllib.request.urlopen(urllib.request.Request(PAGE % name, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}), timeout=60) as r:
            text = r.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as e:
        missing[name] = str(e)
        continue
    m = re.search(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S)
    try:
        d = json.loads(html.unescape(m.group(1))) if m else {}
    except ValueError:
        d = {}
    if d.get("name"):
        found[name] = {"name": d["name"], "category": d.get("applicationCategory", ""), "by": (d.get("author") or {}).get("name", ""), "about": (d.get("description") or "")[:300], "page": "https://play.google.com/store/apps/details?id=" + name}
    else:
        missing[name] = "the page has no data about an app"
    time.sleep(0.4)
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump({"found": found, "missing": missing}, f, indent=1, ensure_ascii=False)
print(len(found), "found,", len(missing), "missing")
