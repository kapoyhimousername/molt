"""The device test against the simulated tablet, with and without the restart, and what its file may hold."""
import json
import zipfile

from molt import core, probe
from molt.gui import demo


def go(tmp_path, monkeypatch, change=None, **more):
    env = demo.workspace()
    env.patch(lambda s: (s["props"].update({"ro.serialno": "SECRET12345"}), s["settings"].setdefault("secure", {}).update(bluetooth_name="Vince's tablet", android_id="abcdef0123456789", clock_seconds="1", lock_screen_theme_id_os='{"info_widget":{"slogan":"my secret slogan"},"time_view":{"style_id":"s8"}}', long="hello world and more")))
    if change:
        env.patch(change)
    monkeypatch.setattr(core.LOG, "path", None)
    path, data = probe.run(core.Workspace(env.root), say=lambda *_a: None, ask=lambda q: True, folder=str(tmp_path), **more)
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n).decode("utf-8") for n in z.namelist()}
    return env, data, files


def test_everything_is_tried_and_undone(tmp_path, monkeypatch):
    env, data, files = go(tmp_path, monkeypatch)
    assert [s["name"] for s in data["steps"] if not s["ok"]] == []
    assert [a["action"] for a in data["actions"]] == list(probe.STEPS) and all(a["same_as_before"] and not a["undo_failed"] for a in data["actions"])
    assert len(data["restart"]["apps"]) == 4 and not data["restart"]["undo_failed"]
    assert all(p["installed"] and p.get("enabled", 0) in (0, 1) and not p.get("suspended") for n, p in env.dev()["packages"].items() if n in probe.HARMLESS)
    assert "molt_test" not in json.dumps(env.dev()["settings"])


def test_nothing_personal_in_the_file(tmp_path, monkeypatch):
    _env, data, files = go(tmp_path, monkeypatch, restart=False)
    whole = "\n".join(files.values())
    for secret in ("SECRET12345", "MOCKSERIAL", "Vince's tablet", "abcdef0123456789", "hello world", "secret slogan"):
        assert secret not in whole
    settings = json.loads(files["settings.json"])
    assert settings["secure"]["clock_seconds"] == "1" and settings["secure"]["long"] == "[20 characters]"
    assert data["lock_clock"]["time_view"]["style_id"] == "s8" and "characters" in data["lock_clock"]["info_widget"]["slogan"]
    assert files["packages.csv"].count("\n") > 200 and data["restart"] is None


def test_a_managed_device_is_only_read(tmp_path, monkeypatch):
    _env, data, _files = go(tmp_path, monkeypatch, change=lambda s: s.update(owners=[{"kind": "device", "package": "com.example.mdm", "user": 0}]))
    assert data["managed"] and data["actions"] == [] and data["restart"] is None


def test_a_cut_off_test_is_undone_by_the_next(tmp_path, monkeypatch):
    env = demo.workspace()
    ws, ask = core.Workspace(env.root), lambda q: True
    monkeypatch.setattr(core.LOG, "path", None)

    def pulled(self, a):
        raise KeyboardInterrupt
    with monkeypatch.context() as m:
        m.setattr(probe.Probe, "undo", lambda self, a: [] if not a.rollback else pulled(self, a))
        try:
            probe.run(ws, say=lambda *_a: None, ask=ask, folder=str(tmp_path), restart=False)
            raise AssertionError("the test was not cut off")
        except KeyboardInterrupt:
            pass
    _path, data = probe.run(ws, say=lambda *_a: None, ask=ask, folder=str(tmp_path), restart=False)
    assert data["leftovers"]["changes"] == 1 and data["leftovers"]["undo_failed"] == [] and len(data["leftovers"]["found"]) == 1
    assert all(a["same_as_before"] for a in data["actions"])


def test_no_app_with_data_is_uninstalled(tmp_path, monkeypatch):
    def only_the_browser(s):
        for p in probe.NO_DATA:
            s["packages"].pop(p, None)
    _env, data, _files = go(tmp_path, monkeypatch, change=only_the_browser, restart=False)
    assert [a["action"] for a in data["actions"]] == [x for x in probe.STEPS if x != "uninstall"]
