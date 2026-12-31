"""Tests of the window with a simulated tablet: "--ui-test" clicks through a whole run, "--layout-check" looks for cut or
overlapping text at the window sizes of Snap layouts. Both write a JSON report and end with 0 or 1.

    molt-gui --ui-test [FILE]
    molt-gui --layout-check [FILE] [--quick] [--pictures FOLDER]
"""
from __future__ import annotations

import json
import os
import sys
import time

TASKBAR, TITLE_BAR = 48, 32
# 16:9, 16:10, 3:2, 5:4, ultrawide 21:9 and 32:9, and a screen on its side
SCREENS = ((1920, 1080), (2560, 1440), (1366, 768), (2880, 1800), (2256, 1504), (1280, 1024), (3440, 1440), (5120, 1440), (1080, 1920))
PAGES = ("home", "device", "apps", "review", "tweaks", "get", "repair", "undo", "setup", "help")
MOVES = ("Deco", "DevicePic")


def zones(scale):
    """The window sizes of Snap layouts on common screens at this scaling, in logical pixels."""
    from .app import MIN_H, MIN_W
    out = {(MIN_W, MIN_H)}
    for w, h in SCREENS:
        lw, lh = w / scale, h / scale - TASKBAR
        sizes = [(lw, lh), (lw / 2, lh), (lw / 2, lh / 2), (lw * 2 / 3, lh)] + ([(lw / 3, lh)] if lw >= 1500 else [])
        out |= {(max(MIN_W, int(a)), max(MIN_H, int(b - TITLE_BAR))) for a, b in sizes}
    return sorted(out)


class Desk:
    """The window with the demo tablet, and hands to use it."""

    def __init__(self):
        from . import app, demo
        self.app = app.create_application([sys.argv[0]])
        self.env = demo.workspace()
        self.main = app.MainWindow(self.env.root, watch=False)
        self.window = self.main.window
        self.main.show()

    def wait(self, seconds):
        from PySide6.QtCore import QEventLoop
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.app.processEvents(QEventLoop.ProcessEventsFlag.AllEvents, 20)
            time.sleep(0.004)

    def js(self, code):
        from PySide6.QtQml import QQmlEngine, QQmlExpression
        e = QQmlExpression(QQmlEngine.contextForObject(self.window), self.window, code)
        got = e.evaluate()
        if e.hasError():
            raise RuntimeError(e.error().toString())
        return got[0] if isinstance(got, tuple) else got

    def until(self, code, seconds=60):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self.js(code):
                return True
            self.wait(0.05)
        return False

    def items(self, item=None):
        for child in (item or self.window.contentItem()).childItems():
            if child.isVisible() and child.opacity() > 0.01:
                yield child
                yield from self.items(child)

    def find(self, text=None, name=None):
        for i in self.items():
            if (name and i.objectName() == name) or (text and i.metaObject().className().startswith("Btn_QML") and i.property("text") == text):
                return i
        return None

    def click(self, text=None, name=None, seconds=20):
        from PySide6.QtCore import QPointF
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            i = self.find(text, name)
            if i is not None and i.isEnabled():
                p = i.mapToScene(QPointF(i.width() / 2, i.height() / 2))
                if 0 <= p.x() < self.window.width() and 0 <= p.y() < self.window.height():
                    for kind in ("move", "press", "release"):
                        self.mouse(kind, p)
                        self.wait(0.03)
                    self.wait(0.05)
                    return True
            self.wait(0.05)
        return False

    def mouse(self, kind, p, held=False):
        """One event of the mouse, sent to the window as Windows does it. QtTest would bring all of QtWidgets along."""
        from PySide6.QtCore import QEvent, QPointF, Qt
        from PySide6.QtGui import QGuiApplication, QMouseEvent
        left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
        types = {"move": QEvent.Type.MouseMove, "press": QEvent.Type.MouseButtonPress, "release": QEvent.Type.MouseButtonRelease}
        button = none if kind == "move" else left
        buttons = left if kind == "press" or held else none
        QGuiApplication.sendEvent(self.window, QMouseEvent(types[kind], p, QPointF(self.window.mapToGlobal(p.toPoint())), button, buttons, Qt.KeyboardModifier.NoModifier))

    def size(self, w, h):
        self.window.resize(w, h)
        self.wait(0.08)

    def close(self):
        self.main.close()


def _enum(item, name):
    from PySide6.QtQml import QQmlEngine, QQmlExpression
    ctx = QQmlEngine.contextForObject(item)
    if ctx is None:
        return -1
    got = QQmlExpression(ctx, item, "Number(%s)" % name).evaluate()
    try:
        return int(got[0] if isinstance(got, tuple) else got)
    except (TypeError, ValueError):
        return -1


def check(desk, label):
    """Text that is cut without an ellipsis, that leaves its box or the window, and controls that cover each other."""
    out, root = [], desk.window.contentItem()
    boxes = []
    for i in desk.items():
        kind = i.metaObject().className()
        scrolls, clip, p = False, None, i.parentItem()
        while p is not None:
            if p.inherits("QQuickFlickable"):
                scrolls = True
            if p.clip() and clip is None:
                clip = p
            p = p.parentItem()
        r = i.mapRectToItem(root, i.boundingRect())
        if clip is not None:
            c = clip.mapRectToItem(root, clip.boundingRect())
            if not c.intersects(r):
                continue
        if i.inherits("QQuickText") and i.property("text"):
            need, wide = i.property("contentWidth"), i.width()
            if need > wide + 1.5 and _enum(i, "wrapMode") == 0 and _enum(i, "elide") == 3:
                out.append("%s: cut text %r (%d of %d px)" % (label, i.property("text")[:50], wide, need))
            tall = i.property("contentHeight")
            if tall > i.height() + 3 and i.height() > 0 and _enum(i, "elide") == 3:
                out.append("%s: text leaves its box %r" % (label, i.property("text")[:50]))
            if not scrolls and clip is None and (r.right() > root.width() + 1 or r.left() < -1):
                out.append("%s: text outside the window %r" % (label, i.property("text")[:50]))
        if kind.startswith(("Btn_QML", "Sw_QML", "Seg_QML", "Pick_QML", "Field_QML")):
            if r.right() > root.width() + 1 and not scrolls:
                out.append("%s: %s outside the window" % (label, kind.split("_")[0]))
            if clip is not None:
                r = r.intersected(clip.mapRectToItem(root, clip.boundingRect()))
            boxes.append((i, kind.split("_")[0], r))
    for n, (a, ka, ra) in enumerate(boxes):
        for b, kb, rb in boxes[n + 1:]:
            o = ra.intersected(rb)
            if o.width() > 2 and o.height() > 2 and not _above(a, b) and not _above(b, a) and _floats(a) == _floats(b):
                out.append("%s: %s covers %s" % (label, ka, kb))
    return out


def _above(a, b):
    p = b.parentItem()
    while p is not None:
        if p == a:
            return True
        p = p.parentItem()
    return False


def _floats(i):
    """A pane of glass that the page scrolls under, or a sheet over the page. It covers controls of the page on purpose."""
    while i is not None:
        if i.objectName() in ("floating", "sheets"):
            return True
        i = i.parentItem()
    return False


def _prepare(d):
    d.until("!Store.opening")
    d.js('Store.sheet = ""')
    d.js("Store.doctor()")
    d.until("Store.ready && !Store.busy.doctor")
    d.js("Store.readApps()")
    d.until("Store.apps.length > 0")


def layout(path, quick, pictures):
    """Looks at every page at the sizes of common screens and Snap layouts."""
    os.environ["MOLT_MOTION"] = "0"
    d, found, seen = Desk(), [], 0
    _prepare(d)
    d.js('Store.sel = ({"com.heytap.browser": "disable", "com.heytap.market": "mute", "com.taobao.taobao": "uninstall"}); Store.rev++')
    d.js("Store.makeReview()")
    d.until("!!Store.review")
    d.js("Store.loadTweaks()")
    d.js("Store.loadOfficial()")
    d.until("Store.tweaks.length > 0 && Store.official.length > 0")

    def look(name, w, h):
        nonlocal seen
        seen += 1
        found.extend(check(d, "%s %dx%d" % (name, w, h)))
        if pictures:
            d.window.grabWindow().save(os.path.join(pictures, "%s_%dx%d.png" % (name.replace(" ", "_"), w, h)))

    def tour(tag, sizes, pages=PAGES):
        for w, h in sizes:
            d.size(w, h)
            for page in pages:
                d.js('Store.run = ""; Store.page = "%s"' % page)
                d.wait(0.05)
                look(tag + page, w, h)
    tour("", zones(1.0)[::3] if quick else zones(1.0))
    if not quick:
        tour("150 ", [s for s in zones(1.5) if s not in zones(1.0)])
    d.js("backend.setLook('light')")
    tour("light ", [(1280, 760), (480, 400)])
    for scale, sizes in ((1.5, [(1280, 760), (640, 700), (460, 380)]), (2.25, [(1280, 900), (700, 700)])):
        d.window.setProperty("lookText", scale)
        tour("text%d " % (scale * 100), sizes[:1] if quick else sizes)
    d.window.setProperty("lookText", 1.0)
    d.js('Store.helpPart = 1')
    tour("tools ", [(1280, 760), (640, 480), (460, 380)], ("help",))
    d.js('Store.helpPart = 0; Store.manual.chapters.forEach(c => { Store.helpAt = c.id })')
    d.js("Store.logOpen = true")
    tour("log ", [(1280, 760), (960, 500), (460, 380)])
    d.js("Store.logOpen = false")
    # what opens over the pages
    d.js("Store.loadBoards()")
    d.until("!!Store.boards")
    d.js('Store.managed = [{package: "com.example.owner.with.a.long.name", company: "", yours: true}]')
    d.js('Store.trust = {release: {name: "SolCube", version: "6.2.6", date: "2026-12-01", page: "", id: "solcube"}, check: {certificate: "ab".repeat(32), package: "dev.suite"}}')
    d.js('Store.lifting = {name: "com.example.a.name.that.is.long", why: "hard denylist (name part wifi)", package: "com.example.a.name.that.is.long"}')
    d.js('Store.testSteps = [{name: "ROM, settings and all apps", state: "ok"}, {name: "Silence, limit, suspend, turn off, uninstall", state: "fail", note: "The device disconnected. Reconnect it."}, {name: "Restart", state: "run"}]; Store.testing = true; Store.phase = "replug"')
    for part in (0, 1, 2):
        for w, h in ((1280, 760), (640, 480), (460, 380)):
            d.size(w, h)
            d.js("Store.intro(%d)" % part)
            d.wait(0.1)
            look("sheet intro%d" % (part + 1), w, h)
    for sheet in ("about", "wifi", "keyboard", "managed", "trust", "lift", "test"):
        for w, h in ((1280, 760), (640, 480), (460, 380)):
            d.size(w, h)
            d.js('Store.sheet = "%s"' % sheet)
            d.wait(0.1)
            look("sheet " + sheet, w, h)
    d.js('Store.testing = false; Store.testResult = {file: "a.zip", failed: ["Restart"], managed: false, id: "x", device_id: "y"}; Store.testSteps = []')
    for w, h in ((1280, 760), (640, 480), (460, 380)):
        d.size(w, h)
        d.wait(0.1)  # a Flow moves its buttons with the next frame
        look("sheet test done", w, h)
    d.js('Store.sheet = ""; Store.phase = ""')
    d.js('Store.result = {good: 12, bad: [{name: "App with a long name for a test", notes: ["The device refused the change and kept the app on."]}], checks: ["Unlock with PIN", "Camera"], report: ""}; Store.run = "done"; Store.page = "review"')
    for w, h in ((1280, 760), (640, 480), (460, 380)):
        d.size(w, h)
        d.wait(0.1)
        look("done", w, h)
    d.js('Store.run = ""; Store.device = null; Store.conn = {state: "none", serials: 0}; Store.known = []; Store.adb = ""; Store.loadGuide()')
    d.wait(0.4)
    for w, h in ((1280, 760), (640, 480), (460, 380)):
        d.size(w, h)
        for page in ("home", "device", "setup"):
            d.js('Store.page = "%s"' % page)
            d.wait(0.1)
            look("empty " + page, w, h)
        for part, error in ((1, ""), (1, "Could not reach https://dl.google.com/android/repository/repository2-3.xml (timed out). Check the internet connection."), (2, "")):
            d.js("Store.intro(%d)" % part)
            d.js("Store.adbError = %s" % json.dumps(error))
            d.wait(0.1)
            look("empty intro%d%s" % (part + 1, " error" if error else ""), w, h)
        d.js('Store.sheet = ""')
    return report(d, path, {"looked_at": seen, "problems": found}, not found)


def _adb_in_the_introduction(d, step):
    """The step ADB on a PC without it: a failure, a second try, and the version. The download itself is replaced, because its license is for the user to accept."""
    from molt import adbtools
    engine, tries = d.main.backend.engine, []
    kept = d.js("JSON.stringify([Store.adb, Store.adbFrom, Store.conn])")

    def install():
        tries.append(1)
        if len(tries) == 1:
            raise adbtools.AdbSetupError("Could not reach the server. Check the internet connection.")
        return {"version": "37.0.3", "adb_from": "Molt installed ADB in its own folder."}
    engine.do_adb_install = install
    d.js('Store.adb = ""; Store.conn = {state: "noadb", serials: 0}')
    d.wait(0.4)
    step("nothing is installed before the button is pressed", not tries and d.find("Later") is not None)
    step("a failed download says why", d.click("Accept and install") and d.until('Store.adbError.indexOf("Could not reach") === 0', 20))
    d.wait(0.3)
    step("the second try installs ADB inside the introduction", d.click("Accept and try again") and d.until('Store.adb === "37.0.3" && Store.adbError === ""', 20) and len(tries) == 2, d.js("Store.toast"))
    del engine.do_adb_install
    d.until("!Store.busy.look", 20)
    d.js("var k = %s; Store.adb = k[0]; Store.adbFrom = k[1]; Store.conn = k[2]" % kept)


def uitest(path):
    """Clicks through a whole run with the simulated tablet."""
    d, steps = Desk(), []

    def step(name, ok, detail=""):
        steps.append({"step": name, "ok": bool(ok), "detail": str(detail or "")[:300]})
        return bool(ok)

    def go():
        began = time.monotonic()
        d.until("Store.booted", 60)
        early = d.js("Store.opening")
        if not step("the loading screen shows its steps and closes", d.until("!Store.opening", 60) and d.js('Store.boot.device.state === "ok"'), d.js("Store.fatal")):
            return
        took = time.monotonic() - began
        step("it stays for 3 seconds although the start is faster", early and took >= 2.9, "%.1f s" % took)
        if sys.platform == "win32" and getattr(sys, "frozen", False):
            step("the taskbar button takes its icon and name from the window", d.main.identity_ok)
        d.size(1280, 760)
        step("the first start opens Home with the introduction on top", d.js("Store.page") == "home" and d.js("Store.sheet") == "intro")
        d.wait(0.6)
        d.click(name="intro-next")
        _adb_in_the_introduction(d, step)
        d.wait(0.4)
        d.click(name="intro-next")
        d.wait(0.4)
        step("the introduction leads to Setup and does not open again", d.click("Start setup") and d.until('Store.page === "setup" && Store.sheet === ""', 5) and d.js("backend.onboarded"))
        d.click(name="nav-home")
        d.wait(0.6)
        step("a line of Home opens its page", d.click(name="home-device") and d.until('Store.page === "device"', 5))
        d.click(name="nav-apps")
        d.wait(0.6)
        step("Apps leads to Setup before the setup is done", d.js("Store.page") == "setup")
        step("the check of the device", d.click("Check the device") and d.until("Store.ready", 60))
        d.click(name="nav-device")
        step("Check for bloat lists the apps", d.click(name="find") and d.until("Store.apps.length > 100", 90), d.js("Store.toast"))
        d.wait(1)
        d.js("Store.setLevel(0)")
        for p, a in (("com.heytap.browser", "disable"), ("com.heytap.market", "mute"), ("com.taobao.taobao", "uninstall")):
            d.js('Store.choose("%s", "%s")' % (p, a))
        d.wait(0.6)
        step("three apps are selected", d.js("Store.chosen") == 3)
        before = d.env.dev()["packages"]["com.heytap.browser"]["enabled"]
        step("Review shows the plan", d.click("Review") and d.until("!!Store.review && Store.review.total === 3", 60))
        step("nothing changed so far", d.env.dev()["packages"]["com.heytap.browser"]["enabled"] == before == 0)
        d.wait(0.6)
        step("Apply makes the changes and checks them", d.click("Apply") and d.until('Store.run === "done" || Store.run === "stopped"', 180) and d.js('Store.run === "done" && Store.result.good === 3'), d.js("Store.toast"))
        step("the browser is off on the device", d.env.dev()["packages"]["com.heytap.browser"]["enabled"] == 3)
        d.wait(1.2)
        step("Done closes the result", d.click("Done") and d.until('Store.page === "device"', 5))
        d.click(name="nav-undo")
        step("Undo lists the changes", d.until("Store.history.length === 1 && Store.history[0].items.length === 3", 60))
        d.wait(0.6)
        step("Undo all brings them back", d.click("Undo all") and d.until("Store.historyRead && Store.history.length === 0", 90))
        step("the browser is on again on the device", d.env.dev()["packages"]["com.heytap.browser"]["enabled"] in (0, 1))
        d.click(name="nav-repair")
        step("Repair answers", d.until("!!Store.drift", 60))
        d.click(name="nav-tweaks")
        step("Tweaks are read", d.until("Store.tweaks.length > 20", 60))
        d.js('Store.setTweak("clock-seconds", "on")')
        step("a tweak changes and is read back", d.until('!Store.busy.tweak && Store.tweaks.find(t => t.id === "clock-seconds").now.value === "on"', 30), d.js("Store.toast"))
        d.click(name="nav-get")
        step("Get apps lists the free apps", d.until("Store.official.length > 25", 60), d.js("Store.toast"))
        d.js('Store.sheet = "test"')
        d.wait(0.6)
        step("the device test runs and undoes its changes", d.click("Start the test") and d.until("!Store.testing", 240) and d.js("!!Store.testResult && Store.testResult.failed.length === 0"), d.js("Store.testError || JSON.stringify(Store.testSteps.filter(x => x.state !== 'ok'))"))
        d.js('Store.sheet = ""')
        d.until("Store.ready && !Store.reading", 30)
        d.click(name="log")
        d.wait(0.6)
        step("the log opens and the page makes room", d.js("Store.logOpen"))
    try:
        go()
    except Exception as e:  # the report has to be written in any case
        step("the test ran to its end", False, "%s: %s" % (type(e).__name__, e))
    return report(d, path, {"steps": steps}, all(s["ok"] for s in steps))


def report(d, path, data, good):
    errors = list(dict.fromkeys(d.main.errors))
    data = dict(data, passed=bool(good and not errors), qml_errors=errors)
    text = json.dumps(data, indent=1, ensure_ascii=False)
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    elif sys.stdout is not None:
        print(text)
    d.close()
    d.wait(0.2)
    sys.stdout and sys.stdout.flush()
    os._exit(0 if data["passed"] else 1)  # Qt's own threads may still run


def main(args):
    pictures = args[args.index("--pictures") + 1] if "--pictures" in args else ""
    free = [a for a in args[1:] if not a.startswith("--") and a != pictures]
    path = free[0] if free else ""
    if pictures:
        os.makedirs(pictures, exist_ok=True)
    return uitest(path) if args[0] == "--ui-test" else layout(path, "--quick" in args, pictures)
