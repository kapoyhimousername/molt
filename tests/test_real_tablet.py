"""The system apps of a real OnePlus Pad Pro with ColorOS 17 (snapshot of 2026-12-30). Apps that the owner installed are not part of it."""
import csv
import json
from pathlib import Path

import pytest

from molt import core, keyboards, planner

FIXTURE = Path(__file__).parent / "fixtures" / "opd2404_coloros17_packages.csv"
SUMMARY = {"brand": "OnePlus", "skin": "ColorOS 17.0", "sdk": 37, "device_id": "x", "run_id": "x", "snapshot_sha256": "x"}
ROLES = {"com.android.launcher": "home screen", "com.android.contacts": "role dialer", "com.android.mms": "role sms"}


@pytest.fixture(scope="module")
def tablet(tmp_path_factory):
    ws = core.Workspace(str(tmp_path_factory.mktemp("ws")))
    ws.ensure()
    catalog, rules = core.load_catalog(ws), core.load_rules(ws)
    guard = core.Protector(rules, ROLES, catalog=catalog)
    with open(FIXTURE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["local_protect"] = guard.reason(r["package"], planner.is_own(r))
    found = planner.candidates(rows, SUMMARY, catalog, rules=rules, gate=lambda p: keyboards.lock_reason(p, None, None, core.keyboard_table()))
    return rows, found


def test_every_system_app_is_known(tablet):
    rows, found = tablet
    assert len(rows) > 380 and found["unknown"] == []
    assert len(found["items"]) > 230


def test_what_must_never_be_offered(tablet):
    _rows, found = tablet
    offered = {i["package"] for i in found["items"]}
    for p in ("android com.android.systemui com.android.settings com.android.shell com.android.phone com.android.networkstack com.oplus.appplatform com.oplus.appdetail "
              "com.oplus.exsystemservice com.oplus.safecenter com.coloros.bootreg com.android.launcher com.android.contacts com.android.mms com.android.se "
              "com.android.connectivity.resources com.android.providers.settings com.android.permissioncontroller com.android.packageinstaller").split():
        assert p not in offered, p


def test_what_is_offered_now(tablet):
    _rows, found = tablet
    items = {i["package"]: i for i in found["items"]}
    for p in ("com.coloros.gallery3d com.coloros.assistantscreen com.heytap.quicksearchbox com.oplus.aiunit com.coloros.phonemanager com.nearme.instant.platform com.oplus.camera").split():
        assert items[p]["careful"] and items[p]["level"] == 0, p
    assert "mute" in items["com.coloros.gallery3d"]["options"] and "uninstall" not in items["com.coloros.gallery3d"]["options"]


def test_levels(tablet):
    _rows, found = tablet
    by = {n: {i["package"] for i in found["items"] if 0 < i["level"] <= n} for n in (1, 2, 3)}
    assert "com.heytap.market" in by[1] and "com.oplus.statistics.rom" in by[2] and "com.coloros.childrenspace" not in by[2]
    assert by[1] < by[2] < by[3] and len(by[3]) > 50
    assert not any(i["careful"] for i in found["items"] if i["level"])


def test_an_own_app_is_never_locked_by_its_name():
    row = {"package": "com.netflix.mediaclient", "downloaded_type": "yes", "system": "", "path": "/data/app/~~x==/com.netflix.mediaclient-x==/base.apk"}
    guard = core.Protector(core.load_rules(core.Workspace("none")), {"com.chrome.beta": "role browser"})
    assert planner.is_own(row) and guard.reason(row["package"]) and not guard.reason(row["package"], True)
    assert guard.reason("com.chrome.beta", True)
    assert not planner.is_own(dict(row, package="com.coloros.calculator"))


def test_catalog_names_are_readable():
    data = json.loads(Path(core.DATA_DIR, "catalog.json").read_text(encoding="utf-8"))
    for e in data["entries"] + data["core"]:
        assert "\u2014" not in json.dumps(e, ensure_ascii=False)
        assert not e["name"].lower().startswith(("com.", "coloros ", "oplus ")) or e["name"] in ("ColorOS System Resources",), e["name"]
