"""Tests of the window with a simulated tablet: "--ui-test" clicks through a whole run, "--layout-check" looks for cut or
overlapping text at the window sizes of Snap layouts. Both write a JSON report and end with 0 or 1.

    molt-gui --ui-test [FILE]
    molt-gui --layout-check [FILE] [--quick] [--pictures FOLDER] [--part 0/4]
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


CONTROLS = ("Btn_QML", "Sw_QML", "Seg_QML", "Pick_QML", "Field_QML", "Press_QML")


def _walk(root):
    """All visible items as (item, the scroller around it, the frames that clip it inside that scroller, the pane or sheet over the page that it belongs to)."""
    def go(item, flick, frames, floats, faint):
        listed = item.parentItem() is not None and item.parentItem().inherits("QQuickListView")
        for child in item.childItems():
            if not child.isVisible() or child.opacity() <= 0.01:
                continue
            if listed and child.y() == 0 and (child.property("index") or 0) > 0:     # a row that the list has made ahead and not placed yet. Qt does not draw it
                continue
            f = child if child.objectName() in ("floating", "sheets") else floats
            pale = faint or child.opacity() < 0.1
            yield child, flick, frames, f, pale
            if child.metaObject().className().startswith(("Roll_QML", "DevicePic_QML", "AppIcon_QML")):      # digits that roll behind a window, and pictures
                continue
            if child.inherits("QQuickFlickable"):
                yield from go(child, child, (), f, pale)
            elif child.clip():
                if child.height() < 1 or child.width() < 1:     # a closed fold
                    continue
                yield from go(child, flick, frames + (child,), f, pale)
            else:
                yield from go(child, flick, frames, f, pale)
    yield from go(root, None, (), None, False)


def _box(i, root):
    from PySide6.QtCore import QRectF
    return i.mapRectToItem(root, QRectF(0, 0, i.width(), i.height()))      # boundingRect() of a TextInput is only its text


def _ink(i, root):
    """The part of a text item that its words cover. The item itself is often wider or taller."""
    from PySide6.QtCore import QRectF
    w, h = i.property("contentWidth"), i.property("contentHeight")
    x, y = 0.0, 0.0
    if i.inherits("QQuickText"):
        w = min(w, i.width()) if _enum(i, "elide") != 3 else w
        across, down = _enum(i, "horizontalAlignment"), _enum(i, "verticalAlignment")
        x = {2: i.width() - w, 4: (i.width() - w) / 2}.get(across, 0.0)
        y = {64: i.height() - h, 128: (i.height() - h) / 2}.get(down, 0.0)
        x += i.property("leftPadding") if across == 1 else 0
        y += (i.property("topPadding") - i.property("bottomPadding")) / 2 if down == 128 else 0
    return i.mapRectToItem(root, QRectF(x, y, w, h))


def _broken(i):
    """A word that is wider than its box. Qt breaks it in the middle. Names of packages, files and addresses may break, and Chinese."""
    import html
    import re
    if i.property("lineCount") == 1:
        return ""

    from PySide6.QtGui import QFontMetricsF
    room = i.width() - (i.property("leftPadding") or 0) - (i.property("rightPadding") or 0)
    m = QFontMetricsF(i.property("font"))
    text = str(i.property("text"))
    if "<" in text:
        text = html.unescape(re.sub(r"<[^>]+>", lambda t: " " if t.group() == "<br>" else "", text))
    for word in text.split():
        if len(word) > 3 and not re.search(r"[./\\_:]\w|[\u3000-\u9fff]", word) and max(m.horizontalAdvance(x) for x in re.split(r"(?<=-)", word)) > room + 1.5:
            return word
    return ""


def check(desk, label):
    """Text that is cut, shortened or broken inside a word, text and controls that cover each other or leave the window, and
    a page whose end stays under the bar. It measures the whole page, also the part below the edge of the window."""
    out, root = [], desk.window.contentItem()
    texts, boxes, bars, ends = [], [], [], {}
    for i, flick, frames, floats, faint in _walk(root):
        kind = i.metaObject().className()
        if faint:
            continue
        if i.objectName() == "floating" and kind.startswith("Side_QML"):
            bars.append(i.mapRectToItem(root, i.boundingRect()))
        text = i.inherits("QQuickText") or i.inherits("QQuickTextEdit")
        control = kind.startswith(CONTROLS)
        if not text and not control or i.width() < 1 or i.height() < 1:
            continue
        if text and not i.property("text"):
            continue
        name = repr(str(i.property("text"))[:50]) if text else "%s %r" % (kind.split("_")[0], str(i.property("text") or i.property("label") or "")[:40])
        r = _ink(i, root) if text else i.mapRectToItem(root, i.boundingRect())
        if text and i.inherits("QQuickText"):
            need, wide, elide = i.property("contentWidth"), i.width(), _enum(i, "elide")
            if need > wide + 1.5 and _enum(i, "wrapMode") == 0 and elide == 3:
                out.append("%s: cut text %s (%d of %d px)" % (label, name, wide, need))
            if i.property("contentHeight") > i.height() + 3 and elide == 3:
                out.append("%s: text leaves its box %s" % (label, name))
            if i.property("truncated") and not i.property("mono"):      # the last line of the log is long and opens below
                out.append("%s: shortened text %s" % (label, name))
        if text and _enum(i, "wrapMode") in (3, 4):
            word = _broken(i)
            if word:
                out.append("%s: broken word %r in %s" % (label, word, name))
        frame = root.boundingRect()
        for f in frames:
            frame = frame.intersected(_box(f, root))
        if flick is not None:
            f = flick.mapRectToItem(root, flick.boundingRect())
            if flick.property("contentWidth") <= flick.width() + 1 and (r.right() > f.right() + 1 or r.left() < f.left() - 1):
                out.append("%s: %s is wider than its page" % (label, name))
            for g in frames:                    # a fold in the page may clip its content only while it moves
                c = _box(g, root)
                if r.bottom() > c.bottom() + 4 or r.right() > c.right() + 2:
                    out.append("%s: %s leaves its frame" % (label, name))
            ends.setdefault(id(flick), [flick, 0, "", floats])
            if r.bottom() > ends[id(flick)][1]:
                ends[id(flick)][1:3] = [r.bottom(), name]
        elif r.right() > frame.right() + 1 or r.left() < frame.left() - 1 or r.bottom() > frame.bottom() + 4 or r.top() < frame.top() - 4:
            out.append("%s: %s is outside the window" % (label, name))
        layer = (id(flick), id(floats))
        if text:
            texts.append((i, name, r, layer))
        if control and not (kind.startswith("Press_QML") and r.width() > 200):       # a row that opens is one large Press under its own text
            boxes.append((i, name, r, layer))
    for flick, end, name, floats in ends.values():
        more = flick.property("contentHeight") + (flick.property("bottomMargin") or 0) + (flick.property("originY") or 0) - flick.height() - flick.property("contentY")
        low = flick.mapRectToItem(root, flick.boundingRect()).bottom()
        for bar in [] if floats else bars:
            if _cover(bar, flick.mapRectToItem(root, flick.boundingRect()), 2):
                low = min(low, bar.top())
        if flick.inherits("QQuickListView") and low >= flick.mapRectToItem(root, flick.boundingRect()).bottom():
            continue            # without a bar a list always scrolls to its end, and its height is an estimate
        if end - max(0, more) > low + 1:
            out.append("%s: the page ends under the bar or the edge, %s (%d px)" % (label, name, end - max(0, more) - low))
    for (a, na, ra), (b, nb, rb) in _pairs(boxes, boxes, 2):
        if not _above(a, b) and not _above(b, a):
            out.append("%s: %s covers %s" % (label, na, nb))
    for (a, na, ra), (t, nt, rt) in _pairs(boxes, texts, 3):
        if not _above(a, t):
            out.append("%s: %s covers the text %s" % (label, na, nt))
    for (a, na, ra), (b, nb, rb) in _pairs(texts, texts, 4):
        out.append("%s: text %s over text %s, %s" % (label, na, nb, " and ".join("%d,%d %dx%d" % (r.x(), r.y(), r.width(), r.height()) for r in (ra, rb))))
    return out


def _start(desk, label):
    """A page that has opened shows its first line. A list with a header over it could start under that header."""
    out = []
    for i in desk.items():
        if i.inherits("QQuickFlickable") and i.isVisible() and i.height() > 150:
            off = i.property("contentY") - (i.property("originY") or 0) + (i.property("topMargin") or 0)
            log = i.inherits("QQuickListView") and not i.property("topMargin")      # it stays at its last line
            if off > 1 and not log:
                out.append("%s: the page starts %d px too low, under its header" % (label, off))
    return out


def _pairs(one, two, more):
    """Pairs of the same layer that cover each other by more than some pixels. Both lists are sorted from top to bottom first, because a page has hundreds of items."""
    layers = {}
    for x in one:
        layers.setdefault(x[3], ([], []))[0].append(x[:3])
    for x in two:
        layers.setdefault(x[3], ([], []))[1].append(x[:3])
    for a, b in layers.values():
        a.sort(key=lambda x: x[2].top())
        b.sort(key=lambda x: x[2].top())
        tall = max([x[2].height() for x in b], default=0)
        start = 0
        for n, x in enumerate(a):
            if one is two:
                start = n + 1
            else:
                while start < len(b) and b[start][2].top() + tall < x[2].top():
                    start += 1
            for y in b[start:]:
                if y[2].top() > x[2].bottom():
                    break
                if _cover(x[2], y[2], more):
                    yield x, y


def _cover(a, b, more):
    o = a.intersected(b)
    return o.width() > more and o.height() > more


def _above(a, b):
    p = b.parentItem()
    while p is not None:
        if p == a:
            return True
        p = p.parentItem()
    return False


def _prepare(d):
    d.until("!Store.opening")
    d.js('Store.sheet = ""')
    d.js("Store.doctor()")
    d.until("Store.ready && !Store.busy.doctor")
    d.js("Store.readApps()")
    d.until("Store.apps.length > 0")


LONG = "com.example.owner.with.a.long.name"
TALK = ((1280, 760), (640, 480), (460, 380))       # a usual window, a quarter of a small screen, the smallest window


def layout(path, quick, pictures, part=(0, 1)):
    """Looks at every page, sheet and state at the sizes of common screens and Snap layouts, and with the text sizes of Windows.
    part (2, 4) does every fourth group of views, starting with the third, so that four processes can share the work."""
    os.environ["MOLT_MOTION"] = "0"
    d, found, count, seen = Desk(), [], 0, 0
    _prepare(d)
    d.js('Store.sel = ({"com.heytap.browser": "disable", "com.heytap.market": "mute", "com.taobao.taobao": "uninstall"}); Store.rev++')
    d.js("Store.makeReview()")
    d.until("!!Store.review")
    d.js("Store.loadTweaks()")
    d.js("Store.loadOfficial()")
    d.until("Store.tweaks.length > 0 && Store.official.length > 0")

    def mine():
        """Starts the next group of views, and says whether this process does it."""
        nonlocal count
        count += 1
        return count % part[1] == part[0]

    def look(name, w, h, code="", hand=None):
        nonlocal seen
        seen += 1
        if (d.window.width(), d.window.height()) != (w, h):
            d.size(w, h)
        code and d.js(code)
        d.wait(0.05)
        if hand:
            hand()
            d.wait(0.05)
        name = "%s %dx%d" % (name, w, h)
        fresh = code.startswith("Store.page =") and not hand
        wrong = check(d, name) + (_start(d, name) if fresh else [])
        for pause in (0.1, 0.4):            # a list or a Flow moves its parts with a later frame
            if wrong:
                d.wait(pause)
                d.window.grabWindow()       # Wayland draws no hidden window, and without a drawing the parts keep their old places
                wrong = check(d, name) + (_start(d, name) if fresh else [])
        found.extend(dict.fromkeys(wrong))
        if wrong and path:      # the build server keeps the picture of a fault
            d.window.grabWindow().save("%s-%s.png" % (path.removesuffix(".json"), name.replace(" ", "_")))
        if pictures:
            d.window.grabWindow().save(os.path.join(pictures, name.replace(" ", "_") + ".png"))

    def tour(tag, sizes, pages=PAGES, hand=None, alone=True, scale=1.0):
        for w, h in sizes:
            if not alone or mine():
                text(scale)
                for page in pages:
                    look(tag + page, w, h, 'Store.page = "%s"' % page, hand)

    def put(page, **values):
        """Sets properties of a page, for example which rows are open."""
        for i in d.items():
            if i.metaObject().className().startswith(page + "_QML"):
                for k, v in values.items():
                    i.setProperty(k, v)

    def text(size):
        if d.window.property("lookText") != size:
            d.window.setProperty("lookText", size)
            d.wait(0.05)

    d.js('Store.run = ""')
    tour("", zones(1.0)[::3] if quick else zones(1.0))
    if not quick:
        tour("150 ", [s for s in zones(1.5) if s not in zones(1.0)])
    d.js("backend.setLook('light')")
    tour("light ", [(1280, 760), (480, 400)])
    large = ((1.25, TALK[1:]), (1.5, TALK), (2.0, TALK[1:]), (2.25, ((1280, 900), (700, 700), (460, 380))))
    for size, sizes in large:
        tour("text%d " % (size * 100), sizes[:1] if quick else sizes if size not in (1.5, 2.25) else sorted(set(sizes) | set(zones(1.0)[::4])), scale=size)

    # everything that opens inside a page
    apps = d.js("JSON.stringify(Store.apps.map(a => a.package))")
    every = {p: True for p in json.loads(apps)}
    tweaks = {t: True for t in json.loads(d.js("JSON.stringify(Store.tweaks.map(t => t.id))"))}

    def whole_list():
        for i in d.items():
            if i.inherits("QQuickListView") and i.width() > 200 and i.property("cacheBuffer") == 500:
                i.setProperty("cacheBuffer", 60000)
    chapters = {c: True for c in json.loads(d.js("JSON.stringify(Store.manual.chapters.map(c => c.id))"))}
    for size, (w, h) in [(x, y) for x in (1.0, 1.5, 2.25) for y in TALK]:
        tag, sizes = "" if size == 1 else "text%d " % (size * 100), [(w, h)]
        if mine():
            text(size)
            d.js("Store.helpPart = 1")
            tour(tag + "tools ", sizes, ("help",), None, False, size)
            d.js("Store.helpPart = 0")
            tour(tag + "open ", sizes, ("help",), lambda: put("HelpPage", opened=chapters), False, size)
            put("HelpPage", opened={})
            tour(tag + "open ", sizes, ("tweaks",), lambda: put("TweaksPage", openRow=tweaks), False, size)
            put("TweaksPage", openRow={})
        if mine():
            tour(tag + "open ", sizes, ("apps",), lambda: (put("AppsPage", openRow=every, lockedOpen=True), None if quick else whole_list()), False, size)
            put("AppsPage", openRow={}, lockedOpen=False)
        if mine():
            d.js("Store.logOpen = true")
            tour(tag + "log ", [(w, max(h, 500) if w == 640 else h)], ("home", "apps", "setup") if quick or size > 1 else PAGES, None, False, size)
            d.js("Store.logOpen = false")
        if mine():
            text(size)
            _states(d, look, tag, sizes, quick)
        if mine():
            text(size)
            _sheets(d, look, tag, sizes)
    text(1.0)

    # no device, no ADB, and the guide of every brand
    d.js('Store.sheet = ""; Store.phase = ""; Store.run = ""; Store.device = null; Store.conn = {state: "none", serials: 0}; Store.known = []; Store.adb = ""; Store.loadGuide()')
    d.wait(0.4)
    brands = json.loads(d.js("JSON.stringify(Store.guide.brands.map(b => b[0]))"))
    for size, (w, h) in [(x, y) for x in (1.0, 1.5, 2.25) for y in TALK]:
        tag, sizes = "empty " if size == 1 else "empty text%d " % (size * 100), [(w, h)]
        if mine():
            tour(tag, sizes, ("home", "device", "setup"), None, False, size)
            for step, error in ((1, ""), (1, "Could not reach https://dl.google.com/android/repository/repository2-3.xml (timed out). Check the internet connection."), (2, "")):
                look("%sintro%d%s" % (tag, step + 1, " error" if error else ""), w, h, "Store.intro(%d); Store.adbError = %s" % (step, json.dumps(error)))
            d.js('Store.sheet = ""')
            for conn in ("noadb", "unauthorized", "offline", "norights"):
                tour(tag + conn + " ", sizes, ("home", "device"), lambda c=conn: d.js('Store.conn = {state: "%s", serials: 1}' % c), False, size)
            d.js('Store.conn = {state: "none", serials: 0}')
        for few in (brands[0::3], brands[1::3], brands[2::3]):
            if mine():
                for brand in few:
                    d.js('Store.brand = "%s"; Store.loadGuide()' % brand)
                    d.wait(0.1)
                    steps = {t: True for t in json.loads(d.js("JSON.stringify(Store.guide.steps.map(t => t.id))"))}
                    tour(tag + brand + " ", sizes, ("setup",), lambda opened=steps: put("SetupPage", opened=opened), False, size)
                put("SetupPage", opened={})
    return report(d, path, {"looked_at": seen, "problems": found}, not found)


def _states(d, look, tag, sizes, quick):
    """What the pages show while Molt works, afterwards, and without content."""
    keep = "JSON.stringify([Store.review, Store.apps, Store.history, Store.historyRead, Store.drift, Store.tweaks, Store.official])"
    kept = d.js(keep)
    items = json.dumps([{"package": LONG + str(n), "name": n and "Shell" or "A name of an app that is longer than usual", "icon": "", "state": "Uninstalled for this user", "action": "mute"} for n in range(3)])
    runs = [("running " + phase, 'Store.run = "going"; Store.phase = "%s"; Store.total = 30; Store.at = 12; Store.page = "review"' % phase) for phase in (("replug",) if quick else ("changes", "restart", "replug", "reconnect", "unlock", "check"))]
    runs += [
        ("stopped", 'Store.run = "stopped"; Store.phase = ""; Store.page = "review"'),
        ("preparing", 'Store.run = ""; Store.review = null; Store.page = "review"'),
        ("undo list", 'Store.run = ""; Store.historyRead = true; Store.history = [{at: "2026-11-30T21:14:00", items: %s}]; Store.page = "undo"' % items),
        ("repair list", 'Store.drift = {items: %s, "new": [{name: "Shell"}, {name: "%s"}], change: "update", never: false}; Store.page = "repair"' % (items, LONG)),
        ("repair clean", 'Store.drift = {items: [], "new": [], change: "none", never: true}; Store.page = "repair"'),
        ("comparing", 'Store.drift = null; Store.page = "repair"'),
        ("reading", 'Store.setBusy("check", true); Store.phase = "names"; Store.phaseCount = 211; Store.page = "apps"'),
        ("no apps", 'Store.setBusy("check", false); Store.phase = ""; Store.apps = []; Store.listed(); Store.page = "apps"'),
        ("no tweaks", 'Store.tweaks = []; Store.page = "tweaks"'),
        ("no offers", 'Store.official = []; Store.page = "get"'),
        ("done", 'Store.result = {good: 12, bad: [{name: "App with a long name for a test", notes: ["The device refused the change and kept the app on."]}], other: [{name: "Shell", text: "Turned off, because the ROM refuses to uninstall it."}], checks: ["Unlock with PIN", "Camera"], report: ""}; Store.run = "done"; Store.page = "review"'),
        ("message", 'Store.run = ""; Store.page = "device"; Store.say("The device disconnected while Molt changed its apps. Connect it again and press Check and finish.", true)'),
    ]
    for w, h in sizes:
        for name, code in runs:
            look(tag + name, w, h, code)
            d.js(code)              # the next state starts from here, also when another process looks at this one
        d.js('Store.toast = ""; Store.run = ""; Store.phase = ""; var k = %s; Store.review = k[0]; Store.apps = k[1]; Store.history = k[2]; Store.historyRead = k[3]; Store.drift = k[4]; Store.tweaks = k[5]; Store.official = k[6]; Store.listed()' % kept)


def _sheets(d, look, tag, sizes):
    """What opens over the pages."""
    if d.js("!Store.boards"):
        d.js("Store.loadBoards()")
        d.until("!!Store.boards")
    d.js('Store.managed = [{package: "com.example.owner.with.a.long.name", company: "", yours: true}]')
    d.js('Store.trust = {release: {name: "SolCube", version: "6.2.6", date: "2026-12-01", page: "", id: "solcube"}, check: {certificate: "ab".repeat(32), package: "dev.suite"}}')
    d.js('Store.lifting = {name: "com.example.a.name.that.is.long", why: "hard denylist (name part wifi)", package: "com.example.a.name.that.is.long"}')
    d.js('Store.testSteps = [{name: "ROM, settings and all apps", state: "ok"}, {name: "Silence, limit, suspend, turn off, uninstall", state: "fail", note: "The device disconnected. Reconnect it."}, {name: "Restart", state: "run"}]; Store.testing = true; Store.phase = "replug"')
    for w, h in sizes:
        for step in (0, 1, 2):
            look("%ssheet intro%d" % (tag, step + 1), w, h, "Store.intro(%d)" % step)
        for sheet in ("about", "wifi", "keyboard", "managed", "trust", "lift", "test"):
            look("%ssheet %s" % (tag, sheet), w, h, 'Store.sheet = "%s"' % sheet)
    d.js('Store.testing = false; Store.testResult = {file: "a.zip", failed: ["Restart"], managed: false, id: "x", device_id: "y"}; Store.testSteps = []')
    for w, h in sizes:
        look(tag + "sheet test done", w, h, 'Store.sheet = "test"')
    d.js('Store.testResult = null; Store.sheet = ""; Store.phase = ""')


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


def _synchronization(d, step):
    """The messages about Molt on the device, with the answers of the exchange replaced. tests/test_sync.py tests the exchange itself."""
    engine, answers, asked = d.main.backend.engine, [], []
    engine.do_sync = lambda: asked.append(1) or dict({"got": None, "sent": False}, state=answers.pop(0) if answers else "same")

    def plug(state):
        d.js('Store.event("connection", {state: "%s", serials: 2})' % state)

    d.js('Store.conn = {state: "wifi", serials: 1}; Store.run = "done"; Store.toast = ""')
    answers[:] = ["done"]
    plug("usb")
    step("a cable that joins Wi-Fi counts as a new connection", d.js("Store.toast") == "Connected by cable", d.js("Store.toast"))
    step("it synchronizes, also while the result of a run is open", d.until('Store.toast.indexOf("Synchronized with Molt on the") === 0', 30), d.js("Store.toast"))
    d.js('Store.run = ""')
    answers[:] = ["silent", "same"]
    plug("wifi")
    asked.clear()
    step("without an answer Molt asks again later", d.until("Store.syncTries === 1 && Store.syncSoon.running", 30) and d.js("Store.syncSoon.interval") == 15000 and "Molt on" not in d.js("Store.toast"), d.js("Store.toast"))
    d.js("Store.syncSoon.interval = 1; Store.syncSoon.restart()")
    step("the user hears that both sides have the same data", d.until('/^Molt on the .+ has the same data$/.test(Store.toast)', 20) and len(asked) == 2, d.js("Store.toast"))
    d.js('Store.toast = ""; Store.readDevice()')
    d.until("!Store.reading && !Store.syncSoon.running && !Store.busy.sync", 30)
    step("without a new connection it stays quiet", d.js("Store.toast") == "", d.js("Store.toast"))
    del engine.do_sync
    d.js("Store.look()")
    d.until("!Store.busy.look", 20)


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
        _synchronization(d, step)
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
    free = [a for n, a in enumerate(args) if n and not a.startswith("--") and args[n - 1] not in ("--pictures", "--part")]
    path = free[0] if free else ""
    if pictures:
        os.makedirs(pictures, exist_ok=True)
    part = tuple(int(x) for x in args[args.index("--part") + 1].split("/")) if "--part" in args else (0, 1)
    return uitest(path) if args[0] == "--ui-test" else layout(path, "--quick" in args, pictures, part)
