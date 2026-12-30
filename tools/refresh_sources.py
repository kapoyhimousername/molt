"""Reads what Molt needs to know about apps of others: the signing certificates and file rules of F-Droid apps, and the certificates of
the apps on GitHub. Runs on the build server (workflow "Refresh data"), because it loads about 200 MB.

    python tools/refresh_sources.py OUT.json

A person compares OUT.json with src/molt/data/replacements.json and official.json and takes over what changed. Nothing here writes into them.
"""
import json
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from molt import official  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "src/molt/data"
# Apps that could become replacements. The list may name apps that F-Droid does not have. OUT.json says so.
IDEAS = ("org.fossify.keyboard org.fossify.launcher org.fossify.phone org.fossify.messages org.fossify.contacts org.fossify.paint helium314.keyboard com.fsck.k9 net.thunderbird.android org.fdroid.fdroid org.fdroid.basic com.aurora.store "
         "com.looker.droidify org.koreader.launcher.fdroid com.foobnix.pro.pdf.reader de.danoeh.antennapod org.y20k.transistor com.bnyro.translate de.dennisguse.opentracks app.organicmaps app.comaps.fdroid ch.deletescape.lawnchair app.lawnchair "
         "com.kunzisoft.keepass.libre com.beemdevelopment.aegis com.nutomic.syncthingandroid com.github.catfriend1.syncthingfork net.osmand.plus org.schabi.newpipe com.machiav3lli.backup rkr.simplekeyboard.inputmethod org.futo.inputmethod.latin "
         "com.simplemobiletools.flashlight org.fossify.flashlight com.github.muellerma.coffee eu.zimbelstein.trainer com.donnnno.arcticons net.sourceforge.opencamera com.google.zxing.client.android com.artifex.mupdf.viewer.app").split()


def get(url, limit=400 * 1024 * 1024):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "molt"}), timeout=300) as r:
        return r.read(limit)


out = {"fdroid": {}, "missing": [], "github": {}}
index = json.loads(get("https://f-droid.org/repo/index-v2.json"))
table = json.loads((DATA / "replacements.json").read_text(encoding="utf-8"))
for name in sorted({a["id"] for a in table["apps"]} | set(IDEAS)):
    p = index["packages"].get(name)
    if not p:
        out["missing"].append(name)
        continue
    versions = sorted(p["versions"].values(), key=lambda v: -v["manifest"]["versionCode"])[:8]
    out["fdroid"][name] = {"summary": (p["metadata"].get("summary") or {}).get("en-US", ""), "added": p["metadata"].get("lastUpdated"), "preferred": p["metadata"].get("preferredSigner"),
                           "anti": sorted({k for v in versions[:1] for k in (v.get("antiFeatures") or {})}),
                           "versions": [{"code": v["manifest"]["versionCode"], "name": v["manifest"]["versionName"], "file": v["file"]["name"], "sha256": v["file"]["sha256"], "size": v["file"]["size"], "abis": v["manifest"].get("nativecode", []),
                                         "min": v["manifest"].get("usesSdk", {}).get("minSdkVersion"), "signer": v["manifest"].get("signer", {}).get("sha256"), "channels": v.get("releaseChannels", [])} for v in versions]}

more = [("shizuku", "https://api.github.com/repos/RikkaApps/Shizuku/releases/latest", r".*\.apk"), ("shizuku-fork", "https://api.github.com/repos/thedjchi/Shizuku/releases/latest", r".*\.apk")]
for name, api, pattern in [(a["id"], a["api"], a["asset"]) for a in json.loads((DATA / "official.json").read_text(encoding="utf-8"))["apps"]] + more:
    try:
        rel = json.loads(get(api))
        rows = []
        for a in rel["assets"]:
            if re.fullmatch(pattern, a["name"]):
                with tempfile.TemporaryDirectory() as d:
                    f = Path(d) / "a.apk"
                    f.write_bytes(get(a["browser_download_url"]))
                    rows.append({"file": a["name"], "size": a["size"], "digest": a.get("digest"), "package": official.package_name(str(f)), "certificates": official.certificates(str(f))})
        out["github"][name] = {"tag": rel["tag_name"], "at": rel["published_at"], "files": rows}
    except Exception as e:  # one project must not end the whole reading
        out["github"][name] = {"error": "%s: %s" % (type(e).__name__, e)}
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=1, ensure_ascii=False)[:300000])
