"""Builds a plan from a snapshot without an LLM and without a network.

Sources, in this order: the user's catalog, the shipped catalog, name patterns of lock-screen feeds, the UAD-ng rating.
Protection rules win over all of them. A package that no source covers is reported as unknown and never offered.
A device that nobody has researched works the same way: it gets fewer suggestions.
"""
from __future__ import annotations

import base64
import html
import json
import os
import re

SCHEMA = "molt-catalog/1"
LEVELS = {"none": 0, "minimal": 1, "recommended": 2}
ACTIONS = ("uninstall", "disable", "suspend", "mute", "restrict_overlay", "bg_restrict")
GROUPS = ("A1", "A2", "A3", "A4", "R", "V", "E", "C")
RISKS = ("safe", "use", "data")
EVIDENCE = {"proven-cn": "proven on a Chinese ROM", "proven-global": "proven on other ROMs", "unverified": "not verified", "rating": "rating of UAD-ng, not tested on this ROM", "pattern": "found by its name"}
AD_TEXT = re.compile(r"\b(ads?|adverts?|advertis\w+|adware|sponsored|promotional|promotions?)\b", re.I)
SECTION_CODES = {"remove": "Remove", "restrict": "Restrict", "settings": "Settings", "optimize": "Optimize"}


class PlannerError(Exception):
    """An expected, user-facing error."""


# ---------------------------------------------------------------- catalog

def check_catalog(data):
    """Problems of a catalog file, as a list of texts. Used for the shipped file and for every import."""
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        return ["schema must be %r" % SCHEMA]
    problems, seen = [], set()
    if not isinstance(data.get("entries"), list):
        return ["entries must be a list"]
    for i, e in enumerate(data["entries"]):
        tag = "entry %d" % (i + 1)
        if not isinstance(e, dict):
            problems.append(tag + ": must be an object")
            continue
        tag += " (%s)" % e.get("match")
        if not re.match(r"^[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+(\.\*)?$", str(e.get("match", ""))):
            problems.append(tag + ": match must be a package name, or end with .*")
        if e.get("match") in seen:
            problems.append(tag + ": listed twice")
        seen.add(e.get("match"))
        for key, allowed in (("group", GROUPS), ("action", ACTIONS), ("risk", RISKS), ("evidence", tuple(EVIDENCE)), ("level", (0, 1, 2))):
            if e.get(key) not in allowed:
                problems.append("%s: %s must be one of %s" % (tag, key, ", ".join(map(str, allowed))))
        for key in ("name", "does", "lose", "source"):
            if not isinstance(e.get(key), str) or not e[key].strip():
                problems.append("%s: %s is missing" % (tag, key))
        if e.get("group") == "E" and e.get("action") not in ("disable", "suspend", "bg_restrict"):
            problems.append(tag + ": group E can only be disabled, suspended or restricted")
        if (e.get("action") == "restrict_overlay") != (e.get("group") == "A3"):
            problems.append(tag + ": restrict_overlay and group A3 belong together")
        if e.get("level") and (e.get("risk") != "safe" or e.get("evidence") == "unverified" or e.get("group") in ("V", "E", "C")):
            problems.append(tag + ": only a safe and verified entry can be selected in advance")
    return problems


class Catalog:
    def __init__(self, shipped, user=None):
        self.data = shipped
        self.exact, self.prefix = {}, []
        for origin, source in (("shipped", shipped), ("user", user or {})):
            for e in source.get("entries", []):
                e = dict(e, origin=origin)
                if e["match"].endswith(".*"):
                    self.prefix = [x for x in self.prefix if x["match"] != e["match"]] + [e]
                else:
                    self.exact[e["match"].lower()] = e

    def find(self, pkg):
        p = pkg.lower()
        if p in self.exact:
            return self.exact[p]
        hits = [e for e in self.prefix if p.startswith(e["match"][:-1].lower())]
        return max(hits, key=lambda e: len(e["match"])) if hits else None

    def is_feed(self, pkg):
        p = pkg.lower()
        if p in self.data["feed_exceptions"]:
            return False
        return p.startswith(tuple(self.data["feed_prefixes"])) or any(w in part for part in p.split(".") for w in self.data["feed_name_parts"])

    def is_yours(self, pkg):
        p = pkg.lower()
        for y in self.data["yours"]:
            if p == y or (y.endswith(".*") and p.startswith(y[:-1])):
                return True
        return any(part in self.data["yours_name_parts"] for part in re.split(r"[._]", p))

    def has_overlay_word(self, pkg):
        return any(part in self.data["overlay_name_parts"] for part in re.split(r"[._]", pkg.lower()))


# ---------------------------------------------------------------- candidates

def brand_of(summary):
    text = ("%s %s" % (summary.get("brand", ""), summary.get("skin", ""))).lower()
    for brand, words in (("vivo", ("vivo", "iqoo", "origin", "funtouch")), ("oplus", ("oppo", "oneplus", "realme", "coloros", "oxygen")),
                         ("xiaomi", ("xiaomi", "redmi", "poco")), ("samsung", ("samsung",))):
        if any(w in text for w in words):
            return brand
    return "any"


def expected_refusal(sdk, brand, action, pkg, system):
    """What this ROM is expected to refuse, or an empty text. A guess from reports, for the dry run and the review page."""
    if action == "uninstall" and system and sdk >= 37:
        return "Android 17 refuses to uninstall system apps through pm"
    if action in ("disable", "suspend") and system and brand == "vivo" and sdk >= 37 and re.match(r"com\.(vivo|bbk|iqoo)\.", pkg):
        return "OriginOS 7 is reported to refuse this for its own apps"
    if action in ("mute", "bg_restrict", "restrict_overlay") and brand == "oplus" and sdk >= 36:
        return "ColorOS may refuse app-op changes while permission monitoring is on"
    return ""


def short_name(pkg):
    words = [w for w in re.split(r"[._]", pkg) if w.lower() not in ("com", "org", "net", "android", "app", "apps", "google")]
    return " ".join(words[-2:]).capitalize() or pkg


def first_sentence(text, limit=160):
    text = re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", text or "")).strip()
    m = re.match(r"^(.{12,%d}?[.!])(\s|$)" % limit, text)
    return m.group(1) if m else (text[:limit].rsplit(" ", 1)[0] + "..." if len(text) > limit else text)


def candidates(rows, summary, catalog, overlay_allowed=(), busy=(), desired=None):
    """Return {"items": [...], "unknown": [...], "protected": [...], "already_off": [...]} for a snapshot."""
    brand, sdk = brand_of(summary), int(summary.get("sdk") or 0)
    declined = {p for p, d in ((desired or {}).get("refused") or {}).items() if d.get("status") == "restored_by_user"}
    items, unknown, protected, off = [], [], [], []
    for r in rows:
        pkg = r["package"]
        if r["state"] == "removed_for_user0":
            continue
        entry, rating = catalog.find(pkg), r.get("uad_removal", "")
        if r.get("local_protect"):
            if entry or rating in ("Recommended", "Advanced"):
                protected.append({"package": pkg, "why": r["local_protect"]})
            continue
        if rating == "Unsafe" and not (entry and entry["origin"] == "user"):
            protected.append({"package": pkg, "why": "rated Unsafe by UAD-ng"})
            continue
        if r["state"] == "disabled":
            if entry or rating:
                off.append(pkg)
            continue
        downloaded = r.get("downloaded_type") == "yes"
        preload = any(x in r.get("path", "") for x in catalog.data["preload_paths"])
        description = first_sentence(r.get("uad_description", ""))
        it = {"package": pkg, "downloaded": downloaded, "source": "UAD-ng", "evidence": "rating", "does": description or "No description.", "level": 0}
        if entry:
            it.update({k: entry[k] for k in ("name", "group", "action", "level", "risk", "does", "lose", "evidence", "source")})
        elif catalog.is_feed(pkg):
            it.update(name=short_name(pkg), group="A1", action="disable", level=1 if not downloaded else 0, risk="safe", evidence="pattern", source="name pattern",
                      does=description or "Shows stories, news or ads on the lock screen.", lose="The feed. A normal wallpaper stays.")
        elif catalog.is_yours(pkg):
            if not rating:
                continue
            it.update(name=short_name(pkg), group="Y", action="uninstall" if downloaded else "disable", risk="use", lose="This app. It is an app that many people use.")
        elif rating in ("Recommended", "Advanced", "Expert"):
            ad = rating != "Expert" and bool(AD_TEXT.search(r.get("uad_description", "")))
            group = "A2" if ad else {"Recommended": "R", "Advanced": "V", "Expert": "E"}[rating]
            it.update(name=short_name(pkg), group=group, action="disable", risk="safe" if rating == "Recommended" else "use",
                      level=2 if rating == "Recommended" else 0, lose="Nothing known." if rating == "Recommended" else "This feature.")
        elif pkg in overlay_allowed and catalog.has_overlay_word(pkg):
            it.update(name=short_name(pkg), group="A3", action="restrict_overlay", risk="use", evidence="pattern", source="name pattern",
                      does="May show windows over other apps.", lose="Its floating windows.")
        elif downloaded and pkg in busy:
            it.update(name=short_name(pkg), group="C", action="bg_restrict", risk="use", evidence="pattern", source="CPU measurement",
                      does="It was busy in the background during the snapshot.", lose="Its notifications can be late.")
        else:
            unknown.append({"package": pkg, "downloaded": downloaded, "path": r.get("path", "")})
            continue
        if downloaded and it["action"] in ("disable", "uninstall"):
            # Uninstalling a downloaded app deletes it with its data, so it is never selected in advance.
            it["action"] = "disable" if it["group"] == "E" else "uninstall"
            it["risk"], it["level"] = "data", 0
            it["lose"] = "The app and its data. Only an app store brings it back."
            it["note"] = "preinstalled partner app" if preload else "possibly installed by you"
        elif it["action"] == "uninstall" and not downloaded and sdk >= 37:
            it["action"] = "disable"
        if pkg in declined:
            it["level"], it["note"] = 0, "you restored it before"
        it["refuse"] = expected_refusal(sdk, brand, it["action"], pkg, not downloaded)
        items.append(it)
    order = {g: i for i, g in enumerate(("A1", "A2", "A3", "A4", "R", "V", "E", "Y", "C"))}
    items.sort(key=lambda x: (order[x["group"]], -x["level"], x["package"]))
    count = {}
    for it in items:
        letter = it["group"][0]
        count[letter] = count.get(letter, 0) + 1
        it["id"] = "%s%d" % (letter, count[letter])
    return {"items": items, "unknown": unknown, "protected": protected, "already_off": off, "brand": brand}


SETTINGS = (
    ("S1", "global", "wifi_scan_always_enabled", "Background Wi-Fi scanning off", "any", "Apps cannot scan for Wi-Fi while Wi-Fi is off.", "Location is less exact while Wi-Fi is off."),
    ("S2", "global", "ble_scan_always_enabled", "Background Bluetooth scanning off", "any", "Apps cannot scan for Bluetooth devices while Bluetooth is off.", "Location is less exact while Bluetooth is off."),
    ("S3", "secure", "switch_quick_app_service", "Quick apps off", "vivo", "Web pages cannot open vivo quick apps.", "Quick apps."),
)


def settings_for(brand):
    return [s for s in SETTINGS if s[4] in ("any", brand)]


# ---------------------------------------------------------------- choice

def expand_ids(text):
    ids = []
    for part in re.split(r"[,\s]+", text.strip()):
        m = re.match(r"^([A-Za-z])(\d+)-(?:([A-Za-z]))?(\d+)$", part)
        if m and (m.group(3) or m.group(1)).upper() == m.group(1).upper() and int(m.group(2)) <= int(m.group(4)):
            ids += ["%s%d" % (m.group(1).upper(), n) for n in range(int(m.group(2)), int(m.group(4)) + 1)]
        elif re.match(r"^[A-Za-z]\d+$", part):
            ids.append(part.upper())
        elif part:
            raise PlannerError("%r is not an item id. Use ids such as A1 or R2-R5." % part)
    return ids


def parse_code(code):
    """Read the text that the review page copies, for example "Remove: A1-A4, R1 | If refused: restrict"."""
    ids, policy = [], None
    for part in (code or "").split("|"):
        if not part.strip():
            continue
        if ":" not in part:
            raise PlannerError("%r has no colon. Paste the text of the review page." % part.strip())
        head, tail = part.split(":", 1)
        head = head.strip().lower()
        if head == "if refused":
            policy = tail.strip().lower()
        elif head in ("remove", "restrict", "settings", "optimize"):
            ids += expand_ids(tail)
        else:
            raise PlannerError("%r is not a section of the review page." % head)
    return ids, policy


def choose(found, level="none", code=None, add=(), skip=()):
    """Ids that are selected by level, page code and package names, after the skips."""
    items = {i["id"]: i for i in found["items"]}
    known = set(items) | {s[0] for s in settings_for(found["brand"])} | {"O1"}
    chosen = {i["id"] for i in found["items"] if 0 < i["level"] <= LEVELS[level]}
    policy = None
    if code:
        ids, policy = parse_code(code)
        wrong = [i for i in ids if i not in known]
        if wrong:
            raise PlannerError("Not in this review: %s. The ids belong to one snapshot only." % ", ".join(wrong))
        chosen |= set(ids)
    by_package = {i["package"]: i["id"] for i in found["items"]}
    for name in add:
        if name not in by_package and name not in known:
            raise PlannerError("%s is not in the review. Unknown and protected packages cannot be added." % name)
        chosen.add(by_package.get(name, name))
    for name in skip:
        if name not in by_package and name not in known:
            raise PlannerError("%s is not in the review." % name)
        chosen.discard(by_package.get(name, name))
    return chosen, policy


def build_plan(found, chosen, summary, schema, policy, approval):
    items = [{"id": i["id"], "package": i["package"], "action": i["action"], "group": "V" if i["group"] == "Y" else i["group"], "name": i["name"],
              "evidence": i["evidence"], "reason": i["does"], "network_block": False} for i in found["items"] if i["id"] in chosen]
    return {"plan_schema": schema, "device_id": summary["device_id"], "run_id": summary["run_id"], "snapshot_sha256": summary["snapshot_sha256"],
            "network_profile": summary.get("network_profile", "A"), "if_refused": policy, "approval_text": approval, "items": items,
            "settings": [{"id": s[0], "namespace": s[1], "key": s[2], "value": "0"} for s in settings_for(found["brand"]) if s[0] in chosen],
            "optimize": {"bg_dexopt": "O1" in chosen}}


# ---------------------------------------------------------------- review page

TITLES = {"A1": "Lock-screen feeds", "A2": "Ads and promotions", "A3": "Windows over other apps", "A4": "App stores (kept, but silent)", "R": "Recommended",
          "V": "Features some people use", "E": "Experts only", "Y": "Apps you may use", "C": "Busy in the background"}
VERBS = {"uninstall": "Uninstall", "disable": "Turn off", "suspend": "Suspend", "mute": "Mute", "restrict_overlay": "No windows over other apps", "bg_restrict": "Limit in the background"}


def page_data(found, summary, catalog):
    def item(i):
        def upper(text):
            return text[:1].upper() + text[1:]
        note = [VERBS[i["action"]], upper(EVIDENCE[i["evidence"]])] + ([upper(i["note"])] if i.get("note") else [])
        return {"id": i["id"], "name": i["name"], "summary": i["does"], "does": i["does"], "lose": i["lose"], "affects": i["refuse"] or "Nothing known.",
                "pkg": i["package"], "risk": i["risk"], "refuse": bool(i["refuse"]), "level": i["level"], "action": ". ".join(note)}

    def groups(names):
        return [{"title": TITLES[g], "items": [item(i) for i in found["items"] if i["group"] == g]} for g in names if any(i["group"] == g for i in found["items"])]
    sections = [
        {"key": "remove", "code": "Remove", "title": "Apps", "refusePolicy": True, "groups": groups(("A1", "A2", "A4", "R", "V", "E", "Y")), "done": found["already_off"]},
        {"key": "restrict", "code": "Restrict", "title": "Limits", "note": "These apps stay and open normally.", "groups": groups(("A3", "C"))},
        {"key": "settings", "code": "Settings", "title": "Settings", "groups": [{"title": "", "items": [
            {"id": s[0], "name": s[3], "summary": s[5], "does": s[5], "lose": s[6], "affects": "Nothing known.", "pkg": s[2], "risk": "use", "level": 0} for s in settings_for(found["brand"])]}]},
        {"key": "optimize", "code": "Optimize", "title": "Speed", "groups": [{"title": "", "items": [
            {"id": "O1", "name": "Prepare apps now", "summary": "Runs Android's own overnight job now. It takes 5 to 20 minutes.", "does": "Android compiles apps in advance.", "lose": "Nothing.",
             "affects": "The device gets warm while it runs.", "pkg": "cmd package bg-dexopt-job", "risk": "safe", "level": 0}]}]},
        {"key": "manual", "title": "By hand on the device", "note": "ADB cannot change these.", "groups": [{"title": "", "items": [
            {"id": "M%d" % (n + 1), "name": m["name"], "path": m["path"]} for n, m in enumerate(x for x in catalog.data["manual"] if x["brand"] in ("any", found["brand"]))]}]},
    ]
    return {"title": "Molt: choose what changes", "phone": "%s, %s, Android %s" % (summary.get("label"), summary.get("skin"), summary.get("android")),
            "sections": [s for s in sections if any(g["items"] for g in s["groups"])]}


def picture(folder, name):
    with open(os.path.join(folder, name), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def review_page(prompt_text, data, brand_folder):
    """The page template lives in the planner prompt, so an assistant and Molt show the same page."""
    page = re.search(r"```html\n(.*?)\n```", prompt_text, re.S).group(1)
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    start, end = page.index("const DATA ="), page.index("/* ===== DATA END")
    page = page[:start] + "const DATA = " + blob + ";\n" + page[end:]
    page = page.replace("<title>Phone Cleanup</title>", '<title>Molt</title>\n<link rel="icon" href="%s">' % picture(brand_folder, "square-simple.png"))
    page = page.replace("When you're done, press Copy choices and paste the result into the chat. Nothing on your phone changes until then.",
                        "Copy choices copies one line of text for Molt's plan command. Nothing on the device changes before you apply the plan.")
    page = page.replace("If the phone won't remove an app:", "If the ROM refuses:").replace("Phone may refuse", "The ROM may refuse")
    page = page.replace('<h1 id="title"></h1>', '<img src="%s" alt="" width="52" height="96" style="float:right;margin:0 0 12px 16px"><h1 id="title"></h1>' % picture(brand_folder, "phone-detailed.png"))
    return page


def review_text(found):
    lines = ["# Review", "", "| Id | App | Package | Action | What you lose | Evidence | Expected |", "|---|---|---|---|---|---|---|"]
    for i in found["items"]:
        lines.append("| %s | %s | `%s` | %s | %s | %s | %s |" % tuple(html.escape(str(x), quote=False).replace("|", "/") for x in (
            i["id"], i["name"], i["package"], i["action"], i["lose"], i["evidence"] + ", " + i["source"], i["refuse"] or "works")))
    lines += ["", "## Kept for safety", ""] + ["- `%s`: %s" % (p["package"], p["why"]) for p in found["protected"]]
    lines += ["", "## Unknown, kept (%d)" % len(found["unknown"]), ""] + ["- `%s`" % u["package"] for u in found["unknown"]]
    return "\n".join(lines) + "\n"
