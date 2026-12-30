"""Puts the answers of Google Play (tools/look_up_apps.py) into the catalog. Usage: python tools/merge_apps.py apps.json

Name, developer and category are the words of the store page, and the entry links to it. Nothing else is claimed about an app.
The entries describe apps that people install themselves, so none is selected in advance.
"""
import json
import re
import sys
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "src/molt/data/catalog.json"
ACTION = {"SOCIAL": ("bg_restrict", "C"), "SHOPPING": ("mute", "V"), "NEWS_AND_MAGAZINES": ("mute", "V")}


def words(category):
    game = category.startswith("GAME_")
    text = category.replace("GAME_", "").replace("_AND_", " and ").replace("_", " ").lower()
    return "a game (%s)" % text if game else text


catalog = json.loads(FILE.read_text(encoding="utf-8"))
have = {e["match"].lower() for e in catalog["entries"]} | {c["package"].lower() for c in catalog["core"]}
added = 0
for package, x in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["found"].items():
    if package.lower() in have:
        continue
    action, group = ACTION.get(x["category"], ("disable", "V"))
    name = re.split(r" [-\u2013\u2014|] |: ", x["name"])[0].strip()
    e = {"match": package, "name": name, "zh": "", "group": group, "action": action, "level": 0, "risk": "use", "tier": "free",
         "does": "App by %s. Google Play lists it as %s." % (x["by"].rstrip("."), words(x["category"])),
         "lose": {"bg_restrict": "Its messages can be late.", "mute": "Its notifications."}.get(action, "This app."), "evidence": "described", "source": x["page"]}
    if x["category"] == "FINANCE":
        e.update(tier="careful", why="You may need it to pay or to confirm a payment.")
    if re.search(r"keyboard", x["name"] + x["about"], re.I):
        e.update(tier="careful", why="Turn on another keyboard first, and test it on the lock screen.")
    catalog["entries"].append(e)
    added += 1
FILE.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("%d added, %d entries" % (added, len(catalog["entries"])))
