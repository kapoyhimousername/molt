"""The device test. It reads what Molt needs to know about a ROM, tries every kind of change on a few harmless apps, undoes each one,
and packs everything into one ZIP file on the Desktop.

Serial number, addresses, accounts, network names and other personal values never reach the file. See "SAFE" and Log.mask.
"""
from __future__ import annotations

import csv
import datetime
import io
import json
import os
import re
import sys
import time
import zipfile

from . import adbtools, core, keyboards, link, onphone, owners, planner, tweaks

STEPS = ("mute", "bg_restrict", "suspend", "disable", "uninstall")
# Apps that every ROM can miss for a few minutes. The first that are installed and running are used.
HARMLESS = ("com.heytap.pictorial", "com.vivo.magazine", "com.heytap.browser", "com.vivo.browser", "com.miui.android.fashiongallery", "com.heytap.reader", "com.vivo.space", "com.vivo.website", "com.vivo.game",
            "com.nearme.gamecenter", "com.heytap.yoli", "com.vivo.video.longvideo", "com.heytap.book", "com.vivo.ebook", "com.android.browser", "com.mi.globalbrowser", "com.samsung.android.app.tips", "com.android.egg")
# An uninstall deletes the data of the app. These hold nothing that belongs to the user.
NO_DATA = ("com.heytap.pictorial", "com.vivo.magazine", "com.miui.android.fashiongallery", "com.samsung.android.app.tips", "com.android.egg")
# A setting is written out only when its value has one of these forms. Everything else can be a name, an address or an account.
SAFE = re.compile(r"null|true|false|-?\d{1,6}(\.\d{1,4})?|[a-z_]{1,14}")
SECRET = re.compile(r"android_id|serial|mac|imei|phone|number|name|account|user_id|token|key$|address|ssid|location|latitude|longitude|ip_|uuid|guid|oaid|vaid|email|secret|pass", re.I)
COMMANDS = {"displays": "dumpsys display | grep -iE 'mode|refresh|fps' | head -60", "overlays": "cmd overlay list --user 0", "features": "pm list features", "libraries": "pm list libraries", "users": "pm list users",
            "started": "am get-started-user-state 0", "whoami": "id", "selinux": "getenforce", "services": "service list | cut -c1-120", "appops_shell": "cmd appops get --user 0 com.android.shell",
            "shell_permissions": "dumpsys package com.android.shell | grep -E 'granted=|userId='", "standby": "am get-standby-bucket", "thermal": "dumpsys thermalservice | head -30", "battery": "dumpsys battery",
            "touch": "getevent -p | grep -E 'add device|name:|003[56]  *:|0074|INPUT_PROP'", "assistant": "cmd role get-role-holders --user 0 android.app.role.ASSISTANT; dumpsys voiceinteraction | head -30",
            "foreground": "dumpsys activity activities | grep -E 'topResumedActivity|mFocusedApp' | head -4", "cgroups": "cat /proc/self/cgroup; ls -ld /sys/fs/cgroup/cgroup.procs /dev/cg2_bpf/cgroup.procs 2>&1",
            "storage": "df -k /data /system /product /system_ext 2>/dev/null", "memory": "cat /proc/meminfo | head -6", "ime": "ime list -s", "roles": "dumpsys role | head -120", "wifi_debugging": "settings get global adb_wifi_enabled",
            "properties": "getprop | grep -vE 'serial|imei|mac|sim|gsm|phone|account|\\.id\\]|persist\\.radio|net\\.|dhcp|wlan|bluetooth|uuid|oaid|device_name|ril'"}


def same(a, b):
    """Equal states. Android counts "default" and "enabled" as on, and it moves the standby bucket by itself."""
    def plain(x):
        return dict(x, enabled=x["enabled"] if x["enabled"] not in (0, 1, None) else 1, bucket=None)
    return plain(a) == plain(b)


class Probe:
    def __init__(self, ws, say=print, ask=None):
        self.ws, self.say, self.ask = ws, say, ask or (lambda q: False)
        self.data = {"schema": "molt-device-test/1", "version": core.TOOL_VERSION, "started": core.now_iso(), "pc": sys.platform, "steps": [], "actions": [], "tweaks": {}, "restart": None}
        self.files = {}

    def step(self, name, work):
        """A step that fails leaves a line and the test goes on."""
        self.say("  %s ..." % name)
        t0 = time.monotonic()
        try:
            got, ok = work(), True
        except (core.ToolError, onphone.HelperError, OSError, ValueError, KeyError, tweaks.TweakError) as e:
            got, ok = "%s: %s" % (type(e).__name__, e), False
        self.data["steps"].append({"name": name, "ok": ok, "seconds": round(time.monotonic() - t0, 1), "note": "" if ok else core.LOG.mask(str(got))[:500]})
        self.say("  %s %s" % ("ok  " if ok else "FAIL", name if ok else "%s: %s" % (name, str(got).split("\n")[0][:160])))
        return got if ok else None

    # ---------------------------------------------------------------- reading
    def connect(self):
        self.settings, self.adb, self.dev, self.did = core.new_context(self.ws)
        self.folder = os.path.join(self.ws.device_dir(self.did), "device_test")
        os.makedirs(self.folder, exist_ok=True)
        self.brand = planner.brand_of({"brand": self.dev.brand, "skin": self.dev.skin})
        self.data["device"] = {"name": self.dev.label, "model": self.dev.model, "brand": self.brand, "rom": self.dev.skin, "sdk": self.dev.sdk, "build": self.dev.build, "form": self.dev.form, "wireless": self.adb.wireless}
        verdict = owners.judge(core.read_owners(self.adb), self.settings["devices"][self.did].get("own_device_owner"))
        self.data["managed"] = verdict.blocked
        return self.dev.label

    def commands(self):
        out = {}
        for name, command in COMMANDS.items():
            code, text = self.adb.shell_rc(command, timeout=60)
            out[name] = {"code": code, "text": core.LOG.mask(text)[:20000]}
        self.files["commands.json"] = json.dumps(out, indent=1, ensure_ascii=False)

    def packages(self):
        dump = self.adb.shell("dumpsys package packages", timeout=300)
        facts = core.parse_package_dump(dump)
        paths = dict(core.parse_pm_list(self.adb.shell("pm list packages -f -u --user 0"), with_paths=True))
        labels = onphone.read_apps(self.adb, "en-US", 0)
        self.data["helper"] = {k: labels[k] for k in ("reason", "total", "complete")}
        names = {a["package"]: a for a in labels["apps"]}
        catalog, rules = core.load_catalog(self.ws), core.load_rules(self.ws)
        guard = core.Protector(rules, core.collect_roles(self.adb, self.dev.sdk), {}, catalog)
        rows = io.StringIO()
        w = csv.writer(rows, lineterminator="\n")
        w.writerow(["package", "label", "local", "path", "uid", "version", "installed", "enabled", "suspended", "flags", "known", "locked"])
        for p in sorted(facts):
            f, a = facts[p], names.get(p) or {}
            w.writerow([p, a.get("label", ""), a.get("local", ""), paths.get(p, f.get("code_path", "")), f.get("uid"), f.get("version"), f.get("user0_installed"), f.get("user0_enabled"), f.get("user0_suspended"), f.get("flags", ""),
                        "yes" if catalog.find(p) or p.lower() in catalog.core else "", guard.reason(p) or ""])
        self.files["packages.csv"] = rows.getvalue()
        self.facts, self.guard = facts, guard
        self.data["packages"] = len(facts)

    def all_settings(self):
        rows, hidden = {}, 0
        for ns in tweaks.NAMESPACES:
            rows[ns] = {}
            for line in self.adb.shell("settings list " + ns).split("\n"):
                key, sign, value = line.partition("=")
                if sign:
                    good = SAFE.fullmatch(value) and not SECRET.search(key)
                    hidden += not good
                    rows[ns][key] = value if good else "[%d characters]" % len(value)
        self.data["settings"] = {ns: len(r) for ns, r in rows.items()}
        self.data["settings"]["hidden"] = hidden
        self.files["settings.json"] = json.dumps(rows, indent=1, ensure_ascii=False, sort_keys=True)

    def lock_clock(self):
        """The record of the lock screen on OriginOS, without the text that the user wrote on it."""
        text = self.adb.shell("settings get secure lock_screen_theme_id_os")
        try:
            whole = json.loads(text)
        except ValueError:
            self.data["lock_clock"] = "none"
            return

        def clean(x, key=""):
            if isinstance(x, dict):
                return {k: clean(v, k) for k, v in x.items()}
            if isinstance(x, list):
                return [clean(v, key) for v in x]
            return x if not isinstance(x, str) or re.search(r"id|type|color|path|version|align|tool", key) else "[%d characters]" % len(x)
        self.data["lock_clock"] = clean(whole)

    def keyboards(self):
        state = keyboards.read(self.adb.shell, core.keyboard_table())
        self.data["keyboards"] = dict(state, next=keyboards.next_step(state))

    def limits(self):
        self.data["limits"] = core.probe_appops(self.adb)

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
        run = os.path.join(self.folder, "run")
        os.makedirs(run, exist_ok=True)
        return core.Applier(self.ws, self.settings, self.adb, self.dev, self.did, run, {}, dry_run=False)

    def leftovers(self):
        """Undoes what a test that was cut off left behind. The undo lines are on disk before each change."""
        a = self.applier()
        count = len(a.rollback)
        self.data["leftovers"] = {"changes": count, "undo_failed": self.undo(a)}
        if count:
            self.say("       An earlier test was cut off. Its %d open changes are undone." % count)

    def change(self, a, p, action, way="act_"):
        rec = {"id": "T", "package": p, "steps": [], "notes": [], "prior": {}, "final_action": "", "achieved": []}
        status = getattr(a, way + action)({"id": "T", "package": p, "group": "R", "action": action}, rec)
        return status, rec

    def undo(self, a):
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
        """Each action once: change, read back, undo, read back."""
        apps = self.pick(1)
        if not apps:
            raise core.ToolError("None of the harmless test apps is installed and on.")
        p, a = apps[0], self.applier()
        before = self.look(p)
        for action in STEPS:
            if action == "uninstall":
                p = next((x for x in self.pick(99) if x in NO_DATA), "")
                if not p:
                    self.say("       uninstall    left out, because every test app here can hold your data")
                    return
                before = self.look(p)
            status, rec = self.change(a, p, action)
            changed = self.look(p)
            failed = self.undo(a)
            after = self.look(p)
            row = {"package": p, "action": action, "status": status, "before": before, "changed": changed, "after": after, "undo_failed": failed, "same_as_before": same(after, before), "steps": rec["steps"], "notes": rec["notes"]}
            self.data["actions"].append(json.loads(core.LOG.mask(json.dumps(row, default=str))))
            self.say("       %-12s %-10s undo %s" % (action, status, "ok" if same(after, before) else "DIFFERENT, see the report"))
            before = after
        if self.dev.sdk >= 37:
            got = onphone.uninstall17(self.adb, p)
            gone = not core.parse_package_dump(self.adb.shell("dumpsys package " + p)).get(p, {}).get("user0_installed")
            back = self.adb.shell("cmd package install-existing --user 0 " + p)
            self.data["uninstall17"] = {"package": p, "answer": got, "gone": gone, "back": back[:200], "installed_again": self.look(p)["installed"]}
            self.say("       %-12s %s" % ("helper 17", "worked" if gone else "refused"))

    def restart(self):
        """Which changes survive a restart, and which keyboards run before the first unlock."""
        apps = self.pick(4)
        plan = list(zip(apps, ("disable", "suspend", "bg_restrict", "mute")))
        a, rows = self.applier(), []
        for p, action in plan:
            status, _rec = self.change(a, p, action)
            rows.append({"package": p, "action": action, "status": status, "before": self.look(p)})
        old = core.read_boot_id(self.adb)
        lock = keyboards.lock_type(self.adb.shell("dumpsys lock_settings"))
        self.say("       The device restarts now. Do NOT unlock it until the next message.")
        wireless = self.adb.wireless
        self.adb.restart()
        if wireless:
            self.say("       Unlock it now and turn Wireless debugging on again.")
        self.adb.sleep(10)
        core.wait_for_boot(self.adb, old)
        self.adb.sleep(12)
        user = self.adb.shell("am get-started-user-state 0").strip()
        early = self.adb.shell("ime list -s").split()
        self.say("       Unlock the device now.")
        core.wait_for_unlock(self.adb, 600)
        self.adb.sleep(20)
        for r in rows:
            r["after_restart"] = self.look(r["package"])
            r["survived"] = same(r["after_restart"], r["before"])
            self.say("       %-12s %s" % (r["action"], "survived the restart" if r["survived"] else "changed by the restart, see the report"))
        self.data["restart"] = {"lock": lock, "user_before_unlock": user, "keyboards_before_unlock": early, "wifi_debugging_after": self.adb.shell("settings get global adb_wifi_enabled").strip(), "apps": rows, "undo_failed": self.undo(a)}

    # ---------------------------------------------------------------- the file
    def save(self, folder):
        self.data["finished"] = core.now_iso()
        text = json.dumps(self.data, indent=1, ensure_ascii=False, default=str)
        self.files["result.json"] = text
        self.files["READ ME.txt"] = ("Device test of Molt %s\n\nThis file holds the names of all installed apps, the settings of the ROM and the results of the test.\n"
                                     "It holds no serial number, no account, no phone number and no network name.\nSend it to the developer of Molt, or attach it in the chat about Molt.\n" % core.TOOL_VERSION)
        log = core.read_text(core.LOG.path, default="") if core.LOG.path else ""
        self.files["adb.log"] = log[-3000000:]
        for name, body in self.files.items():
            self.files[name] = core.LOG.mask(body)
        name = "Molt device test %s %s.zip" % (re.sub(r"[^A-Za-z0-9 _-]", "", self.dev.label), datetime.datetime.now().strftime("%Y-%m-%d %H%M"))
        path = os.path.join(folder, name)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for n, body in self.files.items():
                z.writestr(n, body)
        return path


def desktop():
    for p in (os.path.join(os.environ.get("OneDrive", ""), "Desktop") if os.environ.get("OneDrive") else "", os.path.join(os.path.expanduser("~"), "Desktop"), os.path.expanduser("~")):
        if p and os.path.isdir(p):
            return p
    return os.getcwd()


def run(ws, say=print, ask=None, folder=None, changes=True, restart=True):
    """The whole test. ask(question) returns True or False. Returns the path of the file and the data."""
    p = Probe(ws, say, ask)
    core.LOG.path = os.path.join(ws.root, "logs", "device_test.log")
    if os.path.exists(core.LOG.path):
        os.remove(core.LOG.path)
    if not p.step("Connecting", p.connect):
        return None, p.data
    say("\nPart 1 reads the device. It changes nothing.")
    for name, work in (("ROM and hardware", p.commands), ("All installed apps", p.packages), ("All settings", p.all_settings), ("Keyboards and lock screen", p.keyboards), ("Clock of the lock screen", p.lock_clock), ("Limits", p.limits)):
        p.step(name, work)
    if not p.data["managed"]:
        p.step("Open changes of an earlier test", p.leftovers)
    if p.data["managed"]:
        say("\nAn app manages this device, so the test makes no changes. See the page \"An app manages this device\" in Molt.")
    elif changes and p.ask("Part 2 tries each kind of change on %s and undoes it at once. It takes about 3 minutes. Start it?" % (", ".join(p.pick(1)) or "one app") if hasattr(p, "facts") else "Part 2 tries changes. Start it?"):
        for name, work in (("Two ways to write a setting", p.settings_ways), ("Tweaks with the value they have", p.try_tweaks), ("Silence, limit, suspend, turn off, uninstall", p.try_actions)):
            p.step(name, work)
        if restart and p.ask("Part 3 restarts the device once and looks which changes stay. Everything is undone afterwards. It takes about 5 minutes. Start it?"):
            p.step("Restart", p.restart)
    try:
        onphone.clean(p.adb)
    except core.ToolError:
        pass
    path = p.save(folder or desktop())
    return path, p.data


def _ask(question):
    while True:
        a = input("\n%s\nType y for yes or n for no, then press Enter: " % question).strip().lower()
        if a[:1] in ("y", "n"):
            return a[:1] == "y"


def _guide(ws):
    """The setup steps of the window as text, until a device answers."""
    from . import engine
    e = engine.Engine(lambda *_a: None, root=ws.root, watch=False)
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


def main():
    """The test program for a double-click."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("Molt device test %s, by Vince Retutal\n" % core.TOOL_VERSION)
    print("It reads your device, tries each kind of change on a few harmless apps, undoes them, and saves one ZIP file on your Desktop.")
    print("It asks before every part that changes something.")
    code = 1
    try:
        ws = core.Workspace()
        ws.ensure()
        _guide(ws)
        path, data = run(ws, ask=_ask)
        bad = [s["name"] for s in data["steps"] if not s["ok"]]
        if path:
            print("\nThe test is done.%s\nThe result is here:\n  %s\n\nAttach this file in the chat about Molt." % (" These parts failed, and the file says why: %s." % ", ".join(bad) if bad else "", path))
            code = 0
    except (core.ToolError, link.LinkError, adbtools.AdbSetupError, tweaks.TweakError) as e:
        print("\n%s" % e)
    except KeyboardInterrupt:
        print("\nStopped. Run the test again. It undoes the changes that are still open before it does anything else.")
    if sys.stdin and sys.stdin.isatty():
        input("\nPress Enter to close this window.")
    return code


if __name__ == "__main__":
    sys.exit(main())
