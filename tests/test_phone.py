"""The part of the Android app that is written in Python."""
import importlib.util
import os

import pytest

SPEC = importlib.util.spec_from_file_location("molt_phone", os.path.join(os.path.dirname(__file__), "..", "android/app/src/main/python/molt_phone.py"))
phone = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(phone)


@pytest.mark.parametrize("command,reads", [
    ("dumpsys user", True), ('for p in a b; do echo "$p=$(getprop $p)"; done', True), ("for p in a; do echo \"@@ $p\"; dumpsys package $p 2>&1; cmd appops get $p 2>&1; done", True), ("cmd uimode night", True), ("cmd uimode night yes", False),
    ("settings get global a", True), ("settings put global a 1", False), ("pm list packages -f; pm disable x", False), ("dumpsys package x > /sdcard/a", False), ("pm uninstall --user 0 a.b", False), ("dumpsys x && reboot", False)])
def test_only_reading_is_repeated(command, reads):
    assert phone.only_reads(command) is reads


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
