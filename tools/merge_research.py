"""Merges researched packages into the shipped catalog. The answers follow docs/research/brief.md.

    python tools/merge_research.py INPUT_FOLDER ANSWER_FOLDER   rows of a snapshot (part*.json in both folders)
    python tools/merge_research.py --lists ANSWER.json ...      packages from lists of other projects, without a device

An answer about a package decides its place: "core" goes to the core apps, everything else becomes an entry and loses its lock.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "molt" / "data"
EVIDENCE = {"tested": "proven-cn", "described": "described", "inferred": "unverified"}
KIND = {"feed": ("A1", "disable"), "ads": ("A2", "disable"), "store": ("A4", "mute")}
# Decisions after a second look at the answers: package -> (tier, reason).
REVIEWED = {
    "com.coloros.weather.service": ("careful", "One user reported a flashing screen without it. Others had no trouble."),
    "com.android.contacts": ("careful", "It is the default phone app. Molt locks it as long as it has that role."),
    "com.android.mms": ("careful", "It is the default SMS app. Molt locks it as long as it has that role."),
}


def check(rows, answers):
    want, have = {r["package"] for r in rows}, [a["package"] for a in answers]
    assert sorted(want) == sorted(have), sorted(want ^ set(have))[:10]
    for a in answers:
        assert a["tier"] in ("core", "careful", "free") and a["evidence"] in EVIDENCE and a["advice"] in ("off", "choice", "keep"), a["package"]
        assert a["name"] and a["does"] and a["lose"] and (a["why"] or a["tier"] == "free"), a["package"]
        assert "\u2014" not in json.dumps(a, ensure_ascii=False), a["package"]


def level(a):
    """2: ads, telemetry and leftovers that others turned off. 3: every other app that most people do not miss."""
    if a["tier"] != "free" or a["advice"] != "off" or a["evidence"] == "inferred":
        return 0
    return 2 if a["evidence"] == "tested" and a["kind"] in ("ads", "telemetry", "leftover") else 3


def entry(a, old):
    free, off = a["tier"] == "free", a["advice"] == "off"
    group, action = KIND.get(a["kind"], ("R" if free and off else "E" if a["advice"] == "keep" else "V", "disable"))
    e = {"match": a["package"], "name": a["name"], "zh": a["zh"], "group": group, "action": action,
         "level": level(a), "risk": "safe" if free and off else "use", "tier": a["tier"],
         "does": a["does"], "lose": a["lose"], "evidence": EVIDENCE[a["evidence"]], "source": a["source"] or "inferred from its name and place"}
    if a["tier"] == "careful":
        e["why"] = a["why"]
    if old and free and 0 < old["level"] < 3 and old["group"] in ("A1", "A2", "A4", "R"):
        e.update({k: old[k] for k in ("group", "action", "level", "risk", "evidence")})
    if group in ("V", "E"):
        e["level"] = 0
    return e


# Projects also list names of code and messages. The answer says so, and such a name is no app.
NO_APP = re.compile(r"no app (has|with) this|no app has this|no app that you can turn off|found no app with it|no app with this name|no installed app|not a real package|\(no app\)", re.I)


def merge_lists(paths):
    """Answers without a snapshot. An overlay that should stay is left out, because the name rule for overlays locks it already."""
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    rules = json.loads((DATA / "protect_rules.json").read_text(encoding="utf-8"))
    entries, core = {e["match"]: e for e in catalog["entries"]}, {e["package"]: e for e in catalog.get("core") or []}
    count = {"entries": 0, "core": 0, "no app": 0, "overlay": 0, "loosened": 0}
    for path in paths:
        answers = json.loads(Path(path).read_text(encoding="utf-8"))
        check(answers, answers)
        for a in answers:
            p, words = a["package"], " ".join((a["name"], a["does"], a["lose"], a["why"]))
            if NO_APP.search(words):
                count["no app"] += 1
            elif a["tier"] == "core":
                entries.pop(p, None)
                core[p] = {k: a[k] for k in ("package", "name", "zh", "does", "why", "source")} | ({"phone_only": True} if a.get("phone_only") else {})
                count["core"] += 1
            elif "overlay" in p.lower() and a["advice"] == "keep":
                count["overlay"] += 1
            else:
                count["loosened"] += p in core or p in rules["exact"]
                core.pop(p, None)
                entries[p] = entry(a, entries.get(p))
                count["entries"] += 1
    free = {p.lower() for p in entries}
    rules["exact"] = [p for p in rules["exact"] if p.lower() not in free]
    catalog["entries"], catalog["core"] = list(entries.values()), [core[k] for k in sorted(core)]
    (DATA / "catalog.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA / "protect_rules.json").write_text(json.dumps(rules, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(count, "now", len(entries), "entries and", len(core), "core apps")


def main(inputs, outputs):
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    rules = json.loads((DATA / "protect_rules.json").read_text(encoding="utf-8"))
    entries = {e["match"]: e for e in catalog["entries"]}
    core = {e["package"]: e for e in catalog.get("core") or []}
    for f in sorted(Path(inputs).glob("part*.json")):
        rows = {r["package"]: r for r in json.loads(f.read_text(encoding="utf-8"))}
        answers = json.loads((Path(outputs) / f.name).read_text(encoding="utf-8"))
        check(rows.values(), answers)
        for a in answers:
            p = a["package"]
            if p in REVIEWED:
                a["tier"], a["why"] = REVIEWED[p]
            elif a["tier"] == "careful" and a["advice"] == "keep" and rows[p]["uad_removal"] == "Unsafe":
                a["tier"], a["why"] = "core", "UAD-ng rates it unsafe, and turning it off has no use."
            if a["tier"] == "core":
                entries.pop(p, None)
                core[p] = {k: a[k] for k in ("package", "name", "zh", "does", "why", "source")}
            else:
                core.pop(p, None)
                entries[p] = entry(a, entries.get(p))
    catalog["entries"] = list(entries.values())
    catalog["core"] = [core[k] for k in sorted(core)]
    free = {p.lower() for p in entries}
    before = len(rules["exact"])
    rules["exact"] = [p for p in rules["exact"] if p.lower() not in free]
    (DATA / "catalog.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (DATA / "protect_rules.json").write_text(json.dumps(rules, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("entries %d, core %d, names released from the rules %d" % (len(entries), len(core), before - len(rules["exact"])))


if __name__ == "__main__":
    merge_lists(sys.argv[2:]) if sys.argv[1:2] == ["--lists"] else main(*sys.argv[1:])
