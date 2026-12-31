"""What real ROMs refused in the device tests of 2026-12-30, and what Molt does then."""
import json
import os
import re

import pytest

from molt import core, planner, present
from test_engine import desk  # noqa: F401  the engine with a simulated tablet

SYSTEM = {"path": "/system/app/X/X.apk", "state": "enabled", "system": "yes", "downloaded_type": "no", "uid": "10100", "uad_removal": ""}


def suggest(brand, sdk, *packages, helper=False, seen=None):
    catalog = planner.Catalog(core.read_json(os.path.join(core.DATA_DIR, "catalog.json")))
    skin = {"vivo": "OriginOS 7", "oplus": "ColorOS 17", "xiaomi": "HyperOS 3"}[brand]
    found = planner.candidates([dict(SYSTEM, package=p) for p in packages], {"brand": {"oplus": "OnePlus"}.get(brand, brand), "skin": skin, "sdk": sdk, "uninstall17": helper}, catalog, seen=seen)
    return {i["package"]: i for i in found["items"]}


def test_the_table_is_complete():
    for r in planner.ROMS:
        assert r["brand"] in ("vivo", "oplus", "xiaomi") and r["sdk"] >= 26 and r["name"] and r["tested"]
        assert set(r.get("refuses", {})) | set(r.get("refuses_all", ())) <= {"uninstall", "disable", "suspend"}
        assert all(p == p.lower() for names in r.get("refuses", {}).values() for p in names)
        for package, page in r.get("pages", {}).items():
            assert re.fullmatch(re.escape(package) + r"/\.[\w.]+", page["activity"]) and page["text"].endswith(".")


def test_hyperos_never_offers_turn_off_for_a_system_app():
    apps = suggest("xiaomi", 36, "com.miui.analytics", "com.miui.bugreport")
    assert len(apps) == 2
    for a in apps.values():
        assert a["action"] == "suspend" and "disable" not in a["options"] and {"suspend", "uninstall"} <= set(a["options"]) and "HyperOS 3 refuses to turn system apps off" in a["refuse"]


def test_originos_protects_only_some_apps():
    apps = suggest("vivo", 37, "com.vivo.magazine", "com.vivo.hiboard", "com.vivo.smartlife", helper=True)
    assert apps["com.vivo.magazine"]["options"] == ["mute", "bg_restrict"] and apps["com.vivo.magazine"]["action"] == "bg_restrict"
    assert apps["com.vivo.hiboard"]["action"] == "suspend" and "disable" not in apps["com.vivo.hiboard"]["options"]
    assert all("disable" in a["options"] and a["refuse"] == "" for p, a in apps.items() if p == "com.vivo.smartlife")


def test_the_test_of_this_very_device_counts(tmp_path):
    ws = core.Workspace(str(tmp_path))
    folder = os.path.join(ws.device_dir("x"), "tests")
    core.write_json(os.path.join(folder, "1.json"), {"device": {"build": "B1"}, "actions": [{"package": "com.a.b", "action": "suspend", "status": "refused"}], "refusals": {"com.a.c": {"status": "refused"}, "com.a.d": {"status": "done"}}})
    assert core.seen_refusals(ws, "x", "B1") == {"com.a.b": ["suspend"], "com.a.c": ["disable"]}
    assert core.seen_refusals(ws, "x", "B2") == {}  # another build can answer in another way
    a = suggest("oplus", 37, "com.coloros.weather2", seen={"com.coloros.weather2": ["disable"]})["com.coloros.weather2"]
    assert "disable" not in a["options"] and a["action"] != "disable"


def run(desk, choices):  # noqa: F811
    assert desk("doctor")[0] and desk("check")[0]
    ok, plan = desk("review", choices=choices)
    assert ok, plan
    ok, done = desk("apply", run=plan["run"])
    assert ok, done
    return done


@pytest.mark.parametrize("more, final, off", [({}, "suspend", True), ({"refuse_suspend": True}, "bg_restrict", False)])
def test_a_refused_turn_off_ends_in_the_strongest_change(desk, more, final, off):  # noqa: F811
    app = "com.heytap.browser"
    before = json.loads(json.dumps(desk.env.dev()["packages"][app]))
    desk.env.patch(lambda s: s["packages"][app].update(refuse_disable="noroot", **more))
    done = run(desk, {app: "disable"})
    item, now = done["items"][0], desk.env.dev()["packages"][app]
    assert item["final"] == final and item["status"] == "fallback_done" and bool(now.get("suspended")) is off
    assert now["appops"]["RUN_ANY_IN_BACKGROUND"] == "ignore"  # a suspended app may not work in the background either
    ok, back = desk("undo", packages=[app])
    now = desk.env.dev()["packages"][app]
    assert ok and not back["failed"] and not now.get("suspended") and now.get("appops", {}).get("RUN_ANY_IN_BACKGROUND", "default") == before.get("appops", {}).get("RUN_ANY_IN_BACKGROUND", "default")


def test_a_refused_uninstall_turns_the_app_off(desk):  # noqa: F811
    desk.env.patch(lambda s: s["packages"]["com.heytap.browser"].update(refuse_uninstall="Failure [-1000]"))
    item = run(desk, {"com.heytap.browser": "uninstall"})["items"][0]
    assert item["final"] == "disable" and item["status"] == "fallback_done"


def test_a_restart_that_lifts_the_limit(desk):  # noqa: F811
    """HyperOS 3 lifts one half of the limit at each restart. The run says so, and Repair does not report it for ever."""
    desk.env.patch(lambda s: s.update(reset_ops_on_boot=["RUN_ANY_IN_BACKGROUND"]))
    item = run(desk, {"com.heytap.browser": "bg_restrict"})["items"][0]
    assert item["final"] == "bg_restrict"
    ok, drift = desk("repair_check")
    assert ok and not drift["items"], drift
    state = core.read_json(os.path.join(desk.engine.ws.device_dir(desk.engine.did), "desired_state.json"))["packages"]["com.heytap.browser"]
    assert state["achieved"].count("RUN_ANY_IN_BACKGROUND") == 0 and "RUN_IN_BACKGROUND" in state["achieved"]
    assert any("each restart" in n for n in state["notes"])


def test_silent_apps_need_no_app_op():
    """All three ROMs answered a change of POST_NOTIFICATION with "allow". The permission decides since Android 13."""
    assert present.reached("mute", {"ops": {"RUN_ANY_IN_BACKGROUND": "ignore", "RUN_IN_BACKGROUND": "ignore", "POST_NOTIFICATION": "allow"}, "notifications": False}, 37)


def test_the_result_says_what_was_done_in_another_way(desk):  # noqa: F811
    desk.env.patch(lambda s: s["packages"]["com.heytap.browser"].update(refuse_disable="noroot"))
    done = run(desk, {"com.heytap.browser": "disable"})
    assert done["other"] == [{"name": "OPPO Browser", "text": "Molt suspended it, because the device refuses to turn it off."}] and not done["bad"]


def test_only_known_pages_are_opened(desk):  # noqa: F811
    assert desk("doctor")[0]
    ok, said = desk("open_page", package="com.heytap.browser")
    assert not ok and "no settings page" in said


def test_where_adb_comes_from(desk, monkeypatch):  # noqa: F811
    monkeypatch.setattr(core, "find_adb", lambda s: "/usr/bin/adb")
    if os.name != "nt" and not os.path.islink("/usr/bin/adb"):
        assert "from a package of your Linux" in desk.engine.adb_from()
    own = os.path.join(desk.engine.ws.root, "platform-tools", "adb")
    monkeypatch.setattr(core, "find_adb", lambda s: own)
    assert desk.engine.adb_from() == "Molt installed ADB in its own folder."


def test_linux_without_usb_rights_has_its_own_words():
    from molt import engine, link
    text = "List of devices attached\n1234abcd               no permissions (missing udev rules? user is in the plugdev group); see [http://developer.android.com/tools/device.html] usb:1-1.3 transport_id:1\n"
    assert link.parse_devices(text) == [("1234abcd", "no permissions")] and engine.STATES["no permissions"] == "norights"


DUMP = """ROLE STATE (dumpsys role):
{
  user_states=[
    {
      user_id=0
      roles=[
        {
          name=android.app.role.EMERGENCY
        }
        {
          name=android.app.role.DIALER
          holders=com.example.phone
        }
        {
          name=android.app.role.SMS
          holders=com.example.sms
        }
      ]
    }
    {
      user_id=10
      roles=[
        {
          name=android.app.role.BROWSER
          holders=com.example.work
        }
      ]
    }
  ]
}"""


class Old:
    """A device that does not know "cmd role get-role-holders"."""
    def __init__(self, answers):
        self.answers = answers

    def shell(self, command, timeout=0):
        return next((a for q, a in self.answers.items() if command.startswith(q)), "")


def test_android_12_and_older_still_lock_the_apps_for_calls_and_messages():
    adb = Old({"cmd role": "Unknown command: get-role-holders\nRole manager (role) commands:", "dumpsys role": DUMP})
    assert core.collect_roles(adb, 31) == {"com.example.phone": "role dialer", "com.example.sms": "role sms"}


def test_android_8_and_9_keep_the_apps_for_calls_and_messages_in_settings():
    adb = Old({"settings get secure dialer": "com.example.phone\n", "settings get secure sms": "null", "settings get secure assistant": "com.example.help/.Main"})
    assert core.collect_roles(adb, 28) == {"com.example.phone": "role dialer", "com.example.help": "role assistant"}
