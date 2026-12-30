"""What the window follows and shows on a Linux desktop: animations and text size of GNOME or KDE, progress in the dock, and a
notification at the end of a run. The counterpart of winfx.py. Every function does nothing on Windows, and a missing tool only turns its part off.

The theme needs nothing here: Qt reads it from the desktop and reports a change (QStyleHints.colorScheme, see app.py).
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys

HERE = sys.platform.startswith("linux")
DESKTOP_FILE = "molt"


def _ask(*command):
    if not HERE or not shutil.which(command[0]):
        return ""
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=2, stdin=subprocess.DEVNULL).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def animations_on():
    """GNOME: Settings, Accessibility, Seeing, Animation effects. KDE: the speed of animations, where 0 means none."""
    if _ask("gsettings", "get", "org.gnome.desktop.interface", "enable-animations") == "false":
        return False
    return _ask("kreadconfig6", "--group", "KDE", "--key", "AnimationDurationFactor") not in ("0", "0.0")


def text_scale():
    """GNOME: Settings, Accessibility, Seeing, Large text, and the factor of GNOME Tweaks."""
    m = re.fullmatch(r"\d+(\.\d+)?", _ask("gsettings", "get", "org.gnome.desktop.interface", "text-scaling-factor"))
    return min(2.25, max(1.0, float(m.group(0)))) if m else 1.0


def progress(value):
    """The bar on the icon in the dock, for docks that know the signal of Unity (Dash to Dock, KDE, Ubuntu). None removes it."""
    if not HERE:
        return
    try:
        from PySide6.QtDBus import QDBusConnection, QDBusMessage
        m = QDBusMessage.createSignal("/com/vinceretutal/molt", "com.canonical.Unity.LauncherEntry", "Update")
        m.setArguments(["application://%s.desktop" % DESKTOP_FILE, {"progress": float(value or 0.0), "progress-visible": value is not None}])
        QDBusConnection.sessionBus().send(m)
    except (ImportError, TypeError, RuntimeError):
        pass


def notify(title, text):
    """A notification of the desktop. It is sent only when the window is not in front."""
    if HERE and shutil.which("notify-send"):
        try:
            subprocess.Popen(["notify-send", "--app-name=Molt", "--icon=molt", "--hint=string:desktop-entry:" + DESKTOP_FILE, title, text], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass
