#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Molt core: reads and changes an Android device over ADB, the same way every time.

A reviewed plan says what to change. This module does the reading and the changing:
  - it captures read-only snapshots of the device and builds a review bundle,
  - it validates an approved plan.json against a local hard denylist,
  - it writes the undo line BEFORE every change, reads every result back,
  - it restarts once, verifies, measures, writes report.md,
  - it records desired_state.json / run_history.json for re-runs,
  - it re-applies drift after OTA updates from the saved state (reconcile).

Standard library only. Python 3.9 or newer. Windows, macOS and Linux.
Run "py -3 molt-cli.py --help" (Windows) or "python3 molt-cli.py --help" (Linux, macOS).
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

from . import __version__, adbtools, keyboards, knowledge, link, onphone, owners, planner, present

TOOL_VERSION = __version__
PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PACKAGE_DIR, "data")
PHONE_APP = "com.vinceretutal.molt"  # Molt for Android
_LAUNCHER = os.path.join(os.path.dirname(os.path.dirname(PACKAGE_DIR)), "molt-cli.py")
if getattr(sys, "frozen", False):
    CMD = "molt-cli"
elif os.path.isfile(_LAUNCHER):
    CMD = ('py -3 "%s"' if os.name == "nt" else 'python3 "%s"') % _LAUNCHER
else:
    CMD = "molt"
IS_WINDOWS = os.name == "nt"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # adb must not open a console over the window
PKG_RE = re.compile(r"^[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+$")
ID_RE = re.compile(r"^[A-Za-z]{1,3}[0-9]{1,4}$")
DEVICE_ID_RE = re.compile(r"^[a-z0-9_]{3,64}$")
PLAN_SCHEMA = "molt-plan/1"
STATE_SCHEMA = "molt-state/1"
ALLOWED_ACTIONS = ("uninstall", "disable", "suspend", "mute", "restrict_overlay", "bg_restrict", "keep")
ALLOWED_SETTINGS = {("global", "wifi_scan_always_enabled"): "0", ("global", "ble_scan_always_enabled"): "0",
                    ("secure", "switch_quick_app_service"): "0"}
REFUSAL_POLICIES = ("strongest", "restrict", "disable", "suspend", "leave", "ask")
# What adb says when a command did not reach any device.
GONE = re.compile(r"device '.*' not found|no devices/emulators found|device offline")
# Commands that only read, without a second command behind them. They can be sent twice.
ONLY_READS = re.compile(r"(?:getprop|dumpsys (?!deviceidle|battery \w)\S|cat /|pm (?:list|path)|cmd package list|ime list|settings (?:get|list)|cmd appops get|cmd role get|am get-|df /|df -k /|wm (?:size|density)$)[^;&|<>`$()\n]*")
BUCKET_NAMES = {10: "active", 20: "working_set", 30: "frequent", 40: "rare", 45: "restricted"}

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


class ToolError(Exception):
    """An expected, user-facing error. Printed without a traceback."""


class Silent(ToolError):
    """The device is listed, and gives no answer in time."""


ANSWER_SECONDS = 25  # for the first question to a device. A slow emulator needs up to 10


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------

def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def today():
    return datetime.date.today().isoformat()


def new_run_id(suffix=""):
    rid = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return rid + (("_" + suffix) if suffix else "")


def write_text(path, text, crlf=False):
    """Write UTF-8 WITHOUT a byte-order mark. LF by default, CRLF for .bat files."""
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    data = text.replace("\r\n", "\n")
    if crlf:
        data = data.replace("\n", "\r\n")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(data)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass
    os.replace(tmp, path)  # atomic: a crash never leaves a half-written undo file


def read_text(path, default=None):
    if not os.path.exists(path):
        if default is not None:
            return default
        raise ToolError("File not found: " + path)
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def read_json(path, default=None):
    """The content of a JSON file. A missing file gives "default", or an error for the user when there is none.
    utf-8-sig, because Notepad and PowerShell write a mark at the start of the file."""
    if not os.path.exists(path):
        if default is not None:
            return default
        raise ToolError("File not found: " + path)
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ToolError("Not valid JSON: %s (%s)" % (path, e))


def write_json(path, obj):
    write_text(path, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fmt_mb(kb):
    if kb is None:
        return "not measured"
    return "%.1f MB" % (kb / 1024.0)


def fmt_num(n):
    if n is None:
        return "not measured"
    return "{:,}".format(n)


def _print(msg):
    print(msg, flush=True)


OUT = _print                         # where the text of a command goes. The window sets its own function
EVENT = lambda kind, **data: None    # noqa: E731  progress for the window: phase, plan, item


def say(msg=""):
    OUT(msg)


def heading(msg):
    say("")
    say("=" * 72)
    say(msg)
    say("=" * 72)


# ----------------------------------------------------------------------------
# Workspace
# ----------------------------------------------------------------------------

DEFAULT_SETTINGS = {
    "schema": "molt-settings/1",
    "adb_path": "",
    "adb_command": [],
    "fast_mode": False,
    "android17_uninstall": False,
    "auto_sync": True,
    "upstream": {
        "uad_url": "https://raw.githubusercontent.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation/main/resources/assets/uad_lists.json",
    },
    "devices": {},
    "shizuwall": {
        "package": "com.arslan.shizuwall",
        "mode": "manual",
        "_mode_help": "manual = Molt writes shizuwall_targets.txt and you tick those apps in ShizuWall. broadcast = Molt also sends the ADB broadcast that ShizuWall documents. broadcast is untested, so keep manual.",
        "broadcast_block": "am broadcast -a shizuwall.CONTROL -n com.arslan.shizuwall/.receivers.FirewallControlReceiver --ez state true --es apps {apps}",
        "broadcast_unblock": "am broadcast -a shizuwall.CONTROL -n com.arslan.shizuwall/.receivers.FirewallControlReceiver --ez state false --es apps {apps}",
    },
}


def default_home():
    """Per-user data folder, outside the program folder, so an update never touches the user's runs."""
    if IS_WINDOWS:
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "Molt")
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "molt")


RULE_LISTS = ("exact", "prefixes", "allow_exact", "disable_only", "never_suspend", "restrict_only", "overlay_restrict_never")


def load_rules(ws):
    """Shipped protection rules plus the user's additions from config/protect_user.json."""
    rules = read_json(ws.protect_path)
    extra = read_json(ws.user_protect_path, default={})
    if not isinstance(extra, dict):
        raise ToolError("config/protect_user.json must be a JSON object.")
    for key in RULE_LISTS:
        more = extra.get(key) or []
        if not isinstance(more, list) or not all(isinstance(x, str) for x in more):
            raise ToolError("config/protect_user.json: %s must be a list of package names." % key)
        rules[key] = list(rules.get(key) or []) + more
    rules["lifted"] = list(extra.get("allow_exact") or [])
    return rules


def lift(ws, package, on=True):
    """The user allows an app that a rule locks, or takes that back. The planner still offers only actions that can be undone.
    Core apps and apps with a role have their own reason, which no list of the user changes."""
    data = read_json(ws.user_protect_path, default={})
    names = [p for p in data.get("allow_exact") or [] if p.lower() != package.lower()]
    data["allow_exact"] = names + ([package] if on else [])
    write_json(ws.user_protect_path, data)


class Workspace(object):
    """The folder with everything that belongs to the user: settings, devices, runs, own rules and logs. It stays when Molt is updated or removed."""
    def __init__(self, root=None):
        if root is None:
            root = os.environ.get("MOLT_HOME") or default_home()
        self.root = os.path.abspath(root)
        self.config_dir = os.path.join(self.root, "config")
        self.upstream_dir = os.path.join(self.root, "upstream")
        self.devices_dir = os.path.join(self.root, "devices")
        self.settings_path = os.path.join(self.config_dir, "settings.json")
        # The shipped rules live in the package and are replaced by updates. The user's own rules live in
        # the workspace and are never overwritten.
        self.protect_path = os.path.join(DATA_DIR, "protect_rules.json")
        self.user_protect_path = os.path.join(self.config_dir, "protect_user.json")

    def ensure(self):
        for d in (self.config_dir, self.upstream_dir, os.path.join(self.upstream_dir, "history"), self.devices_dir):
            os.makedirs(d, exist_ok=True)
        if not os.path.exists(self.settings_path):
            write_json(self.settings_path, DEFAULT_SETTINGS)

    def settings(self):
        s = read_json(self.settings_path, default=json.loads(json.dumps(DEFAULT_SETTINGS)))
        # fill keys added in newer versions without overwriting the user's values
        for k, v in DEFAULT_SETTINGS.items():
            if k not in s:
                s[k] = json.loads(json.dumps(v))
        for k in ("upstream", "shizuwall"):
            if not isinstance(s.get(k), dict):
                s[k] = json.loads(json.dumps(DEFAULT_SETTINGS[k]))
        for k, v in DEFAULT_SETTINGS["upstream"].items():
            s["upstream"].setdefault(k, v)
        for k, v in DEFAULT_SETTINGS["shizuwall"].items():
            s["shizuwall"].setdefault(k, v)
        # help texts ("_" keys) are not user values: always take the current wording
        for sect in ("upstream", "shizuwall"):
            for k, v in DEFAULT_SETTINGS[sect].items():
                if k.startswith("_"):
                    s[sect][k] = v
        return s

    def save_settings(self, s):
        write_json(self.settings_path, s)

    def device_dir(self, device_id):
        return os.path.join(self.devices_dir, device_id)

    def runs_dir(self, device_id):
        return os.path.join(self.device_dir(device_id), "runs")


@contextlib.contextmanager
def workspace_lock(ws):
    """One changing command at a time. The operating system releases the lock when the process ends, even after a crash."""
    fh = open(os.path.join(ws.root, "molt.lock"), "a+")
    try:
        try:
            if IS_WINDOWS:
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ToolError("Another Molt command is running in this workspace. Wait until it ends, then run this again. Nothing was changed.")
        yield
    finally:
        fh.close()


# ----------------------------------------------------------------------------
# ADB
# ----------------------------------------------------------------------------

def find_adb(settings):
    """The adb program: the one from the settings, then the PATH, then the usual folders. Raises an error for the user when there is none."""
    cand = []
    if settings.get("adb_path"):
        cand.append(settings["adb_path"])
    w = shutil.which("adb")
    if w:
        cand.append(w)
    if IS_WINDOWS:
        la = os.environ.get("LOCALAPPDATA", "")
        up = os.environ.get("USERPROFILE", "")
        cand += [
            r"C:\platform-tools\adb.exe",
            os.path.join(la, "Android", "Sdk", "platform-tools", "adb.exe"),
            os.path.join(la, "Microsoft", "WinGet", "Links", "adb.exe"),
            os.path.join(up, "Downloads", "platform-tools", "adb.exe"),
            os.path.join(up, "Desktop", "platform-tools", "adb.exe"),
        ]
        cand += glob.glob(os.path.join(la, "Microsoft", "WinGet", "Packages", "Google.PlatformTools*", "platform-tools", "adb.exe"))
    else:
        home = os.path.expanduser("~")
        cand += [os.path.join(home, "platform-tools", "adb"),
                 os.path.join(home, "Downloads", "platform-tools", "adb"),
                 os.path.join(home, "Library", "Android", "sdk", "platform-tools", "adb"),
                 "/usr/bin/adb", "/usr/local/bin/adb", "/opt/homebrew/bin/adb"]
    for c in cand:
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    raise ToolError(
        "adb was not found. Run '%s adb-setup' to download Google's official SDK Platform-Tools, "
        "or install them yourself from https://developer.android.com/tools/releases/platform-tools, then run this again." % CMD)


LOG = link.Log()  # main() sets the file. Without main() nothing is written.


# On the phone there is no adb program. The app sets an object here that talks to the ADB service of its own device:
# run(args, timeout) returns (exit code, stdout, stderr) as bytes, and open(command) returns a running shell command
# with the attributes stdout and stderr, and the methods poll, kill and wait, like subprocess.Popen.
TRANSPORT = None


class Adb(object):
    """One device over adb. Every command goes through run(), which writes the log, hides private values and waits when the device drops out.
    On the phone, core.TRANSPORT answers in place of the adb program."""
    def __init__(self, settings, log=None):
        cmd = settings.get("adb_command") or []
        if TRANSPORT:
            self.adb_path, self.base = "", []
        elif cmd:
            self.base = [str(x) for x in cmd]
            self.adb_path = ""
        else:
            self.adb_path = find_adb(settings)
            self.base = [self.adb_path]
        self.serial = None
        self.key = None
        self.fast = bool(settings.get("fast_mode"))
        self.seen = False  # True after the first command that a device answered
        self.calls = 0
        self.gaps, self.gap_steps = [], []  # when the device was away, and what Molt and the user did about it
        self.log = log or LOG

    @property
    def wireless(self):
        return link.is_wireless(self.serial)

    def run(self, args, timeout=120, use_serial=True, again=True):
        full = list(self.base)
        if use_serial and self.serial:
            full += ["-s", self.serial]
        full += list(args)
        self.calls += 1
        self.log.command(args)
        try:
            if TRANSPORT:
                code, got, wrong = TRANSPORT.run(list(args), timeout)
            else:
                p = subprocess.run(full, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, timeout=timeout, creationflags=NO_WINDOW)
                code, got, wrong = p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired:
            self.log.write("E", "adb", "timed out after %ss" % timeout)
            raise Silent("adb command timed out after %ss: %s" % (timeout, " ".join(args[:3])))
        except OSError as e:
            raise ToolError("Could not start adb (%s)." % e)

        def clean(b):
            t = b.decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "")
            return "\n".join(l for l in t.split("\n") if not l.startswith("* daemon"))
        out, err = clean(got), clean(wrong)
        if args[:1] == ["devices"]:
            self.log.hide(*[n for n, _state in link.parse_devices(out) if not link.is_wireless(n)])
        self.log.answer(args, code, out, err)
        # The device is gone, so this command never reached it and can be sent again. Do not remove this: ColorOS 17 on the OnePlus Pad Pro
        # ends the USB connection some seconds after the first unlock that follows a restart, and builds a new one.
        # After "error: closed" the command may have run already, so only a question is asked again, and only once. The keyboard test of the
        # same tablet ended with this error 15 seconds after its restart, while it read one app (2027-01-01).
        if code and self.seen and not TRANSPORT and not self.fast and args[0] in ("shell", "push", "install"):
            if GONE.search(err) and self.wait_back():
                return self.run(args, timeout, use_serial)
            if again and "error: closed" in err and args[0] == "shell" and ONLY_READS.fullmatch(args[1]) and self.wait_back():
                return self.run(args, timeout, use_serial, again=False)
        self.seen = self.seen or (code == 0 and args[0] == "shell")
        return code, out, err

    def replug(self, waited):
        """What to do while a device on the cable stays away. Called in every round of a wait, with the seconds so far.

        ColorOS 17 on the OnePlus Pad Pro turned USB debugging off after a restart, and only a new connection of the cable turned it on again
        (device test, 2026-12-30). A PC cannot do that, so the user has to. First Molt starts the adb server again, which helps on Windows
        when the driver of the PC holds the old connection."""
        if self.wireless or self.fast or TRANSPORT:
            return
        if waited > 20 and "server" not in self.gap_steps:
            self.gap_steps.append("server")
            self.run(["kill-server"], use_serial=False, timeout=30)
            self.run(["start-server"], use_serial=False, timeout=60)
        elif waited > 30 and "replug" not in self.gap_steps:
            self.gap_steps.append("replug")
            EVENT("phase", name="replug")
            say("  The PC does not see the device. Unlock the device. Unplug the cable, wait 3 seconds, and plug it in again.")
            say("  If the device asks for the use of the USB connection, choose File transfer (\u4f20\u8f93\u6587\u4ef6). If that does not help, look whether USB debugging is still on in Developer options.")

    def gap(self, why, seconds):
        """Keeps how long a device was away and what brought it back. The device test and the export show it."""
        self.gaps.append({"at": now_iso(), "why": why, "seconds": round(seconds), "steps": list(self.gap_steps)})
        self.gap_steps = []

    def wait_back(self, timeout=300):
        """Waits until the same device answers again, on the cable or over Wi-Fi. False when the time is over."""
        say("  The device disconnected. Molt waits for it. Keep the cable connected and the screen unlocked, and choose File transfer if the device asks.")
        EVENT("phase", name="reconnect")
        seen, self.seen, began = self.seen, False, time.time()  # seen is off, so the check itself does not wait again
        try:
            while time.time() - began < timeout:
                if self.back_online() if self.wireless else self.run(["get-state"], timeout=20)[1].strip() == "device":
                    time.sleep(3)  # a new connection can end once more right away
                    if self.run(["shell", "echo back"], timeout=20)[1].strip() == "back":
                        say("  Connected again.")
                        EVENT("phase", name="back")
                        self.gap("connection lost", time.time() - began)
                        return True
                self.replug(time.time() - began)
                time.sleep(2)
        except ToolError:
            pass
        finally:
            self.seen = seen
        return False

    def open(self, command):
        """A shell command that keeps running, such as logcat. The caller reads stdout line by line and ends it with kill."""
        if TRANSPORT:
            return TRANSPORT.open(command)
        return subprocess.Popen(self.base + (["-s", self.serial] if self.serial else []) + ["shell", command], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)

    def read_bytes(self, command, timeout=600):
        """What a shell command prints, byte for byte. Only on a PC."""
        self.log.command(["exec-out", command])
        try:
            p = subprocess.run(self.base + (["-s", self.serial] if self.serial else []) + ["exec-out", command], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, timeout=timeout, creationflags=NO_WINDOW)
        except (OSError, subprocess.SubprocessError) as e:
            raise ToolError("The device sent no data (%s)." % type(e).__name__)
        self.log.write("I", "adb", "%d bytes" % len(p.stdout))
        return p.stdout

    def shell(self, command, timeout=120):
        """Run ONE device-side command line. stdout and stderr are combined (like 2>&1)."""
        return self.shell_rc(command, timeout)[1]

    def shell_rc(self, command, timeout=120):
        """Like shell, and also returns the exit code of the device-side command."""
        rc, out, err = self.run(["shell", command], timeout=timeout)
        text = out
        if err.strip():
            text = (text + "\n" + err) if text.strip() else err
        client_err = " ".join(l.strip().lower() for l in err.split("\n") if l.strip().lower().startswith(("error:", "adb: error", "adb: device")))
        if rc != 0 and ("no devices/emulators found" in client_err or "device offline" in client_err
                        or ("device '" in client_err and "not found" in client_err) or "error: closed" in client_err):
            raise ToolError("The device disconnected (adb said: %s). Reconnect it, unlock it, and run the same command again. "
                            "Already-finished changes are kept and logged." % text.strip()[:200])
        return rc, text.strip("\n")

    def each(self, packages, commands, size=40):
        """Run the same short commands for many packages in few calls. $p stands for the package. Returns {package: text}."""
        found, names = {}, sorted(packages)
        for i in range(0, len(names), size):
            part = names[i:i + size]
            text = self.shell('for p in %s; do echo "@@ $p"; %s 2>&1; done' % (" ".join(part), " 2>&1; ".join(commands)), timeout=300)
            for block in re.split(r"^@@ ", text, flags=re.M)[1:]:
                name, _nl, body = block.partition("\n")
                found[name.strip()] = body.strip()
        return found

    def device_key(self):
        """A short hash that tells two devices of the same model apart. The serial number itself is never stored."""
        try:
            serial = self.getprop("ro.serialno", ANSWER_SECONDS) or self.getprop("ro.boot.serialno", ANSWER_SECONDS)
        except Silent:
            # adb can list a device whose connection is dead. On 2027-01-01 the window waited 104 seconds for this first question.
            way = "Switch Wireless debugging off and on" if TRANSPORT else "Unplug the cable, wait 3 seconds, and plug it in again. On Wi-Fi, switch Wireless debugging off and on"
            raise Silent("The device is connected, but it does not answer. %s. Nothing was changed." % way)
        if not serial:
            if self.wireless:
                # The name of a wireless connection changes, so it cannot stand for the device.
                raise ToolError("This device does not say over Wi-Fi which device it is. Connect it with the cable. Nothing was changed.")
            serial = self.serial or ""
        return hashlib.sha256(("molt-device:" + serial).encode("utf-8")).hexdigest()[:16]

    def restart(self):
        """Android writes to its storage up to 10 seconds later which apps are off, and "adb reboot" does not wait for that.
        So Molt waits first and asks Android for a normal restart, which saves everything."""
        self.sleep(11)
        try:
            code, out, err = self.run(["shell", "svc power reboot"], timeout=90)
        except ToolError:
            return  # the restart itself ended the command
        if code and re.search(r"not found|exception|usage|unknown", out + err, re.I):
            self.run(["reboot"], timeout=60)

    def sleep(self, seconds):
        if self.fast:
            return
        time.sleep(seconds)

    def online(self):
        """Serials that answer, cable first."""
        rows = link.parse_devices(self.run(["devices", "-l"], use_serial=False, timeout=60)[1])
        return sorted((n for n, state in rows if state == "device"), key=link.is_wireless), rows

    def key_of(self, serial):
        old, self.serial = self.serial, serial
        try:
            return self.device_key()
        except Silent:
            raise
        except ToolError:
            return None
        finally:
            self.serial = old

    def find_wireless(self):
        """Connect to every paired device that announces itself in this network. Returns how many addresses answered."""
        found = link.parse_services(self.run(["mdns", "services"], use_serial=False, timeout=30)[1])
        return sum("connected to" in self.run(["connect", a], use_serial=False, timeout=30)[1] for a in found)

    def connect(self, wanted=None, wireless=False):
        """Choose the device. The same device over cable and Wi-Fi counts once, and the cable is preferred.
        wanted is the key of a registered device. wireless allows a search in the network when nothing is connected."""
        online, rows = self.online()
        if not online and wireless and self.find_wireless():
            online, rows = self.online()
        if len(online) > 1:
            keys = {}
            for n in online:
                try:
                    keys[n] = self.key_of(n)
                except Silent as e:  # the same device can answer over its other connection
                    silent = e
            if not keys:
                raise silent
            online = list(keys)
            if len(online) == 1:
                pass
            elif wanted and wanted in keys.values():
                online = [n for n in online if keys[n] == wanted]
            elif None in keys.values() or len(set(keys.values())) > 1:
                raise ToolError("More than one device is connected. Unplug the others, or turn off their Wireless debugging. On the command line, --device-id names one, and '%s status' lists the names." % CMD)
        if not online:
            states = [state for _n, state in rows]
            if "unauthorized" in states:
                raise ToolError("The device is connected but NOT authorized. Unlock it, tick 'Always allow from this computer', tap Allow, then run this again.")
            if states:
                raise ToolError("The device shows as offline. Unplug the cable and plug it in again. On Wi-Fi, switch Wireless debugging off and on. Then run this again.")
            raise ToolError("No device found. Cable: use one that carries data, choose 'File transfer' on the device, and check that USB debugging is on. "
                            "Wi-Fi: turn on Wireless debugging, then run '%s connect'." % CMD)
        self.serial = online[0]
        return True

    def back_online(self):
        """After a restart a wireless device has a new port. Look for the same device again, on any connection."""
        online, _rows = self.online()
        if not online and self.find_wireless():
            online, _rows = self.online()
        for n in online:
            try:
                same = self.key_of(n) == self.key
            except Silent:
                continue
            if same:
                self.serial = n
                return True
        return False

    def getprop(self, name, timeout=120):
        return self.shell("getprop " + name, timeout).strip()


# ----------------------------------------------------------------------------
# Parsers (pure functions; tested by selftest.py)
# ----------------------------------------------------------------------------

def parse_pm_list(text, with_paths=False):
    """Package names from "pm list packages". With paths, a list of (package, path). Android writes " uid:..." behind some lines, and that part is cut."""
    res = []
    for line in text.split("\n"):
        line = line.strip()
        if not line.startswith("package:"):
            continue
        body = line[len("package:"):]
        body = body.split(" uid:")[0].strip()
        if with_paths:
            if "=" in body:
                path, name = body.rsplit("=", 1)
            else:
                path, name = "", body
            res.append((name.strip(), path.strip()))
        else:
            res.append(body.strip())
    return res


def parse_package_dump(text):
    """Parse 'dumpsys package packages' (or 'dumpsys package <pkg>') into facts per package."""
    facts = {}
    section = None
    cur = None
    in_user0 = False
    for line in text.split("\n"):
        if line and not line.startswith(" ") and line.rstrip().endswith(":"):
            section = line.strip()
            cur = None
            in_user0 = False
            continue
        if section not in ("Packages:", None):
            continue
        m = re.match(r"^\s{1,4}Package \[([^\]]+)\] \(", line)
        if m:
            name = m.group(1)
            cur = facts.setdefault(name, {"package": name, "uid": None, "shared_user": "", "code_path": "",
                                          "version": "", "flags": "", "user0_installed": None,
                                          "user0_enabled": None, "user0_hidden": None, "user0_suspended": None,
                                          "post_notifications_granted": None, "post_notifications_flags": ""})
            in_user0 = False
            continue
        if cur is None:
            continue
        s = line.strip()
        if s.startswith("userId=") or s.startswith("appId="):
            mm = re.match(r"^(?:userId|appId)=(\d+)", s)
            if mm and cur["uid"] is None:
                cur["uid"] = int(mm.group(1))
        elif s.startswith("sharedUser="):
            mm = re.search(r"SharedUserSetting\{\S+\s+([^/}\s]+)/(\d+)\}", s)
            cur["shared_user"] = mm.group(1) if mm else s[len("sharedUser="):]
            if mm and cur["uid"] is None:
                cur["uid"] = int(mm.group(2))
        elif s.startswith("codePath="):
            cur["code_path"] = s[len("codePath="):]
        elif s.startswith("versionName="):
            cur["version"] = s[len("versionName="):]
        elif s.startswith("pkgFlags=[") or (s.startswith("flags=[") and not cur["flags"]):
            cur["flags"] = s.split("[", 1)[1].rstrip("]").strip()
        elif re.match(r"^User 0:", s):
            in_user0 = True
            for key, field in (("installed", "user0_installed"), ("hidden", "user0_hidden"), ("suspended", "user0_suspended")):
                mm = re.search(r"\b" + key + r"=(true|false)", s)
                if mm:
                    cur[field] = (mm.group(1) == "true")
            mm = re.search(r"\benabled=(\d)", s)
            if mm:
                cur["user0_enabled"] = int(mm.group(1))
        elif re.match(r"^User \d+:", s):
            in_user0 = False
        elif in_user0 and s.startswith("android.permission.POST_NOTIFICATIONS: granted="):
            mm = re.search(r"granted=(true|false)", s)
            cur["post_notifications_granted"] = (mm.group(1) == "true") if mm else None
            mm = re.search(r"flags=\[([^\]]*)\]", s)
            cur["post_notifications_flags"] = mm.group(1).strip() if mm else ""
    return facts


def parse_appops_mode(text, op):
    """Return the package-level mode of an app-op: 'allow', 'ignore', 'default', ... or None if unreadable."""
    if text is None:
        return None
    low = text.lower()
    if "no operations" in low:
        return "default"
    if "exception" in low or "unknown operation" in low or "error" in low or "usage:" in low:
        return None
    for line in text.split("\n"):
        s = line.strip()
        if s.lower().startswith("uid mode:"):
            continue
        m = re.match(r"^" + re.escape(op) + r":\s*([a-z_]+)", s)
        if m:
            return m.group(1)
    if re.search(r"Uid mode:\s*" + re.escape(op) + r":", text):
        return "default"
    return None


def parse_bucket(text):
    m = re.match(r"^\s*(\d+)\s*$", text or "")
    if not m:
        return None
    return int(m.group(1))


def parse_df(text):
    """Return dict(total_kb, used_kb, avail_kb) for /data, or None."""
    best = None
    for line in (text or "").split("\n"):
        parts = line.split()
        if len(parts) < 6 or parts[0] == "Filesystem":
            continue
        mount = parts[-1]
        vals = []
        for p in parts[1:4]:
            vals.append(_size_to_kb(p))
        if None in vals:
            continue
        row = {"total_kb": vals[0], "used_kb": vals[1], "avail_kb": vals[2], "mount": mount}
        if mount == "/data":
            return row
        best = row
    return best


def _size_to_kb(tok):
    m = re.match(r"^(\d+(?:\.\d+)?)([KMGT]?)$", tok)
    if not m:
        return None
    v = float(m.group(1))
    mult = {"": 1, "K": 1, "M": 1024, "G": 1024 * 1024, "T": 1024 * 1024 * 1024}[m.group(2)]
    return int(v * mult)


def parse_meminfo(text):
    """Total, free and used memory, and the memory of each process, from "dumpsys meminfo". Values that a ROM leaves out stay None."""
    res = {"total_kb": None, "free_kb": None, "used_kb": None, "pss": {}, "pss_found": False}
    for key, field in (("Total RAM", "total_kb"), ("Free RAM", "free_kb"), ("Used RAM", "used_kb")):
        m = re.search(key + r":\s*([\d,]+)\s*K", text or "")
        if m:
            res[field] = int(m.group(1).replace(",", ""))
    in_pss = False
    for line in (text or "").split("\n"):
        if line.strip().startswith("Total PSS by process"):
            in_pss = True
            res["pss_found"] = True
            continue
        if in_pss:
            if not line.strip():
                break
            m = re.match(r"^\s*([\d,]+)\s*K(?:B)?:\s+(\S+)\s+\(pid\s+(\d+)", line)
            if m:
                proc = m.group(2)
                res["pss"][proc] = res["pss"].get(proc, 0) + int(m.group(1).replace(",", ""))
    return res


def pss_for_package(pss_map, pkg):
    total = 0
    for proc, kb in pss_map.items():
        if proc == pkg or proc.startswith(pkg + ":"):
            total += kb
    return total


def parse_uptime(text):
    m = re.match(r"^\s*(\d+(?:\.\d+)?)", text or "")
    return float(m.group(1)) if m else None


def parse_thermal(text):
    m = re.search(r"Thermal Status:\s*(\d+)", text or "")
    return int(m.group(1)) if m else None


def parse_battery(text):
    """Charge in percent and temperature in degrees from "dumpsys battery". Android reports tenths of a degree."""
    res = {"level": None, "temp_c": None}
    m = re.search(r"^\s*level:\s*(\d+)", text or "", re.M)
    if m:
        res["level"] = int(m.group(1))
    m = re.search(r"^\s*temperature:\s*(\d+)", text or "", re.M)
    if m:
        res["temp_c"] = int(m.group(1)) / 10.0
    return res


def parse_top(text):
    """Return list of (cpu_percent, args) for process rows of toybox 'top -b -n 1'."""
    rows = []
    started = False
    for line in (text or "").split("\n"):
        if "PID" in line and "USER" in line:
            started = True
            continue
        if not started:
            continue
        parts = line.split()
        if len(parts) < 12 or not parts[0].isdigit():
            continue
        try:
            cpu = float(parts[8])
        except ValueError:
            continue
        rows.append((cpu, " ".join(parts[11:])))
    return rows


def parse_resolve(text):
    """Return the package name chosen by 'cmd package resolve-activity --brief', or '' if ambiguous/none."""
    last = ""
    for line in (text or "").split("\n"):
        s = line.strip()
        if "/" in s and not s.startswith("priority") and " " not in s:
            last = s
    if not last or "ResolverActivity" in last:
        return ""
    return last.split("/")[0]


def parse_component_list(text):
    """'pkg/cls:pkg2/cls2' -> [pkg, pkg2]"""
    out = []
    t = (text or "").strip()
    if not t or t == "null":
        return out
    for comp in re.split(r"[:]", t):
        comp = comp.strip()
        if "/" in comp:
            out.append(comp.split("/")[0])
    return out


# ----------------------------------------------------------------------------
# Protection rules
# ----------------------------------------------------------------------------

def keyboard_table():
    return read_json(os.path.join(DATA_DIR, "keyboards.json"))


class Protector(object):
    """Says why a package must not be touched. Three sources, strongest first: the current roles and the user's own list,
    the names in the rules and the core apps of the catalog, and name patterns.

    Name patterns are a guess for packages that nobody looked at. They do not count for released packages, which the
    shipped catalog describes, and not for apps that the user installed."""

    def __init__(self, rules, role_packages=None, device_overrides=None, catalog=None, sim=True):
        """sim: the device has a mobile network. A Wi-Fi tablet does not need the parts for calls, so their lock is only a rule that the user can lift."""
        self.core = {k: v["why"] for k, v in (catalog.core if catalog else {}).items() if sim or not v.get("phone_only")}
        self.calls = set() if sim or not catalog else {k for k, v in catalog.core.items() if v.get("phone_only")}
        self.released = (set(catalog.released) if catalog else set()) | {k["package"].lower() for k in keyboard_table()["keyboards"] if k["safe_to_turn_off"] != "no"}
        self.exact = set(p.lower() for p in rules.get("exact", []))
        self.prefixes = [p.lower() for p in rules.get("prefixes", [])]
        self.tokens = [t.lower() for t in rules.get("name_part_tokens", [])]
        self.short = set(t.lower() for t in rules.get("short_tokens_whole_part_only", []))
        self.allow = set(p.lower() for p in rules.get("allow_exact", []))
        self.overlay_never = set(p.lower() for p in rules.get("overlay_restrict_never", []))
        self.disable_only = set(p.lower() for p in rules.get("disable_only", []))
        self.never_suspend = set(p.lower() for p in rules.get("never_suspend", []))
        self.restrict_only = set(p.lower() for p in rules.get("restrict_only", []))
        self.roles = {}
        for pkg, why in (role_packages or {}).items():
            self.roles[pkg.lower()] = why
        self.overrides = set(p.lower() for p in (device_overrides or []))

    def reason(self, pkg, own=False):
        p = pkg.lower()
        if p in self.roles:
            return "protected role: " + self.roles[p]
        if p in self.overrides:
            return "your per-device keep list (protected_overrides)"
        if p in self.core:
            return self.core[p]
        if p in self.allow:
            return ""
        if p in self.calls:
            return "hard denylist (needed for calls, and this device has no mobile network)"
        if p in self.exact:
            return "hard denylist (exact name)"
        if own or p in self.released:
            return ""
        for pre in self.prefixes:
            if p.startswith(pre):
                return "hard denylist (prefix %s)" % pre
        for part in re.split(r"[._]", p):
            if not part:
                continue
            for t in self.tokens:
                if t in self.short:
                    if part == t:
                        return "hard denylist (name part '%s')" % t
                elif part.startswith(t) or part.endswith(t):
                    return "hard denylist (name part '%s')" % t
        return ""


# ----------------------------------------------------------------------------
# UAD-ng
# ----------------------------------------------------------------------------

class Uad(object):
    """The package list of UAD-ng. Names are compared without case, because the list and some ROMs differ in it."""
    def __init__(self, path):
        self.data = {}
        self.lower = {}
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8-sig") as f:
                self.data = json.load(f)
            for k in self.data:
                self.lower.setdefault(k.lower(), k)

    def get(self, pkg):
        if pkg in self.data:
            return self.data[pkg]
        k = self.lower.get(pkg.lower())
        return self.data.get(k) if k else None

    @staticmethod
    def _list(entry, field):
        v = (entry or {}).get(field) or []
        if isinstance(v, str):
            v = [v]
        return [x for x in v if isinstance(x, str)]


def dependency_blocks(removal_set, installed, uad):
    """Return {pkg: reason} for removal candidates that must stay because something staying needs them.
    Implements the upstream PROMPT.md rule in both directions, iterated to a fixed point."""
    removal = set(p.lower() for p in removal_set)
    inst = set(p.lower() for p in installed)
    blocked = {}
    changed = True
    while changed:
        changed = False
        staying = inst - (removal - set(blocked))
        for c in sorted(removal):
            if c in blocked:
                continue
            e = uad.get(c)
            for nb in Uad._list(e, "neededBy"):
                if nb.lower() in staying:
                    blocked[c] = "UAD-ng neededBy %s, which stays installed" % nb
                    break
            if c in blocked:
                changed = True
                continue
            for s in sorted(staying):
                se = uad.get(s)
                if c in [d.lower() for d in Uad._list(se, "dependencies")]:
                    blocked[c] = "%s (staying) lists it in UAD-ng dependencies" % s
                    break
            if c in blocked:
                changed = True
    return blocked


# ----------------------------------------------------------------------------
# Device context
# ----------------------------------------------------------------------------

PROPS = [
    "ro.product.manufacturer", "ro.product.brand", "ro.product.model", "ro.product.device",
    "ro.build.version.release", "ro.build.version.sdk", "ro.build.display.id", "ro.build.version.incremental",
    "ro.build.version.security_patch",
    "ro.vivo.os.name", "ro.vivo.os.version", "ro.vivo.os.build.display.id", "ro.vivo.product.version",
    "ro.build.version.opporom", "ro.build.version.oplusrom", "ro.build.version.oplusrom.display",
    "ro.build.version.realmeui", "ro.vendor.oplus.market.name", "ro.oplus.image.my_region.type",
    "ro.product.marketname", "ro.product.vendor.marketname", "ro.config.low_ram", "persist.sys.locale",
    "ro.product.locale", "ro.build.characteristics", "ro.mi.os.version.name", "ro.miui.ui.version.name",
]


class Device(object):
    """Model, ROM and Android version from the build properties. "skin" is the readable name of the ROM, such as ColorOS 17.
    The properties of ColorOS and OriginOS are different, and a new version can rename them. Read a new one here and nowhere else."""
    def __init__(self, adb, props):
        self.adb = adb
        self.props = props
        try:
            self.sdk = int(props.get("ro.build.version.sdk") or "0")
        except ValueError:
            self.sdk = 0
        self.model = props.get("ro.product.model", "")
        self.brand = props.get("ro.product.brand", "")

    @property
    def skin(self):
        p = self.props
        if p.get("ro.vivo.os.build.display.id"):
            # OriginOS 7 reports ro.vivo.os.name=Funtouch; the display id carries the real skin name.
            return p.get("ro.vivo.os.build.display.id")
        if p.get("ro.vivo.os.name"):
            return "%s %s" % (p.get("ro.vivo.os.name"), p.get("ro.vivo.os.version", ""))
        if p.get("ro.build.version.oplusrom.display") or p.get("ro.build.version.opporom"):
            return "ColorOS %s" % (p.get("ro.build.version.oplusrom.display") or p.get("ro.build.version.opporom"))
        if p.get("ro.mi.os.version.name"):
            return "HyperOS %s" % p["ro.mi.os.version.name"].upper().replace("OS", "").strip()
        if p.get("ro.miui.ui.version.name"):
            return "MIUI %s" % p["ro.miui.ui.version.name"].upper().replace("V", "").strip()
        return "unknown skin"

    @property
    def build(self):
        return self.props.get("ro.build.display.id", "")

    @property
    def build_identity(self):
        """Every property that changes with a system update. The display id alone misses some vivo updates."""
        keys = ("ro.build.display.id", "ro.build.version.incremental", "ro.vivo.product.version",
                "ro.build.version.oplusrom", "ro.build.version.security_patch")
        return "|".join(self.props.get(k, "") for k in keys)

    @property
    def form(self):
        """"phone" or "tablet". Read once."""
        if not hasattr(self, "_form"):
            hinge = "sensor.hinge_angle" in self.adb.shell("pm list features")
            self._form = present.form_factor(self.props.get("ro.build.characteristics"), self.adb.shell("wm size"), self.adb.shell("wm density"), hinge)
        return self._form

    @property
    def label(self):
        p = self.props
        known = present.picture_for(read_json(os.path.join(DATA_DIR, "device_pictures.json")), self.model, "phone")["name"]
        if known:
            return known
        name = p.get("ro.vendor.oplus.market.name") or p.get("ro.product.marketname") or p.get("ro.product.vendor.marketname") or ""
        name = name or self.model
        # Chinese versions report names such as "一加平板 Pro", which hold the brand already.
        return name if name.lower().startswith(self.brand.lower()) or re.match("[\u4e00-\u9fff]", name) else ("%s %s" % (self.brand, name)).strip()


def platform_notes(dev, play_installed):
    """What this ROM is known to refuse, as sentences for the report. Each note names where the fact comes from."""
    p = dev.props
    vivo = bool(p.get("ro.vivo.os.name") or p.get("ro.vivo.os.build.display.id"))
    oplus = bool(p.get("ro.build.version.oplusrom.display") or p.get("ro.build.version.opporom") or p.get("ro.build.version.oplusrom"))
    n = []
    if vivo and dev.sdk >= 37:
        n.append("vivo OriginOS 7 / Android 17: on the X300 Ultra (V2547A) and other OriginOS 7 phones, ADB is refused for uninstall, disable AND suspend of vivo's own system apps "
                 "('only root can delete system app for a particular user', 'Cannot disable ... no root permission', 'Cannot suspend ... no root permission'). "
                 "Expect: downloaded-type (†) partner apps still uninstall; vivo system apps can at most be background-restricted or muted (if app-ops are accepted); the rest needs the switches inside each app.")
    elif vivo:
        n.append("vivo OriginOS 6 and older: many vivo system apps refuse uninstall (DELETE_FAILED_USER_RESTRICTED) and some refuse disable ('no root permission'); background restriction worked on all such apps in upstream tests.")
    if oplus:
        n.append("ColorOS: the developer option 'Disable permission monitoring', called 'Disable system optimization' since ColorOS 16, must be ON for limits and for silencing. ColorOS 16 China builds were reported to refuse app-op writes from ADB (MANAGE_APP_OPS_MODES), to silently refuse disable for protected HeyTap packages ('new state: enabled'), "
                 "and to accept 'pm suspend' but sometimes reset it at restart (finish and reconcile re-check and re-apply it).")
    if dev.sdk >= 37 and not vivo:
        n.append("Android 17: preinstalled system apps usually refuse 'pm uninstall --user 0' without root; 'pm disable-user' usually still works.")
    if not play_installed:
        n.append("Google Play Store is not installed: preinstalled app stores are only muted, never removed (they may be the only way to update system apps).")
    return n


def read_props(adb):
    text = adb.shell('for p in %s; do echo "$p=$(getprop $p)"; done' % " ".join(PROPS))
    values = dict(line.split("=", 1) for line in text.split("\n") if "=" in line)
    return {p: values.get(p, "").strip() for p in PROPS}


def resolve_device_id(ws, settings, dev, key, requested=None):
    """Find or register the connected device. The key separates two devices of the same model."""
    devices = settings.setdefault("devices", {})
    if requested:
        if not DEVICE_ID_RE.match(requested):
            raise ToolError("Device id must be 3-64 characters of a-z, 0-9 and _ (got %r)." % requested)
        info = devices.get(requested)
        if info and info.get("model") and info["model"].lower() != dev.model.lower():
            raise ToolError("Device id %s is registered for model %s, but the connected device is %s. Nothing was changed."
                            % (requested, info["model"], dev.model))
        if info and info.get("key") and info["key"] != key:
            raise ToolError("Device id %s belongs to another %s, not to the connected one. Nothing was changed." % (requested, dev.model))
        for did, other in devices.items():
            if did != requested and other.get("key") == key:
                raise ToolError("The connected device is already registered as %s. Nothing was changed." % did)
        devices.setdefault(requested, {}).update({"model": dev.model, "label": dev.label, "key": key})
        ws.save_settings(settings)
        return requested
    for did, info in devices.items():
        if info.get("key") == key and (info.get("model") or "").lower() == dev.model.lower():
            return did
    base = re.sub(r"[^a-z0-9]+", "_", ("%s_%s" % (dev.brand, dev.model)).lower()).strip("_")[:60] or "device"
    did, n = base, 1
    while did in devices or os.path.isdir(ws.device_dir(did)):
        n += 1
        did = "%s_%d" % (base, n)
    devices[did] = {"model": dev.model, "label": dev.label, "key": key}
    ws.save_settings(settings)
    say("Registered new device id: %s (model %s)" % (did, dev.model))
    if n > 1:
        say("NOTE: another %s is already registered. This one gets its own id and its own state." % dev.model)
    return did


def parse_device_admins(text):
    """Packages of active device admins. Handles 'ComponentInfo{pkg/cls}' and the plain 'pkg/cls:' lines
    printed under 'Enabled Device Admins (User 0, ...)' on newer Android versions."""
    admins = set(re.findall(r"ComponentInfo\{([A-Za-z0-9_.]+)/", text or ""))
    in_block = False
    for line in (text or "").split("\n"):
        if "Enabled Device Admins" in line:
            in_block = True
            continue
        if in_block:
            m = re.match(r"^\s+([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)+)/[A-Za-z0-9_.$]+:?\s*$", line)
            if m:
                admins.add(m.group(1))
            elif line.strip() and not line.startswith("      ") and not re.match(r"^\s+\S+=", line):
                in_block = False
    return sorted(admins)


def package_is_disabled(adb, pkg):
    """pm list -d, with dumpsys 'enabled=' as the authority (ColorOS can list a disabled app as enabled)."""
    if pkg in parse_pm_list(adb.shell("pm list packages --user 0 -d " + pkg)):
        return True
    f = parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {})
    return f.get("user0_enabled") in (2, 3, 4)


def read_owners(adb, policy=None):
    """Three sources, because a ROM can leave one of them out. The user names in "dumpsys user" are not kept."""
    policy = adb.shell("dumpsys device_policy") if policy is None else policy
    return owners.read(policy, adb.shell("dpm list-owners"), adb.shell("dumpsys user"))


def check_not_managed(adb, settings, did, policy=None):
    """Stop on a device that an organization manages. Returns notes about owners that do not matter here."""
    policy = adb.shell("dumpsys device_policy") if policy is None else policy
    verdict = owners.judge(read_owners(adb, policy),
                           (settings.get("devices", {}).get(did) or {}).get("own_device_owner"))
    if verdict.blocked:
        raise ToolError(verdict.message(CMD))
    return verdict.notes


ROLES = ("DIALER", "SMS", "BROWSER", "ASSISTANT", "HOME", "CALL_SCREENING", "EMERGENCY")


def parse_roles(dump):
    """The holders of each role in "dumpsys role", for the first user: {"SMS": ["com.example.sms"]}."""
    got, user, role = {}, "0", ""
    for line in dump.split("\n"):
        name, _eq, value = line.strip().partition("=")
        if name == "user_id":
            user = value
        elif name == "name":
            role = value.rsplit(".", 1)[-1]
        elif name == "holders" and user == "0" and PKG_RE.match(value):
            got.setdefault(role, []).append(value)
    return got


def collect_roles(adb, sdk):
    """Packages that have a job right now: home screen, keyboard, phone, messages, browser, assistant and more, with that job as the reason.
    They are locked, whatever the catalog says. The list is read again before each run, because the user can change a default app at any time."""
    roles = {}

    def add(pkgs, why):
        for p in pkgs:
            if p and PKG_RE.match(p):
                roles.setdefault(p, why)
    add([parse_resolve(adb.shell("cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME"))], "home screen")
    add(parse_component_list(adb.shell("settings get secure default_input_method")), "current keyboard")
    if sdk >= 29:
        for role in ROLES:
            out = adb.shell("cmd role get-role-holders android.app.role." + role)
            if "Unknown command" in out:
                # Android 12 and older cannot answer this (emulator, 2027-01-01). Molt then did not lock the apps for calls, messages and the web.
                held = parse_roles(adb.shell("dumpsys role"))
                for r in ROLES:
                    add(held.get(r, []), "role " + r.lower())
                break
            add([x for x in re.split(r"[;\s]+", out) if PKG_RE.match(x)], "role " + role.lower())
    else:
        # Android 8 and 9 have no roles and keep these apps in settings.
        add([adb.shell("settings get secure dialer_default_application").strip()], "role dialer")
        add([adb.shell("settings get secure sms_default_application").strip()], "role sms")
        add(parse_component_list(adb.shell("settings get secure assistant")), "role assistant")
    add(parse_component_list(adb.shell("settings get secure enabled_accessibility_services")), "accessibility service")
    wv = adb.shell("dumpsys webviewupdate")
    m = re.search(r"Current WebView package \(name, version\): \(([^,]+),", wv)
    if m:
        add([m.group(1).strip()], "WebView provider")
    add([parse_resolve(adb.shell("cmd package resolve-activity --brief -a android.media.action.IMAGE_CAPTURE"))], "camera app")
    add([parse_resolve(adb.shell("cmd package resolve-activity --brief -a android.intent.action.VIEW -d content://media/external/images/media/1 -t image/jpeg"))], "gallery app")
    return roles


# ----------------------------------------------------------------------------
# Upstream sync
# ----------------------------------------------------------------------------

def _download(url, dest, timeout=60):
    """Loads a file into a second file first, so that a broken download never replaces a good copy."""
    req = urllib.request.Request(url, headers={"User-Agent": "molt/%s" % TOOL_VERSION})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    tmp = dest + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dest)
    return len(data)


def uad_path(ws):
    """The refreshed list, or the copy that ships with Molt."""
    p = os.path.join(ws.upstream_dir, "uad_lists.json")
    return p if os.path.exists(p) else os.path.join(DATA_DIR, "uad_lists.json")


def sync_upstream(ws, settings, offline=False):
    """Refresh the UAD-ng package list. A failed download keeps the earlier copy and never stops a snapshot.

    The planner prompt ships with Molt (data/assistant/PLANNER_PROMPT.md). Text from other projects is
    reviewed in the repository before it reaches a device, so it is not downloaded here."""
    heading("Step U: Refresh the UAD-ng package list")
    name, dest = "uad_lists.json", os.path.join(ws.upstream_dir, "uad_lists.json")
    meta_path = os.path.join(ws.upstream_dir, "upstream_meta.json")
    old_meta = read_json(meta_path, default={})
    meta = {"fetched_at": now_iso(), "previous_fetch": old_meta.get("fetched_at"), "files": {}, "warnings": []}
    old_hash = sha256_file(dest) if os.path.exists(dest) else None
    fresh = False
    if not offline:
        tmp = dest + ".new"
        try:
            _download(settings["upstream"]["uad_url"], tmp)
            data = read_json(tmp)
            if not isinstance(data, dict) or len(data) < 500:
                raise ToolError("the downloaded list has too few entries")
            if old_hash and sha256_file(tmp) != old_hash:
                shutil.copy2(dest, os.path.join(ws.upstream_dir, "history", "%s_%s_%s" % (new_run_id(), old_hash[:8], name)))
            os.replace(tmp, dest)
            fresh = True
        except (urllib.error.URLError, OSError, ValueError, ToolError) as e:
            meta["warnings"].append("Could not refresh %s (%s)." % (name, e))
            if os.path.exists(tmp):
                os.remove(tmp)
    if os.path.exists(dest):
        h = sha256_file(dest)
        meta["files"][name] = {"sha256": h, "bytes": os.path.getsize(dest), "fresh": fresh, "entries": len(read_json(dest)),
                               "changed_since_previous": bool(old_hash) and h != old_hash, "url": settings["upstream"]["uad_url"]}
        say("  %-16s %s  %s" % (name, h[:12], "changed" if old_hash and h != old_hash else ("unchanged" if fresh and old_hash else ("new" if fresh else "earlier copy"))))
    else:
        meta["warnings"].append("The copy that ships with Molt is used.")
    write_json(meta_path, meta)
    for w in meta["warnings"]:
        say("  WARNING: " + w)
    return meta


# ----------------------------------------------------------------------------
# Snapshot
# ----------------------------------------------------------------------------

def list_packages(adb, flags=""):
    """Output of "pm list packages". A failed or empty scan stops the run, because it would look like missing apps."""
    rc, out = adb.shell_rc("pm list packages --user 0" + (" " + flags if flags else ""), timeout=180)
    may_be_empty = flags in ("-d", "-3")
    if rc != 0 or (not may_be_empty and not parse_pm_list(out)) or re.search(r"exception|^error", out, re.I | re.M):
        raise ToolError("The device did not return a complete app list (%s). Unlock it, reconnect the cable and run this again. Nothing was changed."
                        % (out.strip()[:120] or "empty answer"))
    return out


def capture_lists(adb, outdir, prefix):
    """Saves the package lists of the device (all, system, downloaded, disabled) and returns them. Raises an error when a list is empty,
    because an empty list once looked like "all apps are gone"."""
    cmds = {
        prefix + "_all.txt": "-f -u",
        prefix + ".txt": "",
        prefix + "_system.txt": "-s",
        prefix + "_downloaded.txt": "-3",
        prefix + "_disabled.txt": "-d",
    }
    res = {}
    for fname, flags in cmds.items():
        out = list_packages(adb, flags)
        write_text(os.path.join(outdir, fname), out + "\n")
        res[fname] = out
    return res


def capture_measurements(adb, sdk, outdir, suffix):
    """Saves storage, memory, battery, temperature and processor load as the device prints them."""
    m = {}
    items = [
        ("df_%s.txt" % suffix, "df /data"),
        ("meminfo_%s.txt" % suffix, "dumpsys meminfo"),
        ("uptime_%s.txt" % suffix, "cat /proc/uptime"),
        ("battery_%s.txt" % suffix, "dumpsys battery"),
        ("top_%s.txt" % suffix, "top -b -n 1 -m 15"),
        ("cpufreq_%s.txt" % suffix, "cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq"),
    ]
    if sdk >= 29:
        items.append(("thermal_%s.txt" % suffix, "dumpsys thermalservice"))
    for fname, cmd in items:
        out = adb.shell(cmd, timeout=180)
        write_text(os.path.join(outdir, fname), out + "\n")
        m[fname] = out
    return m


def summarize_measurements(m, suffix):
    """The numbers of capture_measurements() for the report."""
    df = parse_df(m.get("df_%s.txt" % suffix, ""))
    mem = parse_meminfo(m.get("meminfo_%s.txt" % suffix, ""))
    return {
        "df": df,
        "ram_total_kb": mem["total_kb"], "ram_used_kb": mem["used_kb"], "ram_free_kb": mem["free_kb"],
        "uptime_s": parse_uptime(m.get("uptime_%s.txt" % suffix, "")),
        "battery": parse_battery(m.get("battery_%s.txt" % suffix, "")),
        "thermal_status": parse_thermal(m.get("thermal_%s.txt" % suffix, "")),
        "busy": [(c, a) for c, a in parse_top(m.get("top_%s.txt" % suffix, "")) if c >= 30.0],
    }


def new_context(ws, device_id_arg=None, need_connect=True):
    """Connects and returns (settings, adb, device, id of the device). The id belongs to a key made from the serial number, so two devices of the
    same model stay apart. The serial number itself is not stored."""
    ws.ensure()
    settings = ws.settings()
    adb = Adb(settings)
    known = settings.get("devices") or {}
    adb.connect((known.get(device_id_arg) or {}).get("key"), wireless=any(d.get("wireless") for d in known.values()))
    adb.key = adb.device_key()
    props = read_props(adb)
    dev = Device(adb, props)
    if dev.sdk and dev.sdk < 26:
        say("NOTE: Android SDK %d. Molt is built for Android 8 and newer." % dev.sdk)
    cu = adb.shell("am get-current-user").strip()
    if re.match(r"^\d+$", cu) and cu != "0":
        raise ToolError("The device is currently in another user / second space (user %s). Switch back to the main user (owner), then run this again. Nothing was changed." % cu)
    did = resolve_device_id(ws, settings, dev, adb.key, device_id_arg)
    if bool(settings["devices"][did].get("wireless")) != adb.wireless:
        settings["devices"][did]["wireless"] = adb.wireless
        ws.save_settings(settings)
    return settings, adb, dev, did


SETUP_VERSION = 1


def require_setup(settings, did):
    """Reading for a plan and changing need a finished setup of exactly this device. Undoing never does."""
    if ((settings.get("devices") or {}).get(did) or {}).get("setup", {}).get("version") != SETUP_VERSION:
        raise ToolError("The setup of this device is not finished. Run '%s doctor' once with this device connected. Nothing was changed." % CMD)


def probe_appops(adb):
    """Does the ROM accept a limit from ADB? Writes the current mode of the shell app back, so nothing changes."""
    pkg, op = "com.android.shell", "RUN_IN_BACKGROUND"
    mode = parse_appops_mode(adb.shell("cmd appops get --user 0 %s %s" % (pkg, op)), op)
    if mode is None:
        return "unknown"
    out = adb.shell("cmd appops set --user 0 %s %s %s" % (pkg, op, mode))
    return "refused" if "SecurityException" in out or "MANAGE_APP_OPS_MODES" in out else "accepted"


def listed_mode(text, op):
    """The mode of one app-op in the list of all app-ops of a package. The list leaves out what has the default."""
    if not text or re.search(r"exception|usage:|^error|no uid for", text, re.I | re.M):
        return None
    return parse_appops_mode(text, op) or "default"


def read_present(adb, dev, packages, facts):
    """The current limits of these apps. Off and uninstalled apps are in the app lists already."""
    state = {}
    ops = [op for op, since in (("RUN_ANY_IN_BACKGROUND", 28), ("RUN_IN_BACKGROUND", 24), ("POST_NOTIFICATION", 33), ("SYSTEM_ALERT_WINDOW", 23)) if dev.sdk >= since]
    texts = adb.each(packages, ["cmd appops get --user 0 $p"])
    for p in sorted(packages):
        f = facts.get(p, {})
        state[p] = {"ops": {op: listed_mode(texts.get(p), op) for op in ops},
                    "notifications": f.get("post_notifications_granted"), "suspended": bool(f.get("user0_suspended"))}
    return state


def read_present_settings(adb):
    return {"%s/%s" % (ns, key): adb.shell("settings get %s %s" % (ns, key)).strip() for ns, key in ALLOWED_SETTINGS}


def has_sim(adb, dev):
    """False only for a tablet without a mobile network. A phone always counts as one with it."""
    return dev.form == "phone" or "feature:android.hardware.telephony\n" in adb.shell("pm list features") + "\n"


def cmd_snapshot(ws, args):
    """Reads the device into a new run folder. Changes nothing."""
    if not args.skip_upstream:
        sync_upstream(ws, ws.settings(), offline=args.offline)
    settings, adb, dev, did = new_context(ws, args.device_id)
    require_setup(settings, did)
    ddir = ws.device_dir(did)
    desired = read_json(os.path.join(ddir, "desired_state.json"), default={})
    mode = args.mode
    if mode == "auto":
        mode = "rerun" if desired else "initial"
    profile = (args.profile or desired.get("network_profile") or settings["devices"].get(did, {}).get("network_profile") or "A").upper()
    if profile not in ("A", "B"):
        raise ToolError("--profile must be A or B.")
    settings["devices"].setdefault(did, {})["network_profile"] = profile
    ws.save_settings(settings)
    run_id = new_run_id()
    run_dir = os.path.join(ws.runs_dir(did), run_id)
    snap = os.path.join(run_dir, "snapshot")
    heading("Step S: Read-only snapshot of %s (%s, Android SDK %s, %s)" % (dev.label, dev.model, dev.sdk, dev.skin))
    say("Run folder: " + run_dir)
    knowledge.collect(ws, adb, dev, did)
    write_text(os.path.join(snap, "device_props.txt"), "\n".join("%s=%s" % kv for kv in dev.props.items()) + "\n")
    policy = adb.shell("dumpsys device_policy")
    for note in check_not_managed(adb, settings, did, policy):
        say("  NOTE: " + note)
    admins = parse_device_admins(policy)
    users_out = adb.shell("pm list users")
    user_ids = re.findall(r"UserInfo\{(\d+):", users_out)
    EVENT("phase", name="apps")
    say("  reading app lists ...")
    lists = capture_lists(adb, snap, "packages_before")
    EVENT("phase", name="details")
    say("  reading package details (this can take a minute) ...")
    dump = adb.shell("dumpsys package packages", timeout=300)
    write_text(os.path.join(snap, "package_dump.txt"), dump + "\n")
    facts = parse_package_dump(dump)
    EVENT("phase", name="roles")
    say("  reading protected roles ...")
    roles = collect_roles(adb, dev.sdk)
    for a in admins:
        roles.setdefault(a, "device admin")
    EVENT("phase", name="measure")
    say("  measuring storage, RAM, battery, heat ...")
    meas = capture_measurements(adb, dev.sdk, snap, "before")
    write_text(os.path.join(snap, "diskstats_before.txt"), adb.shell("dumpsys diskstats", timeout=180) + "\n")
    write_text(os.path.join(snap, "dexopt_before.txt"), adb.shell("dumpsys package dexopt", timeout=300) + "\n")
    saw = adb.shell("cmd appops query-op SYSTEM_ALERT_WINDOW allow")
    write_text(os.path.join(snap, "appops_saw_allow.txt"), saw + "\n")
    downloaded = set(parse_pm_list(lists["packages_before_downloaded.txt"]))
    bg_state = {}
    if dev.sdk >= 28:
        say("  reading background state of downloaded apps ...")
        for p, text in adb.each(downloaded, ["am get-standby-bucket --user 0 $p", "cmd appops get --user 0 $p RUN_ANY_IN_BACKGROUND"]).items():
            first, _nl, rest = text.partition("\n")
            bg_state[p] = {"bucket": parse_bucket(first), "run_any_in_background": parse_appops_mode(rest, "RUN_ANY_IN_BACKGROUND")}
    summ = summarize_measurements(meas, "before")
    rules = load_rules(ws)
    sim = has_sim(adb, dev)
    prot = Protector(rules, roles, desired.get("protected_overrides"), load_catalog(ws), sim)
    uad = Uad(uad_path(ws))
    shutil.copy2(uad_path(ws), os.path.join(snap, "uad_lists.json"))
    mem = parse_meminfo(meas["meminfo_before.txt"])
    all_paths = dict(parse_pm_list(lists["packages_before_all.txt"], with_paths=True))
    installed = set(parse_pm_list(lists["packages_before.txt"]))
    disabled = set(parse_pm_list(lists["packages_before_disabled.txt"]))
    systemset = set(parse_pm_list(lists["packages_before_system.txt"]))
    rows = []
    for pkg in sorted(all_paths):
        f = facts.get(pkg, {})
        path = all_paths.get(pkg, "")
        dl = pkg in downloaded or path.startswith("/system/custom/") or "/custom/app/" in path
        e = uad.get(pkg) or {}
        state = "removed_for_user0" if pkg not in installed else ("disabled" if pkg in disabled else "enabled")
        rows.append({
            "package": pkg,
            "state": state,
            "downloaded_type": "yes" if dl else "",
            "system": "yes" if pkg in systemset else "",
            "path": path,
            "uid": f.get("uid") if f.get("uid") is not None else "",
            "shared_user": f.get("shared_user", ""),
            "chain3_blockable": ("yes" if (f.get("uid") or 0) >= 10000 and not f.get("shared_user") else "no"),
            "persistent": "yes" if "PERSISTENT" in f.get("flags", "").split() else "",
            "local_protect": prot.reason(pkg, planner.is_own({"downloaded_type": "yes" if dl else "", "system": "yes" if pkg in systemset else "", "path": path, "package": pkg})),
            "uad_list": e.get("list", ""),
            "uad_removal": e.get("removal", ""),
            "uad_description": re.sub(r"\s+", " ", e.get("description", ""))[:400],
            "uad_needed_by": " ".join(Uad._list(e, "neededBy")),
            "uad_dependencies": " ".join(Uad._list(e, "dependencies")),
            "pss_before_mb": round(pss_for_package(mem["pss"], pkg) / 1024.0, 1) if pss_for_package(mem["pss"], pkg) else "",
            "bucket_before": (bg_state.get(pkg) or {}).get("bucket", ""),
            "run_any_bg_before": (bg_state.get(pkg) or {}).get("run_any_in_background", ""),
        })
    csv_path = os.path.join(snap, "packages.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else ["package"])
        w.writeheader()
        for r in rows:
            w.writerow(r)
    snapshot_sha = sha256_file(os.path.join(snap, "packages_before_all.txt"))
    summary = {
        "tool_version": TOOL_VERSION, "stamp": knowledge.stamp(), "run_id": run_id, "device_id": did, "label": dev.label,
        "model": dev.model, "brand": dev.brand, "sdk": dev.sdk, "android": dev.props.get("ro.build.version.release"),
        "skin": dev.skin, "form": dev.form, "sim": sim, "connection": "wifi" if adb.wireless else "usb", "build": dev.build, "build_identity": dev.build_identity, "security_patch": dev.props.get("ro.build.version.security_patch"),
        "network_profile": profile, "mode": mode, "users_count": len(user_ids), "user_ids": user_ids,
        "managed_device": False, "snapshot_sha256": snapshot_sha,
        "counts": {"all_including_removed": len(all_paths), "installed_user0": len(installed),
                   "system": len(systemset & installed), "downloaded": len(downloaded), "disabled": len(disabled)},
        "protected_roles": roles,
        "measurements_before": summ,
        "google_play_installed": "com.android.vending" in installed,
        "gms_installed": "com.google.android.gms" in installed,
        "platform_notes": platform_notes(dev, "com.android.vending" in installed),
        "created_at": now_iso(),
    }
    write_json(os.path.join(snap, "device_summary.json"), summary)
    EVENT("phase", name="present")
    say("  reading what is already changed ...")
    found, _summary, _catalog = find_candidates(ws, run_dir, {"device_id": did})
    mine = {p for p, d in (desired.get("packages") or {}).items() if d.get("desired_action") not in (None, "keep")}
    ask = {i["package"] for i in found["items"]} | (mine & installed - disabled)
    write_json(os.path.join(snap, "present.json"), {"packages": read_present(adb, dev, ask, facts), "settings": read_present_settings(adb),
                                                    "keyboards": keyboards.read(adb.shell, keyboard_table())})
    drift = None
    if desired:
        drift = compute_drift(ws, did, adb, dev, desired, lists=lists, current_profile=profile)
        write_json(os.path.join(run_dir, "drift_report.json"), drift)
        write_text(os.path.join(run_dir, "drift_report.md"), drift_markdown(drift))
    write_json(os.path.join(run_dir, "run.json"), {"run_id": run_id, "device_id": did, "status": "snapshot",
                                                   "mode": mode, "network_profile": profile,
                                                   "snapshot_sha256": snapshot_sha, "created_at": now_iso(),
                                                   "tool_version": TOOL_VERSION, "stamp": knowledge.stamp()})
    bundle = build_bundle(ws, did, run_dir, summary, drift)
    say("")
    say("Snapshot finished. Nothing on the device was changed.")
    say("  Apps installed for user 0: %d (system %d, downloaded %d, disabled %d)" % (
        len(installed), len(systemset & installed), len(downloaded), len(disabled)))
    for note in summary["platform_notes"]:
        say("  NOTE: " + note)
    if drift:
        say("  Drift: %d regressed, %d new since last run, %d removed by OTA, %d compliant. OS change: %s" % (
            len(drift["regressed"]), len(drift["new_since_last_run"]), len(drift["removed_by_ota"]),
            drift["compliant_count"], drift["os_change"]))
    say("")
    say("RUN ID: " + run_id)
    say("Next: %s plan" % CMD)
    say("Optional, for an assistant: REVIEW BUNDLE in " + bundle)
    return run_dir


def build_bundle(ws, did, run_dir, summary, drift):
    """Copies the files that a reviewer needs into one folder. The folder holds no serial number and no account."""
    b = os.path.join(run_dir, "review_bundle")
    os.makedirs(b, exist_ok=True)
    snap = os.path.join(run_dir, "snapshot")
    copies = [
        (os.path.join(snap, "device_summary.json"), "01_device_summary.json"),
        (os.path.join(snap, "packages.csv"), "02_packages.csv"),
        (os.path.join(snap, "appops_saw_allow.txt"), "03_appops_display_over_apps.txt"),
        (os.path.join(snap, "top_before.txt"), "04_top_before.txt"),
        (os.path.join(snap, "thermal_before.txt"), "05_thermal_before.txt"),
        (os.path.join(DATA_DIR, "assistant", "PLANNER_PROMPT.md"), "06_PLANNER_PROMPT.md"),
        (os.path.join(DATA_DIR, "assistant", "KNOWLEDGE_PACKAGES.md"), "07_KNOWLEDGE_PACKAGES.md"),
        (os.path.join(DATA_DIR, "assistant", "WORKFLOW.md"), "08_WORKFLOW.md"),
        # The two files above point to it. 12 belongs to "inspect", which writes into the same folder.
        (os.path.join(DATA_DIR, "assistant", "KNOWLEDGE_NETWORK.md"), "13_KNOWLEDGE_NETWORK.md"),
        (os.path.join(run_dir, "drift_report.md"), "09_drift_report.md"),
        (os.path.join(ws.device_dir(did), "desired_state.json"), "10_desired_state.json"),
        (os.path.join(ws.device_dir(did), "run_history.json"), "11_run_history.json"),
    ]
    present = []
    for src, dst in copies:
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(b, dst))
            present.append(dst)
    readme = [
        "# Review bundle (read this file first)", "",
        "Produced by Molt %s at %s. Everything here was READ from the device; nothing was changed." % (TOOL_VERSION, now_iso()), "",
        "| Field | Value |", "|---|---|",
        "| run_id | %s |" % summary["run_id"],
        "| device_id | %s |" % did,
        "| device | %s (model %s) |" % (summary["label"], summary["model"]),
        "| Android / SDK | %s / %s |" % (summary["android"], summary["sdk"]),
        "| skin / build | %s / %s |" % (summary["skin"], summary["build"]),
        "| session mode | %s |" % summary["mode"],
        "| network profile | %s |" % summary["network_profile"],
        "| snapshot_sha256 | %s |" % summary["snapshot_sha256"],
        "| Google Play installed | %s |" % summary["google_play_installed"], "",
        "## Platform notes (what this ROM is known to refuse)", ""] + ["- " + x for x in summary.get("platform_notes", [])] + ["",
        "## Files", "",
    ]
    desc = {
        "01_device_summary.json": "device facts, counts, protected roles (home, keyboard, dialer, SMS, browser, assistant, accessibility, WebView, camera, gallery, device admins), before-measurements",
        "02_packages.csv": "EVERY package with state, downloaded_type (the † mark), path, uid, shared_user, chain3_blockable, local_protect (local hard denylist verdict), UAD-ng list/removal/description/neededBy/dependencies, PSS before",
        "03_appops_display_over_apps.txt": "apps allowed to display over other apps (Group A3 input)",
        "04_top_before.txt": "CPU snapshot", "05_thermal_before.txt": "thermal status",
        "06_PLANNER_PROMPT.md": "how to build the plan, with the review page template. Follow this file",
        "07_KNOWLEDGE_PACKAGES.md": "what is known about packages on Chinese vivo, OPPO and OnePlus ROMs, and what device tests measured",
        "08_WORKFLOW.md": "the plan.json schema, the state files and the drift classes",
        "13_KNOWLEDGE_NETWORK.md": "Private DNS, blocking per app (network profile B) and the tools for it",
        "09_drift_report.md": "re-runs only: REGRESSED / NEW_SINCE_LAST_RUN / REMOVED_BY_OTA / COMPLIANT",
        "10_desired_state.json": "re-runs only: what was approved before", "11_run_history.json": "re-runs only: every earlier run",
    }
    for p in present:
        readme.append("- `%s`: %s" % (p, desc.get(p, "")))
    readme += ["", "## The plan you must output after the user approves", "",
               "Output ONE JSON object in a ```json code block (and as a downloadable file named plan.json if you can). The user saves it with `save-plan`. Schema:", "",
               "```json", json.dumps(plan_template(summary), indent=2), "```", "",
               "Rules the executor enforces locally (it will refuse violating items): package must exist on the device; local_protect must be empty; "
               "group E (Expert) may only use disable, suspend or bg_restrict; restrict_overlay only for group A3; settings only global wifi_scan_always_enabled / ble_scan_always_enabled = 0 and secure switch_quick_app_service = 0; app stores (A4) only mute when Google Play is missing; "
               "network_block only when network profile is B; run_id and snapshot_sha256 must match this bundle; ids must be unique."]
    write_text(os.path.join(b, "00_README_FIRST.md"), "\n".join(readme) + "\n")
    return b


def plan_template(summary):
    """An empty plan for this snapshot. The hash ties the plan to the snapshot, so a plan can never be used on another device or an older reading."""
    return {
        "plan_schema": PLAN_SCHEMA,
        "device_id": summary.get("device_id"),
        "run_id": summary.get("run_id"),
        "snapshot_sha256": summary.get("snapshot_sha256"),
        "network_profile": summary.get("network_profile", "A"),
        "if_refused": "restrict",
        "approval_text": "<paste the user's exact approval code here>",
        "items": [
            {"id": "A1", "package": "com.example.feed", "action": "disable", "group": "A1", "name": "Lock-screen feed",
             "evidence": "PROVEN-CN", "reason": "one line", "network_block": False}
        ],
        "settings": [{"id": "S1", "namespace": "global", "key": "wifi_scan_always_enabled", "value": "0"}],
        "optimize": {"bg_dexopt": False},
    }


# ----------------------------------------------------------------------------
# Plan validation
# ----------------------------------------------------------------------------

def latest_run_dir(ws, did, status=None):
    """The newest run folder, or the newest one with one of these states."""
    rd = ws.runs_dir(did)
    if not os.path.isdir(rd):
        return None
    for name in sorted(os.listdir(rd), reverse=True):
        p = os.path.join(rd, name)
        rj = read_json(os.path.join(p, "run.json"), default={})
        if rj and (status is None or rj.get("status") in status):
            return p
    return None


def find_run(ws, run_arg, status=None):
    """Locate a run folder by id (searching all devices) or the newest run with the given status."""
    if run_arg:
        for did in (os.listdir(ws.devices_dir) if os.path.isdir(ws.devices_dir) else []):
            p = os.path.join(ws.runs_dir(did), run_arg)
            if os.path.isdir(p):
                return p
        raise ToolError("Run %s was not found under %s." % (run_arg, ws.devices_dir))
    best = None
    for did in (os.listdir(ws.devices_dir) if os.path.isdir(ws.devices_dir) else []):
        p = latest_run_dir(ws, did, status)
        if p and (best is None or os.path.basename(p) > os.path.basename(best)):
            best = p
    if not best:
        raise ToolError("No suitable run found. Run the snapshot step first.")
    return best


def validate_plan(plan, run, summary, packages_csv_rows, protector):
    """Checks a plan against the snapshot and all protection rules. Returns (errors, warnings). A plan with one error is not used at all.
    Every plan passes here, whether it comes from the window, the command line or an LLM."""
    errors, warnings = [], []
    if not isinstance(plan, dict):
        return ["The plan is not a JSON object."], warnings
    if plan.get("plan_schema") != PLAN_SCHEMA:
        errors.append("plan_schema must be %r." % PLAN_SCHEMA)
    for k in ("device_id", "run_id", "snapshot_sha256"):
        if plan.get(k) != run.get(k if k != "device_id" else "device_id"):
            errors.append("%s in the plan (%r) does not match this run (%r). The plan was made for a different snapshot." % (k, plan.get(k), run.get(k)))
    prof = (plan.get("network_profile") or "A").upper()
    if prof != (run.get("network_profile") or "A").upper():
        errors.append("network_profile %s does not match the snapshot's profile %s." % (prof, run.get("network_profile")))
    pol = plan.get("if_refused", "restrict")
    if pol not in REFUSAL_POLICIES:
        errors.append("if_refused must be one of %s." % ", ".join(REFUSAL_POLICIES))
    rows = {r["package"]: r for r in packages_csv_rows}
    seen_ids, seen_pkgs = set(), set()
    items = plan.get("items") or []
    if not isinstance(items, list):
        errors.append("items must be a list.")
        items = []
    play, unknown_off = summary.get("google_play_installed", True), 0
    for it in items:
        if not isinstance(it, dict):
            errors.append("every item must be a JSON object (got %r)." % (it,))
            continue
        tag = "%s %s" % (it.get("id"), it.get("package"))
        iid, pkg, act, grp = it.get("id"), it.get("package"), it.get("action"), str(it.get("group", ""))
        if not iid or not ID_RE.match(str(iid)):
            errors.append("%s: id must look like A1, R12, V3, E2, C4." % tag)
        elif iid in seen_ids:
            errors.append("%s: duplicate id." % tag)
        seen_ids.add(iid)
        if not pkg or not PKG_RE.match(str(pkg)):
            errors.append("%s: invalid package name." % tag)
            continue
        if pkg in seen_pkgs:
            errors.append("%s: package listed twice." % tag)
        seen_pkgs.add(pkg)
        if act not in ALLOWED_ACTIONS:
            errors.append("%s: action must be one of %s." % (tag, ", ".join(ALLOWED_ACTIONS)))
        if not re.match(r"^(A[1-4]|R|V|E|C|B|X|U|K)$", grp):
            errors.append("%s: group must be A1, A2, A3, A4, R (Recommended), V (Advanced), E (Expert), C (background), X (extra round), U (unknown) or K (keyboard)." % tag)
        if grp == "E" and act not in ("disable", "suspend", "bg_restrict", "keep"):
            errors.append("%s: Expert items may only be disabled, suspended or background-restricted, never uninstalled." % tag)
        if grp == "A4" and not play and act in ("uninstall", "disable", "suspend"):
            errors.append("%s: Google Play is not installed, so a preinstalled app store may only be muted (it may be the only way to update system apps)." % tag)
        if act == "uninstall" and pkg.lower() in protector.disable_only:
            errors.append("%s: this package must never be uninstalled (disable_only list of the protection rules)." % tag)
        if act == "suspend" and pkg.lower() in protector.never_suspend:
            errors.append("%s: suspending this package is known to break features (never_suspend list)." % tag)
        if act == "restrict_overlay" and grp != "A3":
            errors.append("%s: restrict_overlay is only for group A3." % tag)
        if act == "restrict_overlay" and pkg.lower() in protector.overlay_never:
            errors.append("%s: this app's overlay (caller ID / in-call) must never be restricted." % tag)
        if it.get("network_block") and prof != "B":
            errors.append("%s: network_block needs network profile B." % tag)
        r = rows.get(pkg)
        if not r:
            errors.append("%s: package is not on this device (not in packages.csv)." % tag)
            continue
        if grp == "U":
            lock = planner.unknown_lock(r)
            if lock:
                errors.append("%s: an unknown app that stays as it is: %s." % (tag, lock))
            if act not in ("disable", "bg_restrict", "keep"):
                errors.append("%s: an unknown app may only be limited or turned off." % tag)
            if act == "disable" and r["downloaded_type"] != "yes":
                unknown_off += 1
        if r["state"] == "removed_for_user0" and act != "keep":
            warnings.append("%s: already removed for user 0; it will be skipped." % tag)
        why = protector.reason(pkg, planner.is_own(r))
        if why and act != "keep":
            errors.append("%s: REFUSED by local protection rules (%s)." % (tag, why))
    if unknown_off > planner.UNKNOWN_OFF_PER_RUN:
        errors.append("Only %d unknown system app can be turned off in one run." % planner.UNKNOWN_OFF_PER_RUN)
    for s in plan.get("settings") or []:
        if not isinstance(s, dict):
            errors.append("every setting must be a JSON object.")
            continue
        key = (s.get("namespace", "global"), s.get("key"))
        if key not in ALLOWED_SETTINGS or str(s.get("value")) != ALLOWED_SETTINGS[key]:
            errors.append("setting %s: only global wifi_scan_always_enabled=0, global ble_scan_always_enabled=0 and secure switch_quick_app_service=0 are allowed." % (s.get("key"),))
        if not s.get("id") or not ID_RE.match(str(s.get("id"))):
            errors.append("setting %s: id must look like S1." % (s.get("key"),))
    opt = plan.get("optimize") or {}
    if not isinstance(opt, dict):
        errors.append("optimize must be an object like {\"bg_dexopt\": false}.")
    return errors, warnings


def load_csv_rows(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def run_protector(ws, run_dir, did):
    summary = read_json(os.path.join(run_dir, "snapshot", "device_summary.json"))
    desired = read_json(os.path.join(ws.device_dir(did), "desired_state.json"), default={})
    rules = load_rules(ws)
    return Protector(rules, summary.get("protected_roles", {}), desired.get("protected_overrides"), load_catalog(ws), summary.get("sim", True)), summary


def get_clipboard_text():
    """The text of the clipboard through the tools of the system, for the command line only."""
    try:
        import tkinter
        r = tkinter.Tk()
        r.withdraw()
        t = r.clipboard_get()
        r.destroy()
        if t:
            return t
    except Exception:
        pass
    if IS_WINDOWS:
        p = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return p.stdout.decode("utf-8", "replace")
    raise ToolError("Could not read the clipboard. Save the plan to a file and use --file instead.")


def extract_json_object(text):
    """Finds the plan in a text that may have other text around it."""
    t = text.strip()
    blocks = re.findall(r"```json\s*\n(.*?)\n```", t, re.S) + re.findall(r"```[A-Za-z]*\s*\n(.*?)\n```", t, re.S)
    for b in blocks:
        try:
            obj = json.loads(b[b.find("{"):b.rfind("}") + 1])
        except (ValueError, json.JSONDecodeError):
            continue
        if isinstance(obj, dict) and obj.get("plan_schema"):
            return obj
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < i:
        raise ToolError("No JSON object found. Copy the whole plan code block.")
    try:
        return json.loads(t[i:j + 1])
    except json.JSONDecodeError as e:
        raise ToolError("The copied plan is not valid JSON (%s). Copy the whole code block again with the Copy button." % e)


def cmd_save_plan(ws, args):
    """Reads a plan, checks it, and saves it in the run folder."""
    run_dir = find_run(ws, args.run, status=("snapshot", "planned"))
    run = read_json(os.path.join(run_dir, "run.json"))
    if args.file:
        plan = extract_json_object(read_text(args.file))
    else:
        plan = extract_json_object(get_clipboard_text())
    prot, summary = run_protector(ws, run_dir, run["device_id"])
    rows = load_csv_rows(os.path.join(run_dir, "snapshot", "packages.csv"))
    errors, warnings = validate_plan(plan, run, summary, rows, prot)
    heading("Step P: Check the approved plan")
    for w in warnings:
        say("  warning: " + w)
    if errors:
        for e in errors:
            say("  ERROR: " + e)
        write_text(os.path.join(run_dir, "plan_errors.txt"), "\n".join(errors) + "\n")
        raise ToolError("The plan was NOT saved (%d problems). The problems are listed in: %s"
                        % (len(errors), os.path.join(run_dir, "plan_errors.txt")))
    write_json(os.path.join(run_dir, "plan.json"), plan)
    run["status"] = "planned"
    run["plan_saved_at"] = now_iso()
    write_json(os.path.join(run_dir, "run.json"), run)
    items = plan.get("items") or []
    say("  Plan saved: %s" % os.path.join(run_dir, "plan.json"))
    say("  %d app items, %d settings, optimize=%s, if refused: %s" % (
        len(items), len(plan.get("settings") or []), (plan.get("optimize") or {}).get("bg_dexopt", False), plan.get("if_refused", "restrict")))
    by = {}
    for it in items:
        by.setdefault(it["action"], 0)
        by[it["action"]] += 1
    for k in sorted(by):
        say("    %-17s %d" % (k, by[k]))
    say("Next: the dry run (changes nothing):")
    say("  " + CMD + " apply")


def load_catalog(ws):
    user = read_json(os.path.join(ws.config_dir, "catalog_user.json"), default={})
    problems = planner.check_catalog(user) + planner.check_notes(user) if user else []
    if problems:
        raise ToolError("config/catalog_user.json has problems: " + " | ".join(problems[:5]))
    return planner.Catalog(read_json(os.path.join(DATA_DIR, "catalog.json")), user)


def find_candidates(ws, run_dir, run):
    """The suggestions and unknown apps of a run, from its snapshot."""
    snap = os.path.join(run_dir, "snapshot")
    summary = dict(read_json(os.path.join(snap, "device_summary.json")), uninstall17=bool(ws.settings().get("android17_uninstall")))
    rows = load_csv_rows(os.path.join(snap, "packages.csv"))
    catalog = load_catalog(ws)
    overlay = set(re.findall(r"^\s*(?:package:)?([\w]+(?:\.[\w]+)+)", read_text(os.path.join(snap, "appops_saw_allow.txt"), default=""), re.M))
    busy = {re.split(r":", a)[0] for _c, a in (summary.get("measurements_before") or {}).get("busy") or []}
    desired = read_json(os.path.join(ws.device_dir(run["device_id"]), "desired_state.json"), default={})
    now = read_json(os.path.join(snap, "present.json"), default={})
    mine = {p: d for p, d in (desired.get("packages") or {}).items() if not rolled_back_run(ws, run["device_id"], d)}
    info = (ws.settings().get("devices") or {}).get(run["device_id"]) or {}

    def gate(pkg):
        return keyboards.lock_reason(pkg, now.get("keyboards"), valid_proof(info, summary["build"]), keyboard_table())
    found = planner.candidates(rows, summary, catalog, overlay, busy, desired, now, mine, load_rules(ws), gate, seen_refusals(ws, run["device_id"], summary["build"]))
    # A package that a staying app needs is not selected in advance. Apply checks this again.
    uad = Uad(os.path.join(snap, "uad_lists.json"))
    running = [r["package"] for r in rows if r["state"] == "enabled"]
    off = [i["package"] for i in found["items"] if i["level"] and i["action"] in ("disable", "uninstall", "suspend")]
    blocked = dependency_blocks(off, running, uad)
    for i in found["items"]:
        if i["package"].lower() in blocked:
            i["level"], i["note"] = 0, "another app needs it"
    return found, summary, catalog


def seen_refusals(ws, did, build):
    """What the device test found on this very device, as {package: [refused actions]}. A system update can change it, so only the same build counts."""
    folder, found = os.path.join(ws.device_dir(did), "tests"), {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        test = read_json(os.path.join(folder, name), default={}) if name.endswith(".json") else {}
        if (test.get("device") or {}).get("build") != build:
            continue
        for x in test.get("actions") or []:
            if x["status"] in ("refused", "protected_by_phone") and x["action"] in ("disable", "suspend"):
                found.setdefault(x["package"], set()).add(x["action"])
        for pkg, x in (test.get("refusals") or {}).items():
            if x["status"] in ("refused", "protected_by_phone"):
                found.setdefault(pkg, set()).add("disable")
    return {p: sorted(a) for p, a in found.items()}


def valid_proof(info, build):
    """The passed lock screen test of a keyboard. A system update can change the lock screen, so it ends the proof."""
    proof = info.get("keyboard_proof")
    return proof if proof and proof.get("build") == build else None


def cmd_plan(ws, args):
    """Suggest and save a plan with the built-in catalog. No LLM and no network."""
    run_dir = find_run(ws, args.run, status=("snapshot", "planned"))
    run = read_json(os.path.join(run_dir, "run.json"))
    found, summary, catalog = find_candidates(ws, run_dir, run)
    heading("Suggestions for %s (%s, Android %s)" % (summary["label"], summary["skin"], summary["android"]))
    count = {}
    for i in found["items"]:
        count[i["group"]] = count.get(i["group"], 0) + 1
    for g in ("A1", "A2", "A3", "A4", "R", "V", "E", "Y", "C"):
        if count.get(g):
            say("  %-28s %d" % (planner.TITLES[g], count[g]))
    say("  %-28s %d" % ("Unknown", len(found["unknown"])))
    say("  %-28s %d" % ("No change needed", len(found["applied"])))
    prompt = read_text(os.path.join(DATA_DIR, "assistant", "PLANNER_PROMPT.md"))
    page = os.path.join(run_dir, "review.html")
    write_text(page, planner.review_page(prompt, planner.page_data(found, summary, catalog), os.path.join(DATA_DIR, "brand")))
    write_text(os.path.join(run_dir, "review.md"), planner.review_text(found))
    write_json(os.path.join(run_dir, "unknown_packages.json"), {"device": {k: summary.get(k) for k in ("brand", "model", "skin", "android", "sdk", "build")}, "packages": found["unknown"]})
    say("Review page: " + page)
    level = args.level or "none"
    if not (args.level or args.code or args.add or args.limit or args.turn_off or args.action):
        if IS_WINDOWS and not ws.settings().get("fast_mode") and not args.no_open and OUT is _print:
            try:
                os.startfile(page)
            except OSError:
                pass
        say("Nothing is selected yet. Tick the apps on the page and press Copy choices, then run:")
        say('  %s plan --code "<the copied text>"' % CMD)
        say("Or take a ready selection: %s plan --level minimal   (or recommended, thorough)" % CMD)
        if found["unknown"]:
            say("To look at the unknown apps: %s unknown" % CMD)
        return 0

    def names(text):
        return [x.strip() for x in (text or "").split(",") if x.strip()]
    actions = {}
    for pair in names(args.action):
        if "=" not in pair:
            raise ToolError("--action needs pairs such as com.example.app=mute.")
        key, verb = pair.split("=", 1)
        actions[key.strip()] = verb.strip()
    chosen, policy, unknown = planner.choose(found, level, args.code, names(args.add), names(args.skip), names(args.limit), names(args.turn_off), actions)
    policy = args.if_refused or policy or "strongest"
    plan = planner.build_plan(found, chosen, summary, PLAN_SCHEMA, policy, "level %s; code %s; add %s; skip %s; limit %s; turn off %s" % (
        level, args.code or "-", args.add or "-", args.skip or "-", args.limit or "-", args.turn_off or "-"), unknown)
    if not plan["items"] and not plan["settings"] and not plan["optimize"]["bg_dexopt"]:
        if args.level and args.level != "none" and found["applied"] and not (args.code or args.add or args.limit or args.turn_off or args.action):
            say("Nothing to change: everything in this selection is in place already (%d). %s lists it." % (len(found["applied"]), os.path.join(run_dir, "review.md")))
            return 0
        raise ToolError("Nothing is selected. No plan was saved.")
    path = os.path.join(run_dir, "suggested_plan.json")
    write_json(path, plan)
    args.file, args.run, args.clipboard = path, run["run_id"], False
    return cmd_save_plan(ws, args)


def cmd_catalog(ws, args):
    """Add researched packages to the user's catalog. The research can come from a person or an LLM. Molt works without it."""
    dest = os.path.join(ws.config_dir, "catalog_user.json")
    if not args.add_file:
        cat = load_catalog(ws)
        own = sum(1 for e in list(cat.exact.values()) + cat.prefix if e["origin"] == "user")
        say("Shipped catalog: %d entries of %s. Your own entries: %d (%s)." % (len(cat.data["entries"]), cat.data["updated"], own, dest))
        return 0
    new = read_json(args.add_file)
    problems = planner.check_catalog(new)
    if problems:
        for x in problems[:20]:
            say("  ERROR: " + x)
        raise ToolError("The file was not added (%d problems)." % len(problems))
    rules = load_rules(ws)
    guard = Protector(rules, catalog=load_catalog(ws))
    refused = [e["match"] for e in new["entries"] if guard.reason(e["match"].replace(".*", ".x"))]
    old = read_json(dest, default={"schema": planner.SCHEMA, "entries": []})
    merged = {e["match"]: e for e in old["entries"]}
    merged.update({e["match"]: e for e in new["entries"] if e["match"] not in refused})
    write_json(dest, {"schema": planner.SCHEMA, "updated": today(), "entries": [merged[k] for k in sorted(merged)], "notes": old.get("notes") or []})
    say("Added or updated: %d entries." % (len(new["entries"]) - len(refused)))
    for x in refused:
        say("  Not added, because the protection rules cover it: " + x)
    say("The next plan uses them. Nothing on a device changed.")
    return 0


def set_clipboard_text(text):
    """True when the text is on the clipboard."""
    if IS_WINDOWS:
        tries = [(["clip"], "utf-16")]
    elif sys.platform == "darwin":
        tries = [(["pbcopy"], "utf-8")]
    else:
        tries = [(["wl-copy"], "utf-8"), (["xclip", "-selection", "clipboard"], "utf-8")]
    for command, encoding in tries:
        if shutil.which(command[0]):
            try:
                p = subprocess.run(command, input=text.encode(encoding), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
            except (OSError, subprocess.SubprocessError):
                continue
            if p.returncode == 0:
                return True
    return False


def cmd_share(ws, args):
    """The export for a developer or an LLM: devices, apps, settings, refusals, answers, and what differs from the shipped data."""
    path = os.path.abspath(args.out or "Molt export %s.zip" % today())
    s = knowledge.export(ws, path, own=not args.without_own_apps)
    say("Exported: %s" % path)
    say("  %d device(s), %d apps that Molt does not know, %d answers of an LLM, %d new and %d changed library entries." % (s["devices"], s["new_apps"], s["answers"], s["library_new"], s["library_changed"]))
    say("Give this file to an LLM with web search or to a developer. START_HERE.md inside explains the task.")
    return 0


def cmd_import(ws, args):
    """Takes over an export or a device test from another installation. Changes no device."""
    got = knowledge.import_zip(ws, os.path.abspath(args.file))
    if not got["new"]:
        say("Molt has this data already.")
    else:
        say("Imported: %d device(s) (%s), %d test(s), %d new description(s)." % (got["devices"], ", ".join(got["names"]) or "none", got["tests"], got["entries"]))
    return 0


def cmd_test(ws, args):
    """The device test, as in Help, Tools. It asks before every part that changes something."""
    from . import engine, probe
    e = engine.Engine(lambda *_a: None, root=ws.root, watch=False)
    old, folder = OUT, os.path.abspath(args.out) if args.out else None
    path, data = probe.run(e, (lambda _q: True) if args.yes else probe._ask, folder)
    globals()["OUT"] = old
    say("The result: %s" % path if path else "The device did not answer.")
    return 0 if path and all(s["ok"] for s in data["steps"]) else 1


def cmd_unknown(ws, args):
    """List the unknown apps, write a research prompt for them, or read the answer to it."""
    run_dir = find_run(ws, args.run, status=("snapshot", "planned"))
    run = read_json(os.path.join(run_dir, "run.json"))
    found, summary, _catalog = find_candidates(ws, run_dir, run)
    dest = os.path.join(ws.config_dir, "catalog_user.json")
    if args.add_answer or args.paste:
        text = read_text(args.add_answer) if args.add_answer else get_clipboard_text()
        entries, notes, problems = planner.read_answer(text, [u["package"] for u in found["unknown"]])
        merged = planner.merge_user_catalog(read_json(dest, default={}), entries, notes, today())
        wrong = planner.check_catalog(merged) + planner.check_notes(merged)
        if wrong:
            raise ToolError("The answer was not added: " + " | ".join(wrong[:5]))
        if entries or notes:
            write_json(dest, dict(merged, stamp=knowledge.stamp()))
        # The question and the whole answer stay on the PC for the export, also when nothing could be used.
        knowledge.keep_answer(ws, run.get("device_id", ""), planner.research_prompt(found, summary) or "", text,
                              {"offered": [e["match"] for e in entries], "described": [n["package"] for n in notes if not n["keep"]], "locked": [n["package"] for n in notes if n["keep"]], "skipped": problems})
        heading("Answer read")
        say("  %-34s %d" % ("Now offered, never selected", len(entries)))
        say("  %-34s %d" % ("Described, still your own choice", sum(1 for n in notes if not n["keep"])))
        say("  %-34s %d" % ("Described and locked", sum(1 for n in notes if n["keep"])))
        for x in problems:
            say("  skipped: " + x)
        say("Your library is %s. Nothing on the device changed." % dest)
        say("Next: %s plan" % CMD)
        return 0
    heading("Unknown apps on %s: %d" % (summary["label"], len(found["unknown"])))
    for u in found["unknown"]:
        if not u["lock"]:
            say("  %-5s %s%s%s" % (u["id"], u["package"], "  (downloaded)" if u["downloaded"] else "", "  " + u["does"] if u["does"] else ""))
    locked = [u for u in found["unknown"] if u["lock"]]
    if locked:
        say("Locked, because the device needs them to start or research says so: %d" % len(locked))
        for u in locked:
            say("  %-5s %s  (%s)" % (u["id"], u["package"], u["lock"]))
    prompt = planner.research_prompt(found, summary)
    if prompt:
        path = os.path.join(run_dir, "unknown_prompt.txt")
        write_text(path, prompt)
        left = len(planner.to_research(found)) - planner.PROMPT_PACKAGES
        say("Research prompt: " + path + ("  (the first %d apps, %d follow after the answer)" % (planner.PROMPT_PACKAGES, left) if left > 0 else ""))
        if args.copy:
            say("The prompt is on the clipboard." if set_clipboard_text(prompt) else "The clipboard is not available. Copy the text from the file.")
        else:
            say("To copy it: %s unknown --copy" % CMD)
        say("Then copy the answer of the LLM and run: %s unknown --paste   (or --add-answer FILE)" % CMD)
    say("To limit or turn off an unknown app: %s plan --limit U1,U2 --turn-off U3" % CMD)
    return 0


# ----------------------------------------------------------------------------
# Apply engine
# ----------------------------------------------------------------------------

class Applier(object):
    """Makes the changes of one plan. For each item: write the undo line to the disk, make the change, read the device back, log the result.
    Keep this order. When the cable comes off in the middle, the undo line exists already.
    The act_... functions return "done", "already", "refused", "failed" or "dry", and note what the device said."""
    def __init__(self, ws, settings, adb, dev, did, run_dir, plan, dry_run, label=None):
        self.ws, self.settings, self.adb, self.dev, self.did = ws, settings, adb, dev, did
        self.run_dir, self.plan, self.dry = run_dir, plan, dry_run
        self.policy = plan.get("if_refused", "restrict")
        self.results = []
        # newest last; written newest first. When an interrupted run is resumed, the undo lines of
        # the changes already made are KEPT (never start from an empty list).
        self.rollback = [] if dry_run else read_json(os.path.join(run_dir, "rollback.json"), default={"entries": []}).get("entries", [])
        self.appops_blocked = False
        self.label = label or dev.label
        self.facts = {}
        dump = os.path.join(run_dir, "snapshot", "package_dump.txt")
        if os.path.exists(dump):
            self.facts = parse_package_dump(read_text(dump))
        csvp = os.path.join(run_dir, "snapshot", "packages.csv")
        self.rows = {r["package"]: r for r in load_csv_rows(csvp)} if os.path.exists(csvp) else {}
        self.log_path = os.path.join(run_dir, "removal_log.csv")
        self.network_targets = []
        self.network_skipped = []
        rules = load_rules(ws)
        self.never_suspend = set(p.lower() for p in rules.get("never_suspend", []))

    # ---- files ----
    def _write_rollback_files(self):
        if self.dry:
            return
        write_rollback_files(self.run_dir, self.rollback, self.dev.model, self.label, os.path.basename(self.run_dir), self.adb.adb_path)

    def add_rollback(self, item_id, pkg, lines, comment):
        entry = {"id": item_id, "package": pkg, "lines": list(lines), "comment": comment, "time": now_iso()}
        self.rollback.append(entry)
        self._write_rollback_files()
        return entry

    def drop_undo(self, entry, lines=None):
        """Remove undo lines of a change that did not happen. Call it only after a read-back proved that.
        A ROM that refuses a change usually refuses its undo too, and that would look like a failed rollback."""
        if not entry or self.dry:
            return
        entry["lines"] = [] if lines is None else [x for x in entry["lines"] if x not in lines]
        if not entry["lines"]:
            self.rollback = [e for e in self.rollback if e is not entry]
        self._write_rollback_files()

    def log(self, pkg, group, action, result):
        if self.dry:
            return
        new = not os.path.exists(self.log_path)
        with open(self.log_path, "a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\r\n")
            if new:
                w.writerow(["time", "package", "group", "action", "result"])
            w.writerow([now_iso(), pkg, group, action, re.sub(r"\s+", " ", result).strip()[:500]])

    def sh(self, rec, command):
        if self.dry:
            rec["steps"].append({"cmd": command, "out": "(dry run: not executed)"})
            return ""
        out = self.adb.shell(command)
        rec["steps"].append({"cmd": command, "out": out[:500]})
        return out

    def read(self, rec, command):
        out = self.adb.shell(command)
        rec["steps"].append({"cmd": command, "out": out[:300], "read_only": True})
        return out

    # ---- state reads ----
    def is_installed(self, pkg):
        out = self.adb.shell("pm list packages --user 0 " + pkg)
        return pkg in parse_pm_list(out)

    def is_disabled(self, pkg):
        return package_is_disabled(self.adb, pkg)

    def appop(self, pkg, op):
        return parse_appops_mode(self.adb.shell("cmd appops get --user 0 %s %s" % (pkg, op)), op)

    def notif_granted(self, pkg):
        f = parse_package_dump(self.adb.shell("dumpsys package " + pkg)).get(pkg, {})
        return f.get("post_notifications_granted")

    def bucket(self, pkg):
        return parse_bucket(self.adb.shell("am get-standby-bucket --user 0 " + pkg))

    # ---- actions ----
    def act_uninstall(self, it, rec):
        """Uninstalls for user 0. The install file of a system app stays on the read-only partition, so it can come back.
        Android 17 refuses this for system apps. With the opt-in helper Molt asks the package service directly (onphone.uninstall17)."""
        pkg = it["package"]
        if not self.is_installed(pkg):
            rec["notes"].append("already removed for user 0")
            rec["final_action"] = "uninstall"
            return "already"
        row = self.rows.get(pkg, {})
        dl = row.get("downloaded_type") == "yes"
        if self.dev.sdk and self.dev.sdk < 26 and not dl:
            rec["notes"].append("Android < 8: system apps are disabled instead of uninstalled (no restore command).")
            return self.act_disable(it, rec)
        if dl and row.get("system") == "yes":
            entry = self.add_rollback(it["id"], pkg, ["cmd package install-existing --user 0 " + pkg],
                              "uninstalled %s (removable system preload, e.g. /system/custom/app: the restore line may fail; then reinstall it from the app store)" % pkg)
        elif dl:
            entry = self.add_rollback(it["id"], pkg, [], "downloaded-type app (†): cannot be restored by this file; reinstall %s from the app store" % pkg)
        else:
            entry = self.add_rollback(it["id"], pkg, ["cmd package install-existing --user 0 " + pkg], "uninstalled " + pkg)
        out = self.sh(rec, "pm uninstall --user 0 " + pkg)
        if self.dry:
            return "dry"
        if re.search(r"^\s*Success\s*$", out, re.M) and not self.is_installed(pkg):
            self.log(pkg, it["group"], "uninstall", "Success")
            rec["final_action"] = "uninstall"
            return "done"
        self.log(pkg, it["group"], "uninstall", "FAILED: " + out)
        if self.dev.sdk >= 37 and not dl and self.settings.get("android17_uninstall") and self.is_installed(pkg):
            # Android 17 refuses this in the pm command. The user allowed the way through the package service.
            try:
                got = onphone.uninstall17(self.adb, pkg)
            except onphone.HelperError as e:
                got = {"ok": False, "error": str(e)}
            if got["ok"] and not self.is_installed(pkg):
                self.log(pkg, it["group"], "uninstall", "Success with the helper for Android 17")
                rec["final_action"] = "uninstall"
                rec["notes"].append("uninstalled with the helper for Android 17")
                return "done"
            rec["notes"].append("the helper for Android 17 did not work: %s" % (got.get("error") or got.get("message") or "no reason"))
        if self.is_installed(pkg):
            self.drop_undo(entry)
        rec["notes"].append("uninstall refused: " + out.strip()[:200])
        return "refused"

    def act_disable(self, it, rec):
        """Turns the app off. ColorOS 17 and OriginOS 7 refuse this for some of their own apps, and run_item() then uses a weaker action."""
        pkg = it["package"]
        if not self.is_installed(pkg):
            rec["notes"].append("not installed for user 0")
            return "already"
        if self.is_disabled(pkg):
            rec["notes"].append("already off before this run (no undo line written)")
            rec["final_action"] = "disable"
            self.log(pkg, it["group"], "disable", "already disabled before the run")
            return "already"
        entry = self.add_rollback(it["id"], pkg, ["pm enable --user 0 " + pkg], "disabled " + pkg)
        out = self.sh(rec, "pm disable-user --user 0 " + pkg)
        if self.dry:
            return "dry"
        if "new state: disabled-user" in out and self.is_disabled(pkg):
            self.log(pkg, it["group"], "disable", "new state: disabled-user")
            rec["final_action"] = "disable"
            return "done"
        self.log(pkg, it["group"], "disable", "FAILED: " + out)
        if not self.is_disabled(pkg):
            self.drop_undo(entry)
        rec["notes"].append("disable refused: " + out.strip()[:200])
        if "non-disable" in out or "Cannot disable a protected package" in out:
            return "protected_by_phone"
        return "refused"

    def is_suspended(self, pkg):
        f = parse_package_dump(self.adb.shell("dumpsys package " + pkg)).get(pkg, {})
        return f.get("user0_suspended")

    def act_suspend(self, it, rec):
        """Suspends the app: it stays visible with a grey icon and does not open. This works on ColorOS 17 when disable and limits are refused."""
        pkg = it["package"]
        if not self.is_installed(pkg):
            rec["notes"].append("not installed for user 0")
            return "already"
        if pkg.lower() in getattr(self, "never_suspend", set()):
            rec["notes"].append("suspend skipped: on the never_suspend list")
            return "refused"
        if self.is_suspended(pkg):
            rec["notes"].append("already suspended before this run")
            rec["final_action"] = "suspend"
            return "already"
        entry = self.add_rollback(it["id"], pkg, ["pm unsuspend --user 0 " + pkg], "suspended " + pkg)
        out = self.sh(rec, "pm suspend --user 0 " + pkg)
        if self.dry:
            return "dry"
        if self.is_suspended(pkg):
            self.log(pkg, it["group"], "suspend", out.strip() or "suspended")
            rec["final_action"] = "suspend"
            rec["notes"].append("suspended (on some ROMs this resets at reboot; finish and reconcile re-check it)")
            return "done"
        self.log(pkg, it["group"], "suspend", "FAILED: " + out)
        self.drop_undo(entry)
        rec["notes"].append("suspend refused: " + out.strip()[:200])
        return "refused"

    def _achieve(self, rec, what):
        rec.setdefault("achieved", [])
        if what not in rec["achieved"]:
            rec["achieved"].append(what)

    def _set_ops(self, it, rec, pkg, ops, comment, extra_rollback=None, pre_lines=None):
        """Read the current modes, write ONE rollback entry, then set each op to ignore and read back."""
        priors = {}
        for op, min_sdk in ops:
            if self.dev.sdk and self.dev.sdk < min_sdk:
                rec["notes"].append("%s not available on this Android version" % op)
                continue
            mode = self.appop(pkg, op)
            if mode is None:
                rec["notes"].append("%s could not be read; skipped" % op)
                continue
            priors[op] = mode
        rec["prior"].setdefault("appops", {}).update(priors)
        lines = list(pre_lines or [])
        for op, mode in priors.items():
            if mode != "ignore":
                lines.append("cmd appops set --user 0 %s %s %s" % (pkg, op, mode))
        lines += list(extra_rollback or [])
        entry = self.add_rollback(it["id"], pkg, lines, comment) if lines else None
        rec["_undo"] = entry
        ok, failed = [], []
        for op, mode in priors.items():
            if mode == "ignore":
                ok.append(op + " already ignore")
                self._achieve(rec, op)
                continue
            if self.appops_blocked:
                failed.append(op + " (skipped: this ROM blocks app-op changes from ADB)")
                self.drop_undo(entry, ["cmd appops set --user 0 %s %s %s" % (pkg, op, mode)])
                continue
            out = self.sh(rec, "cmd appops set --user 0 %s %s ignore" % (pkg, op))
            if self.dry:
                continue
            if "MANAGE_APP_OPS_MODES" in out:
                self.appops_blocked = True
                failed.append(op + " (SecurityException MANAGE_APP_OPS_MODES)")
                if self.appop(pkg, op) == mode:
                    self.drop_undo(entry, ["cmd appops set --user 0 %s %s %s" % (pkg, op, mode)])
                continue
            back = self.appop(pkg, op)
            if back == "ignore":
                ok.append(op)
                self._achieve(rec, op)
            else:
                failed.append("%s (read back %s: the system undid it)" % (op, back))
                if back == mode:
                    self.drop_undo(entry, ["cmd appops set --user 0 %s %s %s" % (pkg, op, mode)])
        return ok, failed

    def act_bg_restrict(self, it, rec, comment_prefix="background-restricted "):
        """Limits the work in the background: app-op RUN_ANY_IN_BACKGROUND, standby bucket, and the battery exception. The state from before is noted for the undo."""
        pkg = it["package"]
        if not self.is_installed(pkg):
            rec["notes"].append("not installed for user 0")
            return "already"
        extra, bucket_prior = [], None
        if self.dev.sdk >= 28:
            bucket_prior = self.bucket(pkg)
            rec["prior"]["bucket"] = bucket_prior
            if bucket_prior in (5, 50):
                rec["notes"].append("standby bucket %s (exempt/never); bucket left alone" % bucket_prior)
            elif bucket_prior is None:
                rec["notes"].append("standby bucket could not be read; bucket left alone")
            elif self.dev.sdk >= 30 and bucket_prior != 45:
                extra.append("am set-standby-bucket --user 0 %s %s" % (pkg, BUCKET_NAMES.get(bucket_prior, str(bucket_prior))))
        ok, failed = self._set_ops(it, rec, pkg, [("RUN_ANY_IN_BACKGROUND", 28), ("RUN_IN_BACKGROUND", 24)],
                                   comment_prefix + pkg, extra_rollback=extra)
        if self.dev.sdk >= 30 and bucket_prior not in (5, 50, None) and not self.dry:
            if bucket_prior == 45:
                ok.append("bucket already restricted")
                self._achieve(rec, "bucket")
            else:
                out = self.sh(rec, "am set-standby-bucket --user 0 %s restricted" % pkg)
                back = self.bucket(pkg)
                if back == 45:
                    ok.append("bucket restricted")
                    self._achieve(rec, "bucket")
                else:
                    # Android decides about the bucket of its own apps. OriginOS 7 kept com.vivo.magazine at 10 (device test, 2026-12-30). The app-ops
                    # are what stops the work, so a refused bucket is a note, and a failure only when nothing else worked.
                    (rec["notes"] if ok else failed).append("standby bucket stays at %s: %s" % (back, out.strip()[:120] or "the system keeps it"))
                    if back == bucket_prior:
                        self.drop_undo(rec.get("_undo"), extra)
        if self.dry:
            return "dry"
        self.log(pkg, it["group"], "bg_restrict", "ok: %s | failed: %s" % (", ".join(ok) or "-", ", ".join(failed) or "-"))
        rec["notes"] += ["failed: " + f for f in failed]
        if ok and not failed:
            rec["final_action"] = "bg_restrict"
            return "done"
        if ok:
            rec["final_action"] = "bg_restrict"
            return "partial"
        return "failed"

    def act_mute(self, it, rec):
        """Blocks the notifications, through the permission on Android 13 and newer and through the app-op."""
        pkg = it["package"]
        if not self.is_installed(pkg):
            rec["notes"].append("not installed for user 0")
            return "already"
        pre, ok, failed = [], [], []
        granted = None
        if self.dev.sdk >= 33:
            granted = self.notif_granted(pkg)
            rec["prior"]["post_notifications_granted"] = granted
            if granted:
                pre = ["pm clear-permission-flags --user 0 %s android.permission.POST_NOTIFICATIONS user-set user-fixed" % pkg,
                       "pm grant --user 0 %s android.permission.POST_NOTIFICATIONS" % pkg]
            elif granted is None:
                rec["notes"].append("notification permission state could not be read; permission left unchanged (app-ops only)")
        ops = [("RUN_ANY_IN_BACKGROUND", 28), ("RUN_IN_BACKGROUND", 24)]
        if granted is None:
            # Since Android 13 the permission decides. ColorOS 17, OriginOS 7 and HyperOS 3 all answered a change of the app-op with "allow" and kept
            # that value after the undo (device tests, 2026-12-30), so the app-op is only used when the permission cannot be read.
            ops.insert(0, ("POST_NOTIFICATION", 33))
        # Read app-op priors first, write ONE rollback entry, THEN change anything.
        priors = {}
        for op, min_sdk in ops:
            if self.dev.sdk and self.dev.sdk < min_sdk:
                continue
            mode = self.appop(pkg, op)
            if mode is not None:
                priors[op] = mode
        rec["prior"]["appops"] = priors
        lines = list(pre) + ["cmd appops set --user 0 %s %s %s" % (pkg, op, m) for op, m in priors.items() if m != "ignore"]
        entry = self.add_rollback(it["id"], pkg, lines, "muted " + pkg) if lines else None
        if self.dev.sdk >= 33 and granted is True:
            o1 = self.sh(rec, "pm revoke --user 0 %s android.permission.POST_NOTIFICATIONS" % pkg)
            o2 = self.sh(rec, "pm set-permission-flags --user 0 %s android.permission.POST_NOTIFICATIONS user-set user-fixed" % pkg)
            if not self.dry:
                if self.notif_granted(pkg) is False:
                    ok.append("notification permission revoked + locked")
                    self._achieve(rec, "POST_NOTIFICATIONS")
                else:
                    failed.append("notification permission (%s %s)" % (o1.strip()[:80], o2.strip()[:80]))
        elif granted is False:
            ok.append("notification permission already off")
            self._achieve(rec, "POST_NOTIFICATIONS")
        for op, mode in priors.items():
            if mode == "ignore":
                ok.append(op + " already ignore")
                self._achieve(rec, op)
                continue
            if self.appops_blocked:
                failed.append(op + " (skipped: ROM blocks app-op changes)")
                self.drop_undo(entry, ["cmd appops set --user 0 %s %s %s" % (pkg, op, mode)])
                continue
            out = self.sh(rec, "cmd appops set --user 0 %s %s ignore" % (pkg, op))
            if self.dry:
                continue
            if "MANAGE_APP_OPS_MODES" in out:
                self.appops_blocked = True
                failed.append(op + " (SecurityException MANAGE_APP_OPS_MODES)")
                if self.appop(pkg, op) == mode:
                    self.drop_undo(entry, ["cmd appops set --user 0 %s %s %s" % (pkg, op, mode)])
                continue
            back = self.appop(pkg, op)
            if back == "ignore":
                ok.append(op)
                self._achieve(rec, op)
            else:
                failed.append("%s (read back %s)" % (op, back))
                if back == mode:
                    self.drop_undo(entry, ["cmd appops set --user 0 %s %s %s" % (pkg, op, mode)])
        if self.dry:
            return "dry"
        self.log(pkg, it["group"], "mute", "ok: %s | failed: %s" % (", ".join(ok) or "-", ", ".join(failed) or "-"))
        rec["notes"] += ["failed: " + f for f in failed]
        rec["final_action"] = "mute" if ok else rec.get("final_action", "none")
        if ok and not failed:
            return "done"
        return "partial" if ok else "failed"

    def act_restrict_overlay(self, it, rec):
        """Forbids windows over other apps."""
        pkg = it["package"]
        if not self.is_installed(pkg):
            return "already"
        ok, failed = self._set_ops(it, rec, pkg, [("SYSTEM_ALERT_WINDOW", 21)], "overlay restricted " + pkg)
        if self.dry:
            return "dry"
        self.log(pkg, it["group"], "restrict_overlay", "ok: %s | failed: %s" % (", ".join(ok) or "-", ", ".join(failed) or "-"))
        rec["notes"] += ["failed: " + f for f in failed]
        if ok and not failed:
            rec["final_action"] = "restrict_overlay"
            return "done"
        return "failed"

    def keyboard_gate(self, it):
        """The keyboards can change between the snapshot and now, so they are read again."""
        if it["action"] == "keep":
            return ""
        if not hasattr(self, "_keyboards"):
            self._keyboards = keyboards.read(self.adb.shell, keyboard_table())
        info = (self.settings.get("devices") or {}).get(self.did) or {}
        return keyboards.lock_reason(it["package"], self._keyboards, valid_proof(info, self.dev.build), keyboard_table()) or ""

    def forecast(self, it):
        """What this ROM is expected to do, from its version and from refusals recorded on this device. Dry run only."""
        pkg, act = it["package"], it["action"]
        system = self.rows.get(pkg, {}).get("downloaded_type") != "yes"
        old = (read_json(os.path.join(self.ws.device_dir(self.did), "desired_state.json"), default={}).get("refused") or {}).get(pkg)
        after = {"strongest": "the strongest change that the ROM accepts follows", "restrict": "background restriction follows", "suspend": "background restriction, then suspend follow",
                 "disable": "disable, then background restriction follow"}.get(self.policy, "the item stays unchanged")
        if it["group"] == "A4":
            after = "the store is muted"
        if old and old.get("requested_action") == act and old.get("status") in ("refused", "failed", "protected_by_phone"):
            return "this device refused it in run %s; %s" % (old.get("run_id"), after)
        why = planner.expected_refusal(self.dev.sdk, planner.brand_of({"brand": self.dev.brand, "skin": self.dev.skin}), act, pkg, system, self.settings.get("android17_uninstall"))
        return why + ("; " + after if act in ("uninstall", "disable", "suspend") else "") if why else ""

    def run_item(self, it):
        """One item of the plan with its fallback. The plan names in "if_refused" what follows when the ROM refuses the wanted action."""
        rec = {"id": it["id"], "package": it["package"], "group": it["group"], "name": it.get("name", ""),
               "requested_action": it["action"], "final_action": "none", "status": "", "notes": [], "steps": [],
               "prior": {}, "evidence": it.get("evidence", ""), "network_block": bool(it.get("network_block")),
               "downloaded_type": self.rows.get(it["package"], {}).get("downloaded_type") == "yes"}
        act = it["action"]
        is_store = it["group"] == "A4"
        if act == "keep":
            rec["status"] = "kept"
            rec["final_action"] = "keep"
            return rec
        if act == "uninstall":
            st = self.act_uninstall(it, rec)
            if st == "refused":
                if is_store:
                    rec["notes"].append("app store refused removal: muted automatically (Group A4 rule)")
                    st = self._fallback(self.act_mute, it, rec)
                elif self.policy == "strongest":
                    st = self._strongest(it, rec, (self.act_disable, self.act_suspend, self.act_bg_restrict))
                elif self.policy == "disable":
                    st2 = self.act_disable(it, rec)
                    st = "fallback_done" if st2 in ("done", "already") else st2
                    if st2 in ("refused", "protected_by_phone"):
                        st = self._fallback(self.act_bg_restrict, it, rec)
                elif self.policy in ("restrict", "suspend"):
                    st = self._restrict_then_maybe_suspend(it, rec)
        elif act == "disable":
            st = self.act_disable(it, rec)
            if st in ("refused", "protected_by_phone"):
                if is_store:
                    rec["notes"].append("app store refused disable: muted automatically (Group A4 rule)")
                    st = self._fallback(self.act_mute, it, rec)
                elif self.policy == "strongest":
                    st = self._strongest(it, rec, (self.act_suspend, self.act_bg_restrict))
                elif self.policy in ("restrict", "disable", "suspend"):
                    st = self._restrict_then_maybe_suspend(it, rec)
        elif act == "suspend":
            st = self.act_suspend(it, rec)
            if st == "refused" and self.policy in ("strongest", "restrict", "disable", "suspend"):
                st = self._fallback(self.act_bg_restrict, it, rec)
            elif st == "done":
                self._limit_too(it, rec)
        elif act == "mute":
            st = self.act_mute(it, rec)
        elif act == "bg_restrict":
            st = self.act_bg_restrict(it, rec)
        elif act == "restrict_overlay":
            st = self.act_restrict_overlay(it, rec)
        else:
            st = "failed"
        rec["status"] = st
        rec.pop("_undo", None)
        return rec

    def _strongest(self, it, rec, ways):
        """The user wanted the app gone, so the strongest change that the ROM accepts follows: off, then suspended, then limited.
        A suspended app cannot open, show a window or send notifications. That is much closer to "off" than a limit, and it held through the restart
        on ColorOS 17, OriginOS 7 and HyperOS 3 (device tests, 2026-12-30)."""
        st = "refused"
        for way in ways:
            st = self._fallback(way, it, rec)
            if st in ("fallback_done", "already"):
                if way == self.act_suspend:
                    self._limit_too(it, rec)
                return "fallback_done"
            if st == "fallback_partial":
                return st
        return st

    def _limit_too(self, it, rec):
        """A suspended app may still work in the background, so its background work is stopped as well. A refusal of this part changes nothing."""
        if self.dry:
            return
        wanted = rec["final_action"]
        self.act_bg_restrict(it, rec, "limited the suspended app ")
        rec["final_action"] = wanted

    def _restrict_then_maybe_suspend(self, it, rec):
        """After a refused "turn off": limit the app, and suspend it when the ROM refuses limits too.
        ColorOS 17 on the OnePlus Pad Pro refuses to turn off its browser and refuses limits, and it accepts to suspend (device test, 2026-12-30)."""
        st = self._fallback(self.act_bg_restrict, it, rec)
        if st == "failed" or (self.policy == "suspend" and st == "fallback_partial"):
            st2 = self.act_suspend(it, rec)
            if st2 == "done":
                return "fallback_done"
        return st

    def _fallback(self, fn, it, rec):
        st = fn(it, rec)
        if st in ("done", "partial"):
            return "fallback_done" if st == "done" else "fallback_partial"
        return st

    def apply_setting(self, s):
        """Writes one setting with an undo line, and reads it back. A value that cannot be read before the change is not changed."""
        rec = {"id": s["id"], "key": s["key"], "namespace": s.get("namespace", "global"), "steps": [], "notes": [],
               "status": ""}
        ns, key, val = rec["namespace"], s["key"], str(s["value"])
        prior = self.adb.shell("settings get %s %s" % (ns, key)).strip()
        rec["prior"] = prior
        if not re.match(r"^(null|[A-Za-z0-9._:-]{1,64})$", prior):
            rec["status"] = "skipped"
            rec["notes"].append("unreadable prior value; not changed")
            return rec
        if prior == val:
            rec["status"] = "already"
            return rec
        if prior == "null":
            line = "settings delete %s %s" % (ns, key)
        else:
            line = "settings put %s %s %s" % (ns, key, prior)
        entry = self.add_rollback(s["id"], key, [line], "setting %s %s was %s" % (ns, key, prior))
        self.sh(rec, "settings put %s %s %s" % (ns, key, val))
        if self.dry:
            rec["status"] = "dry"
            return rec
        back = self.adb.shell("settings get %s %s" % (ns, key)).strip()
        rec["status"] = "done" if back == val else "failed"
        if back == prior:
            self.drop_undo(entry)
        self.log(key, "S", "setting", "%s -> %s (read back %s)" % (prior, val, back))
        return rec

    def network_phase(self):
        """Profile B: collect packages that are still running (not removed/disabled) and asked for network_block."""
        if self.dry:
            return
        for rec in self.results:
            if not rec.get("network_block"):
                continue
            if rec["final_action"] in ("uninstall", "disable"):
                rec["notes"].append("network block not needed: the app cannot run")
                continue
            f = self.facts.get(rec["package"], {})
            uid, shared = f.get("uid"), f.get("shared_user")
            if uid is None or uid < 10000 or shared:
                self.network_skipped.append((rec["package"], "system or shared UID %s %s: Android's firewall chain cannot block it" % (uid, shared or "")))
                rec["notes"].append("network block impossible (system/shared UID)")
                continue
            self.network_targets.append(rec["package"])
        if not self.network_targets:
            return
        sw = self.settings.get("shizuwall", {})
        write_text(os.path.join(self.run_dir, "shizuwall_targets.txt"), "\n".join(self.network_targets) + "\n")
        if sw.get("mode") == "broadcast" and not self.dry:
            apps = ",".join(self.network_targets)
            unblock = sw["broadcast_unblock"].format(apps=apps)
            self.add_rollback("NET", "shizuwall", [unblock], "ShizuWall network block for: " + apps)
            out = self.adb.shell(sw["broadcast_block"].format(apps=apps))
            self.log("shizuwall", "NET", "broadcast block", out)

    def execute(self):
        """The whole plan: checks the locks once more, runs the items, and writes results and rollback files after each one."""
        heading(("DRY RUN (nothing will change): " if self.dry else "APPLYING: ") + "plan for %s" % self.label)
        items = list(self.plan.get("items") or [])
        EVENT("plan", total=len(items) + len(self.plan.get("settings") or []))
        prot, _summary = run_protector(self.ws, self.run_dir, self.did)
        # roles can change between snapshot and apply (new keyboard, launcher, browser): read them again
        for pkg, why in collect_roles(self.adb, self.dev.sdk).items():
            prot.roles.setdefault(pkg.lower(), why)
        for a in parse_device_admins(self.adb.shell("dumpsys device_policy")):
            prot.roles.setdefault(a.lower(), "device admin")
        installed = set(parse_pm_list(list_packages(self.adb)))
        removal = [i["package"] for i in items if i["action"] in ("uninstall", "disable", "suspend")
                   and not prot.reason(i["package"], planner.is_own(self.rows.get(i["package"], {}))) and i["package"].lower() not in prot.restrict_only]
        uad = Uad(os.path.join(self.run_dir, "snapshot", "uad_lists.json"))
        # An app that is already off cannot need another app, so it does not keep one alive.
        running = installed - set(parse_pm_list(list_packages(self.adb, "-d")))
        dep_blocked = dependency_blocks(removal, running | set(removal), uad)
        for n, it in enumerate(items):
            if self.results:
                last = self.results[-1]
                EVENT("item", index=n, package=last["package"], status=last["status"], final=last["final_action"], note="; ".join(last["notes"])[:200])
            EVENT("start", index=n, package=it["package"], name=it.get("name", ""), action=it["action"])
            why = prot.reason(it["package"], planner.is_own(self.rows.get(it["package"], {})))
            if why and it["action"] != "keep":
                rec = {"id": it["id"], "package": it["package"], "group": it["group"], "name": it.get("name", ""),
                       "requested_action": it["action"], "final_action": "none", "status": "blocked_protected",
                       "notes": [why], "steps": [], "prior": {}, "network_block": False}
                self.results.append(rec)
                say("  [%s] %s -> BLOCKED (%s)" % (it["id"], it["package"], why))
                continue
            why = self.keyboard_gate(it)
            if why:
                self.results.append({"id": it["id"], "package": it["package"], "group": it["group"], "name": it.get("name", ""), "requested_action": it["action"],
                                     "final_action": "none", "status": "blocked_protected", "notes": [why], "steps": [], "prior": {}, "network_block": False})
                say("  [%s] %s -> BLOCKED (%s)" % (it["id"], it["package"], why))
                continue
            if it["package"].lower() in prot.restrict_only and it["action"] in ("uninstall", "disable", "suspend"):
                rec = {"id": it["id"], "package": it["package"], "group": it["group"], "name": it.get("name", ""),
                       "requested_action": it["action"], "final_action": "none", "status": "", "notes": [
                           "restrict_only list: never removed, disabled or suspended; muted/background-restricted instead"],
                       "steps": [], "prior": {}, "network_block": bool(it.get("network_block")), "downloaded_type": False}
                rec["status"] = self._fallback(self.act_mute if it["group"] == "A4" else self.act_bg_restrict, it, rec)
                rec.pop("_undo", None)
                self.results.append(rec)
                say("  [%s] %-45s %-16s -> %s (restrict_only)" % (it["id"], it["package"], it["action"], rec["status"]))
                continue
            if it["package"].lower() in dep_blocked:
                rec = {"id": it["id"], "package": it["package"], "group": it["group"], "name": it.get("name", ""),
                       "requested_action": it["action"], "final_action": "none", "status": "blocked_dependency",
                       "notes": [dep_blocked[it["package"].lower()]], "steps": [], "prior": {}, "network_block": False}
                self.results.append(rec)
                say("  [%s] %s -> KEPT (%s)" % (it["id"], it["package"], dep_blocked[it["package"].lower()]))
                continue
            rec = self.run_item(it)
            if self.dry and rec["status"] == "dry":
                rec["forecast"] = self.forecast(it)
                if rec["forecast"]:
                    rec["notes"].insert(0, "expected: " + rec["forecast"])
            self.results.append(rec)
            say("  [%s] %-45s %-16s -> %s%s" % (it["id"], it["package"], it["action"], rec["status"],
                                                 (" (" + "; ".join(rec["notes"])[:120] + ")") if rec["notes"] else ""))
        if self.results:
            last = self.results[-1]
            EVENT("item", index=len(items), package=last["package"], status=last["status"], final=last["final_action"], note="; ".join(last["notes"])[:200])
        settings_results = []
        for s in self.plan.get("settings") or []:
            r = self.apply_setting(s)
            settings_results.append(r)
            say("  [%s] setting %s -> %s" % (s["id"], s["key"], r["status"]))
        if (self.plan.get("network_profile") or "A").upper() == "B":
            self.network_phase()
        return settings_results


def write_rollback_files(run_dir, entries, model, label, run_id, adb_path):
    """rollback.bat (CRLF) and rollback.sh (LF), newest change first, with a device-model guard."""
    safe_model = model if re.match(r"^[A-Za-z0-9 _.+\-]+$", model or "") else ""
    adb_dir = os.path.dirname(adb_path) if adb_path else ""
    bat = ["@echo off", "setlocal",
           "REM Rollback for run %s on %s. Newest change first. Generated by Molt %s." % (run_id, label, TOOL_VERSION),
           'if exist "C:\\platform-tools\\adb.exe" set "PATH=C:\\platform-tools;%PATH%"']
    if adb_dir and IS_WINDOWS:
        bat.append('if exist "%s\\adb.exe" set "PATH=%s;%%PATH%%"' % (adb_dir, adb_dir))
    bat += ["where adb 1>nul 2>nul",
            "if errorlevel 1 (",
            "  echo adb.exe was not found. Install Google Platform-Tools to C:\\platform-tools, then run this again.",
            '  if "%~1"=="" pause',
            "  exit /b 1",
            ")",
            "call adb get-state 1>nul 2>nul",
            "if errorlevel 1 (",
            "  echo No single authorized device found. Connect exactly ONE device with USB debugging ON, unlock it, then run this again.",
            '  if "%~1"=="" pause',
            "  exit /b 1",
            ")"]
    if safe_model:
        bat += ['set "MODEL="',
                "for /f \"delims=\" %%m in ('adb shell getprop ro.product.model') do set \"MODEL=%%m\"",
                'if /i not "%%MODEL%%"=="%s" (' % safe_model,
                '  echo This rollback is for model %s, but the connected device reports "%%MODEL%%". Nothing was changed.' % safe_model,
                '  if "%~1"=="" pause',
                "  exit /b 1",
                ")"]
    bat += ["set OK=0", "set BAD=0", 'set "MOLT_OUT=%TEMP%\\molt_undo_%RANDOM%.txt"']
    bat.append("echo Undoing %d change(s) from run %s ..." % (len(entries), run_id))
    sh = ["#!/bin/sh",
          "# Rollback for run %s on %s. Newest change first. Generated by Molt %s." % (run_id, label, TOOL_VERSION),
          'ADB="${ADB:-adb}"',
          "OK=0; BAD=0",
          "undo() {",
          '  OUT="$("$ADB" shell "$1" 2>&1 </dev/null)"; RC=$?',
          '  if [ "$RC" -ne 0 ] || printf "%s" "$OUT" | grep -qiE "exception|failure|error:"; then',
          '    BAD=$((BAD+1)); echo "FAILED: $1"; printf "%s\\n" "$OUT" | head -n 2',
          "  else OK=$((OK+1)); fi",
          "}",
          'HERE="$(cd "$(dirname "$0")" && pwd)"',
          '"$ADB" get-state >/dev/null 2>&1 || { echo "No single authorized device found."; exit 1; }']
    if safe_model:
        sh += ['MODEL="$("$ADB" shell getprop ro.product.model | tr -d \'\\r\')"',
               '[ "$MODEL" = "%s" ] || { echo "This rollback is for model %s, but the device reports $MODEL. Nothing was changed."; exit 1; }' % (safe_model, safe_model)]
    for e in reversed(entries):
        bat.append("REM [%s] %s" % (e["id"], e["comment"].replace("%", "%%")))
        sh.append("# [%s] %s" % (e["id"], e["comment"]))
        for line in e["lines"]:
            bat.append('call :undo "%s"' % line.replace("%", "%%"))
            sh.append('undo "%s"' % line)
    # Exit codes: 0 every line worked, 2 some lines failed, 1 nothing was undone.
    bat += ['del "%MOLT_OUT%" 1>nul 2>nul',
            'if %BAD% EQU 0 goto all_ok',
            'if %OK% EQU 0 goto none_ok',
            'echo %OK% undone, %BAD% failed, on %date% %time%> "%~dp0ROLLED_BACK_PARTLY.txt"',
            "echo Rollback finished with errors: %OK% undone, %BAD% failed. The failed lines are listed above.",
            "echo Restart the device once now with its power menu",
            'if "%~1"=="" pause', "exit /b 2",
            ":none_ok",
            "echo Rollback FAILED: none of the %BAD% lines worked. Check the cable and the USB debugging prompt, then run this again.",
            'if "%~1"=="" pause', "exit /b 1",
            ":all_ok",
            'echo Rolled back on %date% %time%> "%~dp0ROLLED_BACK.txt"',
            "echo Rollback finished: %OK% undone. Restart the device once now with its power menu",
            'if "%~1"=="" pause', "exit /b 0",
            ":undo",
            'call adb shell %1 1>"%MOLT_OUT%" 2>&1',
            "set RC=%ERRORLEVEL%",
            'findstr /i /c:"exception" /c:"failure" /c:"error:" "%MOLT_OUT%" 1>nul && set RC=1',
            'if "%RC%"=="0" (set /a OK+=1 >nul) else (set /a BAD+=1 >nul & echo FAILED: %~1& type "%MOLT_OUT%")',
            "exit /b 0"]
    sh += ['if [ "$BAD" -eq 0 ]; then',
           '  date > "$HERE/ROLLED_BACK.txt"; echo "Rollback finished: $OK undone. Restart the device once now with its power menu"; exit 0',
           'elif [ "$OK" -eq 0 ]; then',
           '  echo "Rollback FAILED: none of the $BAD lines worked. Check the cable and the USB debugging prompt, then run this again."; exit 1',
           "fi",
           'echo "$OK undone, $BAD failed" > "$HERE/ROLLED_BACK_PARTLY.txt"',
           'echo "Rollback finished with errors: $OK undone, $BAD failed. The failed lines are listed above. Restart the device once now with its power menu"',
           "exit 2"]
    write_text(os.path.join(run_dir, "rollback.bat"), "\n".join(bat) + "\n", crlf=True)
    write_text(os.path.join(run_dir, "rollback.sh"), "\n".join(sh) + "\n")
    write_json(os.path.join(run_dir, "rollback.json"), {"run_id": run_id, "model": model, "entries": entries})


def cmd_apply(ws, args):
    """Dry run, or with --execute the real run."""
    try:
        run_dir = find_run(ws, args.run, status=("planned", "applied_dry", "applying"))
    except ToolError:
        last = find_run(ws, args.run, status=None)
        st = read_json(os.path.join(last, "run.json"), default={}).get("status")
        if st in ("applied", "finished"):
            raise ToolError("The newest run (%s) was already applied (status: %s). Next step is finish; for another round take a new snapshot." % (os.path.basename(last), st))
        raise ToolError("No saved plan found. Run '%s plan' first." % CMD)
    run = read_json(os.path.join(run_dir, "run.json"))
    plan = read_json(os.path.join(run_dir, "plan.json"))
    settings, adb, dev, did = new_context(ws, run["device_id"])
    if did != run["device_id"]:
        raise ToolError("The connected device (%s) is not the device of this run (%s). Nothing was changed." % (did, run["device_id"]))
    require_setup(settings, did)
    summary = read_json(os.path.join(run_dir, "snapshot", "device_summary.json"))
    if dev.build != summary.get("build") or summary.get("build_identity", dev.build_identity) != dev.build_identity:
        raise ToolError("The device's build changed since the snapshot (%s -> %s). Take a new snapshot. Nothing was changed." % (summary.get("build"), dev.build))
    dry = not args.execute
    if run.get("mode") != "reconcile":
        prot, _s = run_protector(ws, run_dir, did)
        errors, _w = validate_plan(plan, run, summary, load_csv_rows(os.path.join(run_dir, "snapshot", "packages.csv")), prot)
        if errors:
            raise ToolError("plan.json no longer passes the checks (was it edited by hand?): " + " | ".join(errors[:5]))
    if not dry and run.get("status") == "applying":
        say("NOTE: this run was interrupted earlier. Resuming: the undo lines of the changes already made are kept, "
            "and items that are already done are recognised and skipped.")
    if not dry and run.get("status") == "applied":
        raise ToolError("This run was already applied. Use finish next, or take a new snapshot for another round.")
    if not dry and os.path.exists(os.path.join(run_dir, "results.json")):
        raise ToolError("results.json already exists for this run; it was applied (maybe interrupted). Use finish, or take a new snapshot.")
    if not dry:
        run["status"] = "applying"
        run["applying_since"] = run.get("applying_since") or now_iso()
        write_json(os.path.join(run_dir, "run.json"), run)
    ap = Applier(ws, settings, adb, dev, did, run_dir, plan, dry)
    srs = ap.execute()
    st_counts = {}
    for r in ap.results:
        st_counts[r["status"]] = st_counts.get(r["status"], 0) + 1
    say("")
    say("Summary: " + ", ".join("%s %d" % kv for kv in sorted(st_counts.items())))
    if dry:
        write_json(os.path.join(run_dir, "dry_run.json"), {"results": ap.results, "settings": srs, "at": now_iso()})
        run["status"] = "planned"
        write_json(os.path.join(run_dir, "run.json"), run)
        say("DRY RUN finished. Nothing was changed. If the list above is what you approved, run the same command with --execute.")
        return
    results = {"run_id": run["run_id"], "applied_at": now_iso(), "device_id": did, "items": ap.results,
               "settings": srs, "network_targets": ap.network_targets, "network_skipped": ap.network_skipped,
               "appops_blocked": ap.appops_blocked, "if_refused": ap.policy}
    write_json(os.path.join(run_dir, "results.json"), results)
    run["status"] = "applied"
    run["applied_at"] = now_iso()
    write_json(os.path.join(run_dir, "run.json"), run)
    regenerate_rollback_all(ws, did)
    if ap.network_targets:
        say("Profile B: %d app(s) to block in ShizuWall are listed in shizuwall_targets.txt." % len(ap.network_targets))
    for p, why in ap.network_skipped:
        say("  cannot network-block %s: %s" % (p, why))
    refused = [r for r in ap.results if r["status"] in ("refused", "failed", "protected_by_phone")]
    if refused:
        say("Not changed (%d): " % len(refused) + ", ".join("%s %s" % (r["id"], r["package"]) for r in refused))
        if ap.policy in ("ask", "leave"):
            say("You chose 'If refused: %s'. For a restriction of these items, take a new snapshot after finish and plan them again." % ap.policy)
    say("Rollback files: %s (rollback.bat / rollback.sh)" % run_dir)
    say("Next: restart once, verify, measure and report:")
    say("  " + CMD + " finish --health-minutes 10")


# ----------------------------------------------------------------------------
# Finish: reboot once, verify, measure, report, state
# ----------------------------------------------------------------------------

def read_boot_id(adb):
    try:
        return adb.shell("cat /proc/sys/kernel/random/boot_id").strip()
    except ToolError:
        return ""


def wait_for_boot(adb, old_boot_id="", timeout=600):
    """Wait until the device is back from the restart: a NEW boot_id and sys.boot_completed=1."""
    t0 = time.time()
    while True:
        try:
            if not adb.wireless:
                adb.run(["wait-for-device"], timeout=30)
            elif not adb.back_online():
                raise ToolError("not back yet")
            bid = read_boot_id(adb)
            if (not old_boot_id or (bid and bid != old_boot_id)) and adb.shell("getprop sys.boot_completed").strip() == "1":
                adb.gap("restart", time.time() - t0)
                return True
        except ToolError:
            pass
        if adb.wireless and (adb.fast or time.time() - t0 > timeout):
            raise ToolError("The device restarted and is not back on Wi-Fi yet. Unlock it, open Developer options, turn on Wireless debugging, or plug in the cable. "
                            "Then run the same finish command again. It will not restart a second time.")
        if time.time() - t0 > timeout:
            raise ToolError("The PC did not see the device again within %d minutes. If the device shows its home screen, unplug the cable, plug it in again, choose File transfer, check USB debugging in Developer options, "
                            "and press Check again. If it is stuck on the logo and 'adb devices' still lists it, run rollback.bat." % (timeout // 60))
        adb.replug(time.time() - t0 - 80)  # a normal start takes up to 80 seconds
        adb.sleep(3) if adb.fast else time.sleep(3)


def wait_for_unlock(adb, timeout=300):
    """Until the first unlock after a restart, Android keeps app data locked and several states read wrong."""
    t0, told = time.time(), False
    while True:
        state = adb.shell("am get-started-user-state 0").strip()
        if "RUNNING_LOCKED" not in state:
            return "RUNNING_UNLOCKED" in state
        if not told:
            EVENT("phase", name="unlock")
            say("  Unlock the device once now (PIN, pattern or password). The checks continue after that.")
            told = True
        if time.time() - t0 > timeout or adb.fast:
            raise ToolError("The device was not unlocked after the restart. Unlock it, then run the same finish command again. It will not restart a second time.")
        time.sleep(3)


def cmd_finish(ws, args):
    """Restart, wait for the unlock, compare every change with the device, measure, write the report and the approved state.
    The wait for the first unlock matters: before it, Android hides the state of many apps."""
    run_dir = find_run(ws, args.run, status=("applied", "finishing"))
    run = read_json(os.path.join(run_dir, "run.json"))
    if run.get("status") == "finishing" and not args.no_reboot:
        say("NOTE: an earlier finish of this run already restarted the device. It will NOT restart it again; continuing with the checks.")
        args.no_reboot = True
    results = read_json(os.path.join(run_dir, "results.json"))
    plan = read_json(os.path.join(run_dir, "plan.json"))
    settings, adb, dev, did = new_context(ws, run["device_id"])
    ap = Applier(ws, settings, adb, dev, did, run_dir, plan, dry_run=False)
    ap.rollback = read_json(os.path.join(run_dir, "rollback.json"), default={"entries": []}).get("entries", [])
    heading("Step F: Restart once, verify, measure and report")
    if not args.no_reboot:
        run["status"] = "finishing"
        write_json(os.path.join(run_dir, "run.json"), run)
        say("  The device restarts now (once)." + (" " + link.wireless_note(dev.sdk) if adb.wireless else " Do not unplug it."))
        old_bid = read_boot_id(adb)
        EVENT("phase", name="restart")
        adb.restart()
        if adb.wireless:
            adb.run(["disconnect", adb.serial], use_serial=False, timeout=30)  # the old port would stay in the list as offline
        adb.sleep(10)
        wait_for_boot(adb, old_bid)
        say("  Boot completed.")
    if not wait_for_unlock(adb):
        say("  NOTE: this ROM did not report its unlock state. Make sure the device is unlocked.")
    EVENT("phase", name="check")
    # verify disables stayed, uninstalls stayed
    reverted, retried_ok = [], []
    disabled_now = set(parse_pm_list(list_packages(adb, "-d")))
    installed_now = set(parse_pm_list(list_packages(adb)))
    for rec in results["items"]:
        pkg = rec["package"]
        if rec["final_action"] == "disable" and pkg in installed_now and pkg not in disabled_now:
            # ColorOS can list a disabled app as enabled after a restart; dumpsys 'enabled=' is authoritative.
            f = parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {})
            if f.get("user0_enabled") in (2, 3, 4):
                rec["notes"].append("pm list showed it enabled after restart, but dumpsys says enabled=%s (still disabled)" % f.get("user0_enabled"))
            else:
                reverted.append(rec)
        if rec["final_action"] == "uninstall" and pkg in installed_now:
            rec["notes"].append("came back after restart")
            reverted.append(rec)
        if rec["final_action"] == "suspend" and pkg in installed_now:
            f = parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {})
            if not f.get("user0_suspended"):
                reverted.append(rec)

    def still_ok(rec):
        """Whether a change holds after the restart."""
        pkg = rec["package"]
        if rec["final_action"] == "disable":
            if pkg in parse_pm_list(adb.shell("pm list packages --user 0 -d " + pkg)):
                return True
            return parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {}).get("user0_enabled") in (2, 3, 4)
        if rec["final_action"] == "suspend":
            return bool(parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {}).get("user0_suspended"))
        return pkg not in parse_pm_list(adb.shell("pm list packages --user 0 " + pkg))
    verbs = {"disable": "pm disable-user --user 0 ", "uninstall": "pm uninstall --user 0 ", "suspend": "pm suspend --user 0 "}
    said = {}
    for rec in reverted:
        say("  %s was undone by the system at restart: retrying once (already approved)." % rec["package"])
        said[rec["package"]] = adb.shell(verbs[rec["final_action"]] + rec["package"])
    if reverted:
        adb.sleep(30)  # a system that turns an app on again does it within some seconds
    for rec in reverted:
        out, ok = said[rec["package"]], still_ok(rec)
        rec["notes"].append("reverted at boot; retry %s (%s)" % ("worked" if ok else "FAILED", out.strip()[:80]))
        if ok:
            retried_ok.append(rec["package"])
        else:
            rec["status"] = "reverted_by_system"
            rec["final_action"] = "none"
        ap.log(rec["package"], rec["group"], "retry after reboot", "ok" if ok else "FAILED " + out)
    # HyperOS 3 sets RUN_ANY_IN_BACKGROUND back to "allow" at each restart and keeps RUN_IN_BACKGROUND (device test, Xiaomi 13, 2026-12-30). Molt
    # sets it again once and no longer expects it, or Repair would report the same app after every restart.
    for rec in results["items"]:
        if rec["final_action"] in ("bg_restrict", "mute") and "RUN_ANY_IN_BACKGROUND" in (rec.get("achieved") or []) and rec["package"] in installed_now:
            if parse_appops_mode(adb.shell("cmd appops get --user 0 %s RUN_ANY_IN_BACKGROUND" % rec["package"]), "RUN_ANY_IN_BACKGROUND") not in ("ignore", None):
                adb.shell("cmd appops set --user 0 %s RUN_ANY_IN_BACKGROUND ignore" % rec["package"])
                rec["achieved"] = [a for a in rec["achieved"] if a != "RUN_ANY_IN_BACKGROUND"]
                rec["notes"].append("the restart lifted a part of the limit, and this ROM does so at each restart. %s" % (
                    "The other part holds" if "RUN_IN_BACKGROUND" in rec["achieved"] else "Suspend or uninstall this app for a change that stays"))
                ap.log(rec["package"], rec["group"], "limit after reboot", "RUN_ANY_IN_BACKGROUND was lifted")
    # ColorOS puts apps back in their old standby bucket at a restart. Set the approved ones again.
    for rec in results["items"]:
        if rec["final_action"] == "bg_restrict" and "bucket" in (rec.get("achieved") or []) and rec["package"] in installed_now:
            if parse_bucket(adb.shell("am get-standby-bucket --user 0 " + rec["package"])) not in (45, None):
                adb.shell("am set-standby-bucket --user 0 %s restricted" % rec["package"])
                ok = parse_bucket(adb.shell("am get-standby-bucket --user 0 " + rec["package"])) == 45
                rec["notes"].append("the restart lifted the standby bucket; set again: %s" % ("ok" if ok else "FAILED"))
                if not [a for a in rec["achieved"] if a != "bucket"]:
                    rec["notes"].append("this ROM allows only the bucket, so the limit lasts until the next restart")
                ap.log(rec["package"], rec["group"], "bucket after reboot", "ok" if ok else "FAILED")
    EVENT("phase", name="measure")
    # wait until 3 minutes after boot
    up = parse_uptime(adb.shell("cat /proc/uptime")) or 0
    if up < 180 and not args.skip_wait:
        say("  Waiting %d s so the after-measurements are taken 3 minutes after boot ..." % int(180 - up))
        adb.sleep(int(180 - up) + 1)
    after = os.path.join(run_dir, "after")
    lists = capture_lists(adb, after, "packages_after")
    meas = capture_measurements(adb, dev.sdk, after, "after")
    crash = adb.shell("logcat -d -b crash", timeout=120)
    write_text(os.path.join(after, "logcat_crash_after.txt"), crash + "\n")
    err_tail = adb.shell("logcat -d -t 3000 '*:E'", timeout=120)
    write_text(os.path.join(after, "logcat_errors_after.txt"), err_tail + "\n")
    health = []
    if args.health_minutes and args.health_minutes > 0:
        say("  Watching CPU and heat for %d minute(s) (retry-loop check) ..." % args.health_minutes)
        for i in range(args.health_minutes):
            top = adb.shell("top -b -n 1 -m 15")
            th = parse_thermal(adb.shell("dumpsys thermalservice")) if dev.sdk >= 29 else None
            bt = parse_battery(adb.shell("dumpsys battery"))
            health.append({"minute": i + 1, "top": parse_top(top)[:15], "thermal": th, "battery_temp_c": bt["temp_c"]})
            if i < args.health_minutes - 1:
                adb.sleep(60)
        write_json(os.path.join(after, "health_watch.json"), health)
    if (plan.get("optimize") or {}).get("bg_dexopt"):
        say("  Optimizing apps now (cmd package bg-dexopt-job). This can take 5-20 minutes; keep the device connected.")
        out = adb.shell("cmd package bg-dexopt-job", timeout=2400)
        write_text(os.path.join(after, "bg_dexopt_output.txt"), out + "\n")
        if "success" not in out.lower():
            say("  NOTE: Android did not finish this job (%s). Leave the device on the charger with the screen off. Android repeats the job by itself at night." % (out.strip()[:80] or "no answer"))
        write_text(os.path.join(after, "dexopt_after.txt"), adb.shell("dumpsys package dexopt", timeout=300) + "\n")
    report = build_report(run_dir, run, results, dev, lists, meas, crash, health, retried_ok)
    write_text(os.path.join(run_dir, "report.md"), report)
    write_json(os.path.join(run_dir, "results.json"), results)
    update_state(ws, did, dev, run, plan, results, lists, settings)
    run["status"] = "finished"
    run["finished_at"] = now_iso()
    write_json(os.path.join(run_dir, "run.json"), run)
    regenerate_rollback_all(ws, did)
    b = os.path.join(run_dir, "review_bundle_after")
    os.makedirs(b, exist_ok=True)
    for src in ("report.md", "results.json", "removal_log.csv"):
        if os.path.exists(os.path.join(run_dir, src)):
            shutil.copy2(os.path.join(run_dir, src), os.path.join(b, src))
    write_text(os.path.join(b, "logcat_crash_after.txt"), redact_crash_log(crash))
    say("")
    say(report.split("## Details")[0])
    say("Report saved: " + os.path.join(run_dir, "report.md"))
    say("Files for a review of the result: " + b)
    if IS_WINDOWS and not settings.get("fast_mode") and OUT is _print:
        try:
            os.startfile(b)
        except OSError:
            pass


def redact_crash_log(text):
    """Keep only crash headlines and stack frames; mask e-mail addresses and long digit runs (phone numbers, ids)."""
    keep = [l for l in (text or "").split("\n") if re.search(r"FATAL EXCEPTION|Process: |ANR in |^\S*\s*.*\s+at [A-Za-z_$]", l)]
    out = []
    for l in keep[:400]:
        l = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<email>", l)
        l = re.sub(r"\d{7,}", "<number>", l)
        out.append(l)
    return ("\n".join(out) or "no crash entries") + "\n"


HAND_CHECKS = (
    "Unlock with PIN, fingerprint and face", "The lock screen shows a normal wallpaper and no stories", "Home screen, widgets, Back, Home and Recents",
    "Control Center opens", "Calls and SMS in both directions, on devices with a SIM", "Mobile data, Wi-Fi and Bluetooth", "Camera and gallery",
    "A notification of a messaging app", "The app store opens and updates an app", "Alarm", "Payment and banking apps open and accept the PIN",
    "The screen for system updates opens")


def build_report(run_dir, run, results, dev, lists_after, meas_after, crash, health, retried_ok):
    """Writes report.md, the result of a run for people."""
    snap = os.path.join(run_dir, "snapshot")
    summ_b = read_json(os.path.join(snap, "device_summary.json"))
    mb = summ_b["measurements_before"]
    ma = summarize_measurements(meas_after, "after")
    mem_b = parse_meminfo(read_text(os.path.join(snap, "meminfo_before.txt")))

    def cnt(fname, src_dir=None, text=None):
        if text is None:
            text = read_text(os.path.join(src_dir, fname))
        return len(parse_pm_list(text))
    before = {k: cnt("packages_before%s.txt" % k, snap) for k in ("", "_system", "_downloaded", "_disabled")}
    after = {k: len(parse_pm_list(lists_after["packages_after%s.txt" % k])) for k in ("", "_system", "_downloaded", "_disabled")}
    gone = [r for r in results["items"] if r["final_action"] in ("uninstall", "disable") and r["status"] in ("done", "fallback_done", "already")]
    pss_removed = sum(pss_for_package(mem_b["pss"], r["package"]) for r in gone)
    restricted = [r for r in results["items"] if r["final_action"] in ("bg_restrict", "mute", "restrict_overlay")]
    mem_a = parse_meminfo(meas_after.get("meminfo_after.txt", ""))
    pss_restricted_b = sum(pss_for_package(mem_b["pss"], r["package"]) for r in restricted)
    pss_restricted_a = sum(pss_for_package(mem_a["pss"], r["package"]) for r in restricted)
    if not mem_b["pss_found"]:
        pss_removed = pss_restricted_b = None   # this Android build printed no per-process PSS list
    if not mem_a["pss_found"]:
        pss_restricted_a = None

    def d(a, b):
        if a is None or b is None:
            return "not measured"
        return "{:+,}".format(b - a)

    def dmb(a, b):
        if a is None or b is None:
            return "not measured"
        return "%+.1f MB" % ((b - a) / 1024.0)
    dfb, dfa = mb.get("df") or {}, ma.get("df") or {}
    L = ["# Debloat report: %s" % summ_b["label"], "",
         "Run %s, %s (%s, Android %s / SDK %s, build %s). Network profile %s." % (
             run["run_id"], summ_b["model"], summ_b["skin"], summ_b["android"], summ_b["sdk"], summ_b["build"], run.get("network_profile")),
         "Every number below comes from a command output saved in this run folder.", "",
         "| Measure | Before | After | Change |", "|---|---|---|---|",
         "| Apps installed for user 0 | %s | %s | %s |" % (fmt_num(before[""]), fmt_num(after[""]), d(before[""], after[""])),
         "| of which preinstalled (system) | %s | %s | %s |" % (fmt_num(before["_system"]), fmt_num(after["_system"]), d(before["_system"], after["_system"])),
         "| of which downloaded type | %s | %s | %s |" % (fmt_num(before["_downloaded"]), fmt_num(after["_downloaded"]), d(before["_downloaded"], after["_downloaded"])),
         "| Disabled apps | %s | %s | %s |" % (fmt_num(before["_disabled"]), fmt_num(after["_disabled"]), d(before["_disabled"], after["_disabled"])),
         "| Storage used on /data | %s | %s | %s |" % (fmt_mb(dfb.get("used_kb")), fmt_mb(dfa.get("used_kb")), dmb(dfb.get("used_kb"), dfa.get("used_kb"))),
         "| Storage free on /data | %s | %s | %s |" % (fmt_mb(dfb.get("avail_kb")), fmt_mb(dfa.get("avail_kb")), dmb(dfb.get("avail_kb"), dfa.get("avail_kb"))),
         "| RAM used by removed/disabled apps (PSS) | %s | %s | %s |" % (fmt_mb(pss_removed), "0" if pss_removed is not None else "not measured",
                                                                     ("-" + fmt_mb(pss_removed)) if pss_removed else ("0" if pss_removed == 0 else "not measured")),
         "| RAM used by restricted/muted apps (PSS) | %s | %s | %s |" % (fmt_mb(pss_restricted_b), fmt_mb(pss_restricted_a), dmb(pss_restricted_b, pss_restricted_a)),
         "| Used RAM (whole device) | %s | %s | %s |" % (fmt_mb(mb.get("ram_used_kb")), fmt_mb(ma.get("ram_used_kb")), dmb(mb.get("ram_used_kb"), ma.get("ram_used_kb"))),
         "| Free RAM (whole device) | %s | %s | %s |" % (fmt_mb(mb.get("ram_free_kb")), fmt_mb(ma.get("ram_free_kb")), dmb(mb.get("ram_free_kb"), ma.get("ram_free_kb"))),
         "| Thermal status (0 = none) | %s | %s | |" % (mb.get("thermal_status"), ma.get("thermal_status")),
         "| Battery temperature | %s | %s | |" % (
             ("%.1f C" % mb["battery"]["temp_c"]) if mb.get("battery", {}).get("temp_c") is not None else "not measured",
             ("%.1f C" % ma["battery"]["temp_c"]) if ma.get("battery", {}).get("temp_c") is not None else "not measured"),
         "| Uptime when measured | %s | %s | |" % (
             ("%d s" % mb["uptime_s"]) if mb.get("uptime_s") is not None else "not measured",
             ("%d s" % ma["uptime_s"]) if ma.get("uptime_s") is not None else "not measured"),
         "",
         "Notes: the 'before' RAM was measured without a restart and the 'after' RAM about 3 minutes after one, so the whole-device RAM change includes the effect of the restart; differences under about 100 MB are normal variation. "
         "Preinstalled apps keep their install files on the read-only system partition, so uninstalling them frees only their updates, data and cache, and disabling frees no storage.", ""]
    stc = {}
    for r in results["items"]:
        stc[r["status"]] = stc.get(r["status"], 0) + 1
    fa = {}
    for r in results["items"]:
        fa[r["final_action"]] = fa.get(r["final_action"], 0) + 1
    L += ["## Counts", "", "- by final state: " + ", ".join("%s %d" % kv for kv in sorted(fa.items())),
          "- by result: " + ", ".join("%s %d" % kv for kv in sorted(stc.items())), ""]
    if retried_ok:
        L += ["- turned back on by the system at boot and disabled again: " + ", ".join(retried_ok), ""]
    crashes = re.findall(r"Process: ([A-Za-z0-9_.:]+)", crash or "")
    fatal = len(re.findall(r"FATAL EXCEPTION", crash or ""))
    touched = set(r["package"] for r in results["items"])
    related = sorted(set(c for c in crashes if c.split(":")[0] in touched))
    L += ["## Stability check after the restart", "",
          "- crash buffer: %d FATAL EXCEPTION entr%s since boot; processes: %s" % (fatal, "y" if fatal == 1 else "ies", ", ".join(sorted(set(crashes))) or "none"),
          "- crashes in apps changed by this run: %s" % (", ".join(related) or "none"), ""]
    if health:
        hot = {}
        for h in health:
            for cpu, a in h["top"]:
                if cpu >= 20 and a.split(":")[0] in touched:
                    hot[a] = hot.get(a, 0) + 1
        L += ["- CPU/heat watch: %d samples, max thermal status %s, max battery temperature %s C; changed apps busy (>=20%% CPU) in 2+ samples: %s" % (
            len(health), max([h["thermal"] or 0 for h in health]), max([h["battery_temp_c"] or 0 for h in health]),
            ", ".join(k for k, v in hot.items() if v >= 2) or "none"), ""]
    L += ["## Details", "", "| ID | Package | Requested | Final | Result | Notes |", "|---|---|---|---|---|---|"]
    for r in results["items"]:
        L.append("| %s | %s%s | %s | %s | %s | %s |" % (r["id"], r["package"], " †" if r.get("downloaded_type") else "",
                                                       r["requested_action"], r["final_action"], r["status"],
                                                       "; ".join(r["notes"]).replace("|", "/")[:300]))
    for s in results.get("settings") or []:
        L.append("| %s | setting %s | set | | %s | was %s |" % (s["id"], s["key"], s["status"], s.get("prior")))
    if results.get("network_targets"):
        L += ["", "Profile B ShizuWall targets: " + ", ".join(results["network_targets"])]
    if results.get("network_skipped"):
        L += ["", "Could not be network-blocked: " + "; ".join("%s (%s)" % tuple(x) for x in results["network_skipped"])]
    dl = [r["package"] for r in results["items"] if r.get("downloaded_type") and r["final_action"] == "uninstall"]
    L += ["", "## Check these on the device", ""] + ["- [ ] " + x for x in HAND_CHECKS]
    L += ["", "If one of them fails, undo the item that belongs to it (restore --package <name>) and restart. A payment app that complains about "
          "Developer options works again after you turn them off.", ""]
    L += ["", "## Undo", "",
          "Connect the device with USB debugging ON, open a terminal in this run folder and run `.\\rollback.bat` (PowerShell) or `sh rollback.sh`. "
          "To undo every run on this device, newest first, run `ROLLBACK_ALL.bat` in the device folder.",
          "Downloaded-type apps (†) the undo file cannot bring back (reinstall them from the app store): " + (", ".join(dl) or "none"), ""]
    return "\n".join(L) + "\n"


ROLLBACK_MARKERS = ("ROLLED_BACK.txt", "ROLLED_BACK_PARTLY.txt")


def run_was_rolled_back(ws, did, run_id):
    return bool(run_id) and any(os.path.exists(os.path.join(ws.runs_dir(did), run_id, m)) for m in ROLLBACK_MARKERS)


def rolled_back_run(ws, did, entry):
    """The run whose rollback undid this entry, or None. Every run since the approval counts, reconcile runs included."""
    for rid in entry.get("run_ids") or [entry.get("run_id")]:
        if run_was_rolled_back(ws, did, rid):
            return rid
    return None


def run_chain(ws, did, previous, run_id):
    """Runs that hold undo lines for an entry: the earlier ones that still count, then the new one."""
    old = [r for r in (previous or {}).get("run_ids") or [(previous or {}).get("run_id")] if r and r != run_id]
    return ([] if any(run_was_rolled_back(ws, did, r) for r in old) else old) + [run_id]


def prune_network_targets(st):
    """Keep only network targets that are still wanted and can still run."""
    packages = st.get("packages") or {}
    st["network_targets"] = [p for p in st.get("network_targets") or []
                             if packages.get(p, {}).get("network_block")
                             and packages[p].get("desired_action") not in ("keep", "uninstall", "disable", None)]


def update_state(ws, did, dev, run, plan, results, lists_after, settings):
    """Merges a run into desired_state.json, the approved state that "reconcile" repairs after a system update."""
    ddir = ws.device_dir(did)
    sp = os.path.join(ddir, "desired_state.json")
    st = read_json(sp, default={})
    if not st:
        st = {"schema": STATE_SCHEMA, "device_id": did, "packages": {}, "settings": {}, "protected_overrides": [],
              "refused": {}, "network_targets": []}
    st.update({"device_id": did, "model": dev.model, "label": dev.label, "skin": dev.skin, "sdk": dev.sdk,
               "last_verified_os_build": dev.build, "last_verified_build_identity": dev.build_identity, "network_profile": run.get("network_profile", "A"),
               "updated_at": now_iso(), "last_run_id": run["run_id"]})
    for k in ("packages", "settings", "refused"):
        st.setdefault(k, {})
    st.setdefault("protected_overrides", [])
    for r in results["items"]:
        pkg = r["package"]
        if r["final_action"] in ("uninstall", "disable", "suspend", "mute", "bg_restrict", "restrict_overlay"):
            chain = run_chain(ws, did, st["packages"].get(pkg), run["run_id"])
            st["packages"][pkg] = {"desired_action": r["final_action"], "requested_action": r["requested_action"], "run_ids": chain,
                                   "achieved": r.get("achieved"),
                                   "id": r["id"], "group": r["group"], "name": r.get("name", ""),
                                   "evidence": r.get("evidence", ""), "approved_on": today(), "run_id": run["run_id"],
                                   "downloaded_type": bool(r.get("downloaded_type")),
                                   "network_block": bool(r.get("network_block")),
                                   "prior": r.get("prior", {}), "notes": r["notes"][-3:]}
            st["refused"].pop(pkg, None)
        elif r["final_action"] == "keep":
            st["packages"][pkg] = {"desired_action": "keep", "id": r["id"], "run_id": run["run_id"], "approved_on": today()}
        elif r["status"] in ("refused", "failed", "protected_by_phone", "reverted_by_system"):
            st["refused"][pkg] = {"requested_action": r["requested_action"], "status": r["status"],
                                  "notes": r["notes"][-3:], "run_id": run["run_id"]}
    for s in results.get("settings") or []:
        if s["status"] in ("done", "already"):
            chain = run_chain(ws, did, st["settings"].get(s["key"]), run["run_id"])
            st["settings"][s["key"]] = {"run_ids": chain, "namespace": s["namespace"], "value": "0", "prior": s.get("prior"), "run_id": run["run_id"]}
    if results.get("network_targets"):
        st["network_targets"] = sorted(set(st.get("network_targets", []) + results["network_targets"]))
    prune_network_targets(st)
    st["if_refused"] = plan.get("if_refused", "restrict")
    st["appops_blocked"] = bool(results.get("appops_blocked") or st.get("appops_blocked"))
    write_json(sp, st)
    # Only reviewed runs add packages to the "known" list; a reconcile run must never absorb
    # packages that nobody reviewed (they must stay NEW_SINCE_LAST_RUN until the next reviewed run).
    if run.get("mode") in ("initial", "rerun"):
        kp = os.path.join(ddir, "known_packages.txt")
        known = set(l.strip() for l in read_text(kp, default="").split("\n") if l.strip())
        snap_all = os.path.join(ws.runs_dir(did), run["run_id"], "snapshot", "packages_before_all.txt")
        known |= set(n for n, _ in parse_pm_list(read_text(snap_all, default=""), with_paths=True))
        write_text(kp, "\n".join(sorted(known)) + "\n")
    hp = os.path.join(ddir, "run_history.json")
    hist = read_json(hp, default={"device_id": did, "runs": []})
    meta = read_json(os.path.join(ws.upstream_dir, "upstream_meta.json"), default={"files": {}})
    stc = {}
    for r in results["items"]:
        stc[r["status"]] = stc.get(r["status"], 0) + 1
    hist["runs"] = [h for h in hist.get("runs", []) if h.get("run_id") != run["run_id"]]
    hist["runs"].append({
        "run_id": run["run_id"], "mode": run.get("mode"), "network_profile": run.get("network_profile"),
        "os_build": dev.build, "sdk": dev.sdk, "skin": dev.skin, "finished_at": now_iso(),
        "planner_prompt_sha256": sha256_file(os.path.join(DATA_DIR, "assistant", "PLANNER_PROMPT.md")),
        "uad_sha256": (meta["files"].get("uad_lists.json") or {}).get("sha256"),
        "items": len(results["items"]), "results": stc, "run_folder": "runs/" + run["run_id"],
        "tool_version": TOOL_VERSION,
    })
    write_json(hp, hist)


def regenerate_rollback_all(ws, did):
    """Writes the files that undo every run, newest first. They need only adb, so they work when Molt itself does not."""
    rd = ws.runs_dir(did)
    runs = [n for n in sorted(os.listdir(rd), reverse=True) if os.path.exists(os.path.join(rd, n, "rollback.bat"))]
    bat = ["@echo off", "setlocal", "REM Undo EVERY run on this device, newest run first. Generated by Molt %s." % TOOL_VERSION,
           'set "PARTLY="', "echo This undoes %d run(s), newest first." % len(runs)]
    sh = ["#!/bin/sh", "# Undo EVERY run on this device, newest run first.", 'cd "$(dirname "$0")" || exit 1', "PARTLY="]
    for n in runs:
        bat += ['call "%%~dp0runs\\%s\\rollback.bat" nopause' % n, "if errorlevel 2 (", "  set PARTLY=1", ") else if errorlevel 1 (", "  echo Stopped: the rollback of run %s did not run. Nothing after it was undone." % n, "  exit /b 1", ")"]
        sh += ['sh "runs/%s/rollback.sh"; RC=$?' % n, 'if [ "$RC" -eq 2 ]; then PARTLY=1; elif [ "$RC" -ne 0 ]; then echo "Stopped at run %s. Nothing after it was undone."; exit 1; fi' % n]
    bat += ["if defined PARTLY (", "  echo Every run was processed, but some lines failed. They are listed above.", "  exit /b 2", ")",
            "echo All runs undone. Restart the device once with its power menu.", "exit /b 0"]
    sh += ['[ -z "$PARTLY" ] || { echo "Every run was processed, but some lines failed. They are listed above."; exit 2; }',
           'echo "All runs undone. Restart the device once with its power menu."']
    write_text(os.path.join(ws.device_dir(did), "ROLLBACK_ALL.bat"), "\n".join(bat) + "\n", crlf=True)
    write_text(os.path.join(ws.device_dir(did), "ROLLBACK_ALL.sh"), "\n".join(sh) + "\n")


# ----------------------------------------------------------------------------
# Drift / reconcile
# ----------------------------------------------------------------------------

def compute_drift(ws, did, adb, dev, desired, lists=None, current_profile=None):
    """Compares the device with the approved state: what came back, which setting changed, which app is new."""
    if lists is None:
        tmp = {}
        tmp["all"] = list_packages(adb, "-f -u")
        tmp["inst"] = list_packages(adb)
        tmp["dis"] = list_packages(adb, "-d")
    else:
        tmp = {"all": lists["packages_before_all.txt"], "inst": lists["packages_before.txt"], "dis": lists["packages_before_disabled.txt"]}
    all_u = set(n for n, _ in parse_pm_list(tmp["all"], with_paths=True))
    inst = set(parse_pm_list(tmp["inst"]))
    dis = set(parse_pm_list(tmp["dis"]))
    regressed, compliant, removed, rolled_back, info = [], [], [], [], []
    for pkg, d in sorted((desired.get("packages") or {}).items()):
        a = d.get("desired_action")
        if a in (None, "keep", "none"):
            continue
        undone = rolled_back_run(ws, did, d)
        if undone:
            rolled_back.append({"package": pkg, "desired_action": a, "run_id": undone})
            continue
        if pkg not in all_u:
            if a == "uninstall" and d.get("downloaded_type"):
                compliant.append(pkg)
            else:
                removed.append({"package": pkg, "desired_action": a})
            continue
        if a == "uninstall":
            (regressed.append({"package": pkg, "desired_action": a, "detail": "installed again for user 0"}) if pkg in inst else compliant.append(pkg))
            continue
        if pkg not in inst:
            compliant.append(pkg)
            continue
        if a == "suspend":
            f = parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {})
            (compliant.append(pkg) if f.get("user0_suspended") else regressed.append({"package": pkg, "desired_action": a, "detail": "suspension was reset"}))
            continue
        if a == "disable":
            if pkg in dis:
                compliant.append(pkg)
            else:
                f = parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {})
                (compliant.append(pkg) if f.get("user0_enabled") in (2, 3, 4)
                 else regressed.append({"package": pkg, "desired_action": a, "detail": "enabled again"}))
            continue
        achieved = d.get("achieved")

        def want(x):
            # older state files have no 'achieved' list: then every part is checked
            return achieved is None or x in achieved
        issues = []
        if a in ("bg_restrict", "mute"):
            for op, min_sdk in (("RUN_ANY_IN_BACKGROUND", 28), ("RUN_IN_BACKGROUND", 24)):
                if dev.sdk >= min_sdk and want(op):
                    m = parse_appops_mode(adb.shell("cmd appops get --user 0 %s %s" % (pkg, op)), op)
                    if m is not None and m != "ignore":
                        issues.append("%s=%s" % (op, m))
        if a == "bg_restrict" and dev.sdk >= 30 and want("bucket"):
            pb = (d.get("prior") or {}).get("bucket")
            if pb not in (5, 50):
                b = parse_bucket(adb.shell("am get-standby-bucket --user 0 " + pkg))
                if b is not None and b != 45:
                    # Opening an app moves it out of the restricted bucket by design: report, do not treat as drift.
                    info.append("%s: standby bucket is %s now (it was restricted; opening the app lifts it; the app-op restriction still applies)" % (pkg, b))
        if a == "mute" and dev.sdk >= 33 and want("POST_NOTIFICATIONS"):
            f = parse_package_dump(adb.shell("dumpsys package " + pkg)).get(pkg, {})
            if f.get("post_notifications_granted") is True:
                issues.append("POST_NOTIFICATIONS granted again")
        if a == "restrict_overlay" and want("SYSTEM_ALERT_WINDOW"):
            m = parse_appops_mode(adb.shell("cmd appops get --user 0 %s SYSTEM_ALERT_WINDOW" % pkg), "SYSTEM_ALERT_WINDOW")
            if m is not None and m != "ignore":
                issues.append("SYSTEM_ALERT_WINDOW=%s" % m)
        if issues:
            regressed.append({"package": pkg, "desired_action": a, "detail": ", ".join(issues)})
        else:
            compliant.append(pkg)
    settings_drift = []
    for key, s in (desired.get("settings") or {}).items():
        undone = rolled_back_run(ws, did, s)
        if undone:
            rolled_back.append({"package": "setting " + key, "desired_action": "value " + str(s.get("value")), "run_id": undone})
            continue
        v = adb.shell("settings get %s %s" % (s.get("namespace", "global"), key)).strip()
        if v != s.get("value"):
            settings_drift.append({"key": key, "namespace": s.get("namespace", "global"), "value_now": v, "desired": s.get("value")})
    known_path = os.path.join(ws.device_dir(did), "known_packages.txt")
    known = set(l.strip() for l in read_text(known_path, default="").split("\n") if l.strip())
    new = sorted(p for p in inst if known and p not in known and p not in (desired.get("packages") or {}))
    network = []
    was_b = (desired.get("network_profile") or "A").upper() == "B" and desired.get("network_targets")
    if was_b and (current_profile or "B").upper() == "A":
        # switching to network profile A (no firewall app): the old ShizuWall blocks are no longer wanted
        info.append("Switching to network profile A: the previous ShizuWall blocks were not checked and need no action.")
        was_b = False
    if was_b:
        chain = adb.shell("cmd connectivity get-chain3-enabled").strip()
        for pkg in desired["network_targets"]:
            if pkg not in inst or rolled_back_run(ws, did, (desired.get("packages") or {}).get(pkg, {})):
                continue
            out = adb.shell("cmd connectivity get-package-networking-enabled " + pkg).strip().lower()
            # AOSP prints "<package>:deny" or "<package>:allow"
            state = ("blocked" if out.endswith(":deny") or out.endswith("false") else
                     ("NOT blocked" if out.endswith(":allow") or out.endswith("true") else "unknown (%s)" % out[:60]))
            network.append({"package": pkg, "state": state, "chain3": chain})
    prev_build = desired.get("last_verified_os_build", "")
    os_change = "none"
    if prev_build and (prev_build != dev.build or desired.get("last_verified_build_identity", dev.build_identity) != dev.build_identity):
        os_change = "MINOR_UPDATE"
        if desired.get("sdk") and int(desired["sdk"]) != dev.sdk:
            os_change = "MAJOR_UPGRADE"
        elif desired.get("skin") and desired["skin"].split(" ")[-1].split(".")[0] != dev.skin.split(" ")[-1].split(".")[0]:
            os_change = "MAJOR_UPGRADE"
    return {"device_id": did, "checked_at": now_iso(), "build_now": dev.build, "build_before": prev_build,
            "sdk_now": dev.sdk, "skin_now": dev.skin, "os_change": os_change,
            "regressed": regressed, "settings_drift": settings_drift, "new_since_last_run": new,
            "removed_by_ota": removed, "compliant_count": len(compliant), "compliant": compliant, "network": network,
            "rolled_back_by_user": rolled_back, "info": info}


def drift_markdown(dr):
    """The result of compute_drift() as a text."""
    L = ["# Drift report (%s)" % dr["device_id"], "",
         "Checked %s. Build before: %s. Build now: %s. OS change: **%s**." % (dr["checked_at"], dr["build_before"] or "-", dr["build_now"], dr["os_change"]), "",
         "## REGRESSED (%d): approved changes the system undid" % len(dr["regressed"]), ""]
    L += ["- %s: wanted %s, %s" % (r["package"], r["desired_action"], r["detail"]) for r in dr["regressed"]] or ["- none"]
    L += ["", "## Settings drift (%d)" % len(dr["settings_drift"]), ""]
    L += ["- %s: now %s, wanted %s" % (s["key"], s["value_now"], s["desired"]) for s in dr["settings_drift"]] or ["- none"]
    L += ["", "## NEW_SINCE_LAST_RUN (%d): need a review before any change" % len(dr["new_since_last_run"]), ""]
    L += ["- " + p for p in dr["new_since_last_run"]] or ["- none"]
    if dr.get("rolled_back_by_user"):
        L += ["", "## ROLLED_BACK_BY_USER (%d): you ran that run's rollback file; never re-applied automatically" % len(dr["rolled_back_by_user"]), ""]
        L += ["- %s (was %s, run %s)" % (r["package"], r["desired_action"], r["run_id"]) for r in dr["rolled_back_by_user"]]
    if dr.get("info"):
        L += ["", "## Notes (no action needed)", ""] + ["- " + x for x in dr["info"]]
    L += ["", "## REMOVED_BY_OTA (%d): no longer on the device, nothing to do" % len(dr["removed_by_ota"]), ""]
    L += ["- %s (was %s)" % (r["package"], r["desired_action"]) for r in dr["removed_by_ota"]] or ["- none"]
    if dr.get("network"):
        L += ["", "## Network profile B: ShizuWall blocks right now", ""]
        L += ["- %s: %s (chain3: %s)" % (n["package"], n["state"], n["chain3"]) for n in dr["network"]]
        if any(n["state"] != "blocked" for n in dr["network"]):
            L += ["", "Some apps are not blocked right now. On the device: start Shizuku, open ShizuWall, make sure the firewall switch is ON and those apps are ticked. "
                  "Android clears these rules at every restart; ShizuWall re-applies them only when Shizuku is running and 'Auto-enable firewall when Shizuku starts' is ON."]
    L += ["", "## COMPLIANT: %d package(s) still exactly as approved." % dr["compliant_count"], ""]
    return "\n".join(L) + "\n"


def cmd_reconcile(ws, args):
    """Shows what came back after an update, and with --execute repairs the approved items only. It never adds a new change."""
    settings, adb, dev, did = new_context(ws, args.device_id)
    ddir = ws.device_dir(did)
    desired = read_json(os.path.join(ddir, "desired_state.json"), default={})
    if not desired:
        raise ToolError("No desired_state.json for %s yet. Do a first run first: snapshot, plan, apply, finish." % did)
    if (desired.get("model") or "").lower() != dev.model.lower():
        raise ToolError("Model mismatch: desired_state is for %s but the device is %s. Nothing was changed." % (desired.get("model"), dev.model))
    require_setup(settings, did)
    check_not_managed(adb, settings, did)
    heading("Step R: Drift check for %s" % dev.label)
    dr = compute_drift(ws, did, adb, dev, desired)
    say(drift_markdown(dr))
    if dr["new_since_last_run"] or dr["os_change"] == "MAJOR_UPGRADE":
        say("ADVICE: %s. Take a new snapshot and plan them." % (
            "major OS upgrade detected" if dr["os_change"] == "MAJOR_UPGRADE" else "new packages appeared"))
    net_missing = [n["package"] for n in dr.get("network", []) if n["state"] != "blocked"]
    if not dr["regressed"] and not dr["settings_drift"]:
        if net_missing:
            say("COMPLIANT for apps and settings, BUT network profile B blocks are missing for: %s. "
                "Start Shizuku (%s shizuku-start) and open ShizuWall (firewall ON, apps ticked), then run this check again." % (", ".join(net_missing), CMD))
        else:
            say("COMPLIANT: nothing to re-apply.")
        return
    if args.execute and dr["os_change"] == "MAJOR_UPGRADE" and not args.force_after_major:
        raise ToolError("A MAJOR upgrade was detected (%s -> %s). Re-applying old decisions without review is refused. "
                        "Take a new snapshot and make a new plan. Nothing was changed." % (dr["build_before"], dr["build_now"]))
    if not args.execute:
        say("DRY RUN: nothing was changed. To re-apply the %d regressed item(s) above, run the same command with --execute." % (len(dr["regressed"]) + len(dr["settings_drift"])))
        return
    run_id = new_run_id("reconcile")
    run_dir = os.path.join(ws.runs_dir(did), run_id)
    snap = os.path.join(run_dir, "snapshot")
    say("Taking the 'before' snapshot for this reconcile run ...")
    write_text(os.path.join(snap, "device_props.txt"), "\n".join("%s=%s" % kv for kv in dev.props.items()) + "\n")
    lists = capture_lists(adb, snap, "packages_before")
    dump = adb.shell("dumpsys package packages", timeout=300)
    write_text(os.path.join(snap, "package_dump.txt"), dump + "\n")
    roles = collect_roles(adb, dev.sdk)
    meas = capture_measurements(adb, dev.sdk, snap, "before")
    shutil.copy2(uad_path(ws), os.path.join(snap, "uad_lists.json"))
    rows = []
    downloaded = set(parse_pm_list(lists["packages_before_downloaded.txt"]))
    inst = set(parse_pm_list(lists["packages_before.txt"]))
    dis = set(parse_pm_list(lists["packages_before_disabled.txt"]))
    for pkg, path in parse_pm_list(lists["packages_before_all.txt"], with_paths=True):
        rows.append({"package": pkg, "state": "removed_for_user0" if pkg not in inst else ("disabled" if pkg in dis else "enabled"),
                     "downloaded_type": "yes" if (pkg in downloaded or "/custom/app/" in path) else "", "path": path})
    with open(os.path.join(snap, "packages.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["package", "state", "downloaded_type", "path"])
        w.writeheader()
        for r in rows:
            w.writerow(r)
    summary = {"run_id": run_id, "device_id": did, "label": dev.label, "model": dev.model, "sdk": dev.sdk,
               "android": dev.props.get("ro.build.version.release"), "skin": dev.skin, "form": dev.form, "sim": has_sim(adb, dev), "connection": "wifi" if adb.wireless else "usb", "build": dev.build, "build_identity": dev.build_identity,
               "protected_roles": roles, "measurements_before": summarize_measurements(meas, "before"),
               "snapshot_sha256": sha256_file(os.path.join(snap, "packages_before_all.txt")), "network_profile": desired.get("network_profile", "A")}
    write_json(os.path.join(snap, "device_summary.json"), summary)
    items = []
    for r in dr["regressed"]:
        d = desired["packages"][r["package"]]
        items.append({"id": d.get("id") or "X1", "package": r["package"], "action": d["desired_action"], "group": d.get("group", "X"),
                      "name": d.get("name", ""), "evidence": d.get("evidence", ""), "reason": "re-apply after drift: " + r["detail"],
                      "network_block": d.get("network_block", False)})
    seen = set()
    for i, it in enumerate(items):
        if it["id"] in seen or not ID_RE.match(str(it["id"])):
            it["id"] = "X%d" % (i + 1)
        seen.add(it["id"])
    plan = {"plan_schema": PLAN_SCHEMA, "device_id": did, "run_id": run_id, "snapshot_sha256": summary["snapshot_sha256"],
            "network_profile": desired.get("network_profile", "A"), "if_refused": desired.get("if_refused", "restrict"),
            "approval_text": "automatic reconcile of previously approved items", "items": items,
            "settings": [{"id": "S%d" % (i + 1), "namespace": s["namespace"], "key": s["key"], "value": s["desired"]} for i, s in enumerate(dr["settings_drift"])],
            "optimize": {"bg_dexopt": False}}
    write_json(os.path.join(run_dir, "plan.json"), plan)
    write_json(os.path.join(run_dir, "run.json"), {"run_id": run_id, "device_id": did, "status": "planned", "mode": "reconcile",
                                                   "network_profile": plan["network_profile"], "snapshot_sha256": summary["snapshot_sha256"],
                                                   "created_at": now_iso(), "tool_version": TOOL_VERSION, "stamp": knowledge.stamp()})
    ap = Applier(ws, settings, adb, dev, did, run_dir, plan, dry_run=False)
    srs = ap.execute()
    results = {"run_id": run_id, "applied_at": now_iso(), "device_id": did, "items": ap.results, "settings": srs,
               "network_targets": ap.network_targets, "network_skipped": ap.network_skipped,
               "appops_blocked": ap.appops_blocked, "if_refused": ap.policy}
    write_json(os.path.join(run_dir, "results.json"), results)
    rj = read_json(os.path.join(run_dir, "run.json"))
    rj["status"] = "applied"
    write_json(os.path.join(run_dir, "run.json"), rj)
    say("Re-applied. Next: restart once, verify and report. Run exactly:")
    say("  %s finish --run %s" % (CMD, run_id))


# ----------------------------------------------------------------------------
# Other commands
# ----------------------------------------------------------------------------

def cmd_init(ws, args):
    """Creates the workspace and loads the package list."""
    ws.ensure()
    s = ws.settings()
    ws.save_settings(s)  # writes refreshed help texts and newly added keys, even if adb is missing below
    heading("Workspace check")
    say("  Workspace folder : " + ws.root)
    say("  Python           : %s (%s)" % (sys.version.split()[0], sys.executable))
    if sys.version_info < (3, 9):
        raise ToolError("Python 3.9 or newer is needed.")
    if not os.path.exists(ws.protect_path):
        raise ToolError("protect_rules.json is missing from the program folder. Install Molt again.")
    load_rules(ws)
    say("  protect_rules    : OK")
    try:
        a = Adb(s)
        rc, out, err = a.run(["version"], use_serial=False, timeout=30)
        say("  adb              : " + (a.adb_path or " ".join(a.base)))
        have = adbtools.parse_version(out)
        say("                     version %s" % (have or (out or err).strip()[:80]))
        if have and adbtools.is_older(have, adbtools.KNOWN_STABLE):
            say("                     NOTE: %s is older than %s. '%s adb-setup' gets the newest one." % (have, adbtools.KNOWN_STABLE, CMD))
        if a.adb_path and not s.get("adb_path"):
            s["adb_path"] = a.adb_path
            ws.save_settings(s)
    except ToolError as e:
        say("  adb              : NOT FOUND. " + str(e))
        return 1
    say("  settings.json    : " + ws.settings_path)
    say("Init OK.")
    return 0


def limits_help(dev):
    """How to make this ROM accept limits. The names of the switch follow the version and the language of the device."""
    p = dev.props
    if not (p.get("ro.build.version.oplusrom.display") or p.get("ro.build.version.oplusrom")):
        return ["Developer options of this ROM may hold a switch for it. On Xiaomi it is 'USB debugging (Security settings)'."]
    major = re.match(r"\D*(\d+)", p.get("ro.build.version.oplusrom.display") or p.get("ro.build.version.oplusrom"))
    if major and int(major.group(1)) < 16:
        return ["On the device, search for Developer options in Settings and open it. Scroll to the bottom and turn on 'Disable permission monitoring' (禁止权限监控).", "Then run doctor again."]
    lines = ["1. On the device, search for Developer options in Settings, open it and scroll to the bottom.",
             "2. Turn on 'Disable system optimization' and confirm with 'Turn on anyway'.",
             "3. Run doctor again. When Molt is done, turn the switch off. The changes stay.",
             "While the switch is on, some Settings pages show Android's plain look."]
    if not (p.get("persist.sys.locale") or p.get("ro.product.locale") or "").lower().startswith("en"):
        lines.insert(1, "   The switch is hidden in the Chinese menus. Change the language to English first (设置, 系统与更新, 语言), and back to Chinese afterwards. The switch stays on.")
    return lines


def cmd_doctor(ws, args):
    """Checks adb, the connection, the owner of the device and whether the ROM accepts limits. This finishes the setup of a device."""
    if cmd_init(ws, args):
        return 1
    settings, adb, dev, did = new_context(ws, args.device_id)
    heading("Device check")
    say("  device id : %s" % did)
    say("  device    : %s (model %s)" % (dev.label, dev.model))
    say("  Android   : %s (SDK %d), %s, build %s" % (dev.props.get("ro.build.version.release"), dev.sdk, dev.skin, dev.build))
    notes = check_not_managed(adb, settings, did)
    say("  managed   : no (OK)")
    for note in notes:
        say("              " + note)
    say("  type      : %s, connected by %s" % (dev.form, "Wi-Fi" if adb.wireless else "cable"))
    if adb.wireless:
        say("              " + link.wireless_note(dev.sdk))
    limits = probe_appops(adb)
    say("  limits    : %s" % {"accepted": "accepted", "unknown": "not known, this device does not show them",
                               "refused": "REFUSED. Molt can turn apps off, but it cannot silence or limit them yet."}[limits])
    if limits == "refused":
        for line in limits_help(dev):
            say("              " + line)
    vend = "com.android.vending" in parse_pm_list(adb.shell("pm list packages --user 0 com.android.vending"))
    say("  Play Store: %s" % ("installed" if vend else "NOT installed (stores will only be muted)"))
    shz = adb.shell("pidof shizuku_server").strip() if dev.sdk >= 23 else ""
    say("  Shizuku   : %s" % ("running (pid %s)" % shz if shz else "not running (only needed for network profile B)"))
    ch = adb.shell("cmd connectivity help")
    say("  chain3    : %s" % ("available (network profile B possible)" if "set-package-networking-enabled" in ch else "NOT available on this build (network profile B impossible)"))
    desired = read_json(os.path.join(ws.device_dir(did), "desired_state.json"), default={})
    say("  state     : %s" % ("desired_state.json present (re-runs possible)" if desired else "no runs yet (next: snapshot, then plan)"))
    settings["devices"][did]["setup"] = {"version": SETUP_VERSION, "done_at": now_iso(), "form": dev.form, "limits": limits, "build": dev.build}
    ws.save_settings(settings)
    say("Doctor OK. The setup of %s is finished." % did)
    return 0


def cmd_pair(ws, args):
    """Pair once with the code that the device shows. The key of this PC stays on the device."""
    ws.ensure()
    address, code = link.check_address(args.address), link.check_code(args.code)
    adb = Adb(ws.settings())
    rc, out, err = adb.run(["pair", address, code], use_serial=False, timeout=60)
    if "successfully paired" not in out.lower():
        raise ToolError("Pairing failed: %s. The code and the port change every time the device opens that window, so read both again." % LOG.mask((out + " " + err).strip()[:200] or "no answer"))
    say("Paired. Next: %s connect" % CMD)
    return 0


def cmd_connect(ws, args):
    """Connect by Wi-Fi. Without an address, look for paired devices in this network."""
    ws.ensure()
    adb = Adb(ws.settings())
    if args.address:
        out = adb.run(["connect", link.check_address(args.address)], use_serial=False, timeout=60)[1]
        if "connected to" not in out:
            raise ToolError("Not connected: %s. Use the address on the main page of Wireless debugging. The pairing window shows another port." % LOG.mask(out.strip()[:200] or "no answer"))
    elif not adb.find_wireless():
        raise ToolError("No paired device was found in this network. Check that Wireless debugging is on and that both use the same Wi-Fi network. "
                        "Some routers block the search. Then run '%s connect ADDRESS' with the address that the device shows." % CMD)
    _settings, adb, dev, did = new_context(ws)
    say("Connected to %s (%s) by %s." % (dev.label, did, "Wi-Fi" if adb.wireless else "cable, which is preferred while it is plugged in"))
    if adb.wireless:
        say(link.wireless_note(dev.sdk))
    return 0


def cmd_keyboard(ws, args):
    """Show the keyboards, choose one, or prove with one restart that it works on the lock screen."""
    settings, adb, dev, did = new_context(ws, args.device_id)
    table = keyboard_table()
    state = keyboards.read(adb.shell, table)
    info = settings["devices"][did]
    if args.use:
        fit = [k for k in keyboards.replacements(state) if k["package"].lower() == args.use.lower()]
        if not fit:
            raise ToolError("%s is not an installed replacement. Install Gboard or SwiftKey first." % args.use)
        if not fit[0]["direct_boot"]:
            raise ToolError("%s cannot start before the first unlock after a restart, so it cannot replace the preinstalled keyboard." % fit[0]["name"])
        adb.shell("ime enable --user 0 " + fit[0]["component"])
        adb.shell("ime set --user 0 " + fit[0]["component"])
        state = keyboards.read(adb.shell, table)
        if state["selected"] != fit[0]["component"]:
            raise ToolError("The device kept its old keyboard. Choose %s in Settings, under Keyboard." % fit[0]["name"])
        say("%s is the keyboard now." % fit[0]["name"])
    if args.test:
        step, text = keyboards.next_step(state)
        if step != "test":
            raise ToolError(text)
        if adb.wireless:
            raise ToolError("This test needs the cable, because Wi-Fi starts only after the unlock.")
        if state["lock"] in ("", "NONE"):
            raise ToolError("Set a screen lock first. Without one, the device unlocks itself and the test proves nothing.")
        say("The device restarts now. Do NOT unlock it until Molt says so. The old keyboard stays, so you cannot be locked out.")
        old = read_boot_id(adb)
        adb.restart()
        adb.sleep(10)
        wait_for_boot(adb, old)
        adb.sleep(15)
        ok, text = keyboards.check_locked(state, adb.shell("ime list -s"), adb.shell("am get-started-user-state 0"), state["selected"])
        if ok:
            pkg = keyboards.package(state["selected"])
            info["keyboard_proof"] = {"component": state["selected"], "build": dev.build, "tested_at": now_iso(),
                                      "version": (re.search(r"versionName=(\S+)", adb.shell("dumpsys package " + pkg)) or ["", ""])[1]}
            ws.save_settings(settings)
        elif ok is False:
            info.pop("keyboard_proof", None)
            ws.save_settings(settings)
        say(text)
        say("Unlock the device now. Check on the lock screen that you can type letters, digits and symbols.")
        return 0 if ok else 1
    heading("Keyboards of %s" % dev.label)
    for k in state["keyboards"]:
        say("  %-34s %s" % (k["name"], ", ".join(x for x in ("in use" if k["selected"] else "", "on" if k["enabled"] else "off",
                                                          {True: "works before the unlock", False: "does not start before the unlock", None: "start before the unlock not known"}[k["direct_boot"]]) if x)))
    say("  Screen lock: " + (state["lock"].capitalize() or "not known"))
    say(keyboards.next_step(state, valid_proof(info, dev.build))[1])
    return 0


def cmd_logcat(ws, args):
    """Show the live system log of the device. Ends with Ctrl+C. Nothing is saved."""
    _settings, adb, _dev, _did = new_context(ws, args.device_id)
    command = "logcat -v threadtime -T 1"
    if args.package:
        if not PKG_RE.match(args.package):
            raise ToolError("%r is not a package name." % args.package)
        uid = parse_package_dump(adb.shell("dumpsys package " + args.package)).get(args.package, {}).get("uid")
        if uid is None:
            raise ToolError("%s is not installed on this device." % args.package)
        command += " --uid=%s" % uid
    return subprocess.call(adb.base + ["-s", adb.serial, "shell", command])


def cmd_owners(ws, args):
    """Read-only: which apps are registered as device or profile owner, and what that means here."""
    settings, adb, dev, did = new_context(ws, args.device_id)
    heading("Device and profile owners of %s" % dev.label)
    found = read_owners(adb)
    info = settings["devices"][did]
    if args.confirm_own_device:
        owners.confirm(found, args.confirm_own_device)
        info["own_device_owner"] = args.confirm_own_device
        ws.save_settings(settings)
        say("  Recorded for %s only: this is your own device and %s may stay its owner." % (did, args.confirm_own_device))
    for line in owners.describe(found):
        say("  " + line)
    verdict = owners.judge(found, info.get("own_device_owner"))
    for note in verdict.notes:
        say("  NOTE: " + note)
    if verdict.blocked:
        say("")
        say(verdict.message(CMD))
        return 1
    say("Result: Molt can work on this device.")
    return 0


def cmd_adb_setup(ws, args):
    """Download Google's Platform-Tools into the workspace and check them. Nothing is installed system-wide."""
    heading("ADB setup")
    rel = adbtools.latest_stable()
    say("  Newest stable SDK Platform-Tools: %s (%.1f MB, from %s)" % (rel["version"], rel["size"] / 1e6, rel["url"]))
    if args.check:
        return 0
    say("  Google's license: " + adbtools.LICENSE_URL)
    if not args.accept_license:
        say("  Read the license. To accept it and download, run: %s adb-setup --accept-license" % CMD)
        return 1
    path = adbtools.install(rel, os.path.join(ws.root, "platform-tools"))
    s = ws.settings()
    s["adb_path"] = path
    ws.save_settings(s)
    rc, out, err = Adb(s).run(["version"], use_serial=False, timeout=30)
    if rc != 0 or rel["version"] not in out:
        raise ToolError("The downloaded adb did not report version %s: %s" % (rel["version"], (out + err).strip()[:200]))
    say("  Checksum OK. adb %s works: %s" % (rel["version"], path))
    say("Next: connect the device and run: %s doctor" % CMD)
    return 0


def cmd_status(ws, args):
    """Shows the devices, the last runs and the next step."""
    ws.ensure()
    for did in sorted(os.listdir(ws.devices_dir)):
        dd = ws.device_dir(did)
        if not os.path.isdir(dd):
            continue
        st = read_json(os.path.join(dd, "desired_state.json"), default={})
        say("%s  (%s)  profile %s, %d approved packages, last run %s" % (did, st.get("label", "?"), st.get("network_profile", "?"),
                                                                        len(st.get("packages", {})), st.get("last_run_id", "-")))
        rd = ws.runs_dir(did)
        if os.path.isdir(rd):
            for n in sorted(os.listdir(rd))[-8:]:
                rj = read_json(os.path.join(rd, n, "run.json"), default={})
                say("    %-28s %-10s %s" % (n, rj.get("status", "?"), rj.get("mode", "")))


def cmd_inspect(ws, args):
    """Everything that is known about one package: device, catalog, rules."""
    settings, adb, dev, did = new_context(ws, args.device_id)
    pkgs = [p.strip() for p in args.packages.split(",") if p.strip()]
    for p in pkgs:
        if not PKG_RE.match(p):
            raise ToolError("Invalid package name: " + p)
    queries = adb.shell("dumpsys package queries", timeout=180)
    uad = Uad(uad_path(ws))
    L = ["# Package inspection (%s, %s)" % (dev.label, now_iso()), ""]
    for p in pkgs:
        dump = adb.shell("dumpsys package " + p, timeout=120)
        f = parse_package_dump(dump).get(p)
        L += ["## " + p, ""]
        if not f:
            L += ["not found on this device", ""]
            continue
        L += ["- uid: %s, shared user: %s" % (f["uid"], f["shared_user"] or "none"),
              "- code path: %s" % f["code_path"], "- version: %s" % f["version"], "- flags: %s" % f["flags"],
              "- user 0: installed=%s enabled=%s hidden=%s suspended=%s" % (f["user0_installed"], f["user0_enabled"], f["user0_hidden"], f["user0_suspended"]),
              "- POST_NOTIFICATIONS granted: %s" % f["post_notifications_granted"],
              "- chain3 network block possible: %s" % ("yes" if (f["uid"] or 0) >= 10000 and not f["shared_user"] else "no (system or shared UID)")]
        launcher = adb.shell("cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER " + p)
        L.append("- launcher activity: %s" % (parse_resolve(launcher) and launcher.strip().split("\n")[-1] or "none (no app icon)"))
        e = uad.get(p)
        if e:
            L += ["- UAD-ng: list %s, removal %s" % (e.get("list"), e.get("removal")),
                  "- UAD-ng neededBy: %s" % (", ".join(Uad._list(e, "neededBy")) or "-"),
                  "- UAD-ng dependencies: %s" % (", ".join(Uad._list(e, "dependencies")) or "-"),
                  "- UAD-ng description: " + re.sub(r"\s+", " ", e.get("description", ""))[:600]]
        else:
            L.append("- UAD-ng: no entry")
        qlines = [l.rstrip() for l in queries.split("\n") if p in l][:40]
        L += ["- lines in 'dumpsys package queries' that mention it (%d shown): " % len(qlines)] + ["    " + q for q in qlines]
        ql = [l.strip() for l in dump.split("\n") if re.match(r"^\s*(queriesPackages|queriesIntents|queriesProviders)=", l)]
        L += ["- queries declared in its manifest (dumpsys package): " + ("; ".join(ql)[:1500] if ql else "none printed")]
        perms = re.findall(r"^\s+(android\.permission\.[A-Z_]+): granted=true", dump, re.M)
        L += ["- granted permissions (%d): %s" % (len(perms), ", ".join(sorted(set(perms)))[:1500]), ""]
    rd = latest_run_dir(ws, did)
    out_dir = os.path.join(rd, "review_bundle") if rd else ws.device_dir(did)
    path = os.path.join(out_dir, "12_inspect_%s.md" % new_run_id())
    write_text(path, "\n".join(L) + "\n")
    say("\n".join(L))
    say("Saved for upload: " + path)


def cmd_set_keep(ws, args):
    """Adds a package to the own rules of the user, so that nothing touches it."""
    settings, adb, dev, did = (None, None, None, args.device_id)
    if did and not DEVICE_ID_RE.match(did):
        raise ToolError("Invalid device id: " + did)
    if not did:
        settings, adb, dev, did = new_context(ws, None)
    sp = os.path.join(ws.device_dir(did), "desired_state.json")
    st = read_json(sp, default={})
    if not st:
        raise ToolError("No desired_state.json for " + did)
    for p in [x.strip() for x in args.package.split(",") if x.strip()]:
        if not PKG_RE.match(p):
            raise ToolError("Invalid package: " + p)
        st.setdefault("packages", {})[p] = {"desired_action": "keep", "approved_on": today(), "notes": [args.reason or "set by set-keep"]}
        if p not in st.setdefault("protected_overrides", []):
            st["protected_overrides"].append(p)
        prune_network_targets(st)
        say("  %s: future runs and reconcile will never touch it." % p)
    write_json(sp, st)


def undo_failed(rc, out):
    return rc != 0 or bool(re.search(r"exception|failure|error:", out, re.I))


def cmd_restore(ws, args):
    """Undoes one app, one setting or one run, and reads the device back. It works without a finished setup."""
    settings, adb, dev, did = new_context(ws, args.device_id)
    name = (args.package or args.setting).strip()
    if args.package and not PKG_RE.match(name):
        raise ToolError("Invalid package: " + name)
    rd = ws.runs_dir(did)
    entries = []
    for n in sorted(os.listdir(rd), reverse=True) if os.path.isdir(rd) else []:
        entries += [e for e in reversed(read_json(os.path.join(rd, n, "rollback.json"), default={}).get("entries", [])) if e.get("package") == name]
    if not entries:
        raise ToolError("No recorded change of %s was found in any run of %s." % (name, did))
    heading("Restoring " + name)
    failed = 0
    for line in [l for e in entries for l in e["lines"]]:
        rc, out = adb.shell_rc(line)
        bad = undo_failed(rc, out)
        failed += bad
        say("  %s -> %s%s" % (line, "FAILED: " if bad else "", out.strip()[:120] or "ok"))
    if failed:
        raise ToolError("%d undo line(s) of %s failed. The approved state was left as it is, so nothing is lost. See the lines above." % (failed, name))
    sp = os.path.join(ws.device_dir(did), "desired_state.json")
    st = read_json(sp, default={})
    if args.setting:
        if st.get("settings", {}).pop(name, None) is not None:
            write_json(sp, st)
        say("Done. Reconcile will not change this setting again.")
        return 0
    if args.keep:
        args.device_id = did
        args.reason = "restored by restore --keep"
        cmd_set_keep(ws, args)
    elif st.get("packages", {}).pop(name, None) is not None:
        st.setdefault("refused", {})[name] = {"status": "restored_by_user", "run_id": "", "notes": ["restored with the restore command"]}
        prune_network_targets(st)
        write_json(sp, st)
        say("  %s was removed from the approved state, so reconcile will not re-apply it." % name)
    if not any(e["lines"] for e in entries):
        say("%s was a downloaded app, and its files are gone. Install it again from its app store. Reconcile will leave it alone." % name)
        return 1
    say("Done. Restart the device once and check the feature.")
    return 0


def cmd_shizuku_start(ws, args):
    """Start Shizuku over USB using its install-specific libshizuku.so path (Shizuku v13.6.0+)."""
    settings, adb, dev, did = new_context(ws, args.device_id)
    heading("Start Shizuku over USB")
    if adb.shell("pidof shizuku_server").strip():
        say("  Shizuku is already running.")
        return 0
    out = adb.shell("pm path moe.shizuku.privileged.api")
    paths = [l[len("package:"):].strip() for l in out.split("\n") if l.startswith("package:") and l.strip().endswith("base.apk")]
    if not paths:
        raise ToolError("Shizuku is not installed on this device. Install it first: page Get apps.")
    abi = adb.getprop("ro.product.cpu.abi")
    libdir = {"arm64-v8a": "arm64", "armeabi-v7a": "arm", "x86_64": "x86_64", "x86": "x86"}.get(abi, "arm64")
    lib = paths[0].rsplit("/", 1)[0] + "/lib/" + libdir + "/libshizuku.so"
    if not re.match(r"^/data/app/[A-Za-z0-9_.~=+/-]+/libshizuku\.so$", lib):
        raise ToolError("Unexpected Shizuku path: %s. Use the command shown in the Shizuku app ('Start by connecting to a computer' > View command)." % lib)
    say("  running: adb shell " + lib)
    res = adb.shell(lib, timeout=60)
    say("  " + "\n  ".join(res.strip().split("\n")[-6:]))
    adb.sleep(3)
    if adb.shell("pidof shizuku_server").strip():
        say("Shizuku is running. Open the Shizuku app to confirm, then open ShizuWall.")
        return 0
    raise ToolError("Shizuku did not start. Open the Shizuku app > 'Start by connecting to a computer' > View command, and compare the path. "
                    "On Android 17 the official version may not work. Then uninstall it and install the version of thedjchi, page Get apps.")


def cmd_selftest(ws, args):
    start = [sys.executable, "--self-test"] if getattr(sys, "frozen", False) else [sys.executable, "-m", "molt.selftest"]
    return subprocess.call(start + (["--keep"] if args.keep else []),
                           env=dict(os.environ, PYTHONPATH=os.path.dirname(PACKAGE_DIR)))


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------

def build_parser():
    """The command line. The engine of the window uses the same commands through Engine.run()."""
    ap = argparse.ArgumentParser(prog="molt", description="Manages the preinstalled apps of Android devices over ADB: removes, disables or limits them, verifies each change, and keeps an undo record.")
    ap.add_argument("--version", action="version", version="Molt " + TOOL_VERSION)
    ap.add_argument("--home", help="workspace folder (default: MOLT_HOME, else the per-user data folder)")
    ap.add_argument("-v", "--verbose", action="store_true", help="show every adb command and its answer, in the format of logcat")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True
    sub.add_parser("init", help="check Python, adb and the workspace")
    p = sub.add_parser("doctor", help="init + check the connected device")
    p.add_argument("--device-id")
    p = sub.add_parser("pair", help="Wi-Fi: pair with the address and the 6-digit code that the device shows (once)")
    p.add_argument("address")
    p.add_argument("code")
    p = sub.add_parser("connect", help="Wi-Fi: connect to a paired device; without an address, search this network")
    p.add_argument("address", nargs="?")
    p = sub.add_parser("share", help="pack what Molt learned about your devices into one ZIP file for an LLM or a developer")
    p.add_argument("--out", help="the ZIP file. The default is in the current folder")
    p.add_argument("--without-own-apps", action="store_true", help="leave out the apps that you installed")
    p = sub.add_parser("keyboard", help="show the keyboards, and test a replacement before the preinstalled one is turned off")
    p.add_argument("--use", metavar="PACKAGE", help="choose this keyboard")
    p.add_argument("--test", action="store_true", help="restart once and check that the keyboard in use works on the lock screen")
    p.add_argument("--device-id")
    p = sub.add_parser("logcat", help="show the live system log of the device, until Ctrl+C")
    p.add_argument("--package", help="only the lines of this app")
    p.add_argument("--device-id")
    p = sub.add_parser("upstream", help="refresh the UAD-ng package list")
    p.add_argument("--offline", action="store_true")
    p = sub.add_parser("snapshot", help="read-only snapshot + upload bundle (starts a run)")
    p.add_argument("--device-id")
    p.add_argument("--profile", choices=["A", "B", "a", "b"])
    p.add_argument("--mode", choices=["auto", "initial", "rerun"], default="auto")
    p.add_argument("--skip-upstream", action="store_true")
    p.add_argument("--offline", action="store_true")
    p = sub.add_parser("plan", help="suggest changes with the built-in catalog and save the chosen ones (no LLM)")
    p.add_argument("--run")
    p.add_argument("--level", choices=list(planner.LEVELS), help="minimal: feeds, ads and stores. recommended: also telemetry and tested leftovers. thorough: also features that most people do not miss")
    p.add_argument("--code", help="the text copied from the review page")
    p.add_argument("--add", help="more items, by id or package name, separated by commas")
    p.add_argument("--skip", help="items to leave out, by id or package name, separated by commas")
    p.add_argument("--limit", help="unknown apps to limit in the background, by id or package name")
    p.add_argument("--turn-off", help="unknown apps to turn off, by id or package name. One system app per run")
    p.add_argument("--action", help="another action for an app: package=mute, limit, off or uninstall, separated by commas")
    p.add_argument("--if-refused", choices=list(REFUSAL_POLICIES))
    p.add_argument("--no-open", action="store_true", help="do not open the review page")
    p = sub.add_parser("catalog", help="show the catalog, or add a file with researched packages")
    p.add_argument("--add-file")
    p = sub.add_parser("unknown", help="list unknown apps, write a research prompt for them, or add the answer")
    p.add_argument("--run")
    p.add_argument("--copy", action="store_true", help="put the prompt on the clipboard")
    p.add_argument("--paste", action="store_true", help="read the answer from the clipboard")
    p.add_argument("--add-answer", metavar="FILE", help="read the answer from a file")
    p = sub.add_parser("import", help="take over an export or a device test from another installation")
    p.add_argument("file")
    p = sub.add_parser("test", help="try what the ROM allows, undo everything, and write one ZIP file")
    p.add_argument("--out", metavar="FOLDER", help="where the file goes (the Desktop)")
    p.add_argument("--yes", action="store_true", help="start every part without a question")
    p = sub.add_parser("save-plan", help="check an approved plan and save it")
    p.add_argument("--file")
    p.add_argument("--clipboard", action="store_true")
    p.add_argument("--run")
    p = sub.add_parser("apply", help="dry run of the saved plan; add --execute to change the device")
    p.add_argument("--run")
    p.add_argument("--execute", action="store_true")
    p = sub.add_parser("finish", help="restart once, verify, measure, write report and state")
    p.add_argument("--run")
    p.add_argument("--no-reboot", action="store_true")
    p.add_argument("--skip-wait", action="store_true")
    p.add_argument("--health-minutes", type=int, default=0)
    p = sub.add_parser("reconcile", help="drift check after an update; add --execute to re-apply")
    p.add_argument("--device-id")
    p.add_argument("--execute", action="store_true")
    p.add_argument("--force-after-major", action="store_true", help=argparse.SUPPRESS)
    p = sub.add_parser("inspect", help="detailed facts about packages")
    p.add_argument("--packages", required=True)
    p.add_argument("--device-id")
    p = sub.add_parser("set-keep", help="never touch these packages again on this device")
    p.add_argument("--package", required=True)
    p.add_argument("--reason")
    p.add_argument("--device-id")
    p = sub.add_parser("restore", help="undo every recorded change of one package or one setting")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--package")
    g.add_argument("--setting", help="settings key, for example wifi_scan_always_enabled")
    p.add_argument("--keep", action="store_true")
    p.add_argument("--device-id")
    p = sub.add_parser("owners", help="show which app manages this device, if any")
    p.add_argument("--device-id")
    p.add_argument("--confirm-own-device", metavar="PACKAGE", help="record that this is your own device and that you installed this owner app yourself")
    p = sub.add_parser("adb-setup", help="download Google's Platform-Tools and check them")
    p.add_argument("--check", action="store_true", help="only show the newest stable version")
    p.add_argument("--accept-license", action="store_true", help="you have read and accept Google's SDK license")
    sub.add_parser("status", help="list devices and runs")
    p = sub.add_parser("shizuku-start", help="network profile B: start Shizuku over USB (finds the libshizuku.so path itself)")
    p.add_argument("--device-id")
    p = sub.add_parser("selftest", help="full mock run against simulated devices (changes nothing real)")
    p.add_argument("--keep", action="store_true")
    return ap


HANDLERS = {"init": cmd_init, "doctor": cmd_doctor, "upstream": lambda w, a: sync_upstream(w, (w.ensure() or w.settings()), a.offline),
            "snapshot": cmd_snapshot, "plan": cmd_plan, "catalog": cmd_catalog, "unknown": cmd_unknown, "share": cmd_share, "import": cmd_import, "test": cmd_test, "save-plan": cmd_save_plan, "apply": cmd_apply, "finish": cmd_finish,
            "reconcile": cmd_reconcile, "inspect": cmd_inspect, "set-keep": cmd_set_keep, "restore": cmd_restore,
            "status": cmd_status, "owners": cmd_owners, "adb-setup": cmd_adb_setup, "selftest": cmd_selftest, "pair": cmd_pair, "connect": cmd_connect, "keyboard": cmd_keyboard, "logcat": cmd_logcat, "shizuku-start": cmd_shizuku_start}


def main(argv=None):
    """Runs one command. Expected errors end with code 1 and a sentence, without a traceback."""
    args = build_parser().parse_args(argv)
    ws = Workspace(args.home)
    ws.ensure()
    if args.cmd != "selftest":
        LOG.path, LOG.echo = os.path.join(ws.root, "logs", "adb.log"), link.screen if args.verbose else None
        LOG.write("I", "molt", "molt %s, version %s" % (args.cmd, TOOL_VERSION))
    handlers = HANDLERS
    try:
        with contextlib.nullcontext() if args.cmd in ("status", "selftest", "logcat") else workspace_lock(ws):
            rc = handlers[args.cmd](ws, args)
        return rc if isinstance(rc, int) else 0
    except (ToolError, owners.OwnerError, adbtools.AdbSetupError, planner.PlannerError, link.LinkError) as e:
        LOG.write("E", "molt", str(e))
        say("")
        say("STOPPED: " + str(e))
        return 2
    except KeyboardInterrupt:
        say("\nInterrupted. Finished changes are logged in removal_log.csv and undoable with rollback.bat.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
