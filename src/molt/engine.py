"""The working part behind the window. It runs the same commands as the command line, one after the other, in its own thread.

A caller sends a request with call(name, **parameters) and gets the answer through the emit function as
("reply", {"id", "ok", "data"}). Everything else that happens arrives as further events:

  connection  the state of the device changed: usb, wifi, unauthorized, offline, none
  boot        a step of the start: name, state (run, ok, warn, fail), text
  phase       what a long command does now
  plan, start, item   progress of a run
  log         one line in the format of logcat
"""
from __future__ import annotations

import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback

from . import adbtools, core, helptext, keyboards, knowledge, link, official, onphone, owners, planner, present, probe, sync, tweaks

SETUP_FILE = os.path.join(core.DATA_DIR, "setup.json")
STATES = {"device": "", "unauthorized": "unauthorized", "authorizing": "unauthorized", "no permissions": "norights"}
ERRORS = (core.ToolError, core.owners.OwnerError, adbtools.AdbSetupError, planner.PlannerError, link.LinkError)
WATCH_SECONDS = 2.0


def replacement(package):
    """A free app without ads that does the same as a preinstalled one, from data/replacements.json."""
    last = package.rsplit(".", 1)[-1].lower()
    return next((a for a in official.free() if a["for"] and ".providers." not in package and re.fullmatch(a["for"], last)), None)


class Refused(Exception):
    """A request that makes no sense now. The text is for the user."""


class Engine:
    """The part between a window and the core. A window calls call(name, number, **data). The worker thread runs do_<name>() and answers with
    the event "reply". One thread does everything in order, so two commands never reach the device at once."""
    def __init__(self, emit, root=None, watch=True):
        self.ws = core.Workspace(root)
        self.ws.ensure()
        self.emit = emit
        self.watching = watch
        self.jobs = queue.Queue()
        self.stopped = threading.Event()
        self.connection = {"state": "none", "serials": 0}
        self.did = None
        self.busy = False
        self.logcat = None
        self.text = []

    # ---------------------------------------------------------------- thread
    def start(self):
        core.OUT = self.text.append
        core.EVENT = lambda kind, **data: self.emit(kind, data)
        core.LOG.path = os.path.join(self.ws.root, "logs", "adb.log")
        core.LOG.echo = lambda line: self.emit("log", {"source": "adb", "line": line})
        threading.Thread(target=self._work, name="engine", daemon=True).start()
        if self.watching:
            threading.Thread(target=self._watch, name="watch", daemon=True).start()

    def stop(self):
        self.stopped.set()
        self.jobs.put(None)
        self.stop_logcat()

    def call(self, name, _id=0, **data):
        self.jobs.put((name, _id, data))

    def _work(self):
        """The worker thread. Expected errors come back as a sentence, and a fault in Molt goes to the log with its traceback. The thread never ends."""
        while not self.stopped.is_set():
            job = self.jobs.get()
            if job is None:
                return
            name, number, data = job
            self.busy = True
            try:
                answer, ok = getattr(self, "do_" + name)(**data), True
            except ERRORS + (Refused, official.OfficialError, tweaks.TweakError) as e:
                answer, ok = str(e), False
                core.LOG.write("W", "molt", str(e))
            except Exception as e:  # a fault in Molt must reach the window and the log, and must not end the thread
                answer, ok = "Molt has a fault (%s: %s). The log holds the details." % (type(e).__name__, e), False
                core.LOG.write("E", "molt", traceback.format_exc())
            self.busy = False
            self.emit("reply", {"id": number, "ok": ok, "data": answer})

    def run(self, *args):
        """One command of the command line. Returns its text."""
        parsed = core.build_parser().parse_args(list(args))
        self.text.clear()
        with core.workspace_lock(self.ws):
            core.HANDLERS[parsed.cmd](self.ws, parsed)
        return "\n".join(self.text)

    # ---------------------------------------------------------------- connection
    def _adb_base(self):
        s = self.ws.settings()
        return [str(x) for x in s["adb_command"]] if s.get("adb_command") else [core.find_adb(s)]

    def _watch(self):
        """Asks the adb server every two seconds. These questions stay out of the log."""
        while not self.stopped.wait(WATCH_SECONDS):
            self.look()

    def look(self):
        """Asks adb which devices are there and sends the event "connection" when that changed."""
        try:
            if core.TRANSPORT:
                out = core.TRANSPORT.run(["devices", "-l"], 20)[1]
            else:
                out = subprocess.run(self._adb_base() + ["devices", "-l"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, timeout=20, creationflags=core.NO_WINDOW).stdout
            rows = link.parse_devices(out.decode("utf-8", "replace").replace("\r", ""))
        except (core.ToolError, OSError, subprocess.SubprocessError):
            rows = None
        state = "noadb" if rows is None else "none"
        for serial, word in rows or []:
            if word == "device":
                state = "wifi" if link.is_wireless(serial) and state != "usb" else "usb" if not link.is_wireless(serial) else state
            elif state == "none":
                state = STATES.get(word, "offline")
        new = {"state": state, "serials": len(rows or [])}
        if new != self.connection:
            self.connection = new
            self.emit("connection", dict(new))
        return new

    # ---------------------------------------------------------------- start
    def do_boot(self):
        """What the loading screen waits for. Every step says what it found."""
        def step(name, state, text):
            self.emit("boot", {"name": name, "state": state, "text": text})
        step("files", "run", "Checking the program files")
        for name in ("catalog.json", "protect_rules.json", "keyboards.json", "tweaks.json", "setup.json", "device_pictures.json", "roms.json"):
            core.read_json(os.path.join(core.DATA_DIR, name))
        core.load_rules(self.ws)
        core.load_catalog(self.ws)
        step("files", "ok", "Program files are complete")
        step("adb", "run", "Starting ADB")
        version = ""
        try:
            version = self.adb_version()
            old = version and adbtools.is_older(version, adbtools.KNOWN_STABLE)
            step("adb", "warn" if old else "ok", "ADB %s%s" % (version, ". Version %s is available" % adbtools.KNOWN_STABLE if old else ""))
        except core.ToolError:
            step("adb", "warn", "ADB is not installed yet")
        step("device", "run", "Looking for a device")
        found = self.look() if version else {"state": "noadb"}
        device = None
        if found["state"] in ("usb", "wifi"):
            try:
                device = self.do_device()
                step("device", "ok", device["name"])
            except ERRORS as e:
                step("device", "warn", str(e))
        else:
            step("device", "ok", {"unauthorized": "A device waits for your permission", "offline": "A device does not answer"}.get(found["state"], "No device connected"))
        return {"version": core.TOOL_VERSION, "adb": version, "adb_from": self.adb_from() if version else "", "connection": dict(self.connection), "device": device, "known": self.do_known(),
                "pictures": core.read_json(os.path.join(core.DATA_DIR, "device_pictures.json")), "home": self.ws.root, "windows": core.IS_WINDOWS}

    def adb_from(self):
        """Where the ADB comes from that Molt uses, for the first step of Setup. A PC often has it already, such as from Fedora's own package."""
        try:
            path = os.path.realpath(core.find_adb(self.ws.settings()))
        except core.ToolError:
            return ""
        own = os.path.realpath(self.ws.root)
        if path.startswith(own + os.sep):
            return "Molt installed ADB in its own folder."
        packaged = path.startswith("/usr/bin/") or path.startswith("/usr/lib")
        return "This PC already had ADB%s, so there is nothing to install. Molt uses *%s*." % (" from a package of your Linux" if packaged else "", path)

    def adb_version(self):
        rc, out, err = core.Adb(self.ws.settings()).run(["version"], use_serial=False, timeout=30)
        return adbtools.parse_version(out)

    # ---------------------------------------------------------------- device
    def context(self):
        got = core.new_context(self.ws)
        self.did = got[3]
        return got

    def info(self, did=None):
        return self.ws.settings()["devices"].get(did or self.did) or {}

    def do_known(self):
        """Every device that Molt has seen, for the device list."""
        rows = []
        for did, d in self.ws.settings()["devices"].items():
            rows.append({"id": did, "name": d.get("label") or did, "model": d.get("model", ""), "form": (d.get("setup") or {}).get("form", "phone"), "color": d.get("color", 0), "ready": bool(d.get("setup"))})
        return rows

    def do_device(self):
        """The facts of the connected device for its page."""
        settings, adb, dev, did = self.context()
        info = settings["devices"][did]
        if info.get("label") != dev.label:
            info["label"] = dev.label
            self.ws.save_settings(settings)
        text = adb.shell('df -k /data; echo "@@"; dumpsys battery; echo "@@"; dumpsys user | grep -i "started" | head -1')
        disk, battery = (text.split("@@") + ["", ""])[:2]
        space, power = core.parse_df(disk), core.parse_battery(battery)
        desired = core.read_json(os.path.join(self.ws.device_dir(did), "desired_state.json"), default={})
        history = core.read_json(os.path.join(self.ws.device_dir(did), "run_history.json"), default={}).get("runs") or []
        last = history[-1] if history else None
        built = desired.get("last_verified_build_identity")
        return {"id": did, "name": dev.label, "brand": planner.brand_of({"brand": dev.brand, "skin": dev.skin}), "model": dev.model, "rom": "" if dev.skin.startswith("unknown") else dev.skin, "android": dev.props.get("ro.build.version.release"), "sdk": dev.sdk,
                "build": dev.build, "form": dev.form, "locale": dev.props.get("persist.sys.locale") or dev.props.get("ro.product.locale") or "",
                "connection": "wifi" if adb.wireless else "usb", "storage": space and {"used": space["used_kb"], "total": space["total_kb"]}, "battery": power, "color": info.get("color", 0),
                "setup": info.get("setup"), "ready": (info.get("setup") or {}).get("version") == core.SETUP_VERSION, "limits": (info.get("setup") or {}).get("limits"),
                "last": last and {"at": last["finished_at"], "changes": sum(v for k, v in last["results"].items() if k in ("done", "fallback_done", "partial", "fallback_partial"))},
                "updated": bool(built and built != dev.build_identity)}

    def do_color(self, id, color):
        s = self.ws.settings()
        s["devices"][id]["color"] = int(color)
        self.ws.save_settings(s)
        return True

    def do_forget(self, id):
        """Removes a device from the list. Its runs and undo files stay on the disk."""
        s = self.ws.settings()
        s["devices"].pop(id, None)
        self.ws.save_settings(s)
        return self.do_known()

    # ---------------------------------------------------------------- setup
    def do_setup(self, brand="", sdk=0, locale="", rom=""):
        """The exact steps for this device, in its own menu language. Before a device answers, the user names the brand."""
        guide = core.read_json(SETUP_FILE)
        out = []
        for step in guide["steps"]:
            if step.get("brands") and brand not in step["brands"]:
                continue
            lines = (sys.platform.startswith("linux") and step["lines"].get("linux")) or step["lines"].get(brand) or step["lines"]["any"]
            out.append({k: step.get(k) for k in ("id", "title", "way", "check", "action", "link", "optional")} | {"lines": [self._words(x, locale) for x in lines]})
        return {"steps": out, "brands": guide["brands"], "works": guide["works"]["pc"], "after": [self._words(x, locale) for x in guide["after"]]}

    @staticmethod
    def _words(line, locale):
        """[[English|中文]] becomes the label that the device shows, with the other one behind it."""
        zh = locale.lower().startswith("zh")

        def swap(m):
            en, cn = m.group(1), m.group(2)
            return "*%s* (%s)" % ((cn, en) if zh else (en, cn)) if cn else "*%s*" % en
        return re.sub(r"\[\[([^|\]]+)\|?([^\]]*)\]\]", swap, line)

    def do_adb_latest(self):
        rel = adbtools.latest_stable()
        try:
            have = self.adb_version()
        except core.ToolError:
            have = ""
        return {"version": rel["version"], "size": rel["size"], "url": rel["url"], "license": adbtools.LICENSE_URL, "have": have}

    def do_adb_install(self):
        """Only after the user accepted the license in the window."""
        try:
            core.Adb(self.ws.settings()).run(["kill-server"], use_serial=False, timeout=30)
        except core.ToolError:
            pass
        self.run("adb-setup", "--accept-license")
        self.look()
        return {"version": self.adb_version(), "adb_from": self.adb_from()}

    def do_restart_adb(self):
        adb = core.Adb(self.ws.settings())
        adb.run(["kill-server"], use_serial=False, timeout=30)
        adb.run(["start-server"], use_serial=False, timeout=60)
        return self.look()

    def do_look(self):
        return self.look()

    def do_doctor(self):
        settings, adb, dev, did = self.context()
        verdict = owners.judge(core.read_owners(adb), settings["devices"][did].get("own_device_owner"))
        if verdict.blocked:
            return {"managed": [{"package": o.package, "company": owners.ORGANIZATION_APPS.get(o.package, ""), "yours": bool(o.package) and owners.may_confirm(o)} for o in verdict.blocked_owners], "unclear": bool(verdict.unclear)}
        text = self.run("doctor")
        device = self.do_device()
        return {"device": device, "help": core.limits_help(self.context()[2]) if device["limits"] == "refused" else [], "text": text}

    def do_owner(self, package):
        """The user says that this is their own device and that they installed the owner app themselves."""
        self.run("owners", "--confirm-own-device", package)
        return self.do_doctor()

    def do_pair(self, address, code):
        self.run("pair", address, code)
        return True

    def do_connect(self, address=""):
        self.run(*(["connect"] + ([address] if address else [])))
        self.look()
        return self.do_device()

    def do_disconnect(self):
        core.Adb(self.ws.settings()).run(["disconnect"], use_serial=False, timeout=30)
        return self.look()

    # ---------------------------------------------------------------- apps
    def run_dir(self):
        d = core.latest_run_dir(self.ws, self.did, status=("snapshot", "planned", "applied_dry"))
        if not d:
            raise Refused("Molt has not read this device yet. Press Check for bloat.")
        return d, core.read_json(os.path.join(d, "run.json"))

    def icon_dir(self):
        return os.path.join(self.ws.device_dir(self.did), "icons")

    def do_check(self, names=True):
        """Reads the device and returns the list of apps."""
        self.context()
        self.run("snapshot", "--profile", "A")
        if names:
            self.names()
        return self.do_apps()

    def names(self):
        """Names and icons from the device. Without them the catalog still names the system apps."""
        _s, adb, dev, did = self.context()
        core.EVENT("phase", name="names")
        locale = "en-US"
        got = onphone.read_apps(adb, locale, 96, lambda n, total=None: core.EVENT("phase", name="names", count=n), cache=self.icon_dir())
        if got["apps"]:
            core.write_json(os.path.join(self.ws.device_dir(did), "labels.json"), {a["package"]: {k: a.get(k) for k in ("label", "local", "version", "icon", "launcher", "installer")} for a in got["apps"]})
        else:
            core.LOG.write("W", "molt", "Names and icons were not read: " + str(got["reason"]))
        return got

    def do_apps(self):
        """The list of the last snapshot, with everything a row shows."""
        if not self.did:
            self.context()
        d, run = self.run_dir()
        found, summary, catalog = core.find_candidates(self.ws, d, run)
        labels = core.read_json(os.path.join(self.ws.device_dir(self.did), "labels.json"), default={})
        folder, summary_brand = self.icon_dir(), planner.brand_of(summary)

        def look(pkg):
            """Asks adb which devices are there and sends the event "connection" when that changed."""
            x = labels.get(pkg) or {}
            icon = x.get("icon") and os.path.join(folder, x["icon"])
            return x, icon if icon and os.path.isfile(icon) else ""
        rows = []
        for i in found["items"]:
            x, icon = look(i["package"])
            known = catalog.find(i["package"])
            rows.append({"id": i["id"], "package": i["package"], "name": i["name"] if known else x.get("label") or i["name"], "local": (known or {}).get("zh") or x.get("local") or "", "icon": icon, "group": i["group"],
                         "own": i["own"], "does": i["does"] if i["does"] != "You installed this app." or not x.get("version") else "You installed this app. Version %s." % x["version"], "lose": i["lose"], "level": i["level"],
                         "action": i["action"], "options": i["options"], "careful": i["careful"], "needs": i["needs"], "refuse": i["refuse"], "evidence": planner.EVIDENCE[i["evidence"]], "source": i["source"], "note": i.get("note", ""),
                         "state": "on"})
        for u in found["unknown"]:
            x, icon = look(u["package"])
            rows.append({"id": u["id"], "package": u["package"], "name": x.get("label") or u["name"], "local": x.get("local") or "", "icon": icon, "group": "U", "own": False, "does": u["does"] or "No description.", "lose": u["lose"] or "Not known.",
                         "level": 0, "action": "bg_restrict", "options": [] if u["lock"] else ["bg_restrict", "disable"], "careful": u["careful"], "lift": u["lift"], "needs": u["lock"] and "Locked: %s." % u["lock"], "refuse": "", "evidence": "", "source": u["source"], "note": "",
                         "state": "limited" if u["now"] else "on"})
        for a in found["applied"]:
            x, icon = look(a["package"])
            known = catalog.find(a["package"])
            rows.append({"id": "", "package": a["package"], "name": a["name"], "local": (known or {}).get("zh", ""), "icon": icon, "group": "done", "own": False, "does": (known or {}).get("does", ""), "lose": (known or {}).get("lose", ""), "level": 0,
                         "action": "", "options": [], "careful": "", "needs": "", "refuse": "", "evidence": "", "source": "", "note": "", "state": a["word"], "by": a["by"]})
        rom = planner.rom_of(summary_brand, int(summary.get("sdk") or 0))
        for r in rows:
            r["page"] = rom.get("pages", {}).get(r["package"], {}).get("text", "")
            other = None if r["own"] else replacement(r["package"])
            r["free"], r["free_id"] = (other["name"], other["id"]) if other else ("", "")
        names = {}
        for r in rows:
            names.setdefault(r["name"], []).append(r)
        for twins in names.values():  # two apps with one name: the row shows the package too
            for r in twins:
                r["twin"] = len(twins) > 1
        locked = []
        for p in found["protected"]:
            x, icon = look(p["package"])
            locked.append({"package": p["package"], "name": p["name"] if catalog.core.get(p["package"].lower()) else x.get("label") or p["name"], "icon": icon, "does": p["does"], "why": p["why"], "lift": p["lift"]})
        return {"run": run["run_id"], "at": run["created_at"], "apps": rows, "locked": locked, "titles": planner.TITLES, "settings": [{"id": s[0], "name": s[3], "does": s[5], "lose": s[6]} for s in found["settings"]],
                "prompt": planner.research_prompt(found, summary), "limits": self.info().get("setup", {}).get("limits"), "levels": list(planner.LEVELS)}

    def do_answer(self, text):
        """The answer of an LLM to the research prompt. It describes apps and never selects one."""
        path = os.path.join(self.ws.root, "answer.txt")
        core.write_text(path, text)
        try:
            said = self.run("unknown", "--add-answer", path)
        finally:
            os.remove(path)
        return {"text": said, "apps": self.do_apps()}

    def do_lift(self, package, on=True):
        """Allows an app that a rule or a name locks. It then stands under the unknown apps with a warning, and nothing is selected."""
        listed = self.do_apps()
        rows = {x["package"]: x for x in listed["locked"] + listed["apps"]}
        if on and not (rows.get(package) or {}).get("lift"):
            raise Refused("This lock has a checked reason, so it stays.")
        core.lift(self.ws, package, on)
        return self.do_apps()

    def do_open_page(self, package):
        """Opens the settings page of an app that the ROM protects, on the device. Only the pages that data/roms.json names."""
        _s, adb, dev, _did = self.context()
        page = planner.rom_of(planner.brand_of({"brand": dev.brand, "skin": dev.skin}), dev.sdk).get("pages", {}).get(package)
        if not page:
            raise Refused("Molt knows no settings page for this app.")
        said = adb.shell("am start -n '%s'" % page["activity"])
        if re.search(r"error|exception|does not exist", said, re.I):
            raise Refused("The device did not open the page. Open the settings of the device and search for the name of the app.")
        return page["text"]

    def do_keep(self, package):
        self.run("set-keep", "--package", package)
        return self.do_apps()

    # ---------------------------------------------------------------- run
    def do_review(self, choices, settings=(), optimize=False):
        """choices is {id or package: action}. Saves the plan and returns what it will do. Nothing changes."""
        if not choices and not settings and not optimize:
            raise Refused("Nothing is selected.")
        d, run = self.run_dir()
        found, summary, _catalog = core.find_candidates(self.ws, d, run)
        items = {k: i for i in found["items"] for k in (i["id"], i["package"])}
        unknown = {k: u for u in found["unknown"] for k in (u["id"], u["package"])}
        actions = {k: v for k, v in choices.items() if k in items}
        chosen, _policy, unk = planner.choose(found, "none", None, tuple(settings) + (("O1",) if optimize else ()), (), [k for k, v in choices.items() if k in unknown and v == "bg_restrict"],
                                              [k for k, v in choices.items() if k in unknown and v == "disable"], actions)
        missing = [k for k in choices if k not in items and k not in unknown]
        if missing:
            raise Refused("The list changed. Read the device again. Not found: %s." % ", ".join(missing[:3]))
        plan = planner.build_plan(found, chosen, summary, core.PLAN_SCHEMA, "strongest", "window", unk)
        path = os.path.join(d, "suggested_plan.json")
        core.write_json(path, plan)
        self.run("save-plan", "--file", path, "--run", run["run_id"])
        self.run("apply", "--run", run["run_id"])
        dry = core.read_json(os.path.join(d, "dry_run.json"))
        return {"run": run["run_id"], "items": [{"package": r["package"], "status": r["status"], "forecast": r.get("forecast", ""), "note": "; ".join(r["notes"])[:200]} for r in dry["results"]], "total": len(plan["items"]) + len(plan["settings"])}

    def do_apply(self, run, restart=True):
        """Changes the device, restarts it once and checks the result."""
        self.run("apply", "--execute", "--run", run)
        if not restart:
            return {"applied": True}
        return self.do_finish(run)

    def do_finish(self, run):
        self.run("finish", "--run", run, "--skip-wait")
        d = os.path.join(self.ws.runs_dir(self.did), run)
        got = core.read_json(os.path.join(d, "results.json"))
        rows = [{"package": r["package"], "name": r["name"], "status": r["status"], "final": r["final_action"], "asked": r["requested_action"], "notes": r["notes"][:3]} for r in got["items"]]
        good = ("done", "already", "fallback_done")
        was = {"suspend": "suspended", "bg_restrict": "limited", "disable": "turned off", "mute": "silenced"}
        want = {"uninstall": "uninstall it", "disable": "turn it off", "suspend": "suspend it"}
        # What the ROM refused and what Molt did in its place. A user who chose "Turn off" and sees a grey icon must find the reason here.
        other = [{"name": r["name"], "text": "Molt %s it, because the device refuses to %s." % (was[r["final"]], want[r["asked"]])} for r in rows
                 if r["status"] in ("fallback_done", "fallback_partial") and r["final"] in was and r["asked"] in want]
        return {"other": other, "run": run, "items": rows, "good": sum(r["status"] in good for r in rows) + sum(s["status"] in ("done", "already") for s in got["settings"]), "bad": [r for r in rows if r["status"] not in good and r["status"] != "kept"],
                "report": os.path.join(d, "report.md"), "folder": d, "checks": list(core.HAND_CHECKS)}

    # ---------------------------------------------------------------- repair
    def do_repair_check(self):
        """What an update brought back, and which apps are new since the last run."""
        settings, adb, dev, did = self.context()
        desired = core.read_json(os.path.join(self.ws.device_dir(did), "desired_state.json"), default={})
        if not desired:
            return {"never": True, "items": [], "new": [], "change": "none"}
        core.require_setup(settings, did)
        drift = core.compute_drift(self.ws, did, adb, dev, desired)
        catalog = core.load_catalog(self.ws)
        labels = core.read_json(os.path.join(self.ws.device_dir(did), "labels.json"), default={})

        def name(pkg):
            e = catalog.find(pkg) or catalog.core.get(pkg.lower())
            return e["name"] if e else (labels.get(pkg) or {}).get("label") or planner.short_name(pkg)
        return {"never": False, "change": drift["os_change"], "before": drift["build_before"], "now": drift["build_now"], "kept": drift["compliant_count"],
                "items": [{"package": r["package"], "name": (desired["packages"].get(r["package"]) or {}).get("name") or name(r["package"]), "action": r["desired_action"], "detail": r["detail"]} for r in drift["regressed"]]
                + [{"package": s["key"], "name": next((x[3] for x in planner.SETTINGS if x[2] == s["key"]), s["key"]), "action": "setting", "detail": "changed back"} for s in drift["settings_drift"]],
                "new": [{"package": p, "name": name(p)} for p in drift["new_since_last_run"]], "gone": [r["package"] for r in drift["removed_by_ota"]]}

    def do_repair(self):
        self.run("reconcile", "--execute", "--force-after-major")
        d = core.latest_run_dir(self.ws, self.did, status=("applied",))
        return self.do_finish(os.path.basename(d)) if d else {"items": [], "good": 0, "bad": []}

    # ---------------------------------------------------------------- undo
    def do_history(self):
        """Every change that Molt recorded and that still has an undo line, newest run first."""
        if not self.did:
            self.context()
        runs, rd = [], self.ws.runs_dir(self.did)
        state = core.read_json(os.path.join(self.ws.device_dir(self.did), "desired_state.json"), default={})
        active = set(state.get("packages") or {}) | set(state.get("settings") or {})
        seen = set()
        for n in sorted(os.listdir(rd), reverse=True) if os.path.isdir(rd) else []:
            entries = core.read_json(os.path.join(rd, n, "rollback.json"), default={}).get("entries", [])
            results = {r["package"]: r for r in core.read_json(os.path.join(rd, n, "results.json"), default={}).get("items", [])}
            rows = []
            for e in reversed(entries):
                p = e["package"]
                if p in seen or p not in active or core.run_was_rolled_back(self.ws, self.did, n):
                    continue
                seen.add(p)
                r = results.get(p) or {}
                word = present.WORDS.get(r.get("final_action")) or "Changed"
                rows.append({"package": p, "name": r.get("name") or next((x[3] for x in planner.SETTINGS if x[2] == p), planner.short_name(p)), "state": word, "back": bool(e["lines"])})
            if rows:
                runs.append({"run": n, "at": core.read_json(os.path.join(rd, n, "run.json"), default={}).get("applied_at") or n, "items": rows})
        labels = core.read_json(os.path.join(self.ws.device_dir(self.did), "labels.json"), default={})
        for r in runs:
            for i in r["items"]:
                x = labels.get(i["package"]) or {}
                icon = x.get("icon") and os.path.join(self.icon_dir(), x["icon"])
                i["icon"] = icon if icon and os.path.isfile(icon) else ""
        return runs

    def do_undo(self, packages):
        """Undo single apps or settings. A failure of one does not stop the others."""
        done, failed = [], []
        for p in packages:
            setting = any(x[2] == p for x in planner.SETTINGS)
            try:
                self.run("restore", "--setting" if setting else "--package", p)
                done.append(p)
            except ERRORS as e:
                failed.append({"package": p, "why": str(e)})
            core.EVENT("item", index=len(done) + len(failed), package=p, status="done" if p in done else "failed", final="", note="")
        return {"done": done, "failed": failed, "history": self.do_history()}

    # ---------------------------------------------------------------- tweaks, keyboards, official apps
    def journal(self):
        return os.path.join(self.ws.device_dir(self.did), "tweaks.jsonl")

    def do_tweaks(self):
        _s, adb, dev, did = self.context()
        rows = tweaks.available(tweaks.load(), planner.brand_of({"brand": dev.brand, "skin": dev.skin}), dev.sdk)
        values = tweaks.read(adb, [r for r in rows if r["fits"] is True and not r.get("needs")])
        changed = {h["id"] for h in tweaks.history(self.journal()) if not h.get("undone")}
        return [dict(r, now=values.get(r["id"]), mine=r["id"] in changed) for r in rows]

    def do_tweak(self, id, value):
        settings, adb, _dev, did = self.context()
        core.require_setup(settings, did)
        entry = next((t for t in tweaks.load()["tweaks"] if t["id"] == id), None)
        if not entry:
            raise Refused("This tweak does not exist.")
        got = tweaks.apply(adb, entry, value, self.journal())
        return dict(got, now=tweaks.read(adb, [entry]).get(id))

    def do_tweak_set(self, id):
        """Sets several tweaks at once. What the ROM refuses is named, and everything can be undone."""
        settings, adb, dev, did = self.context()
        core.require_setup(settings, did)
        data = tweaks.load()
        wanted = next(s for s in data["sets"] if s["id"] == id)["tweaks"]
        rows = [t for t in tweaks.available(data, planner.brand_of({"brand": dev.brand, "skin": dev.skin}), dev.sdk) if t["id"] in wanted and t["fits"] is True]
        got = {t["name"]: tweaks.apply(adb, t, wanted[t["id"]], self.journal())["status"] for t in rows}
        return {"done": [n for n, s in got.items() if s in ("done", "already")], "failed": [n for n, s in got.items() if s not in ("done", "already")], "tweaks": self.do_tweaks()}

    def do_tweak_sets(self):
        return tweaks.load()["sets"]

    def do_tweak_undo(self, id=None):
        _s, adb, _dev, _did = self.context()
        return dict(tweaks.undo(adb, id, self.journal()), tweaks=self.do_tweaks())

    def do_keyboards(self):
        settings, adb, dev, did = self.context()
        state = keyboards.read(adb.shell, core.keyboard_table())
        proof = core.valid_proof(settings["devices"][did], dev.build)
        step, text = keyboards.next_step(state, proof)
        return dict(state, step=step, text=text, proof=proof, wireless=adb.wireless)

    def do_keyboard_use(self, package):
        self.run("keyboard", "--use", package)
        return self.do_keyboards()

    def do_keyboard_test(self):
        said = self.run("keyboard", "--test")
        return dict(self.do_keyboards(), said=said)

    def about(self):
        """Brand, Android version and processor of the device, for the apps that fit."""
        _s, adb, dev, _did = self.context()
        return {"brand": planner.brand_of({"brand": dev.brand, "skin": dev.skin}), "sdk": dev.sdk, "abi": adb.getprop("ro.product.cpu.abi")}

    def installed(self, packages):
        """{package: version} of those that are installed for the main user."""
        _s, adb, _dev, _did = self.context()
        there = set(core.parse_pm_list(adb.shell("pm list packages --user 0")))
        found = adb.each([p for p in packages if p in there], ["dumpsys package $p | grep -m1 versionName"])
        return {p: (re.search(r"versionName=(\S+)", t) or [None, "?"])[1] for p, t in found.items()}

    def do_official(self):
        """The apps of other developers and the free replacements, with the version that is installed."""
        me, rows = self.about(), []
        apps = [(e, "official") for e in official.load()["apps"]] + [(e, "free") for e in official.free()]
        have = self.installed([e["package"] for e, _k in apps])
        for e, kind in apps:
            if not e.get("min_sdk", 0) <= me["sdk"] <= e.get("max_sdk", 999):
                continue
            rows.append({k: e.get(k) for k in ("id", "name", "does", "project", "needs", "license", "package", "starts")} | {"kind": kind, "fits": me["brand"] in e["brands"] or "any" in e["brands"], "installed": have.get(e["package"], ""), "size": e["seen"].get("size", 0)})
        return rows

    def do_official_get(self, id):
        """Downloads an app inside Molt and checks its certificate. Nothing is installed yet."""
        entry = official.find(id)
        if not entry:
            raise Refused("Molt does not know this app.")
        release = official.latest(entry, abi=self.about()["abi"] if entry.get("code_ends") else "")
        folder = os.path.join(self.ws.root, "downloads")
        apk = official.download(release, folder, progress=lambda now, whole: self.emit("download", {"id": id, "now": now, "whole": whole}))
        known = self.ws.settings().get("official_certificates", {}).get(id, "")
        return {"release": release, "apk": apk, "check": official.verify(entry, apk, known)}

    def installer(self):
        """What official.install talks to. The Android app has a second way without ADB."""
        return self.context()[1]

    def do_official_install(self, id, apk, accept=""):
        """accept is the fingerprint that the user saw and accepted. It is asked once per app and kept."""
        entry = official.find(id)
        if not entry or os.path.dirname(os.path.abspath(apk)) != os.path.abspath(os.path.join(self.ws.root, "downloads")):
            raise Refused("Molt installs only what it downloaded and checked itself.")
        settings = self.ws.settings()
        kept = settings.setdefault("official_certificates", {})
        check = official.verify(entry, apk, kept.get(id, "") or accept)
        if check["confirm"]:
            raise Refused("Compare the signature first.")
        got = official.install(self.installer(), apk)
        os.remove(apk)
        kept[id] = check["certificate"]
        self.ws.save_settings(settings)
        return got

    def do_official_start(self, id):
        """Starts Shizuku, which ends with every restart of the device."""
        self.run("shizuku-start")
        return True

    def do_option(self, key, value=None):
        """A setting of the engine that the window may read and change."""
        if key not in ("android17_uninstall", "auto_sync"):
            raise Refused("This setting does not exist.")
        settings = self.ws.settings()
        if value is not None:
            settings[key] = bool(value)
            self.ws.save_settings(settings)
        return bool(settings.get(key))

    # ---------------------------------------------------------------- state file, log, folders
    def do_share(self, path="", own=True):
        """Data of all devices, apps, refusals and answers in one ZIP file for an LLM or a developer (see knowledge.py)."""
        path = path or os.path.join(self.ws.root, "Molt export.zip")
        return dict(knowledge.export(self.ws, path, own), path=path)

    def do_import_data(self, path):
        """Takes over an export or a device test of any other installation. It changes no device."""
        return knowledge.import_zip(self.ws, path)

    def do_imported(self):
        return knowledge.imported(self.ws)

    def do_sync(self):
        """Called by the window when a device is connected. A device without the Android app costs one short question."""
        if not self.ws.settings().get("auto_sync"):
            return {"state": "off"}
        _s, adb, _dev, did = self.context()
        return sync.run(self.ws, adb, did)

    def do_synced(self):
        return sync.last(self.ws)

    # ---------------------------------------------------------------- device test
    def _tell(self):
        return {"say": lambda text: self.emit("test", {"text": text.strip()}), "step": lambda name, state, note="": self.emit("test", {"name": name, "state": state, "note": note})}

    def _tested(self, p):
        if not p.did:
            raise core.ToolError(p.data["steps"][-1]["note"] or "The device did not answer.")
        r = p.data.get("restart") or {}
        return {"id": p.id, "device_id": p.did, "file": probe.file_name(p.data), "failed": [s["name"] for s in p.data["steps"] if not s["ok"]], "managed": p.data.get("managed", False), "open": bool(r.get("open"))}

    def do_test(self, changes=True, restart=True):
        """The device test (probe.py). Its progress arrives as the event "test"."""
        return self._tested(probe.test(self, changes=changes, restart=restart, **self._tell()))

    def do_test_finish(self, id):
        return self._tested(probe.finish_test(self, id, **self._tell()))

    def do_test_save(self, path, id, device_id):
        """One device and one test in one ZIP file."""
        return dict(probe.save(self.ws, device_id, id, path), path=path)

    def do_help(self):
        """The manual, and the chapter that belongs to each page."""
        return helptext.load("phone" if core.TRANSPORT else "pc")

    def do_adb_path(self, on=None):
        """Reads or changes whether "adb" works in every terminal of this user. Molt itself never needs it."""
        folder = os.path.dirname(os.path.realpath(core.find_adb(self.ws.settings())))
        if on is not None:
            (adbtools.add_to_path if on else adbtools.remove_from_path)(folder)
        return adbtools.path_state(folder)

    def do_phone_app(self, path="", install=False):
        """Molt for Android. A signed release holds the APK, a test build asks the user for the file.

        Without "install" it only says what is there. The certificate of the first APK is kept, and another one is refused."""
        settings, adb, _dev, _did = self.context()
        shipped = os.path.join(core.DATA_DIR, "android", "Molt-android.apk")
        # The package for Fedora is built before the app is signed, so there the file of the release page can lie in Downloads.
        places = [shipped, os.path.join(self.ws.root, "Molt-android.apk"), os.path.join(os.path.expanduser("~"), "Downloads", "Molt-android.apk")]
        found = next((p for p in places if os.path.isfile(p)), "")
        apk = path or found
        entry = {"id": "molt", "name": "Molt", "package": core.PHONE_APP}
        if install:
            if not apk:
                raise Refused("This build does not contain the Android app. Choose the file Molt-android.apk.")
            kept = settings.setdefault("official_certificates", {})
            known = kept.get("molt", "") if os.path.abspath(apk) != os.path.abspath(shipped) else ""
            check = official.verify(entry, apk, known)
            official.install(adb, apk)
            kept["molt"] = check["certificate"]
            self.ws.save_settings(settings)
        have = re.search(r"versionName=(\S+)", adb.shell("dumpsys package " + core.PHONE_APP))
        return {"shipped": bool(found), "installed": have.group(1) if have else ""}

    def do_export(self, path):
        """The approved state of this device, to set up another one in the same way."""
        if not self.did:
            self.context()
        d = core.read_json(os.path.join(self.ws.device_dir(self.did), "desired_state.json"), default={})
        if not d.get("packages"):
            raise Refused("Molt has not changed an app on this device yet, so there is nothing to export.")
        core.write_json(path, {"schema": "molt-choice/1", "label": d.get("label"), "skin": d.get("skin"), "sdk": d.get("sdk"), "at": core.now_iso(),
                               "apps": {p: x["desired_action"] for p, x in d["packages"].items() if x.get("desired_action") not in (None, "keep", "none")}, "settings": sorted(d.get("settings") or {})})
        return path

    def do_import(self, path):
        """Selects on this device what an exported file names, as far as it exists and is allowed here. Nothing changes."""
        data = core.read_json(path)
        if not isinstance(data, dict) or data.get("schema") != "molt-choice/1" or not isinstance(data.get("apps"), dict):
            raise Refused("This is not a file that Molt exported.")
        listed = self.do_apps()
        rows = {a["package"]: a for a in listed["apps"]}
        take, skip = {}, []
        for p, action in data["apps"].items():
            a = rows.get(p)
            if a and action in a["options"] and not a["needs"]:
                take[p] = action
            elif a is None or a["group"] != "done":
                skip.append(p)
        return {"from": data.get("label"), "choices": take, "skipped": skip, "done": sum(1 for p in data["apps"] if (rows.get(p) or {}).get("group") == "done")}

    def do_logcat(self, on, package=""):
        """Shows the log of the device live. The lines go out in blocks, because hundreds of events per second would stop the window."""
        self.stop_logcat()
        if not on:
            return False
        _s, adb, _dev, _did = self.context()
        p = adb.open("logcat -v threadtime -T 200 2>&1")
        self.logcat = p

        def pump():
            block, sent = [], time.monotonic()
            for raw in p.stdout:
                block.append(core.LOG.mask(raw.decode("utf-8", "replace").rstrip()))
                if len(block) >= 200 or time.monotonic() - sent > 0.2:
                    self.emit("log", {"source": "logcat", "line": "\n".join(block)})
                    block, sent = [], time.monotonic()
            if block:
                self.emit("log", {"source": "logcat", "line": "\n".join(block)})
        threading.Thread(target=pump, daemon=True).start()
        return True

    def stop_logcat(self):
        if self.logcat and self.logcat.poll() is None:
            self.logcat.kill()
        self.logcat = None

    def do_cleanup(self):
        """Removes the helper from the device and downloaded files from the PC."""
        _s, adb, _dev, _did = self.context()
        onphone.clean(adb)
        shutil.rmtree(os.path.join(self.ws.root, "downloads"), ignore_errors=True)
        return True


def main():
    """The engine over standard input and output, one JSON object per line. For tests and other front ends."""
    import sys
    lock = threading.Lock()

    def emit(kind, data):
        with lock:
            sys.stdout.write(json.dumps({"event": kind, **data}, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    e = Engine(emit)
    e.start()
    for line in sys.stdin:
        if line.strip():
            d = json.loads(line)
            e.call(d.pop("call"), d.pop("id", 0), **d)
    e.stop()


if __name__ == "__main__":
    main()
