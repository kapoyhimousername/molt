"""ColorOS 17 drops the USB connection after the first unlock that follows a restart. Seen on the owner's OnePlus Pad Pro on 2026-12-30."""
import subprocess

import pytest

from molt import core


class Port:
    """Answers like adb. "away" is the number of calls for which the device is gone."""

    def __init__(self, away, message=b"error: device 'X1' not found\n"):
        self.away, self.message, self.done = away, message, []

    def __call__(self, full, **_k):
        args = full[3:] if "-s" in full else full[1:]
        if self.away > 0 and len(self.done):
            self.away -= 1
            return subprocess.CompletedProcess(full, 1, b"", self.message)
        if args[0] == "get-state":
            return subprocess.CompletedProcess(full, 0, b"device\n", b"")
        self.done.append(args[1])
        return subprocess.CompletedProcess(full, 0, args[1].replace("echo ", "").encode() + b"\n", b"")


@pytest.fixture
def adb(monkeypatch):
    monkeypatch.setattr(core.time, "sleep", lambda _s: None)
    a = core.Adb({"adb_command": ["adb"]})
    a.serial = "X1"
    return a


def test_a_command_that_never_arrived_is_sent_again(adb, monkeypatch):
    port, seen = Port(5), []
    monkeypatch.setattr(core.subprocess, "run", port)
    monkeypatch.setattr(core, "EVENT", lambda kind, **d: seen.append(d.get("name")))
    assert adb.shell("echo one").strip() == "one" and adb.shell("pm unsuspend x").strip() == "pm unsuspend x"
    assert port.done == ["echo one", "echo back", "pm unsuspend x"] and seen == ["reconnect", "back"] and adb.gaps[0]["why"] == "connection lost"


def test_a_command_that_may_have_run_is_not_sent_again(adb, monkeypatch):
    port = Port(1, b"error: closed\n")
    monkeypatch.setattr(core.subprocess, "run", port)
    adb.shell("echo one")
    with pytest.raises(core.ToolError, match="disconnected"):
        adb.shell("pm uninstall x")
    assert port.done == ["echo one"]


def test_a_device_that_was_never_there_does_not_wait(adb, monkeypatch):
    port = Port(1)
    port.done.append("")
    monkeypatch.setattr(core.subprocess, "run", port)
    with pytest.raises(core.ToolError, match="disconnected"):
        adb.shell("echo one")
    assert port.done == [""]


def test_the_user_gets_the_way_out_when_the_cable_stays_silent(adb, monkeypatch):
    """ColorOS 17 turned USB debugging off after a restart until the cable was plugged in again (OnePlus Pad Pro, 2026-12-30)."""
    port, seen, said = Port(25), [], []
    clock = iter(range(0, 9000, 4))
    monkeypatch.setattr(core.subprocess, "run", port)
    monkeypatch.setattr(core.time, "time", lambda: next(clock))
    monkeypatch.setattr(core, "EVENT", lambda kind, **d: seen.append(d.get("name")))
    monkeypatch.setattr(core, "OUT", said.append)
    adb.shell("echo one")
    adb.shell("pm unsuspend x")
    assert seen == ["reconnect", "replug", "back"] and adb.gaps[0]["steps"] == ["server", "replug"] and "File transfer" in " ".join(said)


def test_a_question_is_asked_again_once_after_error_closed(adb, monkeypatch):
    """The keyboard test on the owner's tablet ended with "error: closed" 15 seconds after its restart, while it read one app (2027-01-01)."""
    port = Port(1, b"error: closed\n")
    monkeypatch.setattr(core.subprocess, "run", port)
    adb.shell("echo one")
    assert adb.shell("dumpsys package com.example").strip() == "dumpsys package com.example"
    assert port.done == ["echo one", "echo back", "dumpsys package com.example"]


def test_what_counts_as_a_question():
    for text in ("dumpsys package com.example", "getprop ro.serialno", "pm list packages --user 0 -d", "settings get secure default_input_method", "ime list -a", "cat /proc/uptime", "am get-started-user-state 0", "cmd appops get --user 0 a.b RUN_IN_BACKGROUND", "wm size", "dumpsys battery"):
        assert core.ONLY_READS.fullmatch(text), text
    for text in ("pm uninstall x", "settings put secure a b", "ime set a/b", "cmd appops set --user 0 a.b X ignore", "wm size 720x1600", "dumpsys deviceidle whitelist +a.b", "dumpsys battery unplug", "dumpsys battery; pm uninstall x", "cat /a > /b", "getprop $(reboot)", "am start x", "svc power reboot", "pm path x\npm uninstall x"):
        assert not core.ONLY_READS.fullmatch(text), text


class Dead(Port):
    """One connection is listed, and no command on it ends. On 2027-01-01 the window waited 104 seconds for it."""

    def __init__(self, dead, rows):
        super().__init__(0)
        self.dead, self.rows, self.limits = dead, rows, []

    def __call__(self, full, timeout=0, **_k):
        if "devices" in full:
            return subprocess.CompletedProcess(full, 0, ("List of devices attached\n" + "".join("%s\tdevice\n" % r for r in self.rows)).encode(), b"")
        if full[2] in self.dead:
            self.limits.append(timeout)
            raise subprocess.TimeoutExpired(full, timeout)
        return subprocess.CompletedProcess(full, 0, b"SAME\n", b"")


def test_a_dead_cable_does_not_hide_the_working_wifi(adb, monkeypatch):
    port = Dead(["X1"], ["X1", "192.168.1.5:40000"])
    monkeypatch.setattr(core.subprocess, "run", port)
    assert adb.connect() and adb.serial == "192.168.1.5:40000" and max(port.limits) <= 25


def test_a_dead_connection_says_what_to_do(adb, monkeypatch):
    monkeypatch.setattr(core.subprocess, "run", Dead(["X1", "192.168.1.5:40000"], ["X1", "192.168.1.5:40000"]))
    with pytest.raises(core.ToolError, match="does not answer. Unplug the cable"):
        adb.connect()
    monkeypatch.setattr(core.subprocess, "run", Dead(["X1"], ["X1"]))
    adb.connect()
    with pytest.raises(core.ToolError, match="does not answer. Unplug the cable"):
        adb.device_key()
