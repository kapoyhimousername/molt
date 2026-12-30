"""The device test against the simulated tablet, with and without the restart, and what its file may hold."""
import json
import os
import zipfile

from molt import core, engine, knowledge, probe
from molt.gui import demo


def start(env):
    return engine.Engine(lambda *_a: None, root=env.root, watch=False)


def go(tmp_path, monkeypatch, change=None, **more):
    env = demo.workspace()
    env.patch(lambda s: (s["props"].update({"ro.serialno": "SECRET12345"}), s["settings"].setdefault("secure", {}).update(bluetooth_name="Vince's tablet", android_id="abcdef0123456789", clock_seconds="1", lock_screen_theme_id_os='{"info_widget":{"slogan":"my secret slogan"},"time_view":{"style_id":"s8"}}', long="hello world and more")))
    if change:
        env.patch(change)
    monkeypatch.setattr(core.LOG, "path", None)
    monkeypatch.setattr(core, "OUT", lambda *_a: None)
    e = start(env)
    p = probe.test(e, say=lambda *_a: None, step=lambda *_a: None, **more)
    path = str(tmp_path / probe.file_name(p.data))
    probe.save(e.ws, p.did, p.id, path)
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n).decode("utf-8") for n in z.namelist()}
    return env, p.data, files


def test_everything_is_tried_and_undone(tmp_path, monkeypatch):
    env, data, files = go(tmp_path, monkeypatch)
    assert [s for s in data["steps"] if not s["ok"]] == []
    assert [a["action"] for a in data["actions"]] == list(probe.STEPS) and all(a["same_as_before"] and not a["undo_failed"] for a in data["actions"])
    assert len(data["restart"]["apps"]) == 4 and not data["restart"]["undo_failed"] and not data["restart"]["open"]
    assert all(p["installed"] and p.get("enabled", 0) in (0, 1) and not p.get("suspended") for n, p in env.dev()["packages"].items() if n in probe.HARMLESS)
    assert "molt_test" not in json.dumps(env.dev()["settings"])
    assert set(data["ways"]) == {"helper", "switch"} and data["gaps"][0]["why"] == "restart"
    assert json.loads(files["export.json"])["kind"] == "device test"


def test_which_apps_the_rom_protects(tmp_path, monkeypatch):
    """Only apps without an icon are turned off, and each one is on again right away."""
    def labels(self, icons=96):
        core.write_json(os.path.join(self.ws.device_dir(self.did), "labels.json"), {p: {"label": p, "launcher": p == "com.heytap.browser"} for p in names})
    names = list(demo.state()["packages"])
    monkeypatch.setattr(engine.Engine, "names", labels)
    env, data, _files = go(tmp_path, monkeypatch, restart=False, change=lambda s: s["packages"]["com.heytap.pictorial"].update(refuse_disable="noroot"))
    got = data["refusals"]
    assert "com.heytap.browser" not in got and got["com.heytap.pictorial"]["status"] == "refused" and sum(x["status"] == "done" for x in got.values()) > 5
    assert not any(x["undo_failed"] for x in got.values()) and all(env.dev()["packages"][p].get("enabled", 0) in (0, 1) for p in got)


def test_nothing_personal_in_the_file(tmp_path, monkeypatch):
    _env, data, files = go(tmp_path, monkeypatch, restart=False)
    whole = "\n".join(files.values())
    for secret in ("SECRET12345", "MOCKSERIAL", "Vince's tablet", "abcdef0123456789", "hello world", "secret slogan"):
        assert secret not in whole
    base = next(n for n in files if n.endswith("settings.csv"))[:-12]
    assert "secure,clock_seconds,1," in files[base + "settings.csv"] and "secure,long,[20 characters]," in files[base + "settings.csv"]
    clock = json.loads(files[base + "facts.json"])["lock_clock"]
    assert clock["time_view"]["style_id"] == "s8" and "characters" in clock["info_widget"]["slogan"]
    assert files[base + "apps_all.csv"].count("\n") > 200 and data["restart"] is None


def test_a_managed_device_is_only_read(tmp_path, monkeypatch):
    _env, data, files = go(tmp_path, monkeypatch, change=lambda s: s.update(owners=[{"kind": "device", "package": "com.example.mdm", "user": 0}]))
    assert data["managed"] and data["actions"] == [] and data["restart"] is None
    assert next(t for n, t in files.items() if n.endswith("apps_all.csv")).count("\n") > 200


def test_a_cut_off_test_is_undone_by_the_next(tmp_path, monkeypatch):
    env = demo.workspace()
    e, quiet = start(env), {"say": lambda *_a: None, "step": lambda *_a: None}
    monkeypatch.setattr(core.LOG, "path", None)
    monkeypatch.setattr(core, "OUT", lambda *_a: None)

    def pulled(self, a):
        raise KeyboardInterrupt
    with monkeypatch.context() as m:
        m.setattr(probe.Probe, "undo", lambda self, a: [] if not a.rollback else pulled(self, a))
        try:
            probe.test(e, restart=False, **quiet)
            raise AssertionError("the test was not cut off")
        except KeyboardInterrupt:
            pass
    p = probe.test(e, restart=False, **quiet)
    assert p.data["leftovers"]["changes"] == 1 and p.data["leftovers"]["undo_failed"] == [] and len(p.data["leftovers"]["found"]) == 1
    assert all(a["same_as_before"] for a in p.data["actions"])
    assert len(knowledge.tests(e.ws, p.did)) >= 1


def test_the_android_app_goes_on_after_the_restart(monkeypatch):
    """On the phone the restart ends the app, so the test has two halves with a file between them."""
    env = demo.workspace()
    e, quiet = start(env), {"say": lambda *_a: None, "step": lambda *_a: None}
    monkeypatch.setattr(core.LOG, "path", None)
    monkeypatch.setattr(core, "OUT", lambda *_a: None)
    p = probe.Probe(e, quiet["say"], quiet["step"])
    p.connect()
    p.reading()
    p.packages()
    p.restart_begin()
    saved = knowledge.tests(e.ws, p.did)[p.id]
    assert saved["restart"]["open"] and not saved.get("finished")
    assert core.read_boot_id(p.adb) == saved["restart"]["boot_before"]  # the app shows first what to do after the restart, and then its button restarts
    p.adb.restart()
    q = probe.finish_test(start(env), p.id, **quiet)
    assert not q.data["restart"]["open"] and q.data["finished"] and all("survived" in x for x in q.data["restart"]["apps"]) and not q.data["restart"]["undo_failed"]


def test_no_app_with_data_is_uninstalled(tmp_path, monkeypatch):
    def only_the_browser(s):
        for p in probe.NO_DATA:
            s["packages"].pop(p, None)
    _env, data, _files = go(tmp_path, monkeypatch, change=only_the_browser, restart=False)
    assert [a["action"] for a in data["actions"]] == [x for x in probe.STEPS if x != "uninstall"]


def test_the_end_undoes_what_a_disconnection_left(tmp_path, monkeypatch):
    """Without the restart no later step undoes anything, so the end of the test does."""
    real, calls = probe.Probe.undo, []

    def undo(self, a):
        calls.append(1)
        if len(calls) == 2:  # the first one belongs to the leftovers of an earlier test
            raise core.ToolError("The device disconnected.")
        return real(self, a)
    monkeypatch.setattr(probe.Probe, "undo", undo)
    monkeypatch.setattr(probe.Probe, "refusals", lambda self: None)
    env, data, _files = go(tmp_path, monkeypatch, restart=False)
    assert [s["name"] for s in data["steps"] if not s["ok"]] == ["Silence, limit, suspend, turn off, uninstall"]
    assert data["last_undo"] == {"changes": 1, "undo_failed": []}
    app = env.dev()["packages"][next(p for p in probe.HARMLESS if p in env.dev()["packages"])]
    assert app.get("ops", {}).get("POST_NOTIFICATION", "allow") != "ignore"
