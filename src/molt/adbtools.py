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
