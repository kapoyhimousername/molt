"""The connection to a device: cable or Wi-Fi, pairing, reconnecting, and the log of every adb command.

The log uses the format of "adb logcat -v threadtime", so a line can be looked up on the web and opened in any logcat viewer.
Serial numbers, network addresses, pairing codes, user names and e-mail addresses never reach the log.
"""
from __future__ import annotations

import datetime
import os
import re
import sys
import threading

ADDRESS = re.compile(r"^(\d{1,3}(?:\.\d{1,3}){3}|\[[0-9A-Fa-f:]+\]|[A-Za-z0-9][A-Za-z0-9.-]*):(\d{1,5})$")
CODE = re.compile(r"^\d{6}$")
CONNECT_SERVICE = "_adb-tls-connect._tcp"
PAIR_SERVICE = "_adb-tls-pairing._tcp"


class LinkError(Exception):
    """An expected, user-facing error."""


# ---------------------------------------------------------------- lists of adb

def parse_devices(text):
    """Rows of "adb devices -l" as (serial, state)."""
    rows = []
    for line in (text or "").split("\n"):
        m = re.match(r"^(\S+(?: \(\d+\))?\S*)\s+(device|unauthorized|offline|authorizing|connecting|recovery|sideload|bootloader|no permissions)\b", line)
        if m and not line.startswith("List of"):
            rows.append((m.group(1), m.group(2)))
    return rows


def is_wireless(serial):
    """A wireless device is listed by its address or by the name of its mDNS service."""
    return bool(serial) and (CONNECT_SERVICE in serial or bool(ADDRESS.match(serial)))


def parse_services(text, service=CONNECT_SERVICE):
    """Addresses of "adb mdns services" that offer the service, without duplicates."""
    found = []
    for line in (text or "").split("\n"):
        parts = line.split()
        if len(parts) >= 3 and parts[-2].rstrip(".") == service and ADDRESS.match(parts[-1]) and parts[-1] not in found:
            found.append(parts[-1])
    return found


def check_address(text):
    text = (text or "").strip()
    m = ADDRESS.match(text)
    if not m or not 0 < int(m.group(2)) < 65536:
        raise LinkError("%r is not an address with a port. The device shows it, for example 192.168.1.24:41235." % text)
    return text


def check_code(text):
    text = re.sub(r"\s", "", text or "")
    if not CODE.match(text):
        raise LinkError("The pairing code has 6 digits. The device shows it under 'Pair device with pairing code'.")
    return text


def wireless_note(sdk):
    """What a restart does to wireless debugging on this Android version."""
    if sdk < 30:
        return "Wireless debugging needs Android 11 or newer. Use the cable."
    if sdk < 33:
        return "This Android version turns Wireless debugging off at every restart. After the restart, unlock the device and turn it on again, or plug in the cable."
    return "After the restart, unlock the device so that it joins the Wi-Fi network. If Molt does not find it, open Wireless debugging and check that it is on, or plug in the cable."


# ---------------------------------------------------------------- log

SIZE_ONLY = ("dumpsys", "logcat", "pm list", "cmd package list", "top ")
KEEP_LINES = 12
KEEP_BYTES = 2000000


class Log:
    """Writes to a file and, when asked, to the screen. The file is replaced by a new one at 2 MB; one old file stays."""

    def __init__(self, path=None, echo=None):
        self.path, self.echo, self.secrets = path, echo, set()

    def hide(self, *values):
        self.secrets.update(v for v in values if v and len(v) > 3)

    def mask(self, text):
        """Replaces serial numbers, addresses, account names and pairing codes. Every line passes here before it reaches a file or the window."""
        for s in sorted(self.secrets, key=len, reverse=True):
            text = text.replace(s, "[serial]")
        text = re.sub(r"\badb-[A-Za-z0-9]+-[A-Za-z0-9]+\b", "[serial]", text)
        text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}:\d{1,5}\b", "[address]", text)
        text = re.sub(r"\b(?:10|127|172|192|169|100)(?:\.\d{1,3}){3}\b", "[address]", text)
        text = re.sub(r"\[[0-9A-Fa-f:]{4,}\]:\d{1,5}", "[address]", text)
        # The folder of the user holds the name of the account on the PC. "adb push" prints it with every file that it copies.
        text = re.sub(r"(?i)\b([A-Z]:[\\/]+Users[\\/]+)[^\\/:*?\"<>|\r\n]+(?=[\\/])", r"\1[name]", text)
        text = re.sub(r"(?<![\w.\]])(/home/)[^/\s:\"']+(?=/)", r"\1[name]", text)
        text = re.sub(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b", "[address]", text)
        text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", "[e-mail]", text)
        return re.sub(r"(UserInfo\{\d+:)[^:}]*", r"\1[name]", text)

    @staticmethod
    def format(when, pid, tid, level, tag, text):
        return "%s.%03d %5d %5d %s %-8s: %s" % (when.strftime("%m-%d %H:%M:%S"), when.microsecond // 1000, pid, tid, level, tag, text)

    def write(self, level, tag, text):
        """One line in the format of "logcat -v threadtime", so that log viewers and web searches understand it."""
        if not self.path and not self.echo:
            return
        when, pid, tid = datetime.datetime.now(), os.getpid(), threading.get_native_id() % 100000
        lines = [self.format(when, pid, tid, level, tag, x) for x in self.mask(text).split("\n") if x.strip()]
        if self.echo:
            for x in lines:
                self.echo(x)
        if self.path and lines:
            try:
                os.makedirs(os.path.dirname(self.path), exist_ok=True)
                if os.path.exists(self.path) and os.path.getsize(self.path) > KEEP_BYTES:
                    os.replace(self.path, self.path + ".1")
                with open(self.path, "a", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(lines) + "\n")
            except OSError:
                self.path = None  # a full disk or a locked file must not stop a run

    def command(self, args):
        shown = list(args)
        if shown[:1] == ["pair"] and len(shown) > 2:
            shown[2] = "[code]"
        # A record of a setting, such as the lock screen, can hold a text of the user.
        self.write("I", "adb", re.sub(r"(settings put|content insert)(.*?)\{.*", r"\1\2[record]", "adb " + " ".join(shown), flags=re.S))

    def answer(self, args, rc, out, err):
        """Short answers in full. Long lists only with their size, because they hold the names of all apps. Lists of settings hold names and IDs."""
        command = args[1] if args[:1] == ["shell"] and len(args) > 1 else ""
        if "serialno" in command:
            self.hide(out.strip())
        bad = [x for x in err.split("\n") if x.strip()]
        lines = [x for x in out.split("\n") if x.strip()]
        if command.startswith("settings list") and lines or command.startswith(SIZE_ONLY) and len(lines) > 3:
            lines = ["(%d lines)" % len(lines)]
        elif command.startswith("settings get") and (out.lstrip().startswith("{") or len(out) > 80):
            lines = ["(%d characters)" % len(out.strip())]
        elif len(lines) > KEEP_LINES:
            lines = lines[:KEEP_LINES] + ["(%d more lines)" % (len(lines) - KEEP_LINES)]
        if lines:
            self.write("W" if rc else "I", "adb", "\n".join(lines))
        if bad:
            self.write("E" if rc else "W", "adb", "\n".join(bad[:KEEP_LINES]))


def screen(text):
    print(text, file=sys.stderr, flush=True)
