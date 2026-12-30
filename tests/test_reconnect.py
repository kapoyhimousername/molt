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
