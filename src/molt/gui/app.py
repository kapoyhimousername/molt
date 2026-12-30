"""Starts the window. The window itself is written in QML (molt/gui/qml)."""
from __future__ import annotations

import os
import sys

from molt import __version__, core

from . import linuxfx, winfx, winshell

AUMID = "VinceRetutal.Molt"
NAME = "Molt"
QML = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qml")
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
ICONS = os.path.join(core.DATA_DIR, "brand", "app")
MIN_W, MIN_H = 460, 380


def create_application(argv=None):
    winshell.set_app_user_model_id(AUMID)  # before the first window exists
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    from PySide6.QtGui import QFontDatabase, QGuiApplication, QIcon

    app = QGuiApplication.instance() or QGuiApplication(list(argv if argv is not None else sys.argv))
    app.setApplicationName(NAME)
    app.setApplicationDisplayName(NAME)
    app.setApplicationVersion(__version__)
    app.setOrganizationName("Vince Retutal")
    app.setDesktopFileName("molt")
    icon = QIcon()
    if os.path.isdir(ICONS):
        for n in sorted(os.listdir(ICONS)):
            icon.addFile(os.path.join(ICONS, n))
    app.setWindowIcon(icon)
    for f in ("GoogleSansFlex.ttf", "GoogleSansCode.ttf"):
        QFontDatabase.addApplicationFont(os.path.join(FONTS, f))
    return app


class MainWindow:
    """Holds the objects that the window uses, so that none of them is removed too early."""

    def __init__(self, root=None, watch=True, start=True):
        from PySide6.QtCore import QObject, QTimer, QUrl, Signal
        from PySide6.QtQml import QQmlApplicationEngine
        from PySide6.QtQuick import QQuickWindow  # noqa: F401  (gives the root object its type)

        from .bridge import Backend

        self.qml = QQmlApplicationEngine()
        self.errors = []
        self.qml.warnings.connect(lambda ws: self.errors.extend(w.toString() for w in ws))
        self.backend = Backend(root, watch, self.qml)
        self.qml.rootContext().setContextProperty("backend", self.backend)
        self.theme = self.motion = self.store = None
        self.backend.on_look = self.apply_look
        if start:
            self.backend.engine.start()
        self.qml.load(QUrl.fromLocalFile(os.path.join(QML, "Main.qml")))
        if not self.qml.rootObjects():
            raise RuntimeError("The window could not be built: " + "; ".join(self.errors[:5]))
        self.window = self.qml.rootObjects()[0]
        self.backend.window = self.window
        self.apply_look()
        self._place()
        self.identity_ok = None
        if getattr(sys, "frozen", False) and sys.platform == "win32":
            try:
                self.identity_ok = winshell.set_window_identity(int(self.window.winId()), AUMID, sys.executable, NAME)
            except OSError:
                self.identity_ok = False
            for ms in (1500, 5000, 15000):
                QTimer.singleShot(ms, self._refresh_icon)

        class Relay(QObject):
            hit = Signal(str)
        self._relay = Relay(self.qml)
        self._relay.hit.connect(lambda _key: self.apply_look())
        winfx.watch_user_keys([winfx.ACCESSIBILITY_KEY, winfx.PERSONALIZE_KEY, winfx.DESKTOP_KEY], self._relay.hit.emit)
        self.window.activeChanged.connect(self._active)
        if sys.platform != "win32":
            from PySide6.QtGui import QGuiApplication
            QGuiApplication.styleHints().colorSchemeChanged.connect(lambda _s: self.apply_look())

    def _single(self, name):
        """A singleton of the QML part."""
        return self.window.property(name)

    def _active(self):
        """Linux has no message for changed animations or text size, so Molt looks again when its window comes to the front."""
        self._caption()
        if sys.platform != "win32" and self.window.isActive():
            self.apply_look()

    def _system_is_dark(self):
        if sys.platform == "win32":
            return winfx.dark_apps()
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QGuiApplication
        return QGuiApplication.styleHints().colorScheme() != Qt.ColorScheme.Light

    def apply_look(self):
        """Theme, text size and motion, from the choice of the user or from the system."""
        system = winfx if sys.platform == "win32" else linuxfx
        look, motion = self.backend.ui("theme", "auto"), self.backend.ui("motion", "system")
        dark = self._system_is_dark() if look == "auto" else look == "dark"
        forced = os.environ.get("MOLT_MOTION")
        on = forced != "0" if forced else motion == "full" or (motion == "system" and system.animations_on())
        self.window.setProperty("lookDark", dark)
        self.window.setProperty("lookMotion", on)
        self.window.setProperty("lookText", float(os.environ.get("MOLT_TEXT") or system.text_scale()))
        self._caption()

    def _caption(self):
        """The title bar continues the color of the window."""
        from PySide6.QtCore import QTimer

        def paint():
            try:
                c = self.window.property("color")
                winfx.set_dark_title_bar(self.window, c.lightnessF() < 0.5)
                winfx.set_caption_color(self.window, (c.red(), c.green(), c.blue()))
            except RuntimeError:
                pass  # the window was closed in the meantime
        for ms in (0, 250, 500, 800):
            QTimer.singleShot(ms, paint)

    def _place(self):
        """Opens at the size and place of the last time, if that place is on a connected screen."""
        from PySide6.QtCore import QRect
        from PySide6.QtGui import QGuiApplication
        b = self.backend
        screen = QGuiApplication.primaryScreen().availableGeometry()
        w, h = int(b.ui("width") or min(1280, int(screen.width() * 0.88))), int(b.ui("height") or min(820, int(screen.height() * 0.88)))
        self.window.resize(max(MIN_W, w), max(MIN_H, h))
        x, y = b.ui("x"), b.ui("y")
        if isinstance(x, int) and isinstance(y, int) and any(s.availableGeometry().intersects(QRect(x + 40, y, max(1, w - 80), 32)) for s in QGuiApplication.screens()):
            self.window.setPosition(x, y)
        self.maximized = bool(b.ui("maximized"))

    def _refresh_icon(self):
        try:
            winshell.refresh_window_icon(int(self.window.winId()))
        except (OSError, RuntimeError):
            pass

    def show(self):
        self.window.showMaximized() if self.maximized else self.window.show()

    def close(self):
        self.backend.engine.stop()


def run(argv=None, root=None):
    app = create_application(argv)
    main = MainWindow(root)
    main.show()
    app.aboutToQuit.connect(main.close)
    return int(app.exec())


def main():
    args = sys.argv[1:]
    if args[:1] == ["--demo"]:
        from molt.gui.demo import workspace
        return run(sys.argv[:1], workspace().root)
    if args[:1] in (["--ui-test"], ["--layout-check"]):
        from molt.gui import windowtest
        return windowtest.main(args)
    if args:  # the same program also is the command line
        return core.main(args)
    return run(sys.argv[:1])


if __name__ == "__main__":
    sys.exit(main())
