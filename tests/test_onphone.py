"""The helper on the device: copying, reading the answers, icons and the removal on Android 17. The device is a script."""
import base64
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

from molt import core, onphone

ROOT = Path(__file__).resolve().parents[1]
JAR = Path(onphone.DATA, "molt-helper.jar")
PNG = onphone.PNG + b"picture"
ICON = base64.b64encode(PNG).decode()


def line(**data):
    return json.dumps(data)


# Two rows as the helper gave them on Android 17, with shorter icons.
PHONE = line(package="com.android.phone", version="17", versionCode=37, firstInstall=1230768000000, installer=None, system=True, installed=True, suspended=False,
             enabled="default", launcher=False, label="\u7535\u8bdd\u670d\u52a1", local="Phone Services", icon=ICON)
EGG = line(package="com.android.egg", version="1.0", versionCode=12, firstInstall=0, installer=None, system=True, installed=False, suspended=False,
           enabled="default", launcher=False, label="Android Easter Egg", icon=None)
TOTAL, DONE = line(total=2, version="1.0.0", locale="en-US", context=True), line(done=2)


class Device:
    """adb as a Python script. It prints the given text and ends."""
    serial = "TEST"
    open = core.Adb.open

    def __init__(self, tmp_path, text="", err="", there=True, run=(0, "", ""), wait=0):
        self.commands, self.pushed, self.answer = [], [], run
        self.hash = onphone.record()["sha256"] if there else ""
        script = tmp_path / "adb.py"
        script.write_text("import sys, time\nassert sys.argv[1:4] == ['-s', 'TEST', 'shell'] and len(sys.argv) == 5\n"
                          "open(%r, 'a').write(sys.argv[4])\nsys.stdout.buffer.write(%r)\nsys.stdout.flush()\nsys.stderr.write(%r)\nsys.stderr.flush()\ntime.sleep(%r)\n"
                          % (str(tmp_path / "started"), text.encode(), err, wait), encoding="utf-8")
        self.base = [sys.executable, str(script)]

    def shell(self, command, timeout=120):
        self.commands.append(command)
        if command.startswith("sha256sum"):
            return "%s  %s" % (self.hash, onphone.REMOTE) if self.hash else "sha256sum: %s: No such file or directory" % onphone.REMOTE
        return ""

    def run(self, args, timeout=120):
        if args[0] == "push":
            self.pushed.append(args)
            if self.answer[0] == 0:
                self.hash = hashlib.sha256(Path(args[1]).read_bytes()).hexdigest()
        else:
            self.commands.append(args[1])
        return self.answer


# ---------------------------------------------------------------- the shipped file

def test_record_fits_the_jar_and_the_source():
    r = onphone.record()
    assert hashlib.sha256(JAR.read_bytes()).hexdigest() == r["sha256"] and JAR.stat().st_size == r["size"]
    spec = importlib.util.spec_from_file_location("helper_build", ROOT / "helper" / "build.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    assert build.source_hash() == r["source_sha256"], "helper/ has changed. Run helper/build.py."


def test_jar_is_deterministic(tmp_path):
    spec = importlib.util.spec_from_file_location("helper_build", ROOT / "helper" / "build.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    import zipfile
    with zipfile.ZipFile(JAR) as z:
        assert sorted(z.namelist()) == ["NOTICE.txt", "classes.dex"]
        assert z.read("classes.dex")[:4] == b"dex\n" and b"Alexander Chernyshev" in z.read("NOTICE.txt")
        files = {n: z.read(n) for n in z.namelist()}
    build.write_jar(tmp_path / "again.jar", files)
    assert (tmp_path / "again.jar").read_bytes() == JAR.read_bytes()


# ---------------------------------------------------------------- copying

def test_push_only_when_needed(tmp_path):
    d = Device(tmp_path)
    assert onphone.push(d) is False and d.pushed == []
    d = Device(tmp_path, there=False)
    assert onphone.push(d) is True and d.pushed == [["push", str(JAR), onphone.REMOTE]]
    onphone.clean(d)
    assert d.commands[-1] == "rm -f " + onphone.REMOTE


def test_push_reports_a_refusal(tmp_path):
    with pytest.raises(onphone.HelperError, match="Permission denied"):
        onphone.push(Device(tmp_path, there=False, run=(1, "", "adb: error: failed to copy\nremote Permission denied")))


# ---------------------------------------------------------------- the list

def test_read_apps(tmp_path):
    cache, calls = tmp_path / "icons", []
    cache.mkdir()
    (cache / "com.android.phone-36.png").write_bytes(PNG)
    (cache / "notes.txt").write_text("stays")
    d = Device(tmp_path, "\n".join([TOTAL, PHONE, EGG, DONE]) + "\n")
    got = onphone.read_apps(d, "en-US", 96, lambda n, total: calls.append((n, total)), cache=str(cache))
    assert (got["reason"], got["complete"], got["total"], calls) == ("", True, 2, [(1, 2), (2, 2)])
    phone, egg = got["apps"]
    assert phone["label"] == "\u7535\u8bdd\u670d\u52a1" and phone["local"] == "Phone Services" and phone["icon"] == "com.android.phone-37.png"
    assert egg["icon"] == "" and egg["installed"] is False
    assert sorted(p.name for p in cache.iterdir()) == ["com.android.phone-37.png", "notes.txt"]
    assert (cache / "com.android.phone-37.png").read_bytes() == PNG
    assert (tmp_path / "started").read_text() == onphone.START + "list en-US 96"


def test_noise_and_a_broken_end(tmp_path):
    text = "\r\n".join(["WARNING: linker: something", TOTAL, "D/vendor: hello " + PHONE, "{not json}", "{\"package\":\"../../etc\",\"versionCode\":1}", EGG[:40]])
    got = onphone.read_apps(Device(tmp_path, text, err="Killed\n"), cache=str(tmp_path / "icons"))
    assert [a["package"] for a in got["apps"]] == ["com.android.phone"]
    assert not got["complete"] and "1 of 2" in got["reason"] and "Killed" in got["reason"]


@pytest.mark.parametrize("text, err, words", [
    (line(error="java.lang.IllegalStateException: The package service cannot be reached"), "", "cannot be reached"),
    ("", "Aborted\n", "Aborted"),
    ("", "", "no answer"),
    ("Error: Could not find or load main class", "", "main class"),
])
def test_failure_gives_an_empty_list_with_a_reason(tmp_path, text, err, words):
    got = onphone.read_apps(Device(tmp_path, text, err))
    assert got["apps"] == [] and words in got["reason"]


def test_failures_before_the_start(tmp_path):
    assert "Not a language" in onphone.read_apps(Device(tmp_path), "en; reboot")["reason"]
    assert "could not be copied" in onphone.read_apps(Device(tmp_path, there=False, run=(1, "", "x")))["reason"]
    d = Device(tmp_path)
    d.base = [str(tmp_path / "missing-adb")]
    assert onphone.read_apps(d)["reason"]
    assert not (tmp_path / "started").exists()


def test_a_stuck_helper_is_ended(tmp_path):
    got = onphone.read_apps(Device(tmp_path, TOTAL + "\n" + EGG + "\n", wait=60), silence=3)
    assert len(got["apps"]) == 1 and "no answer for 3 seconds" in got["reason"]


@pytest.mark.parametrize("change", [{"icon": "%%%"}, {"icon": base64.b64encode(b"GIF89a").decode()}, {"icon": None}, {"package": "../x"}, {"versionCode": "1/2"}])
def test_wrong_icons_are_not_written(tmp_path, change):
    item = dict({"package": "a.b", "versionCode": 1, "icon": ICON}, **change)
    assert onphone.save_icon(str(tmp_path), item) == "" and list(tmp_path.iterdir()) == []


# ---------------------------------------------------------------- Android 17

def test_uninstall_and_restore(tmp_path):
    out = "noise\n" + line(package="com.android.egg", command="uninstall17", before=True, after=False, code=1, message=None, ok=True, error=None) + "\n"
    d = Device(tmp_path, run=(0, out, ""))
    got = onphone.uninstall17(d, "com.android.egg")
    assert got["ok"] is True and d.commands[-1] == onphone.START + "uninstall17 com.android.egg"
    # The answer of another command is no result.
    assert onphone.restore17(d, "com.android.egg")["ok"] is False


@pytest.mark.parametrize("run, words", [
    ((1, line(package="a.b", command="uninstall17", before=True, after=True, code=-1, message=None, ok=False, error="DELETE_FAILED_INTERNAL_ERROR"), ""), "DELETE_FAILED_INTERNAL_ERROR"),
    ((1, line(error="Usage"), ""), "Usage"),
    ((0, "", "Killed"), "Killed"),
    ((0, line(package="a.b", command="uninstall17"), ""), None),
])
def test_uninstall_never_reports_a_false_success(tmp_path, run, words):
    got = onphone.uninstall17(Device(tmp_path, run=run), "a.b")
    assert got["ok"] is False and (words is None or words in got["error"])


def test_only_package_names_reach_the_shell(tmp_path):
    d = Device(tmp_path)
    for bad in ("", None, "a.b; reboot", "a.b c.d", "-k", "a.b\n"):
        with pytest.raises(onphone.HelperError):
            onphone.uninstall17(d, bad)
    assert d.commands == []
