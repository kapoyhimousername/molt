"""The manual inside both apps. The one source is docs/guide.md, and data/guide.md is an exact copy that ships with Molt.

tools/make_manual.py writes the copy and the PDF, and tests/test_help.py stops a commit where they differ. So the
manual in the apps, on GitHub and on paper always say the same.
"""
from __future__ import annotations

import os
import re

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "guide.md")
PARTS = {"Both apps": "all", "Windows and Linux": "pc", "Android app": "phone", "Test a version": "test"}
# Which chapter the question mark of a page opens. "extras" exists only in the Android app.
PAGES = {"home": "the-first-start", "device": "remove-bloat", "apps": "remove-bloat", "review": "what-each-action-does", "tweaks": "tweaks", "get": "get-apps", "extras": "extras", "repair": "after-a-system-update", "undo": "undo-a-change",
         "setup": {"pc": "set-up-a-device", "phone": "set-up-the-android-app"}, "log": "when-something-goes-wrong"}


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def plain(text):
    """Markdown inside a line: **name** becomes *name*, the sign that both apps use for a name on the screen."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "*").replace("`", "")


def sentences(text):
    """Each sentence starts on its own line in the apps. A full stop inside a name such as "adb.log" is no end."""
    return [x for x in re.split(r"(?<=[.?!])\s+(?=[A-Z\"*])", plain(text)) if x]


def blocks(lines):
    """Paragraphs, numbered steps, points and tables of a chapter."""
    out = []
    for raw in lines:
        line = raw.strip()
        if not line:
            out.append(None)
            continue
        step, point = re.match(r"\d+\. (.*)", line), re.match(r"- (.*)", line)
        if line.startswith("|"):
            cells = [plain(c.strip()) for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            if out and out[-1] and out[-1]["kind"] == "table":
                out[-1]["rows"].append(cells)
            else:
                out.append({"kind": "table", "head": cells, "rows": []})
        elif step or point:
            kind = "steps" if step else "points"
            text = sentences((step or point).group(1))
            if out and out[-1] and out[-1]["kind"] == kind:
                out[-1]["items"].append(text)
            else:
                out.append({"kind": kind, "items": [text]})
        else:
            out.append({"kind": "text", "lines": sentences(line)})
    return [b for b in out if b]


def load(where="pc", path=FILE):
    """The chapters for one app: "pc" or "phone". {"chapters": [{id, title, part, blocks, words}], "pages": {page: id}}"""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    chapters = []
    for section in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = section.partition("\n")
        part = PARTS[head.strip()]
        if part not in ("all", "test", where):
            continue
        for chapter in re.split(r"^### ", body, flags=re.M)[1:]:
            title, _, content = chapter.partition("\n")
            chapters.append({"id": slug(title), "title": title.strip(), "part": part, "blocks": blocks(content.split("\n")), "words": plain(title + " " + content).lower()})
    return {"chapters": chapters, "pages": {p: (i[where] if isinstance(i, dict) else i) for p, i in PAGES.items()}}
