"""Checks of the repository itself: the archive is unchanged, the old name is gone, the data files are complete."""
import hashlib
import json
import re
from pathlib import Path

import pytest

from molt import core, planner

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).parent / "fixtures"


def test_archive_is_byte_exact():
    folder = ROOT / "archive" / "cndebloat-1.0.1"
    lines = (ROOT / "archive" / "cndebloat-1.0.1.sha256").read_text(encoding="utf-8").split("\n")
    listed = {l[66:]: l[:64] for l in lines if l}
    assert len(listed) == len([p for p in folder.rglob("*") if p.is_file()])
    for name, digest in listed.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


def test_old_name_is_gone_from_the_program():
    for p in (ROOT / "src").rglob("*"):
        if p.suffix in (".py", ".md", ".json") and p.name != "selftest.py":
            assert not re.search(r"cndebloat|AndroidDebloat", p.read_text(encoding="utf-8")), p


def test_rules():
    rules = core.load_rules(core.Workspace(str(ROOT / "build" / "none")))
    assert set(rules["allow_exact"]) == set(rules["allow_reasons"])
    protect = core.Protector(rules, {"com.sohu.inputmethod.sogou.oem": "current keyboard"}, catalog=planner.Catalog(json.loads(Path(core.DATA_DIR, "catalog.json").read_text(encoding="utf-8"))))
    assert protect.reason("com.heytap.appplatform") and protect.reason("com.coloros.bootreg")
    assert protect.reason("com.baidu.map.location") and not protect.reason("com.oplus.powermonitor")
    assert protect.reason("com.sohu.inputmethod.sogou.oem").startswith("protected role")


def test_upstream_keep_lists_are_protected():
    """Every package and name pattern that PROMPT.md keeps for safety is locked, or an entry names what breaks and nothing selects it in advance.
    The owner decided on 2026-12-30 that a lock needs a reason of its own: start, unlock, screen, calls or ADB."""
    shipped = planner.Catalog(json.loads(Path(core.DATA_DIR, "catalog.json").read_text(encoding="utf-8")))
    protect = core.Protector(core.load_rules(core.Workspace(str(ROOT / "build" / "none"))), catalog=shipped)
    for p in ("com.oplus.securepay com.oplus.phonemanager com.samsung.android.app.updatecenter com.samsung.android.rampart com.hiya.star "
              "com.samsung.android.smartcallprovider com.samsung.android.fmm com.samsung.android.authfw com.samsung.android.samsungpassautofill com.qualcomm.qti.xrcb "
              "com.vivo.upslide com.vivo.secime.service com.vivo.daemonService com.volte.config com.mediatek.wfo.impl com.iqoo.secure com.android.stk com.android.mms.service").split():
        assert protect.reason(p) or shipped.find(p)["level"] == 0, p
    for part in ("uimremoteclient simappdialog atfwd iwlan volte vowifi wfc wfo xdivert qcrilmsgtunnel confdialer vsim simactivate entitlement kryten colorservice qcolor "
                 "powersavemode ifaa soter trustservice touchservice credentialmanager mainline adservices ondevicepersonalization federatedcompute "
                 "cellbroadcastreceiver sos fota facerecognition snapcam album").split():
        assert protect.reason("com.oem." + part), part
    for feed in "com.glance.lockscreenM com.mfashiongallery.emag com.miui.android.fashiongallery com.vivo.magazine com.heytap.pictorial".split():
        assert not protect.reason(feed), feed


def test_catalog():
    data = json.loads(Path(core.DATA_DIR, "catalog.json").read_text(encoding="utf-8"))
    assert planner.check_catalog(data) == []
    shipped = planner.Catalog(data)
    protect = core.Protector(core.load_rules(core.Workspace(str(ROOT / "build" / "none"))), catalog=shipped)
    uad = json.loads(Path(core.DATA_DIR, "uad_lists.json").read_text(encoding="utf-8"))
    for e in data["entries"]:
        assert not protect.reason(e["match"].replace(".*", ".x")), e["match"]
        assert uad.get(e["match"], {}).get("removal") != "Unsafe" or e.get("tier") == "careful", e["match"]
    for p in shipped.core:
        assert protect.reason(p) and p not in shipped.exact, p


def test_code_of_the_review_page():
    assert planner.parse_code("Remove: A1-A3, R2 | Restrict: C1 | Settings: S1 | If refused: ask") == (["A1", "A2", "A3", "R2", "C1", "S1"], "ask", {})
    assert planner.parse_code("Limit unknown: U1-U2 | Turn off unknown: U4")[2] == {"U1": "limit", "U2": "limit", "U4": "off"}
    for bad in ("A1-A3", "Delete: A1", "Remove: com.example.app", "Remove: A3-R5"):
        with pytest.raises(planner.PlannerError):
            planner.parse_code(bad)


def test_all_four_logos_are_used():
    text = (ROOT / "tools" / "make_icons.py").read_text(encoding="utf-8")
    assert "Molt_{shape}simple.png" in text and "Molt_{shape}detailed.png" in text
    for name in ("Molt_square_simple", "Molt_square_detailed", "Molt_simple", "Molt_detailed"):
        assert (ROOT / "assets" / "brand" / "source" / (name + ".png")).is_file()
        assert name in (ROOT / "docs" / "icons.md").read_text(encoding="utf-8")
    ico = (ROOT / "assets" / "icons" / "Molt.ico").read_bytes()
    count = int.from_bytes(ico[4:6], "little")
    assert sorted((ico[6 + 16 * i] or 256) for i in range(count)) == [16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96, 256]


def test_planner_prompt_has_the_template():
    text = Path(core.DATA_DIR, "assistant", "PLANNER_PROMPT.md").read_text(encoding="utf-8")
    assert "DATA START" in text and "DATA END" in text and "fonts.googleapis" not in text


def test_real_tablet_properties():
    props = dict(l.split("=", 1) for l in (FIXTURES / "opd2404_coloros17_props.txt").read_text(encoding="utf-8").split("\n") if l)
    dev = core.Device(None, props)
    assert dev.sdk == 37 and dev.skin == "ColorOS 17.0" and dev.label == "OnePlus Pad Pro"
    assert any("ColorOS" in n for n in core.platform_notes(dev, True))


def test_state_schema_names():
    assert core.PLAN_SCHEMA == "molt-plan/1" and json.dumps(core.DEFAULT_SETTINGS).count("molt-settings/1") == 1
