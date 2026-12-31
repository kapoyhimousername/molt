"""Molt on the phone: the same engine as on the PC. It talks to the ADB service of its own device through the app."""
import base64
import json
import os
import re
import shlex

from molt import core, engine, knowledge

NAME = "this-device-itself"  # stands for the only device. It is no serial number.


READS = re.compile(r"(dumpsys|getprop|pm (list|path)|settings (get|list)|cmd (appops get|overlay list|role get|package list|uimode night$|window density$)|am get-|dpm list|cat /|service list|ime list|logcat -d|df |id$|getenforce"
                   r"|for p in|echo |done$)")


def only_reads(command):
    """Reading twice is harmless. Changing twice is not."""
    parts = [re.sub(r"^do ", "", x.strip()) for x in command.replace("2>&1", "").split(";")]
    return not re.search(r"[>&|]", "".join(parts)) and all(READS.match(x) for x in parts if x)


class Running:
    """A shell command that keeps running, with the parts of subprocess.Popen that Molt uses."""

    def __init__(self, stream):
        self.stream = stream
        self.stdout, self.stderr = Lines(stream, 1), Lines(stream, 2)

    def poll(self):
        code = self.stream.code()
        return None if code < 0 and not self.stream.over() else max(code, 0)

    def kill(self):
        self.stream.close()

    def wait(self, timeout=None):
        return self.poll()


class Lines:
    """The lines of a running command, one by one, like the pipe of a process."""
    def __init__(self, stream, number):
        self.stream, self.number = stream, number

    def __iter__(self):
        while True:
            line = self.stream.line(self.number)
            if line is None:
                return
            yield bytes(line) + b"\n"

    def close(self):
        pass


class Phone:
    """Answers what Molt asks the adb program on a PC."""

    def __init__(self, host):
        self.host = host

    def run(self, args, timeout):
        """Translates the arguments of adb. Commands about the connection have nothing to do here."""
        what = args[0]
        if what == "devices":
            return 0, b"List of devices attached\n" + (NAME.encode() + b"\tdevice\n" if self.host.connected() else b""), b""
        if what in ("start-server", "kill-server", "disconnect", "connect", "mdns", "get-state", "version"):
            return 0, b"", b""
        if not self.host.connected() and not self.host.reconnect():
            return 1, b"", b"error: no devices/emulators found"
        if what == "wait-for-device":
            return 0, b"", b""
        if what == "reboot":
            return self.shell("reboot", timeout)
        if what == "push":
            return self.push(args[1], args[2])
        if what == "install":
            return self.install(args[-1])
        return self.shell(args[1], timeout)

    def shell(self, command, timeout):
        """One command. When the connection broke, only a command that reads is sent again."""
        r = self.host.exec(command, int(timeout * 1000))
        if r.getCode() == -1:
            core.LOG.write("W", "molt", "The connection broke: " + bytes(r.getErr()).decode("utf-8", "replace"))
            if only_reads(command) and self.host.reconnect():
                r = self.host.exec(command, int(timeout * 1000))
        if r.getCode() == -2:
            raise core.subprocess.TimeoutExpired(command, timeout)
        if r.getCode() == -1:
            return 1, b"", b"error: closed"
        return r.getCode(), bytes(r.getOut()), bytes(r.getErr())

    def push(self, source, target):
        """Writes a file through the shell in pieces, because this connection has no file service."""
        with open(source, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        part, size, sign = shlex.quote(target + ".part"), 48000, ">"
        for i in range(0, max(1, len(data)), size):
            code, out, err = self.shell("echo %s | base64 -d %s %s" % (data[i:i + size], sign, part), 60)
            if code:
                return code, out, err
            sign = ">>"
        return self.shell("mv %s %s" % (part, shlex.quote(target)), 60)

    def install(self, apk):
        """Over ADB without a question. When the ROM refuses that, Android's own installer asks the user."""
        shared = self.host.share(apk)  # a folder that the shell can read
        try:
            got = self.shell("cat %s | pm install -r --user 0 -S %d" % (shlex.quote(shared), os.path.getsize(shared)), 600)
        finally:
            os.remove(shared)
        if re.search(rb"USER_RESTRICTED|INSTALL_FAILED_ABORTED|SecurityException|VERIFICATION_FAILURE", got[1] + got[2]):
            return Android(self.host).run(["install", apk], 600)
        return got

    def open(self, command):
        return Running(self.host.open(command))


class Android:
    """The way without ADB: Android's own installer, which asks the user once. It has the two functions that official.install needs."""

    def __init__(self, host):
        self.host = host

    def run(self, args, timeout=600):
        said = self.host.install(args[-1], int(timeout * 1000))
        return (0 if said == "Success" else 1), said, ""

    def shell(self, command, timeout=60):
        return "package:installed" if self.host.versionOf(command.split()[-1]) else ""


class PhoneEngine(engine.Engine):
    """What differs from the PC: no ADB to install, and a restart ends the app itself."""

    def do_boot(self):
        """The start on the phone: program files, then Wireless debugging, then a run that the restart interrupted."""
        def step(name, state, text):
            self.emit("boot", {"name": name, "state": state, "text": text})
        step("files", "run", "Checking the program files")
        core.load_rules(self.ws)
        core.load_catalog(self.ws)
        step("files", "ok", "Program files are complete")
        step("device", "run", "Connecting to Wireless debugging")
        device, state = None, "none"
        if self.host.connected() or self.host.reconnect():
            state = "usb"
            try:
                device = self.do_device()
                step("device", "ok", device["name"])
            except engine.ERRORS as e:
                step("device", "warn", str(e))
        else:
            step("device", "ok", "Not connected yet")
        self.connection = {"state": state, "serials": int(state == "usb")}
        return {"version": core.TOOL_VERSION, "connection": dict(self.connection), "device": device, "pictures": core.read_json(os.path.join(core.DATA_DIR, "device_pictures.json")), "unfinished": self.unfinished(), "known": any(d["ready"] for d in self.do_known())}

    def unfinished(self):
        """The run whose restart ended the app. "restarted" is False while the device still has to restart."""
        for did in self.ws.settings()["devices"]:
            folder = core.latest_run_dir(self.ws, did, status=("finishing", "applied", "finished"))
            state = core.read_json(os.path.join(folder, "run.json")) if folder else {}
            if state.get("status") in ("finishing", "applied") and state.get("boot_before"):
                return {"run": os.path.basename(folder), "restarted": state["boot_before"] != boot_id()}
            for name, test in reversed(knowledge.tests(self.ws, did).items()):
                r = test.get("restart") or {}
                if r.get("open") and not test.get("finished"):
                    return {"test": name, "restarted": r.get("boot_before") != boot_id()}
        return None

    def do_device(self):
        d = super().do_device()
        d["connection"] = "phone"
        return d

    def do_check(self, names=False):
        """Android itself gives the app the names. The icons are drawn by the app."""
        _s, _adb, _dev, did = self.context()
        self.run("snapshot", "--profile", "A")
        core.EVENT("phase", name="names")
        core.write_json(os.path.join(self.ws.device_dir(did), "labels.json"), json.loads(self.host.labels()))
        return self.do_apps()

    # Apps by other developers work without Wireless debugging too, so these three do not ask ADB.
    def about(self):
        got = json.loads(self.host.about())
        return dict(got, brand=engine.planner.brand_of({"brand": got["brand"]}))

    def installed(self, packages):
        found = {p: self.host.versionOf(p) for p in packages}
        return {p: v for p, v in found.items() if v}

    def installer(self):
        return self.context()[1] if self.host.connected() else Android(self.host)

    def do_doctor(self):
        got = super().do_doctor()
        if got.get("device", {}).get("ready"):
            # So that the app can turn Wireless debugging on by itself after a restart.
            core.TRANSPORT.run(["shell", "pm grant com.vinceretutal.molt android.permission.WRITE_SECURE_SETTINGS"], 30)
        return got

    def do_setup(self, brand="", sdk=0, locale="", rom=""):
        """The steps for a device without a PC, in the order in which they are possible."""
        got = super().do_setup(brand, sdk, locale, rom)
        guide = core.read_json(engine.SETUP_FILE)
        phone = {s["id"]: s for s in guide["phone"]}
        steps = [s for s in got["steps"] if s["id"] in ("unlock", "limits")]
        for s in phone.values():
            steps.append({"id": s["id"], "title": s["title"], "check": s["check"], "action": s.get("action"), "link": None, "optional": s.get("optional"), "way": None, "lines": [self._words(x, locale) for x in s["lines"]]})
        order = ["unlock", "wireless", "pair", "limits", "read"]
        got["steps"] = sorted(steps, key=lambda s: order.index(s["id"]))
        got["works"] = guide["works"]["phone"]  # the app needs a newer Android than a PC with Molt does
        return got

    def do_apply(self, run, restart=True):
        """The restart ends the app, so the check follows when the app is opened again (see "unfinished")."""
        self.run("apply", "--execute", "--run", run)
        return self.applied(run)

    def applied(self, run):
        path = os.path.join(self.ws.runs_dir(self.did), run, "run.json")
        state = core.read_json(path)
        state["boot_before"] = boot_id()
        core.write_json(path, state)
        return {"run": run, "restarted": False}

    def do_repair(self):
        self.run("reconcile", "--execute", "--force-after-major")
        folder = core.latest_run_dir(self.ws, self.did, status=("applied",))
        return self.applied(os.path.basename(folder)) if folder else {"run": "", "restarted": True}

    def do_restart(self):
        self.context()[1].restart()
        return True

    def do_finish(self, run):
        path = os.path.join(self.ws.runs_dir(self.did or self.context()[3]), run, "run.json")
        state = core.read_json(path)
        if state.get("status") == "applied":
            state["status"] = "finishing"  # the restart is over, so Molt must not start another one
            core.write_json(path, state)
        return super().do_finish(run)


def boot_id():
    with open("/proc/sys/kernel/random/boot_id") as f:
        return f.read().strip()


started = {}


def start(host, folder):
    """Called once by the app. host is the Kotlin object with connected, reconnect, exec, open, share and emit."""
    if started:
        return
    core.TRANSPORT = Phone(host)
    e = PhoneEngine(lambda kind, data: host.emit(kind, json.dumps(data, ensure_ascii=False)), root=folder, watch=False)
    e.host = host
    started["engine"] = e
    e.start()


# ---------------------------------------------------------------- what SyncProvider.kt offers to a PC (see sync.py)
def sync_state(asker):
    ws = started["engine"].ws
    yours = next((x["at"] for x in knowledge.imported(ws) if x["origin"] == asker), "")
    return json.dumps({"origin": knowledge.origin(ws), "mark": knowledge.fingerprint(ws, asker), "version": core.TOOL_VERSION, "yours": yours})


def sync_export(asker, path):
    knowledge.export(started["engine"].ws, path, leave_out=(asker,))


def sync_import(path):
    got = knowledge.import_zip(started["engine"].ws, path, direct=True)
    started["engine"].emit("imported", got)


def call(name, number, text):
    started["engine"].call(name, number, **json.loads(text))


def busy():
    return started["engine"].busy
