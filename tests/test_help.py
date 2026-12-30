"""The manual inside the apps, "adb in every terminal", and the Android app from the PC."""
import os
import sys
from pathlib import Path

import pytest

from molt import adbtools, core, engine, helptext

ROOT = Path(__file__).parent.parent


def test_the_copy_is_the_manual():
    assert (ROOT / "docs/guide.md").read_bytes() == (ROOT / "src/molt/data/guide.md").read_bytes(), "Run python tools/make_manual.py"


@pytest.mark.parametrize("where", ["pc", "phone"])
def test_chapters(where):
    got = helptext.load(where)
    ids = [c["id"] for c in got["chapters"]]
    assert len(ids) == len(set(ids)) and all(c["blocks"] for c in got["chapters"])
    assert set(got["pages"].values()) - ({"extras"} if where == "pc" else set()) <= set(ids)
    assert {"all", where, "test"} == {c["part"] for c in got["chapters"]}
    text = str([c["blocks"] for c in got["chapters"]])
    assert "**" not in text and "`" not in text and "](" not in text
    table = next(b for c in got["chapters"] if c["id"] == "what-to-test" for b in c["blocks"] if b["kind"] == "table")
    assert all(len(r) == len(table["head"]) for r in table["rows"]) and len(table["rows"]) >= 10


def test_names_in_the_manual_exist_in_the_apps():
    """A renamed button has to be renamed in the manual too."""
    qml = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "src/molt/gui/qml").rglob("*.qml"))
    kotlin = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "android/app/src/main").rglob("*.kt"))
    for name in ("Check for bloat", "Copy question", "Paste answer", "Something broke", "Several at once", "Save the approved state", "Use a saved state", "Export for an AI"):
        assert "**%s**" % name in (ROOT / "docs/guide.md").read_text(encoding="utf-8")
        assert name in qml and name in kotlin, name
    assert "Install Molt on the device" in qml and "adb in every terminal" in qml


@pytest.mark.skipif(os.name == "nt", reason="links are for Linux")
def test_adb_link(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    folder = tmp_path / "platform-tools"
    folder.mkdir()
    (folder / "adb").write_text("")
    adbtools.add_to_path(str(folder))
    assert adbtools.path_state(str(folder))["on"] and not (tmp_path / ".local/bin/fastboot").exists()
    adbtools.remove_from_path(str(folder))
    assert not os.path.lexists(tmp_path / ".local/bin/adb")
    (tmp_path / ".local/bin/adb").write_text("another program")
    with pytest.raises(adbtools.AdbSetupError):
        adbtools.add_to_path(str(folder))
    adbtools.remove_from_path(str(folder))
    assert (tmp_path / ".local/bin/adb").read_text() == "another program"


@pytest.mark.skipif(sys.platform != "win32", reason="the registry is for Windows")
def test_adb_in_the_user_path(tmp_path, monkeypatch):
    kept = {"v": ("%USERPROFILE%\\bin;C:\\Tools", 2)}
    monkeypatch.setattr(adbtools, "_user_path", lambda: kept["v"])
    monkeypatch.setattr(adbtools, "_save_user_path", lambda v, k: kept.update(v=(v, k)))
    adbtools.add_to_path(str(tmp_path))
    adbtools.add_to_path(str(tmp_path) + "\\")
    assert kept["v"] == ("%USERPROFILE%\\bin;C:\\Tools;" + str(tmp_path), 2) and adbtools.path_state(str(tmp_path))["on"]
    adbtools.remove_from_path(str(tmp_path))
    assert kept["v"] == ("%USERPROFILE%\\bin;C:\\Tools", 2)


def test_the_android_app_from_the_pc(monkeypatch, tmp_path):
    from molt.gui import demo
    env = demo.workspace()
    e = engine.Engine(lambda *_a: None, root=env.root, watch=False)
    e.do_doctor()
    assert e.do_phone_app() == {"shipped": False, "installed": ""}
    with pytest.raises(engine.Refused, match="Choose the file"):
        e.do_phone_app(install=True)
    seen = []
    monkeypatch.setattr(engine.official, "certificate", lambda _p: seen[-1])
    monkeypatch.setattr(engine.official, "package_name", lambda _p: core.PHONE_APP)
    monkeypatch.setattr(engine.official, "install", lambda _adb, _apk: {"ok": True})
    seen.append("aa" * 32)
    e.do_phone_app(str(tmp_path / "Molt-android.apk"), install=True)
    seen.append("bb" * 32)
    with pytest.raises(engine.official.OfficialError, match="another certificate"):
        e.do_phone_app(str(tmp_path / "Molt-android.apk"), install=True)
