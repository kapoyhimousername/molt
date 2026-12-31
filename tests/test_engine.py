"""The engine against a simulated tablet, with the same requests that the window sends."""
import json
import os
import queue
import shutil
import sys

import pytest

from molt import core, engine, selftest


@pytest.fixture
def desk(tmp_path):
    env = selftest.Env()
    st = selftest.coloros_state()
    st["appops_blocked"] = False
    env.use_device(st)
    events, answers = [], queue.Queue()

    def emit(kind, data):
        (answers.put(data) if kind == "reply" else events.append((kind, data)))
    e = engine.Engine(emit, root=env.root, watch=False)
    saved = core.OUT, core.EVENT, core.LOG.path, core.LOG.echo
    e.start()

    def ask(name, **data):
        e.call(name, 1, **data)
        r = answers.get(timeout=120)
        return r["ok"], r["data"]
    ask.events, ask.env, ask.engine = events, env, e
    yield ask
    e.stop()
    core.OUT, core.EVENT, core.LOG.path, core.LOG.echo = saved
    shutil.rmtree(env.root, ignore_errors=True)


def test_boot_and_device(desk):
    ok, d = desk("boot")
    assert ok and d["device"]["name"] == "OnePlus Pad Pro" and d["connection"]["state"] == "usb"
    steps = [x["name"] for k, x in desk.events if k == "boot" and x["state"] != "run"]
    assert steps == ["files", "adb", "device"]
    assert d["device"]["ready"] is False and d["device"]["last"] is None


def test_locked_until_the_setup_is_done(desk):
    ok, said = desk("check")
    assert not ok and "setup of this device" in said
    ok, d = desk("doctor")
    assert ok and d["device"]["ready"] and d["device"]["limits"] == "accepted"


def test_a_whole_run(desk):
    desk("doctor")
    ok, d = desk("check")
    assert ok, d
    apps = {a["package"]: a for a in d["apps"]}
    assert apps["com.heytap.browser"]["name"] == "OPPO Browser" and apps["com.heytap.browser"]["state"] == "on"
    assert any(p["package"] == "com.oplus.olc" or p["why"] for p in d["locked"])
    ok, plan = desk("review", choices={"com.heytap.browser": "disable", "com.heytap.market": "mute"}, settings=["S1"])
    assert ok and plan["total"] == 3 and desk.env.dev()["packages"]["com.heytap.browser"]["enabled"] == 0
    ok, done = desk("apply", run=plan["run"])
    assert ok and done["good"] == 3 and done["bad"] == [] and os.path.isfile(done["report"])
    kinds = [k for k, _x in desk.events]
    assert kinds.count("item") >= 2 and [x["name"] for k, x in desk.events if k == "phase"][-3:] == ["restart", "check", "measure"]
    ok, d = desk("check")
    apps = {a["package"]: a for a in d["apps"]}
    assert apps["com.heytap.browser"]["group"] == "done" and apps["com.heytap.browser"]["by"] == "Molt"
    ok, history = desk("history")
    assert ok and {i["package"] for r in history for i in r["items"]} == {"com.heytap.browser", "com.heytap.market", "wifi_scan_always_enabled"}
    ok, back = desk("undo", packages=["com.heytap.browser", "wifi_scan_always_enabled"])
    assert ok and not back["failed"] and desk.env.dev()["packages"]["com.heytap.browser"]["enabled"] == 1
    assert [i["package"] for r in back["history"] for i in r["items"]] == ["com.heytap.market"]


def test_repair_after_an_update(desk):
    desk("doctor")
    ok, r = desk("repair_check")
    assert ok and r["never"]
    desk("check")
    ok, plan = desk("review", choices={"com.heytap.browser": "disable"})
    desk("apply", run=plan["run"])
    desk.env.patch(lambda s: s["packages"]["com.heytap.browser"].update(enabled=0))
    ok, r = desk("repair_check")
    assert ok and [i["name"] for i in r["items"]] == ["OPPO Browser"]
    ok, r = desk("repair")
    assert ok and r["good"] == 1 and desk.env.dev()["packages"]["com.heytap.browser"]["enabled"] == 3


def test_export_and_import(desk, tmp_path):
    desk("doctor")
    desk("check")
    ok, plan = desk("review", choices={"com.heytap.browser": "disable", "com.heytap.market": "mute"})
    desk("apply", run=plan["run"])
    path = str(tmp_path / "choice.json")
    ok, _p = desk("export", path=path)
    assert ok and json.load(open(path, encoding="utf-8"))["apps"] == {"com.heytap.browser": "disable", "com.heytap.market": "mute"}
    desk("undo", packages=["com.heytap.browser"])
    desk("check")
    ok, got = desk("import", path=path)
    assert ok and got["choices"] == {"com.heytap.browser": "disable"} and got["done"] == 1


def test_wrong_requests(desk):
    desk("doctor")
    desk("check")
    for choices in ({}, {"com.oplus.camera.none": "disable"}, {"com.heytap.market": "uninstall"}):
        ok, said = desk("review", choices=choices)
        assert not ok and isinstance(said, str)
    ok, said = desk("does_not_exist")
    assert not ok and "fault" in said


def test_setup_steps_have_every_part():
    guide = core.read_json(engine.SETUP_FILE)
    brands = [b[0] for b in guide["brands"]]
    for s in guide["steps"]:
        assert s["title"] and s["check"] and ("any" in s["lines"] or set(s["brands"]) <= set(s["lines"]))
    e = engine.Engine(lambda *a: None, root=None if sys.platform == "none" else os.path.join(os.path.dirname(__file__), "..", "build", "none"), watch=False)
    for b in brands:
        en, zh = e.do_setup(brand=b, locale="en-US"), e.do_setup(brand=b, locale="zh-CN")
        assert len(en["steps"]) == (8 if b == "oplus" else 7)
        assert "*Settings* (设置)" in en["steps"][1]["lines"][0] and "*设置* (Settings)" in zh["steps"][1]["lines"][0]
        assert "|" not in json.dumps([en["steps"], zh["steps"], en["after"]])
        assert any("Android 8 or newer" in x for x in en["works"])


def test_android_17_uninstall_only_with_the_switch(desk, monkeypatch):
    asked = []

    def helper(device, package):
        asked.append(package)
        desk.env.patch(lambda s: s["packages"][package].update(installed=False))
        return {"ok": True}
    monkeypatch.setattr(core.onphone, "uninstall17", helper)
    desk.env.patch(lambda s: (s["props"].update({"ro.build.version.sdk": "37", "ro.build.version.release": "17"}), s["packages"]["com.heytap.browser"].update(refuse_uninstall="Failure [DELETE_FAILED_INTERNAL_ERROR]")))
    desk("doctor")
    for on in (False, True):
        assert desk("option", key="android17_uninstall", value=on) == (True, on)
        ok, listed = desk("check")
        assert ("uninstall" in next(a for a in listed["apps"] if a["package"] == "com.heytap.browser")["options"]) is on
        if not on:
            continue
        ok, plan = desk("review", choices={"com.heytap.browser": "uninstall"})
        assert ok, plan
        ok, done = desk("apply", run=plan["run"])
        assert ok and done["items"][0]["final"] == "uninstall" and asked
        ok, back = desk("undo", packages=["com.heytap.browser"])
        assert ok and not back["failed"] and desk.env.dev()["packages"]["com.heytap.browser"]["installed"]
    assert asked == ["com.heytap.browser"]


def test_first_installation_asks_for_the_fingerprint(desk, monkeypatch, tmp_path):
    from molt import official
    entry = dict(official.find("solcube"), certificate=None)
    monkeypatch.setattr(official, "find", lambda name: entry)
    monkeypatch.setattr(official, "latest", lambda e, abi: {"id": e["id"], "name": e["name"], "version": "1"})
    apk = os.path.join(desk.env.root, "downloads", "x.apk")
    os.makedirs(os.path.dirname(apk))
    open(apk, "w").close()
    monkeypatch.setattr(official, "download", lambda r, folder, progress: apk)
    monkeypatch.setattr(official, "package_name", lambda p: entry["package"])
    monkeypatch.setattr(official, "certificate", lambda p: "ab" * 32)
    monkeypatch.setattr(official, "install", lambda adb, p: {"ok": True})
    ok, got = desk("official_get", id="solcube")
    assert ok and got["check"]["confirm"]
    assert desk("official_install", id="solcube", apk=apk)[0] is False
    assert desk("official_install", id="solcube", apk="/etc/hosts", accept="ab" * 32)[0] is False
    assert desk("official_install", id="solcube", apk=apk, accept="ab" * 32)[0] is True
    assert desk("official_get", id="solcube")[1]["check"]["confirm"] is False
    monkeypatch.setattr(official, "certificate", lambda p: "cd" * 32)
    assert desk("official_get", id="solcube")[0] is False
