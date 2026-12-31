"""The link between the window (QML) and the engine, and the few things that only Python can do for the window."""
from __future__ import annotations

import json
import os
import sys

from PySide6.QtCore import Property, QObject, Qt, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices, QGuiApplication

from molt import core, engine

from . import linuxfx, winfx

UI_FILE = "window.json"


class Backend(QObject):
    """What QML can call as "backend". Answers of the engine arrive in its thread and go through a queued signal, because QML may only be touched
    from the thread of the window."""
    replied = Signal(int, bool, str)
    happened = Signal(str, str)
    _raw = Signal(str, str)              # from the threads of the engine to the thread of the window
    changed = Signal()

    def __init__(self, root=None, watch=True, parent=None):
        super().__init__(parent)
        self._raw.connect(self._arrived, Qt.ConnectionType.QueuedConnection)
        self.engine = engine.Engine(lambda kind, data: self._raw.emit(kind, json.dumps(data, ensure_ascii=False)), root=root, watch=watch)
        self.window = None
        self.progress = winfx.TaskbarProgress()
        self.on_look = None              # set by the window: applies theme and motion
        self._saving = winfx.battery_saver_on()
        self._ui = core.read_json(os.path.join(self.engine.ws.config_dir, UI_FILE), default={}) or {}

    # ---------------------------------------------------------------- requests and events
    @Slot(str, str)
    def _arrived(self, kind, text):
        if kind != "reply":
            self.happened.emit(kind, text)
            if kind in ("plan", "item", "phase"):
                self._taskbar(kind, json.loads(text))
            return
        d = json.loads(text)
        self.replied.emit(d["id"], d["ok"], json.dumps(d["data"], ensure_ascii=False))

    @Slot(str, int, str)
    def call(self, name, number, text):
        self.engine.call(name, number, **json.loads(text))

    # ---------------------------------------------------------------- the small settings of the window
    def ui(self, key, default=None):
        return self._ui.get(key, default)

    @Slot(str, str)
    def save(self, key, value):
        self._ui[key] = value
        self._store()

    def _store(self):
        try:
            core.write_json(os.path.join(self.engine.ws.config_dir, UI_FILE), self._ui)
        except OSError:
            pass  # a full or locked disk must not stop the window

    @Slot(str)
    def setMotion(self, value):  # noqa: N802
        self.save("motion", value)
        self.apply_look()

    @Slot(str)
    def setLook(self, value):  # noqa: N802
        self.save("theme", value)
        self.apply_look()

    def apply_look(self):
        self._saving = winfx.battery_saver_on()
        self.changed.emit()
        if self.on_look:
            self.on_look()

    motion = Property(str, lambda s: s._ui.get("motion", "system"), notify=changed)
    look = Property(str, lambda s: s._ui.get("theme", "auto"), notify=changed)
    saving = Property(bool, lambda s: s._saving, notify=changed)
    onboarded = Property(bool, lambda s: bool(s._ui.get("onboarded")), notify=changed)   # the introduction was read or closed once

    # ---------------------------------------------------------------- the rest of the PC
    @Slot(str)
    def copy(self, text):
        QGuiApplication.clipboard().setText(text)

    @Slot(result=str)
    def clipboard(self):
        return QGuiApplication.clipboard().text()

    @Slot(str)
    def openUrl(self, url):  # noqa: N802
        if url.startswith("https://"):
            QDesktopServices.openUrl(QUrl(url))

    @Slot(str)
    def openPath(self, path):  # noqa: N802
        """Opens a file or folder of the workspace, or the list of licenses."""
        home = self.engine.ws.root
        if path == "licenses":
            base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(core.PACKAGE_DIR))
            path = next((p for p in (os.path.join(base, "THIRD_PARTY_NOTICES.md"), os.path.join(core.PACKAGE_DIR, "THIRD_PARTY_NOTICES.md")) if os.path.isfile(p)), "")
            if not path:
                return
        path = os.path.abspath(os.path.join(home, path))
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    @Slot(QUrl, result=str)
    def localPath(self, url):  # noqa: N802
        return url.toLocalFile()

    @Slot(int, int, int, int, bool)
    def closing(self, x, y, w, h, maximized):
        if maximized:
            self._ui["maximized"] = True
        else:
            self._ui.update(x=x, y=y, width=w, height=h, maximized=False)
        self._store()

    @Slot()
    def attention(self):
        """The run is over: the taskbar button flashes when the window is in the background."""
        self._taskbar("end", {})
        if self.window is not None and not self.window.isActive():
            if sys.platform == "win32":
                winfx.flash(int(self.window.winId()))
            else:
                self.window.alert(0)
                linuxfx.notify("Molt is done", "Open Molt to see the result.")

    def _taskbar(self, kind, data):
        """Shows the progress in the taskbar button of Windows, or on the icon in the dock of Linux."""
        if self.window is None:
            return
        if kind == "plan":
            self._total = max(1, data["total"])
            value = 0.0
        elif kind == "item" and getattr(self, "_total", 0):
            value = min(1.0, data["index"] / (self._total + 1))
        elif kind == "end":
            self._total, value = 0, None
        else:
            return
        if sys.platform == "win32":
            self.progress.set(int(self.window.winId()), value, "none" if value is None else "normal")
        else:
            linuxfx.progress(value)
