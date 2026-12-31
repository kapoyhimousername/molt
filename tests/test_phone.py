"""The part of the Android app that is written in Python."""
import importlib.util
import os
import re

import pytest

SPEC = importlib.util.spec_from_file_location("molt_phone", os.path.join(os.path.dirname(__file__), "..", "android/app/src/main/python/molt_phone.py"))
phone = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(phone)


@pytest.mark.parametrize("command,reads", [
    ("dumpsys user", True), ('for p in a b; do echo "$p=$(getprop $p)"; done', True), ("for p in a; do echo \"@@ $p\"; dumpsys package $p 2>&1; cmd appops get $p 2>&1; done", True), ("cmd uimode night", True), ("cmd uimode night yes", False),
    ("settings get global a", True), ("settings put global a 1", False), ("pm list packages -f; pm disable x", False), ("dumpsys package x > /sdcard/a", False), ("pm uninstall --user 0 a.b", False), ("dumpsys x && reboot", False)])
def test_only_reading_is_repeated(command, reads):
    assert phone.only_reads(command) is reads


def test_the_app_ships_every_file_that_the_engine_reads():
    here = os.path.join(os.path.dirname(__file__), "..")
    with open(os.path.join(here, "android/app/build.gradle.kts"), encoding="utf-8") as f:
        left_out = re.findall(r'exclude\((.*?)\)', f.read())
    assert left_out == ['"molt/gui/**", "**/__pycache__/**", "molt/data/brand/app/**"']
    for folder, _dirs, files in os.walk(os.path.join(here, "src/molt")):
        for name in files if "gui" not in folder else []:
            if name.endswith(".py"):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    assert "brand/app" not in f.read() or name in ("selftest.py", "mock_adb.py"), name


class Result:
    def __init__(self, code, out=b""):
        self.code, self.out = code, out

    def getCode(self):  # noqa: N802
        return self.code

    def getOut(self):  # noqa: N802
        return self.out

    def getErr(self):  # noqa: N802
        return b"why"


class Host:
    def __init__(self, *codes):
        self.codes, self.said = list(codes), []

    def reconnect(self):
        return True

    def exec(self, command, _millis):
        self.said.append(command)
        return Result(self.codes.pop(0), b"text")


def test_a_broken_read_is_tried_once_more():
    h = Host(-1, 0)
    assert phone.Phone(h).shell("dumpsys user", 5) == (0, b"text", b"why") and len(h.said) == 2
    h = Host(-1)
    assert phone.Phone(h).shell("pm disable-user --user 0 a.b", 5)[0] == 1 and len(h.said) == 1


def test_the_restart_lets_android_save_first():
    from molt import core
    from molt.gui import demo
    env = demo.workspace()
    _s, adb, _dev, _did = core.new_context(core.Workspace(env.root))
    adb.shell("pm disable-user --user 0 com.heytap.browser")
    adb.restart()
    assert "com.heytap.browser" in adb.shell("pm list packages --user 0 -d")
    env.patch(lambda s: s.update(no_svc=True))
    adb.restart()  # a ROM without that command still restarts
    assert env.dev()["boots"] == 2


def test_setup_says_which_devices_work():
    """The app needs Android 11, and a PC accepts a device with Android 8. Each place shows its own text."""
    got = phone.PhoneEngine.__new__(phone.PhoneEngine).do_setup("oplus", 36, "en-US")
    assert [s["id"] for s in got["steps"]] == ["unlock", "wireless", "pair", "limits", "read"]
    assert any("Android 11 or newer" in x for x in got["works"]) and not any("Android 8 or newer" in x for x in got["works"])
