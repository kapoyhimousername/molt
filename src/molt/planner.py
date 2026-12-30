"""Builds a plan from a snapshot without an LLM and without a network.

Sources, in this order: the user's catalog, the shipped catalog, name patterns of lock-screen feeds, the UAD-ng rating.
Protection rules win over all of them. A package that no source covers is unknown: Molt never suggests a change for it.
The user can still limit it or turn it off, within the locks of unknown_locks().
A device that nobody has researched works the same way: it gets fewer suggestions.
"""
from __future__ import annotations

import base64
import html
import json
import os
import re

from . import present

SCHEMA = "molt-catalog/1"
LEVELS = {"none": 0, "minimal": 1, "recommended": 2, "thorough": 3}
ACTIONS = ("uninstall", "disable", "suspend", "mute", "restrict_overlay", "bg_restrict")
UNKNOWN_ACTIONS = {"limit": "bg_restrict", "off": "disable"}
SHORT_ACTIONS = {"mute": "mute", "silence": "mute", "limit": "bg_restrict", "off": "disable", "uninstall": "uninstall"}
OEM = re.compile(r"^com\.(coloros|oplus|heytap|nearme|oppo|oneplus|opos|vivo|bbk|iqoo|miui|xiaomi|mi|samsung|sec)\.")
UNKNOWN_OFF_PER_RUN = 1  # system apps that nobody described: one at a time, so that a fault has one possible cause
GROUPS = ("A1", "A2", "A3", "A4", "R", "V", "E", "C")
RISKS = ("safe", "use", "data")
EVIDENCE = {"proven-cn": "proven on a Chinese ROM", "proven-global": "proven on other ROMs", "described": "described, not tested", "unverified": "not verified", "own": "installed by you", "rating": "rating of UAD-ng, not tested on this ROM", "pattern": "found by its name"}
AD_TEXT = re.compile(r"\b(ads?|adverts?|advertis\w+|adware|sponsored|promotional|promotions?)\b", re.I)
SECTION_CODES = {"remove": "Remove", "restrict": "Restrict", "settings": "Settings", "optimize": "Optimize"}
KINDS = {"feed": ("A1", "disable"), "ads": ("A2", "disable"), "store": ("A4", "mute"), "leftover": ("R", "disable"), "feature": ("V", "disable")}


PACKAGE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")


# A lock that rests on a rule, a name or a rating, and not on a reviewed reason. The user can lift it for one app.
GUESS = re.compile(r"hard denylist|rated Unsafe by UAD-ng|it runs with the identity of the system|the system keeps it running all the time")
LIFTED = ("You allowed this app yourself. Molt does not know whether the device needs it. Change it alone, restart, and test calls, camera and lock screen. "
          "If the device does not start afterwards and does not answer ADB, only a factory reset helps, and that deletes your data.")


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
        for key, allowed in (("group", GROUPS), ("action", ACTIONS), ("risk", RISKS), ("evidence", tuple(x for x in EVIDENCE if x != "own")), ("level", (0, 1, 2, 3))):
            if e.get(key) not in allowed:
                problems.append("%s: %s must be one of %s" % (tag, key, ", ".join(map(str, allowed))))
        for key in ("name", "does", "lose", "source"):
            if not isinstance(e.get(key), str) or not e[key].strip():
                problems.append("%s: %s is missing" % (tag, key))
        if e.get("group") == "E" and e.get("action") not in ("disable", "suspend", "bg_restrict"):
            problems.append(tag + ": group E can only be disabled, suspended or restricted")
        if (e.get("action") == "restrict_overlay") != (e.get("group") == "A3"):
            problems.append(tag + ": restrict_overlay and group A3 belong together")
        if e.get("tier", "free") not in ("free", "careful"):
            problems.append(tag + ": tier must be free or careful")
        if e.get("tier") == "careful" and (e.get("level") or not e.get("why")):
            problems.append(tag + ": a careful entry needs a reason (why) and level 0")
        if e.get("level") and (e.get("risk") != "safe" or e.get("evidence") == "unverified" or e.get("group") in ("V", "E", "C")):
            problems.append(tag + ": only a safe and verified entry can be selected in advance")
    return problems


def check_notes(data):
    """Problems of the notes in the user's catalog. A note describes a package. It never suggests a change."""
    problems = []
    for n in data.get("notes") or []:
        if not isinstance(n, dict) or not PACKAGE.match(str(n.get("package", ""))) or n.get("keep") not in (True, False):
            problems.append("note %r: package and keep are needed" % (n.get("package") if isinstance(n, dict) else n))
        elif not all(isinstance(n.get(k), str) for k in ("name", "does", "lose", "source")):
            problems.append("note %s: name, does, lose and source must be text" % n["package"])
    return problems


class Catalog:
    """The shipped entries together with the own entries of the user. An own entry wins over a shipped one, but never over the protection rules."""
    def __init__(self, shipped, user=None):
        self.data = shipped
        self.notes = {n["package"].lower(): n for n in (user or {}).get("notes") or []}
        self.exact, self.prefix = {}, []
        self.core = {e["package"].lower(): e for e in shipped.get("core") or []}
        self.released = {e["match"].lower() for e in shipped["entries"] if not e["match"].endswith(".*")}
        for origin, source in (("shipped", shipped), ("user", user or {})):
            for e in source.get("entries", []):
                e = dict(e, origin=origin)
                known = self.exact.get(e["match"].lower())
                if known and known.get("tier") == "careful":
                    e.update(tier="careful", why=known["why"], level=0)  # own research cannot remove a warning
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


with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "roms.json"), encoding="utf-8") as _f:
    ROMS = json.load(_f)["roms"]
# From the strongest to the mildest. When the ROM refuses one, the next one follows, also in core.Applier.run_item.
STRENGTH = ("uninstall", "disable", "suspend", "bg_restrict", "mute")
DOING = {"uninstall": "uninstall this app", "disable": "turn this app off", "suspend": "suspend this app"}


def rom_of(brand, sdk):
    """What the device test measured on this ROM (data/roms.json), or an empty dictionary."""
    return next((r for r in ROMS if r["brand"] == brand and r["sdk"] == sdk), {})


def refusals(sdk, brand, pkg, system, helper=False, seen=()):
    """The actions that this ROM refuses for the app, as {action: "measured" or "android"}. seen: what this very device refused before."""
    rom, found = rom_of(brand, sdk), {a: "measured" for a in seen}
    for action in ("uninstall", "disable", "suspend"):
        if pkg.lower() in rom.get("refuses", {}).get(action, ()) or (system and action in rom.get("refuses_all", ())):
            found[action] = "measured"
    if system and sdk >= 37 and not helper:
        found.setdefault("uninstall", "android")
    return found


def expected_refusal(sdk, brand, action, pkg, system, helper=False, seen=()):
    """What this ROM is expected to refuse, or an empty text. For the dry run and the review page."""
    why = refusals(sdk, brand, pkg, system, helper, seen).get(action)
    if why == "android":
        return "Android 17 refuses to uninstall system apps through pm"
    return "%s refuses to %s" % (rom_of(brand, sdk).get("name", "This device"), DOING[action]) if why else ""


def rom_note(sdk, brand, pkg, system, seen=()):
    """The sentence under "On this ROM". It says why an action is missing among the choices."""
    no = [a for a in ("disable", "suspend") if refusals(sdk, brand, pkg, system, True, seen).get(a)]
    if not no:
        return ""
    name = rom_of(brand, sdk).get("name", "This device")
    if "suspend" in no:
        return "%s protects this app. Molt can only silence and limit it." % name
    return "%s refuses to turn %s off. Molt can suspend it: its icon turns grey, and it does not open or send notifications." % (name, "system apps" if system and "disable" in rom_of(brand, sdk).get("refuses_all", ()) else "this app")


def is_own(row):
    """An app that the user installed. The maker's own removable apps also lie in /data/app, so their names are left out."""
    return row.get("downloaded_type") == "yes" and row.get("system") != "yes" and row.get("path", "").startswith("/data/app/") and not OEM.match(row.get("package", ""))


def options(row, group, sdk, restrict_only=False, disable_only=False, helper=False):
    """The actions that the user can choose for an app, mildest first. helper: the user allowed the way for Android 17."""
    if restrict_only:
        return ["mute", "bg_restrict"]
    # "suspend" is the one action that ColorOS 17 accepted for its browser while it refused limits and "disable".
    found = ["mute", "bg_restrict", "suspend", "disable"]
    downloaded = row.get("downloaded_type") == "yes"
    if group != "E" and not disable_only and (downloaded or sdk < 37 or helper):
        found.append("uninstall")
    return found


def short_name(pkg):
    words = [w for w in re.split(r"[._]", pkg) if w.lower() not in ("com", "org", "net", "android", "app", "apps", "google")]
    return " ".join(words[-2:]).capitalize() or pkg


def first_sentence(text, limit=160):
    text = re.sub(r"\s+", " ", re.sub(r"\(\s*\)|\(\s*$", "", re.sub(r"https?://[^\s)]+", "", text or ""))).strip()
    m = re.match(r"^(.{12,%d}?[.!])(\s|$)" % limit, text)
    return m.group(1) if m else (text[:limit].rsplit(" ", 1)[0] + "..." if len(text) > limit else text)


def unknown_lock(row):
    """Why an unknown package gets no action at all, or an empty text. These are the parts whose loss can stop a start."""
    path, uid = row.get("path", ""), str(row.get("uid", "") or "")
    if row.get("shared_user", "").startswith("android.uid.") or (uid.isdigit() and int(uid) % 100000 < 10000):
        return "it runs with the identity of the system"
    if row.get("persistent") == "yes":
        return "the system keeps it running all the time"
    if "/overlay/" in path or path.startswith("/apex/"):
        return "it is a part of the system without a switch"
    return ""


def candidates(rows, summary, catalog, overlay_allowed=(), busy=(), desired=None, now=None, mine=None, rules=None, gate=None, seen=None):
    """Return {"items": [...], "unknown": [...], "protected": [...], "applied": [...], "settings": [...]} for a snapshot.

    seen holds what the device test found on this very device, as {package: [refused actions]}.
    now is what present.json says about limits and settings. mine holds the packages that Molt changed and that nobody undid.
    An app that already is in the wanted state is listed under "applied" and gets no switch."""
    brand, sdk = brand_of(summary), int(summary.get("sdk") or 0)
    declined = {p for p, d in ((desired or {}).get("refused") or {}).items() if d.get("status") == "restored_by_user"}
    items, unknown, protected, done = [], [], [], []
    restrict_only = {p.lower() for p in (rules or {}).get("restrict_only", [])}
    disable_only = {p.lower() for p in (rules or {}).get("disable_only", [])}
    lifted = {p.lower() for p in (rules or {}).get("lifted", [])}
    limits, mine = (now or {}).get("packages") or {}, mine or {}

    def finished(r, name, action):
        state = present.applied(r["package"], action, r["state"], limits.get(r["package"]), sdk, mine.get(r["package"]))
        if state:
            done.append(dict(state, name=name))
        return bool(state)
    for r in rows:
        pkg = r["package"]
        entry, rating = catalog.find(pkg), r.get("uad_removal", "")
        allowed = pkg.lower() in lifted
        # The snapshot holds the reason of its time. A lift since then counts, but only for a lock that is a guess.
        if r.get("local_protect") and not (allowed and GUESS.search(r["local_protect"])):
            known = catalog.core.get(pkg.lower()) or entry or {}
            guess = bool(GUESS.search(r["local_protect"])) and "/overlay/" not in r.get("path", "")
            if known or rating or guess:
                protected.append({"package": pkg, "name": known.get("name") or short_name(pkg), "does": known.get("does", ""), "why": r["local_protect"], "lift": guess})
            continue
        if rating == "Unsafe" and not entry and not is_own(r) and not allowed:
            protected.append({"package": pkg, "name": short_name(pkg), "does": first_sentence(r.get("uad_description", "")), "why": "rated Unsafe by UAD-ng", "lift": True})
            continue
        if r["state"] in present.OFF_STATES:
            if entry or rating or pkg in mine:
                finished(r, entry["name"] if entry else (mine.get(pkg) or {}).get("name") or short_name(pkg), "disable")
            continue
        downloaded = r.get("downloaded_type") == "yes"
        preload = any(x in r.get("path", "") for x in catalog.data["preload_paths"])
        description = first_sentence(r.get("uad_description", ""))
        it = {"package": pkg, "downloaded": downloaded, "source": "UAD-ng", "evidence": "rating", "does": description or "No description.", "level": 0, "careful": "", "own": is_own(r)}
        keyboard = gate(pkg) if gate else None
        if keyboard is not None and not it["own"]:
            it.update(name=entry["name"] if entry else short_name(pkg), group="K", action="disable", risk="use", evidence="unverified", source="docs/research/keyboards.md",
                      does=entry["does"] if entry else "A keyboard that came with the device.", lose=entry["lose"] if entry else "This keyboard.")
        elif entry:
            it.update({k: entry[k] for k in ("name", "group", "action", "level", "risk", "does", "lose", "evidence", "source")})
            it["careful"] = entry.get("why", "") if entry.get("tier") == "careful" else ""
            if it["own"]:  # the library may describe the app, but it stays under the user's own apps and is never selected
                it.update(group="Y", level=0, note="installed by you")
        elif catalog.is_feed(pkg):
            it.update(name=short_name(pkg), group="A1", action="disable", level=1 if not downloaded else 0, risk="safe", evidence="pattern", source="name pattern",
                      does=description or "Shows stories, news or ads on the lock screen.", lose="The feed. A normal wallpaper stays.")
        elif catalog.is_yours(pkg):
            if not rating:
                continue
            it.update(name=short_name(pkg), group="Y", action="uninstall" if downloaded else "disable", risk="use", lose="This app. It is an app that many people use.")
        elif rating in ("Recommended", "Advanced", "Expert") and not it["own"] and not allowed:
            ad = rating != "Expert" and bool(AD_TEXT.search(r.get("uad_description", "")))
            group = "A2" if ad else {"Recommended": "R", "Advanced": "V", "Expert": "E"}[rating]
            it.update(name=short_name(pkg), group=group, action="disable", risk="safe" if rating == "Recommended" else "use",
                      level=2 if rating == "Recommended" else 0, lose="Nothing known." if rating == "Recommended" else "This feature.")
        elif pkg in overlay_allowed and catalog.has_overlay_word(pkg):
            it.update(name=short_name(pkg), group="A3", action="restrict_overlay", risk="use", evidence="pattern", source="name pattern",
                      does="May show windows over other apps.", lose="Its floating windows.")
        elif it["own"] and pkg not in busy:
            it.update(name=short_name(pkg), group="Y", action="disable", risk="use", evidence="own", source="", does=description or "You installed this app.", lose="This app until you turn it on again.")
        elif downloaded and pkg in busy:
            it.update(name=short_name(pkg), group="C", action="bg_restrict", risk="use", evidence="pattern", source="CPU measurement",
                      does="It was busy in the background during the snapshot.", lose="Its notifications can be late.")
        else:
            note = catalog.notes.get(pkg.lower()) or {}
            # A limited unknown app stays in this list: the next step can be research, or turning it off.
            state = present.applied(pkg, "bg_restrict", r["state"], limits.get(pkg), sdk, mine.get(pkg))
            lock = "research says to keep it" if note.get("keep") else unknown_lock(r)
            if allowed and GUESS.search(lock):
                lock = ""
            unknown.append({"package": pkg, "careful": LIFTED if allowed else "", "lift": bool(GUESS.search(lock)), "downloaded": downloaded, "yours": downloaded and not preload, "path": r.get("path", ""), "name": note.get("name") or short_name(pkg),
                            "does": note.get("does", ""), "lose": note.get("lose", ""), "source": note.get("source", ""),
                            "now": applied_line(dict(state, name="Now")) if state else "",
                            "lock": lock})
            continue
        if it["own"] and it["action"] in ("disable", "uninstall"):
            it["action"], it["level"] = "disable", 0
            it["lose"], it["note"] = "This app until you turn it on again.", "installed by you"
        elif downloaded and it["action"] in ("disable", "uninstall"):
            # Uninstalling a downloaded app deletes it with its data, so it is never selected in advance.
            it["action"] = "disable" if it["group"] == "E" else "uninstall"
            it["risk"], it["level"] = "data", 0
            it["lose"] = "The app and its data. Only an app store brings it back."
            it["note"] = "preinstalled partner app" if preload else "possibly installed by you"
        elif it["action"] == "uninstall" and not downloaded and sdk >= 37:
            it["action"] = "disable"
        refused = refusals(sdk, brand, pkg, not downloaded, summary.get("uninstall17"), (seen or {}).get(pkg, ()))
        if it["action"] in refused:  # the strongest action that this ROM accepts
            it["action"] = next(a for a in STRENGTH[STRENGTH.index(it["action"]) + 1:] if a not in refused)
        if finished(r, it["name"], it["action"]):
            continue
        if pkg in declined:
            it["level"], it["note"] = 0, "you restored it before"
        it["needs"] = keyboard or ""
        it["options"] = [x for x in options(r, it["group"], sdk, pkg.lower() in restrict_only, pkg.lower() in disable_only, summary.get("uninstall17")) if x not in refused]
        if it["group"] == "K":
            it["options"] = [x for x in it["options"] if x in ("suspend", "disable", "uninstall") and (x != "suspend" or "disable" in refused)]
        if it["needs"] or "overlay" in pkg.lower() or "/overlay/" in r.get("path", ""):  # an overlay only holds values, so a change saves nothing
            it["level"] = 0
        if it["action"] not in it["options"]:
            it["options"].insert(0, it["action"])
        it["refuse"] = rom_note(sdk, brand, pkg, not downloaded, (seen or {}).get(pkg, ()))
        items.append(it)
    order = {g: i for i, g in enumerate(("A1", "A2", "A3", "A4", "R", "V", "K", "E", "Y", "C"))}
    items.sort(key=lambda x: (order[x["group"]], -x["level"], x["package"]))
    count = {}
    for it in items:
        letter = it["group"][0]
        count[letter] = count.get(letter, 0) + 1
        it["id"] = "%s%d" % (letter, count[letter])
    unknown.sort(key=lambda u: (bool(u["lock"]), not u["downloaded"], u["package"]))
    for n, u in enumerate(unknown):
        u["id"] = "U%d" % (n + 1)
    values, left = (now or {}).get("settings") or {}, []
    for s in settings_for(brand):
        if values.get("%s/%s" % (s[1], s[2])) == "0":
            done.append({"package": s[2], "name": s[3], "word": "On", "by": ""})
        else:
            left.append(s)
    return {"items": items, "unknown": unknown, "protected": protected, "applied": done, "settings": left, "brand": brand}


SETTINGS = (
    ("S1", "global", "wifi_scan_always_enabled", "Background Wi-Fi scanning off", "any", "Apps cannot scan for Wi-Fi while Wi-Fi is off.", "Location is less exact while Wi-Fi is off."),
    ("S2", "global", "ble_scan_always_enabled", "Background Bluetooth scanning off", "any", "Apps cannot scan for Bluetooth devices while Bluetooth is off.", "Location is less exact while Bluetooth is off."),
    ("S3", "secure", "switch_quick_app_service", "Quick apps off", "vivo", "Web pages cannot open vivo quick apps.", "Quick apps."),
)


def settings_for(brand):
    return [s for s in SETTINGS if s[4] in ("any", brand)]


# ---------------------------------------------------------------- choice

def expand_ids(text):
    """Turns "A1-3,V2" into single ids."""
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
    """Read the text that the review page copies, for example "Remove: A1-A4, R1 | If refused: restrict".
    Return the ids, the policy, and the actions for unknown apps as {id: "limit" or "off"}."""
    ids, policy, unknown = [], None, {}
    for part in (code or "").split("|"):
        if not part.strip():
            continue
        if ":" not in part:
            raise PlannerError("%r has no colon. Paste the text of the review page." % part.strip())
        head, tail = part.split(":", 1)
        head = head.strip().lower()
        if head == "if refused":
            policy = tail.strip().lower()
        elif head in ("limit unknown", "turn off unknown"):
            unknown.update({i: "off" if head.startswith("turn") else "limit" for i in expand_ids(tail)})
        elif head in ("remove", "restrict", "settings", "optimize"):
            ids += expand_ids(tail)
        else:
            raise PlannerError("%r is not a section of the review page." % head)
    return ids, policy, unknown


def choose_unknown(found, wanted):
    """Check {id or package: "limit" or "off"} against the unknown apps of this snapshot. Return {id: action}."""
    by, chosen = {}, {}
    for u in found["unknown"]:
        by[u["id"]] = by[u["package"]] = u
    for key, action in wanted.items():
        u = by.get(key)
        if not u:
            raise PlannerError("%s is not one of the unknown apps in this review." % key)
        if u["lock"]:
            raise PlannerError("%s stays as it is: %s." % (u["package"], u["lock"]))
        chosen[u["id"]] = action
    off = [u["package"] for u in found["unknown"] if chosen.get(u["id"]) == "off" and not u["downloaded"]]
    if len(off) > UNKNOWN_OFF_PER_RUN:
        raise PlannerError("Turn off one unknown system app per run, restart, and use the device for a while. Limit the others for now: %s." % ", ".join(off[1:]))
    return chosen


def choose(found, level="none", code=None, add=(), skip=(), limit=(), turn_off=(), actions=None):
    """Selected ids, the refusal policy, and the actions for unknown apps. By level, page code and package names, after the skips.
    actions names another action for an app, as {id or package: "mute", "limit", "off" or "uninstall"}. It also selects the app."""
    items = {i["id"]: i for i in found["items"]}
    known = set(items) | {s[0] for s in found["settings"]} | {"O1"}
    chosen = {i["id"] for i in found["items"] if 0 < i["level"] <= LEVELS[level]}
    policy, wanted = None, {}
    waiting = {k: i["needs"] for i in found["items"] if i["needs"] for k in (i["id"], i["package"])}
    if code:
        ids, policy, wanted = parse_code(code)
        wrong = [i for i in ids if i not in known]
        if wrong:
            raise PlannerError("Not in this review: %s. The ids belong to one snapshot only." % ", ".join(wrong))
        chosen |= set(ids)
    by_package = {i["package"]: i["id"] for i in found["items"]}
    finished = {d["package"]: d for d in found["applied"]}
    locked = {p["package"]: p["why"] for p in found["protected"]}
    for name in add:
        if name in locked:
            raise PlannerError("%s stays as it is. Reason: %s." % (name, locked[name].rstrip(".")))
        if name in finished:
            raise PlannerError("%s needs no change. Its state is already: %s." % (name, finished[name]["word"]))
        if name not in by_package and name not in known:
            raise PlannerError("%s is not in the review. A protected package cannot be added. For an unknown one use --limit or --turn-off." % name)
        chosen.add(by_package.get(name, name))
    for name, verb in (actions or {}).items():
        i = items.get(by_package.get(name, name))
        action = SHORT_ACTIONS.get(verb, verb)
        if not i or action not in i["options"]:
            raise PlannerError("%s cannot get the action %r. %s" % (name, verb, "Possible: %s." % ", ".join(i["options"]) if i else "It is not in the review."))
        i["action"] = action
        chosen.add(i["id"])
    for name in skip:
        if name not in by_package and name not in known:
            raise PlannerError("%s is not in the review." % name)
        chosen.discard(by_package.get(name, name))
    for i in sorted(chosen):
        if i in waiting:
            raise PlannerError("%s cannot be changed yet. %s" % (items[i]["name"], waiting[i]))
    wanted.update({x: "limit" for x in limit})
    wanted.update({x: "off" for x in turn_off})
    return chosen, policy, choose_unknown(found, wanted)


def build_plan(found, chosen, summary, schema, policy, approval, unknown=None):
    """The plan for the chosen ids, with the action, the fallback and the undo data of each item."""
    items = [{"id": i["id"], "package": i["package"], "action": i["action"], "group": "V" if i["group"] == "Y" else i["group"], "name": i["name"],
              "evidence": i["evidence"], "reason": i["does"], "network_block": False} for i in found["items"] if i["id"] in chosen]
    items += [{"id": u["id"], "package": u["package"], "action": UNKNOWN_ACTIONS[unknown[u["id"]]], "group": "U", "name": u["name"], "evidence": "unknown",
               "reason": u["does"] or "Unknown app. The user chose this action.", "network_block": False} for u in found["unknown"] if u["id"] in (unknown or {})]
    return {"plan_schema": schema, "device_id": summary["device_id"], "run_id": summary["run_id"], "snapshot_sha256": summary["snapshot_sha256"],
            "network_profile": summary.get("network_profile", "A"), "if_refused": policy, "approval_text": approval, "items": items,
            "settings": [{"id": s[0], "namespace": s[1], "key": s[2], "value": "0"} for s in found["settings"] if s[0] in chosen],
            "optimize": {"bg_dexopt": "O1" in chosen}}


# ---------------------------------------------------------------- research of unknown apps

PROMPT_PACKAGES = 40


def to_research(found):
    return [u["package"] for u in found["unknown"] if not u["does"] and not u["yours"]]


def research_prompt(found, summary):
    """A short text for any LLM. It holds the model and package names, and nothing about the owner. Apps that the owner
    installed are left out: they are private, and the owner knows them. Empty when nothing is left to ask."""
    names = to_research(found)[:PROMPT_PACKAGES]
    if not names:
        return ""
    return """Look up these Android packages. Device: %s (%s), %s, Android %s.
Search in English and Chinese. Do not guess: use "unknown" when no source explains a package.
"safe" means that people turned it off on a real device and nothing important broke.
Answer with this JSON only, one object for each package:
[{"package":"","name":"short everyday name","does":"one short sentence","lose":"what stops without it","kind":"feed | ads | store | leftover | feature | system | unknown","safe":"yes | no | unknown","source":"link"}]

%s
""" % (summary.get("label"), summary.get("model"), summary.get("skin"), summary.get("android"), "\n".join(names))


def clean(value, limit=200):
    text = re.sub(r"\s+", " ", "".join(c if c.isprintable() else " " for c in value)).strip() if isinstance(value, str) else ""
    return text if len(text) <= limit else text[:limit - 3].rstrip() + "..."


def read_answer(text, expected):
    """Turn the answer to research_prompt() into (entries, notes, problems).

    An entry is offered in the review, never selected. A note only describes a package. "safe: no" locks the package.
    Only packages of the prompt count, so an answer cannot name anything else."""
    parts = re.findall(r"```[A-Za-z]*\s*\n(.*?)\n\s*```", text, re.S) + [text]
    rows = None
    for part in parts:
        a, b = part.find("["), part.rfind("]")
        try:
            rows = json.loads(part[a:b + 1]) if 0 <= a < b else None
        except ValueError:
            rows = None
        if isinstance(rows, list) and rows and all(isinstance(x, dict) for x in rows):
            break
        rows = None
    if rows is None:
        raise PlannerError("No list was found in the answer. Copy the whole answer, from [ to ].")
    by_name = {p.lower(): p for p in expected}
    entries, notes, problems, seen = [], [], [], set()
    for x in rows:
        pkg = by_name.get(str(x.get("package", "")).strip().lower())
        if not pkg or pkg in seen:
            problems.append("%s: %s" % (clean(str(x.get("package", ""))) or "an entry without a name", "listed twice" if pkg else "not an unknown app of this device"))
            continue
        seen.add(pkg)
        source = x.get("source") or x.get("sources") or ""
        source = clean(", ".join(map(str, source)) if isinstance(source, list) else source)
        name, does, lose = clean(x.get("name"), 60) or short_name(pkg), clean(x.get("does")), clean(x.get("lose")) or "Not known."
        safe, kind = str(x.get("safe", "")).strip().lower(), str(x.get("kind", "")).strip().lower()
        if not does or does.lower().rstrip(".") == "unknown":
            problems.append("%s: still unknown" % pkg)
            continue
        if safe == "yes" and kind in KINDS and source.lower() not in ("", "unknown", "link", "none"):
            group, action = KINDS[kind]
            entries.append({"match": pkg, "name": name, "group": group, "action": action, "level": 0, "risk": "use", "does": does, "lose": lose, "evidence": "unverified", "source": source})
        else:
            notes.append({"package": pkg, "name": name, "does": does, "lose": lose, "source": source or "no source", "keep": safe == "no" or kind == "system"})
    return entries, notes, problems


def merge_user_catalog(old, entries, notes, updated):
    merged = {e["match"]: e for e in old.get("entries") or []}
    merged.update({e["match"]: e for e in entries})
    texts = {n["package"]: n for n in old.get("notes") or [] if n["package"] not in merged}
    texts.update({n["package"]: n for n in notes})
    for pkg in [n["package"] for n in notes]:
        merged.pop(pkg, None)
    return {"schema": SCHEMA, "updated": updated, "entries": [merged[k] for k in sorted(merged)], "notes": [texts[k] for k in sorted(texts)]}


# ---------------------------------------------------------------- review page

TITLES = {"A1": "Lock-screen feeds", "A2": "Ads and promotions", "A3": "Windows over other apps", "A4": "App stores (kept, but silent)", "R": "Recommended", "K": "Keyboards",
          "V": "Features some people use", "E": "Experts only", "Y": "Apps you may use", "C": "Busy in the background", "U": "Unknown apps"}
VERBS = {"uninstall": "Uninstall", "disable": "Turn off", "suspend": "Suspend", "mute": "Mute", "restrict_overlay": "No windows over other apps", "bg_restrict": "Limit in the background"}


def applied_line(d):
    return "%s: %s%s" % (d["name"], d["word"], ", changed by Molt" if d["by"] else "")


def page_data(found, summary, catalog):
    """The data of the review page of the command line."""
    def item(i):
        def upper(text):
            return text[:1].upper() + text[1:]
        note = [VERBS[i["action"]], upper(EVIDENCE[i["evidence"]])] + ([upper(i["note"])] if i.get("note") else [])
        return {"id": i["id"], "name": i["name"], "summary": i["does"], "does": i["does"], "lose": i["lose"], "affects": i["needs"] or i["careful"] or i["refuse"] or "Nothing known.",
                "pkg": i["package"], "risk": i["risk"], "refuse": bool(i["refuse"]), "level": i["level"], "action": ". ".join(note)}

    def groups(names):
        return [{"title": TITLES[g], "items": [item(i) for i in found["items"] if i["group"] == g]} for g in names if any(i["group"] == g for i in found["items"])]
    sections = [
        {"key": "remove", "code": "Remove", "title": "Apps", "refusePolicy": True, "groups": groups(("A1", "A2", "A4", "R", "V", "K", "E", "Y")), "done": [applied_line(d) for d in found["applied"]]},
        {"key": "restrict", "code": "Restrict", "title": "Limits", "note": "These apps stay and open normally.", "groups": groups(("A3", "C"))},
        {"key": "settings", "code": "Settings", "title": "Settings", "groups": [{"title": "", "items": [
            {"id": s[0], "name": s[3], "summary": s[5], "does": s[5], "lose": s[6], "affects": "Nothing known.", "pkg": s[2], "risk": "use", "level": 0} for s in found["settings"]]}]},
        {"key": "optimize", "code": "Optimize", "title": "Speed", "groups": [{"title": "", "items": [
            {"id": "O1", "name": "Prepare apps now", "summary": "Runs Android's own overnight job now. It takes 5 to 20 minutes.", "does": "Android compiles apps in advance.", "lose": "Nothing.",
             "affects": "The device gets warm while it runs.", "pkg": "cmd package bg-dexopt-job", "risk": "safe", "level": 0}]}]},
        {"key": "manual", "title": "By hand on the device", "note": "ADB cannot change these.", "groups": [{"title": "", "items": [
            {"id": "M%d" % (n + 1), "name": m["name"], "path": m["path"]} for n, m in enumerate(x for x in catalog.data["manual"] if x["brand"] in ("any", found["brand"]))]}]},
    ]
    return {"title": "Molt: choose what changes", "phone": "%s, %s, Android %s" % (summary.get("label"), summary.get("skin"), summary.get("android")),
            "sections": [s for s in sections if any(g["items"] for g in s["groups"]) or s.get("done")],
            "unknown": {"prompt": research_prompt(found, summary), "items": [dict({k: u[k] for k in ("id", "name", "package", "lose", "downloaded")}, does=" ".join(x for x in (u["now"] and u["now"] + ".", u["does"]) if x)) for u in found["unknown"] if not u["lock"]],
                        "locked": ["%s: %s" % (u["package"], u["lock"]) for u in found["unknown"] if u["lock"]]}}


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
    for old, new in ((" and paste the result into the chat. Nothing on your phone changes until then.", ". It copies one line of text for Molt's <b>plan</b> command. Nothing on the device changes before you apply the plan."),):
        if old not in page:
            raise PlannerError("The page template changed. planner.review_page() must be updated.")
        page = page.replace(old, new)
    page = page.replace("If the phone won't remove an app:", "If the ROM refuses:").replace("Phone may refuse", "The ROM may refuse")
    page = page.replace('<h1 id="title"></h1>', '<img src="%s" alt="" width="52" height="96" style="float:right;margin:0 0 12px 16px"><h1 id="title"></h1>' % picture(brand_folder, "phone-detailed.png"))
    return page


def review_text(found):
    """The suggestions as a text."""
    lines = ["# Review", "", "| Id | App | Package | Action | What you lose | Evidence | Expected |", "|---|---|---|---|---|---|---|"]
    for i in found["items"]:
        lines.append("| %s | %s | `%s` | %s | %s | %s | %s |" % tuple(html.escape(str(x), quote=False).replace("|", "/") for x in (
            i["id"], i["name"], i["package"], i["action"], i["lose"], i["evidence"] + ", " + i["source"], i["refuse"] or "works")))
    if found["applied"]:
        lines += ["", "## No change needed", ""] + ["- %s (`%s`)" % (applied_line(d), d["package"]) for d in found["applied"]]
    lines += ["", "## Kept for safety", ""] + ["- `%s`: %s" % (p["package"], p["why"]) for p in found["protected"]]
    lines += ["", "## Unknown, kept (%d)" % len(found["unknown"]), ""] + ["- %s `%s`%s" % (u["id"], u["package"], ": " + "; ".join(x for x in (u["now"], u["lock"] or u["does"]) if x) if u["now"] or u["lock"] or u["does"] else "") for u in found["unknown"]]
    return "\n".join(lines) + "\n"
