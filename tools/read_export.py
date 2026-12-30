"""Compares an export of Molt with the source code in this repository copy, and prints only what the source code does not know yet.

    python tools/read_export.py "Molt export 2026-12-30.zip" [--write FOLDER]

--write puts the open work into FOLDER: new_apps.csv for the research, and answers.json with what an LLM said already.
How to go on from there: docs/improving-the-catalog.md, section "Work with an export".
Never commit the export or FOLDER. Rows with own = yes name apps that a person installed, and those are private.
"""
import argparse
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from molt import core, knowledge, planner  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("file")
ap.add_argument("--write")
args = ap.parse_args()

with zipfile.ZipFile(args.file) as z:
    files = {n: z.read(n).decode("utf-8") for n in z.namelist()}
info = json.loads(files["export.json"])
if info.get("schema") != knowledge.SCHEMA:
    sys.exit("This is no export of Molt, or it has another format: %s" % info.get("schema"))
then, now = info["stamp"], knowledge.stamp()
print("Export: Molt %s, commit %s, %s, %s" % (then["version"], then["commit"], then["platform"], info["at"]))
print("Here:   Molt %s, commit %s" % (now["version"], now["commit"]))
changed = [n for n in now["base_files"] if then["base_files"].get(n) != now["base_files"][n]]
print("Data files that changed since the export: %s\n" % (", ".join(changed) or "none"))

shipped = core.read_json(core.os.path.join(core.DATA_DIR, "catalog.json"))
known = {e["match"].lower() for e in shipped["entries"]} | {c["package"].lower() for c in shipped["core"]}
new_rows, said = [], []
for d in info["devices"]:
    base = "devices/%s/" % d["device_id"]
    dev = d.get("device", {})
    print("== %s, %s, build %s" % (dev.get("name", d["device_id"]), dev.get("rom", ""), dev.get("build", "")))
    rows = list(csv.DictReader(io.StringIO(files.get(base + "apps_new.csv", ""))))
    still = [r for r in rows if r["package"].lower() not in known and not knowledge.shipped_pattern(shipped, r["package"])]
    print("   apps without an entry here: %d of %d in the export" % (len(still), len(rows)))
    for r in still:
        new_rows.append(dict(r, device=dev.get("name", ""), build=dev.get("build", "")))
        print("     %-60s %s" % (r["package"], r["name"]))
    for pkg, what in (d.get("refused") or {}).items():
        expected = planner.expected_refusal(dev.get("sdk") or 0, planner.brand_of({"brand": dev.get("brand", ""), "skin": dev.get("rom", "")}), what.split(" ")[0], pkg, True)
        print("   refused: %-50s %s%s" % (pkg, what, "" if expected else "   <- the planner does not expect this"))
library = json.loads(files["library.json"])
print("\nLibrary of the user: %d new entries, %d that change a shipped one" % (len(library["new"]), len(library["changed"])))
said = [json.loads(t) for n, t in sorted(files.items()) if n.startswith("answers/")]
print("Answers of an LLM: %d" % len(said))
if args.write:
    out = Path(args.write)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "new_apps.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ("device", "build") + knowledge.APP_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(new_rows)
    (out / "answers.json").write_text(json.dumps({"answers": said, "library": library}, indent=1, ensure_ascii=False), encoding="utf-8")
    print("Written: %s" % out)
