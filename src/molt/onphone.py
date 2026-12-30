"""Runs Molt's helper on the device. It reads names and icons, and it can uninstall one system app on Android 17.

The helper is a jar in /data/local/tmp that app_process starts as the ADB shell user, as scrcpy does. No app is installed.
It answers with one JSON object per line. Its source is in the folder helper/ of the repository.

A device object has run(args, timeout) -> (rc, out, err), shell(command) -> str and open(command) -> a running process, as core.Adb does.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
import queue
import re
import subprocess
import threading

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "helper")
REMOTE = "/data/local/tmp/molt-helper.jar"
START = "CLASSPATH=%s app_process / molt.helper.Main " % REMOTE
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SILENCE = 60  # seconds without a line before the helper counts as stuck
PACKAGE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)*\Z")
LOCALE = re.compile(r"^[A-Za-z]{2,8}([-_][A-Za-z0-9]{1,8})*\Z")
ICON_FILE = re.compile(r"^[A-Za-z][A-Za-z0-9_.]*--?\d+\.png\Z")
PNG = b"\x89PNG\r\n\x1a\n"


class HelperError(Exception):
    """An expected, user-facing error."""


def record():
    with open(os.path.join(DATA, "helper.json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- the file on the device

def _remote_hash(device):
    m = re.search(r"^([0-9a-f]{64})\s", device.shell("sha256sum " + REMOTE) + "\n", re.M)
    return m.group(1) if m else ""


def push(device):
    """Copies the helper when the device does not have this exact file. Returns True when it was copied."""
    wanted, path = record()["sha256"], os.path.join(DATA, "molt-helper.jar")
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != wanted:
            raise HelperError("The helper file of Molt is damaged. Install Molt again.")
    if _remote_hash(device) == wanted:
        return False
    device.shell("rm -f " + REMOTE)
    rc, out, err = device.run(["push", path, REMOTE], timeout=60)
    if rc != 0:
        raise HelperError("The helper could not be copied to the device: %s" % _last(err or out))
    device.shell("chmod 444 " + REMOTE)  # Newer Android versions object to program files that can be changed.
    if _remote_hash(device) != wanted:
        raise HelperError("The copy of the helper on the device is not complete.")
    return True


def clean(device):
    """Removes the helper from the device."""
    device.shell("rm -f " + REMOTE)


# ---------------------------------------------------------------- answers

def parse_line(raw):
    """The JSON object of a line, or None. Text of the ROM before the object is skipped."""
    text = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    start = text.find('{"')
    if start < 0:
        return None
    try:
        got = json.loads(text[start:])
    except ValueError:
        return None
    return got if isinstance(got, dict) else None


def _last(text):
    lines = [x.strip() for x in (text or "").splitlines() if x.strip()]
    return lines[-1][:300] if lines else "no answer"


def save_icon(cache, item):
    """Writes the icon as <package>-<versionCode>.png. Returns the file name, or an empty text."""
    data, package, code = item.get("icon"), item.get("package"), item.get("versionCode")
    if not (cache and isinstance(data, str) and isinstance(package, str) and PACKAGE.match(package) and isinstance(code, int)):
        return ""
    try:
        png = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        return ""
    if not png.startswith(PNG):
        return ""
    name = "%s-%d.png" % (package, code)
    path = os.path.join(cache, name)
    with open(path + ".new", "wb") as f:
        f.write(png)
    os.replace(path + ".new", path)
    return name


def _stream(device, command, silence):
    """Yields the lines of a command on the device. The last item is the text of stderr."""
    p = device.open(command)
    lines, errors = queue.Queue(), []

    def read_out():
        for raw in p.stdout:
            lines.put(raw)
        lines.put(None)

    def read_err():
        for raw in p.stderr:
            errors.append(raw)
            del errors[:-50]
    threads = [threading.Thread(target=t, daemon=True) for t in (read_out, read_err)]
    for t in threads:
        t.start()
    try:
        while True:
            try:
                raw = lines.get(timeout=silence)
            except queue.Empty:
                raise HelperError("The helper gave no answer for %d seconds." % silence)
            if raw is None:
                break
            yield raw
        threads[1].join(5)
        yield b"".join(errors).decode("utf-8", "replace")
    finally:
        if p.poll() is None:
            p.kill()
        p.wait()
        for t in threads:
            t.join(5)
        p.stdout.close()
        p.stderr.close()


def read_apps(device, locale="en-US", icon_size=96, on_item=None, cache=None, silence=SILENCE):
    """Reads name, version, state and icon of every package of user 0, also of packages that are uninstalled for the user.

    on_item(count, total) is called after each package. Icons go to the folder cache, and "icon" of an app is the file name in it.
    The answer has the keys apps, reason, total and complete. The reason is empty when the whole list came. When the helper
    does not work, apps is empty and the names come from the catalog.
    """
    answer = {"apps": [], "reason": "", "total": 0, "complete": False}
    seen, noise = {}, ""
    try:
        if not LOCALE.match(locale):
            raise HelperError("Not a language: %s" % locale)
        push(device)
        if cache:
            os.makedirs(cache, exist_ok=True)
        size = int(icon_size) if cache else 0
        for raw in _stream(device, START + "list %s %d" % (locale, size), silence):
            item = parse_line(raw) if isinstance(raw, bytes) else None
            if item is None:
                text = raw if isinstance(raw, str) else raw.decode("utf-8", "replace")
                noise = text if text.strip() else noise
            elif isinstance(item.get("package"), str) and PACKAGE.match(item["package"]):
                item["icon"] = save_icon(cache, item)
                seen[item["package"]] = item
                if on_item:
                    on_item(len(seen), answer["total"] or None)
            elif "done" in item:
                answer["complete"] = True
            elif "total" in item:
                answer["total"] = item["total"]
            elif item.get("error"):
                raise HelperError("The helper reports: %s" % item["error"])
        if not answer["complete"]:
            raise HelperError("The list ended after %d of %s apps: %s" % (len(seen), answer["total"] or "an unknown number of", _last(noise)))
        if cache:
            _tidy(cache, {i["icon"] for i in seen.values()})
    except Exception as e:  # Names are an extra. No fault here may stop the reading of the device.
        answer["reason"] = str(e) or type(e).__name__
    answer["apps"] = list(seen.values())
    return answer


def _tidy(cache, used):
    """Removes icons of older versions and of apps that are gone."""
    for name in os.listdir(cache):
        if name not in used and ICON_FILE.match(name):
            os.remove(os.path.join(cache, name))


# ---------------------------------------------------------------- Android 17

def _one(device, command, package):
    """One command of the helper for one package. The answer says whether the package service accepted it. The caller still reads the device back."""
    if not PACKAGE.match(package or ""):
        raise HelperError("Not a package name: %s" % package)
    push(device)
    # The helper itself waits up to 120 seconds for the package service.
    _rc, out, err = device.run(["shell", START + command + " " + package], timeout=180)
    for line in out.splitlines():
        got = parse_line(line)
        if got and got.get("package") == package and got.get("command") == command:
            got["ok"] = got.get("ok") is True
            return got
        if got and got.get("error"):
            return {"package": package, "command": command, "ok": False, "error": got["error"]}
    return {"package": package, "command": command, "ok": False, "error": "The helper gave no result: %s" % _last(err or out)}


def uninstall17(device, package):
    """Uninstalls one system app for user 0 through the package service. Only after an explicit choice of the user.

    The caller applies the protection rules, writes the undo line first and reads the device afterwards.
    Returns the answer of the helper: ok, error, code, message, before and after.
    """
    return _one(device, "uninstall17", package)


def restore17(device, package):
    """Brings one uninstalled system app back for user 0. "pm install-existing --user 0" does the same without the helper."""
    return _one(device, "restore17", package)


def switch_off(device, package):
    """Uninstalls one system app for user 0 with the switch that Android has for apps of a mobile operator (setSystemAppInstallState).

    The service allows it to the ADB shell because of the permission SUSPEND_APPS, and it refuses core apps by itself. Some ROMs refuse "pm uninstall"
    for their own apps and allow this. "pm install-existing --user 0" brings the app back. The same rules as for uninstall17 apply."""
    return _one(device, "switchoff", package)
