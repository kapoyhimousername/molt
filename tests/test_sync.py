"""Import of exports and device tests, the exchange between the Android app and the PC, and locks that the user lifts."""
import json
import os
import re
import zipfile

import pytest

from molt import core, engine, knowledge, planner, sync
from molt.gui import demo


def machine(monkeypatch, run=True):
    """One installation of Molt that has read the simulated tablet."""
    monkeypatch.setattr(core.LOG, "path", None)
    env = demo.workspace()
    e = engine.Engine(lambda *_a: None, root=env.root, watch=False)
    core.OUT = e.text.append
    if run:
        e.do_doctor()
        e.do_check()
    e.env = env
    return e


def answer(e, package, name="A test"):
    core.OUT = e.text.append
    e.do_answer(json.dumps({"apps": [{"package": package, "name": name, "does": "Tests.", "lose": "Nothing.", "verdict": "offer", "source": "https://example.com"}]}))


def library(e):
    """{package: name} of the user's own entries and notes."""
    mine = core.read_json(os.path.join(e.ws.config_dir, "catalog_user.json"), default={})
    return {x.get("match") or x["package"]: x["name"] for x in mine.get("entries", []) + mine.get("notes", [])}


@pytest.fixture
def both(monkeypatch, tmp_path):
    add = {"com.example.mystery": {"path": "/system/app/M/M.apk", "system": True, "uid": 10555, "installed": True, "enabled": 0}, "com.example.riddle": {"path": "/system/app/R/R.apk", "system": True, "uid": 10556, "installed": True, "enabled": 0}}
    real = demo.state
    monkeypatch.setattr(demo, "state", lambda: (lambda s: dict(s, packages=dict(s["packages"], **add)))(real()))
    return machine(monkeypatch), machine(monkeypatch), str(tmp_path / "x.zip")


def test_an_export_goes_into_another_installation(both):
    a, b, path = both
    answer(a, "com.example.mystery")
    a.do_share(path)
    got = b.do_import_data(path)
    assert (got["new"], got["devices"], got["entries"]) == (1, 1, 1) and got["names"]
    assert library(b) == {"com.example.mystery": "A test"}
    assert b.do_import_data(path)["same"] == 1                      # the same file again brings nothing
    # what b exports holds the data of a, and a does not take its own data back
    b.do_share(path)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
    assert any(n.startswith("imported/%s/devices/" % knowledge.origin(a.ws)) for n in names)
    back = a.do_import_data(path)
    assert back["new"] == 1 and [x["origin"] for x in knowledge.imported(a.ws)] == [knowledge.origin(b.ws)]


def test_answers_alone_are_worth_an_export(both, tmp_path):
    """A PC on which only the answers of an LLM were imported has something for the Android app, although it never saw a device."""
    _a, b, path = both
    bare = core.Workspace(str(tmp_path / "bare"))
    bare.ensure()
    with pytest.raises(core.ToolError, match="nothing to export"):
        knowledge.export(bare, path)
    core.write_json(os.path.join(bare.config_dir, "catalog_user.json"), {"schema": "molt-catalog/1", "entries": [], "notes": [{"package": "com.example.mystery", "name": "A note", "does": "Tests.", "lose": "Nothing.", "source": "https://example.com", "keep": False}]})
    knowledge.export(bare, path)
    got = b.do_import_data(path)
    assert (got["new"], got["devices"], got["entries"]) == (1, 0, 1) and library(b) == {"com.example.mystery": "A note"}


def test_an_own_entry_wins(both):
    a, b, path = both
    answer(a, "com.example.mystery", "From a")
    answer(b, "com.example.mystery", "From b")
    a.do_share(path)
    assert b.do_import_data(path)["entries"] == 0
    assert library(b) == {"com.example.mystery": "From b"}


def test_own_apps_stay_out_of_imported_parts_too(both):
    a, b, path = both
    a.do_share(path)
    b.do_import_data(path)
    b.do_share(path, own=False)
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n).decode() for n in z.namelist()}
    assert not [n for n, t in files.items() if "com.taobao.taobao" in t and n.endswith(".csv")] or not planner.is_own({"package": "com.taobao.taobao"})


def test_a_test_of_the_first_program(both, tmp_path):
    """The tablet of the owner was tested with a program that wrote another form."""
    _a, b, path = both
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("result.json", json.dumps({"schema": "molt-device-test/1", "version": "2.0", "started": "2026-12-30T18:00:00+08:00", "device": {"name": "OnePlus Pad Pro", "model": "OPD2404", "brand": "oplus"}, "steps": [{"name": "Restart", "ok": True}], "restart": None}))
        z.writestr("packages.csv", "package,label,local,path,uid,version,installed,enabled,suspended,flags,known,locked\ncom.heytap.browser,Browser,,/product/a.apk,10100,1,True,0,False,SYSTEM,yes,\ncom.example.mine,Mine,,/data/app/~~Zx9_ab==/com.example.mine-Qw12345678901234567890==/base.apk,10200,1,True,0,False,HAS_CODE,,\n")
        z.writestr("commands.json", json.dumps({"whoami": {"code": 0, "text": "uid=2000(shell)"}}))
        z.writestr("settings.json", json.dumps({"secure": {"clock_seconds": "1"}}))
    got = b.do_import_data(path)
    assert (got["new"], got["devices"], got["tests"]) == (1, 1, 1) and got["names"] == ["OnePlus Pad Pro"]
    files = knowledge._stored(b.ws, knowledge.imported(b.ws)[0]["origin"])
    rows = {line.split(",")[0]: line for line in files["devices/oplus_opd2404/apps_all.csv"].split("\n")}
    assert "com.heytap.browser" in rows and "/data/app/com.example.mine/base.apk" in rows["com.example.mine"]


@pytest.mark.parametrize("files, words", [({"a.txt": "x"}, "no export"), ({"export.json": '{"schema": "other"}'}, "no export")])
def test_foreign_files_are_refused(both, files, words):
    _a, b, path = both
    with zipfile.ZipFile(path, "w") as z:
        for n, t in files.items():
            z.writestr(n, t)
    with pytest.raises(core.ToolError, match=words):
        b.do_import_data(path)
    with open(path, "w") as f:
        f.write("no zip")
    with pytest.raises(core.ToolError, match="no ZIP"):
        b.do_import_data(path)


def test_nothing_leaves_its_folder(both):
    _a, b, path = both
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("export.json", json.dumps({"schema": knowledge.SCHEMA, "origin": "aaaaaaaaaaaa", "at": "2027-01-01T00:00:00", "devices": []}))
        for bad in ("../../evil.json", "devices/../../evil.json", "imported/../../../config/settings.json", "config/settings.json", "/etc/evil"):
            z.writestr(bad, "{}")
    before = core.read_text(b.ws.settings_path)
    b.do_import_data(path)
    assert not [f for _d, _s, fs in os.walk(b.ws.root) for f in fs if "evil" in f] and os.listdir(os.path.join(b.ws.root, "imported", "aaaaaaaaaaaa")) == ["export.json"]
    assert json.loads(before)["devices"] == b.ws.settings()["devices"]


class Phone:
    """The device of the PC, with the content provider of the Android app of another installation behind it."""

    def __init__(self, engine_there):
        self.there, self.calls, self.files = engine_there, [], {}
        self.deaf = False       # the import fails on the device after the copy ended

    def shell(self, command, timeout=0):
        self.calls.append(command.split(" ")[1] if command.startswith("content") else command.split(" ")[0])
        if command.startswith("pm path"):
            return "package:/data/app/base.apk"
        m = re.search(r"content://com\.vinceretutal\.molt\.sync/(\w+)/([0-9a-f]{12})", command)
        if m.group(1) == "state":
            return "Row: noise\n" + json.dumps({"origin": knowledge.origin(self.there.ws), "mark": knowledge.fingerprint(self.there.ws, m.group(2)), "version": "2",
                                               "yours": next((x["at"] for x in knowledge.imported(self.there.ws) if x["origin"] == m.group(2)), "")})
        if self.deaf:
            return ""
        knowledge.import_zip(self.there.ws, self.files["/data/local/tmp/molt-sync.zip"], direct=True)
        return ""

    def read_bytes(self, command, timeout=0):
        asker = command.rsplit("/", 1)[1]
        path = os.path.join(self.there.ws.root, "out.zip")
        self.calls.append("export")
        try:
            knowledge.export(self.there.ws, path, leave_out=(asker,))
        except core.ToolError as e:
            return ("Error while accessing provider\njava.io.FileNotFoundException: %s" % e).encode()
        with open(path, "rb") as f:
            return f.read()

    def run(self, args, timeout=0):
        with open(args[1], "rb") as f, open(os.path.join(self.there.ws.root, "in.zip"), "wb") as g:
            g.write(f.read())
        self.files[args[2]] = os.path.join(self.there.ws.root, "in.zip")
        return 0, "", ""


def test_both_sides_learn_and_then_it_is_quiet(both):
    app, pc, _path = both
    answer(app, "com.example.mystery")
    answer(pc, "com.example.riddle")
    phone = Phone(app)
    first = sync.run(pc.ws, phone, "tablet")
    assert first["state"] == "done" and first["got"]["entries"] == 1 and first["sent"]
    for e in (app, pc):
        assert set(library(e)) == {"com.example.mystery", "com.example.riddle"}
    for _n in range(3):                                             # an entry that crossed can cause one more exchange, and then nothing moves
        last = sync.run(pc.ws, phone, "tablet")
    phone.calls.clear()
    assert last["state"] == "same" and sync.run(pc.ws, phone, "tablet")["state"] == "same" and "export" not in phone.calls


def test_a_new_app_without_data_still_gets_what_the_pc_knows(both, monkeypatch):
    """On 2027-01-01 the refusal of a fresh app ended the whole exchange, so the PC never sent anything."""
    _a, pc, _path = both
    answer(pc, "com.example.riddle")
    fresh = machine(monkeypatch, run=False)
    got = sync.run(pc.ws, Phone(fresh), "tablet")
    assert got["state"] == "done" and got["sent"] and not got["got"] and set(library(fresh)) == {"com.example.riddle"}
    assert sync.last(pc.ws)["at"]


def test_another_fault_of_the_app_is_asked_again(both):
    app, pc, _path = both
    phone = Phone(app)
    for _n in range(3):
        sync.run(pc.ws, phone, "tablet")
    answer(app, "com.example.mystery")
    phone.read_bytes = lambda *_a, **_k: b"Error while accessing provider"
    assert sync.run(pc.ws, phone, "tablet")["state"] == "silent"
    del phone.read_bytes
    got = sync.run(pc.ws, phone, "tablet")
    assert got["got"]["entries"] == 1


def test_a_file_that_the_app_lost_is_sent_again(both):
    app, pc, _path = both
    phone = Phone(app)
    phone.deaf = True
    assert sync.run(pc.ws, phone, "tablet")["sent"] and not knowledge.imported(app.ws)
    phone.deaf = False
    assert sync.run(pc.ws, phone, "tablet")["sent"] and knowledge.imported(app.ws)
    for _n in range(3):
        got = sync.run(pc.ws, phone, "tablet")
    assert got["state"] == "same"


def test_a_clock_that_was_set_back_loses_nothing(both):
    """A tablet can start with a wrong year after an empty battery. The exchange still takes its newest data, and a file picked by hand keeps its rule."""
    app, pc, path = both
    assert sync.run(pc.ws, Phone(app), "tablet")["got"]["new"] == 1
    note = os.path.join(pc.ws.root, "imported", knowledge.origin(app.ws), "export.json")
    core.write_json(note, dict(core.read_json(note), at="2036-01-01T00:00:00+08:00"))
    answer(app, "com.example.mystery")
    assert sync.run(pc.ws, Phone(app), "tablet")["got"]["entries"] == 1
    core.write_json(note, dict(core.read_json(note), at="2036-01-01T00:00:00+08:00"))
    app.do_share(path)
    assert pc.do_import_data(path)["same"] == 1
    assert knowledge._moment("2027-01-01T09:00:00+09:00") == knowledge._moment("2027-01-01T08:00:00.000+08:00")


def test_a_device_without_the_app_costs_one_question(both):
    class Bare:
        calls = 0

        def shell(self, _c, timeout=0):
            self.calls += 1
            return ""
    bare = Bare()
    assert sync.run(both[1].ws, bare, "x") == {"state": "none"} and bare.calls == 1


def test_a_lock_that_is_a_guess_can_be_lifted(monkeypatch):
    real = demo.state
    guess = {"com.example.wifi.helper": {"path": "/system/app/W/W.apk", "system": True, "uid": 10557, "installed": True, "enabled": 0}}
    monkeypatch.setattr(demo, "state", lambda: (lambda s: dict(s, packages=dict(s["packages"], **guess)))(real()))
    e = machine(monkeypatch)
    locked = {x["package"]: x for x in e.do_apps()["locked"]}
    assert locked["com.example.wifi.helper"]["lift"] and not locked["com.android.systemui"]["lift"]
    with pytest.raises(engine.Refused):
        e.do_lift("com.android.systemui")
    rows = {a["package"]: a for a in e.do_lift("com.example.wifi.helper")["apps"]}
    a = rows["com.example.wifi.helper"]
    assert a["careful"] and a["options"] == ["bg_restrict", "disable"] and a["level"] == 0
    run = e.do_review({"com.example.wifi.helper": "disable"})
    assert [i["status"] for i in run["items"]] == ["dry"]
    back = e.do_lift("com.example.wifi.helper", on=False)
    assert "com.example.wifi.helper" in {x["package"] for x in back["locked"]}
