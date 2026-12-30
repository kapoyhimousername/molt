"""The device test. It reads what Molt needs to know about a ROM, tries every kind of change on a few harmless apps and undoes each one.

It is a tool in all apps (Help, Tools, Test this device) and a program of its own for a double-click, Molt-device-test.exe. The result lies in
devices/<id>/tests/<time>.json, so it is part of every export. save() writes the same form for this one device and this one test
(knowledge.export), so an import reads both.

Serial number, addresses, accounts, network names and other personal values never reach a file. See SAFE in knowledge.py and Log.mask.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys
import time

from . import adbtools, core, keyboards, knowledge, link, onphone, owners, planner, tweaks

STEPS = ("mute", "bg_restrict", "suspend", "disable", "uninstall")
# Apps that every ROM can miss for a few minutes. The first that are installed and running are used.
HARMLESS = ("com.heytap.pictorial", "com.vivo.magazine", "com.heytap.browser", "com.vivo.browser", "com.miui.android.fashiongallery", "com.mfashiongallery.emag", "com.heytap.reader", "com.vivo.space", "com.vivo.website", "com.vivo.game",
            "com.nearme.gamecenter", "com.xiaomi.gamecenter", "com.heytap.yoli", "com.vivo.video.longvideo", "com.miui.video", "com.heytap.book", "com.vivo.ebook", "com.android.browser", "com.mi.globalbrowser", "com.samsung.android.app.tips", "com.android.egg")
# An uninstall deletes the data of the app. These hold nothing that belongs to the user.
NO_DATA = ("com.heytap.pictorial", "com.vivo.magazine", "com.miui.android.fashiongallery", "com.mfashiongallery.emag", "com.samsung.android.app.tips", "com.android.egg")
# The four changes that are looked at after the restart.
LASTING = ("disable", "suspend", "bg_restrict", "mute")


def same(a, b):
    """Equal states. Android counts "default" and "enabled" as on, and it moves the standby bucket by itself."""
    def plain(x):
        return dict(x, enabled=x["enabled"] if x["enabled"] not in (0, 1, None) else 1, bucket=None)
    return plain(a) == plain(b)


class Probe:
    """The device test. Each part writes its results into one dictionary, and keep() saves it after every step, so that a test that is cut off
    leaves its results too. Every change is undone at once, and an interrupted test is undone at the start of the next one."""
    def __init__(self, engine, say=print, step=None):
        self.e, self.ws, self.say = engine, engine.ws, say
        self.told = step or (lambda name, state, note="": say("  %s %s%s" % ({"run": "...", "ok": "ok  ", "fail": "FAIL"}[state], name, ": " + note if note else "")))
        self.did = self.id = None
        self.listed = []
        self.data = {"schema": "molt-device-test/2", "stamp": knowledge.stamp(), "at": core.now_iso(), "pc": sys.platform, "steps": [], "actions": [], "tweaks": {}, "restart": None}

    def step(self, name, work):
        """A step that fails leaves a line and the test goes on."""
        self.told(name, "run")
        t0 = time.monotonic()
        try:
            got, ok = work(), True
        except (core.ToolError, onphone.HelperError, OSError, ValueError, KeyError, tweaks.TweakError, planner.PlannerError) as e:
            got, ok = "%s: %s" % (type(e).__name__, e), False
        note = "" if ok else core.LOG.mask(str(got))[:500]
        self.data["steps"].append({"name": name, "ok": ok, "seconds": round(time.monotonic() - t0, 1), "note": note})
        self.keep()
        self.told(name, "ok" if ok else "fail", note.split("\n")[0][:160])
        return got if ok else None

    def keep(self):
        if self.did:
            self.data["gaps"] = getattr(self, "before_gaps", []) + self.adb.gaps
            core.write_json(os.path.join(knowledge.tests_dir(self.ws, self.did), self.id + ".json"), json.loads(core.LOG.mask(json.dumps(self.data, ensure_ascii=False, default=str))))

    # ---------------------------------------------------------------- reading
    def connect(self):
        """Finishes the setup of the device, so that the same functions as in the app can read it."""
        self.settings, self.adb, self.dev, self.did = self.e.context()
        self.id = self.id or datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.brand = planner.brand_of({"brand": self.dev.brand, "skin": self.dev.skin})
        self.data["device"] = {"name": self.dev.label, "model": self.dev.model, "brand": self.brand, "rom": self.dev.skin, "sdk": self.dev.sdk, "build": self.dev.build, "form": self.dev.form, "wireless": self.adb.wireless}
        verdict = owners.judge(core.read_owners(self.adb), self.settings["devices"][self.did].get("own_device_owner"))
        self.data["managed"] = bool(verdict.blocked)
        if not self.data["managed"]:
            self.e.run("doctor")
            self.settings = self.ws.settings()
        return self.dev.label

    def reading(self):
        """The same reading as "Check for bloat". Without it, on a device that an app manages, only the facts and a plain list of the apps."""
        if self.data["managed"]:
            knowledge.collect(self.ws, self.adb, self.dev, self.did)
        else:
            listed = self.e.do_check()
            self.listed = listed["apps"]
            self.data["listed"] = {"apps": len(listed["apps"]), "locked": len(listed["locked"])}

    def packages(self):
        """State of every app. The apps for the tests come from this list."""
        self.facts = core.parse_package_dump(self.adb.shell("dumpsys package packages", timeout=300))
        catalog = core.load_catalog(self.ws)
        self.guard = core.Protector(core.load_rules(self.ws), core.collect_roles(self.adb, self.dev.sdk), {}, catalog)
        self.data["packages"] = len(self.facts)
        if self.data["managed"]:
            paths = dict(core.parse_pm_list(self.adb.shell("pm list packages -f -u --user 0"), with_paths=True))
            self.data["apps"] = [{"package": p, "path": re.sub(r"~~[^/]+/|-[A-Za-z0-9_=-]{20,}", "", paths.get(p, f.get("code_path", ""))), "uid": f.get("uid"), "version": f.get("version"), "installed": f.get("user0_installed"), "enabled": f.get("user0_enabled"),
                                  "suspended": f.get("user0_suspended"), "flags": f.get("flags", ""), "in_catalog": "yes" if catalog.find(p) or p.lower() in catalog.core else "", "rule": self.guard.reason(p) or ""} for p, f in sorted(self.facts.items())]

    # ---------------------------------------------------------------- changes with undo
    def settings_ways(self):
        """Does the ROM keep a new key? OriginOS 7 is reported to ignore "settings put"."""
        got = {}
        for ns in tweaks.NAMESPACES:
            for way, command in (("put", "settings put %s molt_test 1" % ns), ("insert", "content insert --uri content://settings/%s --bind name:s:molt_test --bind value:s:1" % ns)):
                said = self.adb.shell(command)
                got["%s %s" % (ns, way)] = {"kept": self.adb.shell("settings get %s molt_test" % ns).strip() == "1", "said": core.LOG.mask(said)[:200]}
                self.adb.shell("settings delete %s molt_test" % ns)
        self.data["settings_ways"] = got

    def try_tweaks(self):
        """Writes to every tweak the value that it already has. Nothing changes, and a refusal shows."""
        rows = [t for t in tweaks.available(tweaks.load(), self.brand, self.dev.sdk) if t["fits"] is True and not t["needs"]]
        now = tweaks.read(self.adb, rows)
        for t in rows:
            state, notes = now[t["id"]], []
            for s, raw in zip(t["how"], state["raw"]):
                if "key" in s and raw is not None and tweaks.VALUE.fullmatch(raw):
                    said = self.adb.shell("settings put %s %s %s" % (s["namespace"], s["key"], raw))
                    notes.append(core.LOG.mask(said)[:160])
            self.data["tweaks"][t["id"]] = {"value": state["value"], "raw": state["raw"], "said": [n for n in notes if n]}

    def pick(self, count):
        """Harmless apps that are installed, on, and not locked by any rule."""
        found = []
        for p in HARMLESS:
            f = self.facts.get(p)
            if f and f.get("user0_installed") and f.get("user0_enabled") in (0, 1, None) and not f.get("user0_suspended") and not self.guard.reason(p) and int(f.get("uid") or 0) >= 10000:
                found.append(p)
        return found[:count]

    def look(self, p):
        f = core.parse_package_dump(self.adb.shell("dumpsys package " + p)).get(p, {})
        ops = {op: core.listed_mode(self.adb.shell("cmd appops get --user 0 %s %s" % (p, op)), op) for op in ("RUN_ANY_IN_BACKGROUND", "RUN_IN_BACKGROUND", "POST_NOTIFICATION")}
        return {"installed": f.get("user0_installed"), "enabled": f.get("user0_enabled"), "suspended": f.get("user0_suspended"), "notifications": f.get("post_notifications_granted"), "ops": ops, "bucket": core.parse_bucket(self.adb.shell("am get-standby-bucket --user 0 " + p))}

    def applier(self):
        run = os.path.join(self.ws.device_dir(self.did), "device_test", "run")
        os.makedirs(run, exist_ok=True)
        return core.Applier(self.ws, self.settings, self.adb, self.dev, self.did, run, {}, dry_run=False)

    def leftovers(self):
        """Undoes what a test that was cut off left behind. The undo lines are on disk before each change."""
        a = self.applier()
        count = len(a.rollback)
        found = {e["package"]: self.look(e["package"]) for e in a.rollback}  # shows which changes lasted, also over a restart
        self.data["leftovers"] = {"changes": count, "found": found, "undo_failed": self.undo(a)}
        if count:
            self.say("       An earlier test was cut off. Its %d open changes are undone." % count)

    def change(self, a, p, action, way="act_"):
        rec = {"id": "T", "package": p, "steps": [], "notes": [], "prior": {}, "final_action": "", "achieved": []}
        status = getattr(a, way + action)({"id": "T", "package": p, "group": "R", "action": action}, rec)
        return status, rec

    def undo(self, a):
        """Undoes one change and reads the device back."""
        failed, stay = [], []
        for e in reversed(a.rollback):
            for line in e["lines"]:
                code, out = self.adb.shell_rc(line)
                if core.undo_failed(code, out):
                    failed.append("%s: %s" % (line, out.strip()[:160]))
                    if e not in stay:
                        stay.insert(0, e)
        a.rollback = stay
        a._write_rollback_files()
        return failed

    def try_actions(self):
        """Each action once: change, read back, undo, read back. A ROM protects some of its own apps from everything, such as com.vivo.magazine on
        OriginOS 7. So a refused action is tried with up to two more apps, which shows whether the ROM refuses it or only protects the app."""
        apps = self.pick(3)
        if not apps:
            raise core.ToolError("None of the harmless test apps is installed and on.")
        a, p = self.applier(), apps[0]
        for action in STEPS:
            tries = [x for x in self.pick(99) if x in NO_DATA][:3] if action == "uninstall" else apps
            if not tries:
                self.say("       uninstall    left out, because every test app here can hold your data")
                return
            for p in tries:
                if self.once(a, p, action) not in ("refused", "protected_by_phone"):
                    break
        self.more_ways(a, p)

    def once(self, a, p, action):
        """One action on one app and its undo. Returns the status."""
        before = self.look(p)
        status, rec = self.change(a, p, action)
        changed = self.look(p)
        failed = self.undo(a)
        after = self.look(p)
        row = {"package": p, "action": action, "status": status, "before": before, "changed": changed, "after": after, "undo_failed": failed, "same_as_before": same(after, before), "steps": rec["steps"], "notes": rec["notes"]}
        self.data["actions"].append(json.loads(core.LOG.mask(json.dumps(row, default=str))))
        self.say("       %-12s %-10s undo %s" % (action, status, "ok" if same(after, before) else "DIFFERENT, see the report"))
        return status

    def refusals(self):
        """Turns each system app off and on again that Molt would suggest and that has no icon on the home screen. The answer shows which apps
        this ROM protects. Apps with an icon are left out, because a launcher removes the icon of an app that is off."""
        labels = core.read_json(os.path.join(self.ws.device_dir(self.did), "labels.json"), default={})
        apps = [x["package"] for x in self.listed if x["level"] and x["state"] == "on" and not x["own"] and "disable" in x["options"] and (labels.get(x["package"]) or {}).get("launcher") is False
                and not self.guard.reason(x["package"]) and self.facts.get(x["package"], {}).get("user0_enabled") in (0, 1, None)][:90]
        a, got = self.applier(), {}
        for n, p in enumerate(apps):
            status, rec = self.change(a, p, "disable")
            failed = self.undo(a)
            got[p] = {"status": status, "notes": rec["notes"], "undo_failed": failed}
            if n % 10 == 9:
                self.say("       %d of %d apps" % (n + 1, len(apps)))
        self.data["refusals"] = got
        bad = [p for p, x in got.items() if x["status"] != "done"]
        self.say("       %d apps can be turned off, %d are protected by the ROM" % (len(got) - len(bad), len(bad)))

    def more_ways(self, a, p):
        """The other ways to uninstall a system app: the helper that asks the package service directly, and the switch of the service that Android
        uses for apps of a mobile operator. Forums report the second one for OriginOS 3 to 6, where "pm" is refused."""
        for way, call in (("helper", onphone.uninstall17), ("switch", onphone.switch_off)):
            a.add_rollback("T", p, ["cmd package install-existing --user 0 " + p], "device test, uninstalled " + p)
            try:
                got = call(self.adb, p)
            except onphone.HelperError as e:
                got = {"ok": False, "error": str(e)}
            gone = not self.look(p)["installed"]
            failed = self.undo(a)
            again = self.look(p)["installed"]
            self.data.setdefault("ways", {})[way] = {"package": p, "answer": got, "gone": gone, "undo_failed": failed, "installed_again": again}
            self.say("       %-12s %s%s" % (way, "worked" if gone else "refused", "" if again else ", and the app did NOT come back"))

    def restart_begin(self):
        """Makes the four changes that restart_end looks at. It does not restart. In the Android app the restart ends the app, so that app first
        shows what to do afterwards, and its button "Restart now" restarts the device. The file holds what is open."""
        a, rows = self.applier(), []
        for p, action in zip(self.pick(4), LASTING):
            status, _rec = self.change(a, p, action)
            rows.append({"package": p, "action": action, "status": status, "before": self.look(p)})
        lock = keyboards.lock_type(self.adb.shell("dumpsys lock_settings"))
        self.data["restart"] = {"lock": lock, "apps": rows, "boot_before": core.read_boot_id(self.adb), "open": True, "usb_before": self.usb()}
        self.keep()

    def usb(self):
        return core.LOG.mask(self.adb.shell(knowledge.FACTS["usb"]))[:3000]

    def restart_wait(self):
        """Only on a PC: restarts the device, waits for it and looks which keyboards run before the first unlock."""
        r = self.data["restart"]
        self.adb.restart()
        if self.adb.wireless:
            self.say("       Unlock it when it is back, and turn Wireless debugging on again.")
        self.adb.sleep(10)
        core.wait_for_boot(self.adb, r["boot_before"])
        self.adb.sleep(12)
        r["user_before_unlock"], r["keyboards_before_unlock"] = self.adb.shell("am get-started-user-state 0").strip(), self.adb.shell("ime list -s").split()
        self.keep()
        core.EVENT("phase", name="unlock")
        self.say("       Unlock the device now.")
        core.wait_for_unlock(self.adb, 600)
        self.adb.sleep(20)

    def restart_end(self):
        """Which changes survived the restart. Then everything is undone."""
        r = self.data["restart"]
        for x in r["apps"]:
            x["after_restart"] = self.look(x["package"])
            x["survived"] = same(x["after_restart"], x["before"])
            self.say("       %-12s %s" % (x["action"], "survived the restart" if x["survived"] else "changed by the restart, see the report"))
        r.update(wifi_debugging_after=self.adb.shell("settings get global adb_wifi_enabled").strip(), usb_after=self.usb(), undo_failed=self.undo(self.applier()), open=False)

    def resume(self, name):
        """Goes on with a test whose restart ended the app."""
        self.id = name
        self.settings, self.adb, self.dev, self.did = self.e.context()
        self.data = core.read_json(os.path.join(knowledge.tests_dir(self.ws, self.did), name + ".json"))
        self.before_gaps = self.data.get("gaps", [])

    # ---------------------------------------------------------------- the file
    def finish(self):
        """The last undo. A disconnection can end a step between a change and its undo, and without a restart nothing else would undo it."""
        if not self.data.get("managed", True):
            try:
                a = self.applier()
                if a.rollback:
                    self.data["last_undo"] = {"changes": len(a.rollback), "undo_failed": self.undo(a)}
                    self.say("       %d open changes undone" % self.data["last_undo"]["changes"] if not a.rollback else "       %d changes are still open. Run the test again with the device connected." % len(a.rollback))
            except (core.ToolError, OSError) as e:
                self.data["last_undo"] = {"error": core.LOG.mask(str(e))[:300]}
        try:
            onphone.clean(self.adb)
        except core.ToolError:
            pass
        self.data["finished"] = core.now_iso()
        self.keep()


def file_name(data):
    name = re.sub(r"[^A-Za-z0-9 _-]", "", (data.get("device") or {}).get("name", ""))
    return "Molt device test %s %s.zip" % (name, str(data.get("at", ""))[:16].replace("T", " ").replace(":", ""))


def save(ws, did, name, path):
    """One device and one test, in the form of an export."""
    return knowledge.export(ws, path, own=True, only=did, test=name)


def desktop():
    for p in (os.path.join(os.environ.get("OneDrive", ""), "Desktop") if os.environ.get("OneDrive") else "", os.path.join(os.path.expanduser("~"), "Desktop"), os.path.expanduser("~")):
        if p and os.path.isdir(p):
            return p
    return os.getcwd()


def test(engine, say=print, step=None, ask=lambda question: True, changes=True, restart=True):
    """The whole test. ask(question) returns True or False before a part that changes something. Returns the finished Probe.

    In the Android app the restart ends the app. Then the answer has data["restart"]["open"], and finish_test() does the rest."""
    p = Probe(engine, say, step)
    if not p.step("Connecting", p.connect):
        return p
    say("\nPart 1 reads the device. It changes nothing.")
    if not p.data["managed"]:  # before the reading, so that an app which is still suspended counts as a normal test app again
        p.step("Open changes of an earlier test", p.leftovers)
    for name, work in (("ROM, settings and all apps", p.reading), ("State of each app", p.packages)):
        p.step(name, work)
    if p.data["managed"]:
        say("\nAn app manages this device, so the test makes no changes. See the page \"An app manages this device\" in Molt.")
    elif hasattr(p, "guard"):
        if changes and ask("Part 2 tries each kind of change on %s and undoes it at once. It also turns each system app without an icon that Molt would suggest off and on again. It takes about 5 minutes. Start it?" % (", ".join(p.pick(1)) or "one app")):
            for name, work in (("Two ways to write a setting", p.settings_ways), ("Tweaks with the value they have", p.try_tweaks), ("Silence, limit, suspend, turn off, uninstall", p.try_actions), ("Which apps the ROM protects", p.refusals)):
                p.step(name, work)
            if restart and ask("Part 3 restarts the device once and looks which changes stay. Everything is undone afterwards. It takes about 5 minutes. Start it?"):
                if core.TRANSPORT:
                    p.step("Four changes before the restart", p.restart_begin)
                    return p
                p.step("Restart", lambda: (say("       The device restarts now. Do NOT unlock it until the next message."), p.restart_begin(), p.restart_wait(), p.restart_end()))
    p.finish()
    return p


def finish_test(engine, name, say=print, step=None):
    """The second half after the restart of the Android app."""
    p = Probe(engine, say, step)
    p.resume(name)
    p.step("After the restart", p.restart_end)
    p.finish()
    return p


def _ask(question):
    while True:
        a = input("\n%s\nType y for yes or n for no, then press Enter: " % question).strip().lower()
        if a[:1] in ("y", "n"):
            return a[:1] == "y"


def _guide(e):
    """The setup steps of the window as text, until a device answers."""
    from . import engine
    ws = e.ws
    try:
        e.adb_version()
    except core.ToolError:
        rel = adbtools.latest_stable()
        print("\nThis PC has no ADB yet. ADB is Google's program that lets a PC talk to an Android device.\nIts license: %s" % adbtools.LICENSE_URL)
        if not _ask("Did you read the license, do you accept it, and may Molt download ADB %s (%.0f MB) from dl.google.com?" % (rel["version"], rel["size"] / 1e6)):
            raise core.ToolError("The test needs ADB.")
        core.HANDLERS["adb-setup"](ws, core.build_parser().parse_args(["adb-setup", "--accept-license"]))
    if e.look()["state"] in ("usb", "wifi"):
        return
    brands = core.read_json(engine.SETUP_FILE)["brands"]
    print("\nNo device answers yet. Which brand is it?")
    for n, b in enumerate(brands):
        print("  %d  %s" % (n + 1, b[1]))
    n = input("Type the number and press Enter: ").strip()
    brand = brands[int(n) - 1][0] if n.isdigit() and 0 < int(n) <= len(brands) else "any"
    for s in e.do_setup(brand=brand)["steps"]:
        if s["id"] in ("unlock", "debug", "limits", "cable", "allow"):
            print("\n%s" % s["title"])
            for c, line in zip("abcdef", s["lines"]):
                print("  %s. %s" % (c, line.replace("*", '"')))
    print("\nWaiting for the device ...")
    told = ""
    while True:
        state = e.look()["state"]
        if state in ("usb", "wifi"):
            print("Connected.")
            return
        if state != told and state in ("unauthorized", "offline"):
            print("The device is not authorized yet. Unlock it and tap Allow (允许)." if state == "unauthorized" else "The device is offline. Unplug the cable and plug it in again.")
        told = state
        time.sleep(2)


def run(e, ask, folder=None):
    """The test in a console, and the ZIP file on the Desktop. Returns (path, data)."""
    core.OUT = e.text.append
    core.EVENT = lambda kind, **data: print("       Unplug the cable, wait 3 seconds, and plug it in again. Choose File transfer (\u4f20\u8f93\u6587\u4ef6) if the device asks.\n"
                                            "       If the PC still does not see it, look whether USB debugging is still on in Developer options.") if kind == "phase" and data.get("name") == "replug" else None
    core.LOG.path = os.path.join(e.ws.root, "logs", "adb.log")
    if os.path.exists(core.LOG.path):
        os.remove(core.LOG.path)
    p = test(e, ask=ask)
    if not p.did:
        return None, p.data
    path = os.path.join(folder or desktop(), file_name(p.data))
    save(e.ws, p.did, p.id, path)
    return path, p.data


def main():
    """The test program for a double-click."""
    from . import engine
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("Molt device test %s, by Vince Retutal\n" % core.TOOL_VERSION)
    print("It reads your device, tries each kind of change on a few harmless apps, undoes them, and saves one ZIP file on your Desktop.")
    print("It asks before every part that changes something. Close Molt while the test runs.")
    code = 1
    try:
        e = engine.Engine(lambda *_a: None, watch=False)
        _guide(e)
        path, data = run(e, _ask)
        bad = [s["name"] for s in data["steps"] if not s["ok"]]
        if path:
            print("\nThe test is done.%s\nThe result is here:\n  %s\n\nAttach this file in the chat about Molt. Molt can import it too (Help, Tools, Import)." % (" These parts failed, and the file says why: %s." % ", ".join(bad) if bad else "", path))
            code = 0
    except (core.ToolError, link.LinkError, adbtools.AdbSetupError, tweaks.TweakError, owners.OwnerError) as e:
        print("\n%s" % e)
    except KeyboardInterrupt:
        print("\nStopped. Run the test again. It undoes the changes that are still open before it does anything else.")
    if sys.stdin and sys.stdin.isatty():
        input("\nPress Enter to close this window.")
    return code


if __name__ == "__main__":
    sys.exit(main())
