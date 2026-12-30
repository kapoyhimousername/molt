"""Finds, downloads and checks Google's SDK Platform-Tools (adb).

Google's terms do not allow shipping adb with another program, so Molt downloads it from Google after the user
has accepted the license. The version, address, size and checksum come from the index that Android Studio uses.
"""
from __future__ import annotations

import hashlib
import io
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

BASE_URL = "https://dl.google.com/android/repository/"
INDEX_URL = BASE_URL + "repository2-3.xml"
LICENSE_URL = "https://developer.android.com/studio/terms"
KNOWN_STABLE = "37.0.3"  # Newest stable release on 2026-12-30. Used for the "older than" note without a network.
STABLE_CHANNEL = "channel-0"


class AdbSetupError(Exception):
    """An expected, user-facing error."""


def host_os():
    return "windows" if os.name == "nt" else ("macosx" if sys.platform == "darwin" else "linux")


def parse_version(text):
    m = re.search(r"^Version (\d+(?:\.\d+)+)", text or "", re.M)
    return m.group(1) if m else ""


def is_older(a, b):
    def key(v):
        return [int(x) for x in v.split(".")]
    return key(a) < key(b)


def _get(url, limit=64 * 1024 * 1024):
    """Loads a file into memory, up to a size limit."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "molt"}), timeout=60) as r:
            data = r.read(limit + 1)
    except (urllib.error.URLError, OSError) as e:
        raise AdbSetupError("Could not reach %s (%s). Check the internet connection." % (url, e))
    if len(data) > limit:
        raise AdbSetupError("The file at %s is larger than expected. It was not used." % url)
    return data


def parse_index(xml_bytes, host):
    """The newest platform-tools release of the stable channel for this operating system."""
    best = None
    for pkg in ET.fromstring(xml_bytes).iter("remotePackage"):
        channel = pkg.find("channelRef")
        if pkg.get("path") != "platform-tools" or channel is None or channel.get("ref") != STABLE_CHANNEL:
            continue
        version = ".".join(pkg.findtext("revision/" + k) or "0" for k in ("major", "minor", "micro"))
        for a in pkg.iter("archive"):
            if a.findtext("host-os") != host:
                continue
            name = a.findtext("complete/url") or ""
            if not re.match(r"^platform-tools[\w.-]*\.zip$", name):
                continue
            rel = {"version": version, "url": BASE_URL + name, "sha1": a.findtext("complete/checksum"),
                   "size": int(a.findtext("complete/size"))}
            if best is None or is_older(best["version"], version):
                best = rel
    if not best:
        raise AdbSetupError("Google's index lists no stable Platform-Tools for %s." % host)
    return best


def latest_stable():
    return parse_index(_get(INDEX_URL), host_os())


# ---------------------------------------------------------------- "adb" in every terminal of the user
# Windows: the folder goes to the end of the PATH of the user account, in the registry. The PATH of the system, which
# needs an administrator, is only read. Linux: a link in ~/.local/bin, which Fedora and Ubuntu have in the PATH.

def _links():
    return [os.path.join(os.path.expanduser("~"), ".local", "bin", n) for n in ("adb", "fastboot")]


def _same(a, b):
    return os.path.normcase(os.path.normpath(os.path.expandvars(a.strip('"')))) == os.path.normcase(os.path.normpath(b))


def _user_path():
    """The PATH of the user account as it is stored, with its variables, and the type of the value."""
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
        try:
            return winreg.QueryValueEx(k, "Path")
        except FileNotFoundError:
            return "", winreg.REG_EXPAND_SZ


def _save_user_path(value, kind):
    import ctypes
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
        winreg.SetValueEx(k, "Path", 0, kind, value)
    # New terminals see the change without a new login, because Explorer reads the variables again.
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0x0002, 3000, None)


def path_state(folder):
    """on: Molt's entry is there. fixed: terminals find this adb without it. other: the folder of another adb that they find."""
    if os.name == "nt":
        on = any(_same(p, folder) for p in _user_path()[0].split(";") if p)
    else:
        on = os.path.islink(_links()[0]) and _same(os.path.dirname(os.path.realpath(_links()[0])), os.path.realpath(folder))
    found = shutil.which("adb")
    other = os.path.dirname(os.path.realpath(found)) if found else ""
    same = bool(other) and _same(other, os.path.realpath(folder))
    return {"on": on or same, "fixed": same and not on, "other": "" if same else other, "folder": folder}


def add_to_path(folder):
    """Makes "adb" work in new terminals of this user. A file of another program is never replaced."""
    if os.name == "nt":
        value, kind = _user_path()
        parts = [p for p in value.split(";") if p]
        if not any(_same(p, folder) for p in parts):
            _save_user_path(";".join(parts + [folder]), kind)
        return
    for link in _links():
        target = os.path.join(folder, os.path.basename(link))
        if os.path.lexists(link) and not os.path.islink(link):
            raise AdbSetupError("%s is a file of another program. It was not replaced." % link)
        if os.path.isfile(target):
            os.makedirs(os.path.dirname(link), exist_ok=True)
            if os.path.islink(link):
                os.remove(link)
            os.symlink(target, link)


def remove_from_path(folder):
    """Takes away only what add_to_path() wrote."""
    if os.name == "nt":
        value, kind = _user_path()
        _save_user_path(";".join(p for p in value.split(";") if p and not _same(p, folder)), kind)
        return
    for link in _links():
        if os.path.islink(link) and _same(os.path.dirname(os.path.realpath(link)), os.path.realpath(folder)):
            os.remove(link)


def install(release, target):
    """Download, compare size and checksum, unpack beside the target, then swap the folders. Returns the adb path."""
    data = _get(release["url"])
    if len(data) != release["size"] or hashlib.sha1(data).hexdigest() != release["sha1"]:
        raise AdbSetupError("The download does not match Google's checksum. It was deleted. Run this again.")
    new, old = target + ".new", target + ".old"
    for d in (new, old):
        shutil.rmtree(d, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        root = os.path.realpath(new)
        for info in z.infolist():
            dest = os.path.realpath(os.path.join(new, info.filename))
            if dest != root and not dest.startswith(root + os.sep):
                raise AdbSetupError("The archive contains an unsafe path. It was not unpacked.")
            z.extract(info, new)
            mode = info.external_attr >> 16
            if mode and not info.is_dir():
                os.chmod(dest, mode & 0o777)
    exe = "adb.exe" if os.name == "nt" else "adb"
    if not os.path.isfile(os.path.join(new, "platform-tools", exe)):
        raise AdbSetupError("The archive contains no %s." % exe)
    try:
        if os.path.isdir(target):
            os.replace(target, old)
        os.replace(os.path.join(new, "platform-tools"), target)
    except OSError as e:
        raise AdbSetupError("The old adb is in use (%s). Run 'adb kill-server', then run this again." % e)
    shutil.rmtree(new, ignore_errors=True)
    shutil.rmtree(old, ignore_errors=True)
    return os.path.join(target, exe)
