"""Tries the Android app on an emulator the way a user does: pairing with the notification, a run with a restart, and undo.

    python tools/android_test.py APK FOLDER_FOR_PICTURES [SIGNED_RELEASE_APK]

With MOLT_TEST=short it leaves out the run with undo, the manual, the window sizes and the extras.
"""
import json
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

APK, OUT = sys.argv[1], Path(sys.argv[2])
APP = "com.vinceretutal.molt"
OUT.mkdir(parents=True, exist_ok=True)
steps = []


class Stopped(Exception):
    """A step failed that the next ones of its part need."""


def adb(*args, timeout=120):
    p = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
    return p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def sh(command, timeout=120):
    return adb("shell", command, timeout=timeout)


def shot(name):
    data = subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout
    (OUT / ("%02d-%s.png" % (len(list(OUT.glob("*.png"))), name))).write_bytes(data)


def nodes():
    for _ in range(5):
        text = adb("exec-out", "uiautomator dump --compressed /dev/tty 2>/dev/null")
        m = re.search(r"<\?xml.*</hierarchy>", text, re.S)
        if m:
            out = []
            for n in ET.fromstring(m.group(0)).iter("node"):
                x1, y1, x2, y2 = map(int, re.findall(r"-?\d+", n.get("bounds")))
                out.append((n.get("text") or n.get("content-desc") or "", (x1 + x2) // 2, (y1 + y2) // 2, n))
            hung = next((n for n in out if n[0].endswith("isn't responding")), None)
            if hung:  # the build server is slow, so the app gets more time
                print("NOTE the emulator says:", hung[0], flush=True)
                wait = next(n for n in out if n[0] == "Wait")
                sh("input tap %d %d" % wait[1:3])
                time.sleep(4)
                continue
            return out
        time.sleep(1)
    return []


def find(pattern):
    return next(((x, y) for t, x, y, _n in nodes() if re.search(pattern, t)), None)


BAR = 1375  # Below this line the bar of glass floats over the page of Molt, on the screen of 720 x 1600 that main() sets.
NAMES = ("Home", "Device", "Apps", "Tweaks", "Repair", "Undo", "Setup")


def covered(node):
    """The page scrolls under the bar, so a control can be in the list of nodes and still get no tap."""
    text, _x, y, n = node
    return y > BAR and n.get("package") == APP and text not in NAMES


def bring_up(match):
    """Scrolls until the last control that matches is above the bar. Returns its place."""
    for _ in range(8):
        hits = [n for n in nodes() if match(n)]
        if hits and not covered(hits[-1]):
            return hits[-1][1:3]
        sh("input swipe 360 1150 360 850 700")
        time.sleep(0.8)
    return None


def tap(pattern, seconds=30, scroll=False):
    end = time.time() + seconds
    while time.time() < end:
        at = find(pattern)
        if at:  # the page may still move
            time.sleep(1)
            at = find(pattern)
        if at and at[1] > BAR and any(covered(n) for n in nodes() if re.search(pattern, n[0])):
            at = bring_up(lambda n: re.search(pattern, n[0]))
        if at:
            sh("input tap %d %d" % at)
            time.sleep(1.2)
            return True
        if scroll:
            sh("input swipe 360 1150 360 650 900")
        time.sleep(0.6)
    return False


def until(pattern, seconds=60):
    end = time.time() + seconds
    while time.time() < end:
        if find(pattern):
            return True
        time.sleep(1)
    return False


def step(name, ok, stop=True):
    steps.append({"step": name, "ok": bool(ok)})
    print("OK  " if ok else "FAIL", name, flush=True)
    shot(re.sub(r"\W+", "-", name)[:40])
    if not ok and stop:
        raise Stopped(name)
    return ok


def finish():
    (OUT / "logcat.txt").write_text(adb("logcat", "-d", "-v", "threadtime", timeout=60)[-3000000:], encoding="utf-8")
    (OUT / "helper.log").write_text(sh("cat /data/local/tmp/molt/helper.log; dumpsys thermalservice | head -40"), encoding="utf-8")
    (OUT / "frames.txt").write_text(sh("dumpsys gfxinfo " + APP)[:100000], encoding="utf-8")
    adb("root")
    time.sleep(4)
    adb("wait-for-device", timeout=30)
    (OUT / "anr.txt").write_text(sh("cat /data/anr/anr_* | grep -A3000 'Cmd line: %s' | head -3000" % APP), encoding="utf-8")
    (OUT / "molt.log").write_text(sh("run-as %s sh -c 'cat files/molt/logs/*'" % APP)[-300000:], encoding="utf-8")
    (OUT / "screen.txt").write_text("\n".join("%r %d %d" % n[:3] for n in nodes()), encoding="utf-8")
    (OUT / "steps.json").write_text(json.dumps(steps, indent=1), encoding="utf-8")
    return 0 if all(s["ok"] for s in steps) else 1


def pair(sdk):
    sh("settings put global development_settings_enabled 1")
    for _ in range(4):
        sh("settings put global adb_wifi_enabled 1")
        time.sleep(3)
        if tap(r"(?i)always allow on this network", 12):
            tap(r"^(Allow|ALLOW)$", 6)
            time.sleep(2)
        if sh("settings get global adb_wifi_enabled").strip() == "1":
            break
    assert sh("settings get global adb_wifi_enabled").strip() == "1", "Wireless debugging stays off on this emulator"
    for p in ["POST_NOTIFICATIONS", "NEARBY_WIFI_DEVICES"] * (sdk >= 33) + ["ACCESS_LOCAL_NETWORK"] * (sdk >= 37):
        sh("pm grant %s android.permission.%s" % (APP, p))
    sh("am start -n %s/.MainActivity" % APP)
    time.sleep(2)
    if not find("^Start pairing$"):
        tap("^Pair Molt with this device$", 10)
    step("the button Start pairing starts the notification", tap("^Start pairing$", 20))
    time.sleep(2)
    if sdk < 33:
        # Developer options do not open here, because this test turned them on with a command. This emulator accepts Molt without pairing.
        step("this emulator connects without pairing", until("^Check the device$", 30))
        return
    tap("^Wireless debugging$", 60, scroll=True)
    step("Android shows the pairing code", tap("(?i)^Pair device with pairing code$", 20) and until(r"^\d{6}$", 20))
    code = next(t for t, _x, _y, _n in nodes() if re.fullmatch(r"\d{6}", t))
    sh("cmd statusbar expand-notifications")
    time.sleep(2)
    if not find("(?i)^Type the code$"):
        tap("Type the pairing code", 10)
    step("the notification asks for the code", tap("(?i)^Type the code$", 20))
    sh("input text %s" % code)
    time.sleep(1)
    if not tap("(?i)^send$", 5):
        sh("input keyevent 66")
    step("the pairing works", until("^Paired$", 40))
    sh("cmd statusbar collapse")
    sh("am start -n %s/.MainActivity" % APP)


def switch(name):
    """Taps the switch with this name. Its name is also a text beside it."""
    for _ in range(6):
        at = [n for n in nodes() if n[3].get("content-desc") == name]
        if at and not covered(at[-1]):
            sh("input tap %d %d" % at[-1][1:3])
            time.sleep(1.5)
            return True
        sh("input swipe 360 1150 360 700 250")
    return False


def screen():
    """The path of the touch screen and the largest values of both directions."""
    for part in sorted(sh("getevent -p").split("add device")[1:], key=lambda t: "INPUT_PROP_DIRECT" not in t):
        x, y = (re.search(r"%s\s*: value -?\d+, min -?\d+, max (\d+)" % c, part) for c in ("0035", "0036"))
        if x and y:
            break
    return re.search(r"/dev/input/event\d+", part).group(0), int(x.group(1)), int(y.group(1))


def two_fingers_hold():
    """Two fingers that rest for about a second. Like real ones they tremble: Linux leaves out a value that equals the last one of the slot, and a
    helper that has just started does not know that value. The first run with this test failed because of it, see also Touch.kt."""
    path, mx, my = screen()
    down = [(3, 0x2F, 0), (3, 0x39, 200), (3, 0x35, mx * 3 // 10), (3, 0x36, my // 2), (3, 0x2F, 1), (3, 0x39, 201), (3, 0x35, mx * 6 // 10), (3, 0x36, my // 2), (1, 330, 1), (0, 0, 0)]
    up = [(3, 0x2F, 0), (3, 0x39, -1), (3, 0x2F, 1), (3, 0x39, -1), (1, 330, 0), (0, 0, 0)]
    down += [(3, 0x2F, 0), (3, 0x35, mx * 3 // 10 + 40), (3, 0x36, my // 2 + 40), (3, 0x2F, 1), (3, 0x35, mx * 6 // 10 + 40), (3, 0x36, my // 2 + 40), (0, 0, 0)]
    text = ["; ".join("sendevent %s %d %d %d" % ((path,) + e) for e in part) for part in (down, up)]
    print("hold:", sh("su 0 sh -c '%s; sleep 1.2; %s'" % tuple(text)).strip()[:200])


def three_fingers_down():
    """Writes the events of three fingers into the touch screen, as the hardware would."""
    path, mx, my = screen()
    out = []

    def send(*event):
        out.append("sendevent %s %d %d %d" % ((path,) + event))
    for frame in range(5):
        for f in range(3):
            send(3, 0x2F, f)
            if frame == 0:
                send(3, 0x39, 100 + f)
            send(3, 0x35, mx * (3 + 2 * f) // 10)
            send(3, 0x36, my * (3 + frame) // 10)
        if frame == 0:
            send(1, 330, 1)
        send(0, 0, 0)
    for f in range(3):
        send(3, 0x2F, f)
        send(3, 0x39, -1)
    send(1, 330, 0)
    send(0, 0, 0)
    print("touch:", path, mx, my, sh("su 0 sh -c '%s'" % "; ".join(out)).strip()[:200])


def extras(sdk):
    helper = "ps -A -o NAME,ARGS | grep '^molt-helper'"
    rate = "settings get system peak_refresh_rate"
    old = sh(rate).strip()
    tap("^Extras$")
    step("the page Extras opens", until("^On the screen$", 10))
    step("the helper starts", switch("Frame rate and temperature") and until("^Running$", 60))
    step("the helper runs as the shell user", "molt-helper" in sh(helper))
    time.sleep(6)
    step("the field with the frame rate is on the screen", "Molt frame rate" in sh("dumpsys window windows"))
    tap("^Add an app$", scroll=True)
    tap("^Name of the app$", 10)
    sh("input text Settings")
    time.sleep(3)
    hits = [n for n in nodes() if n[0] == "Settings"]  # the first one is the field itself
    if hits:
        sh("input tap %d %d" % hits[-1][1:3])
    step("an app gets its own refresh rate", until("^Remove Settings$", 10))
    time.sleep(2)
    sh("am start -a android.settings.SETTINGS")
    time.sleep(5)
    step("the rate changes when the app opens", sh(rate).strip() == "60.0")
    sh("input keyevent 3")
    time.sleep(5)
    step("the old rate comes back after the app", sh(rate).strip() == old)
    sh("am start -n %s/.MainActivity" % APP)
    time.sleep(2)
    tap("^Three fingers down$", 20, scroll=True)
    time.sleep(3)
    before = sh("ls /sdcard/Pictures/Screenshots 2>/dev/null").split()
    three_fingers_down()
    time.sleep(5)
    step("three fingers down take a screenshot", len(sh("ls /sdcard/Pictures/Screenshots").split()) > len(before) + 0 and "No such" not in sh("ls /sdcard/Pictures/Screenshots"))
    for _ in range(4):
        sh("input swipe 360 500 360 1200 200")
    tap("^Remove Settings$", 10, scroll=True)
    for _ in range(3):
        sh("input swipe 360 500 360 1200 200")
    switch("Frame rate and temperature")
    for _ in range(3):
        sh("input swipe 360 1150 360 700 250")
    switch("Three fingers down")  # the switch of the rule
    time.sleep(4)
    step("the helper ends with the last extra", "molt-helper" not in sh(helper))
    sh("input keyevent 4")
    time.sleep(1)


def circle_to_search():
    """ColorOS leaves the setting of the voice service empty although the Google app is the assistant, so this test empties it too (OnePlus Pad Pro, 2027-01-01)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from molt import core
    google = "com.google.android.googlequicksearchbox"
    setting = "settings get secure voice_interaction_service"
    there = "package:" in sh("pm path " + google)
    print("Google app:", there, "assistant:", sh("cmd role get-role-holders android.app.role.ASSISTANT").strip(), "voice service:", sh(setting).strip())
    sh("settings put secure voice_interaction_service ''")

    def soon(check, seconds=20):
        end = time.time() + seconds
        while time.time() < end and not check():
            time.sleep(1)
        return check()
    sh("am start -n %s/.MainActivity" % APP)
    tap("^Tweaks$", 10)
    tap("^Extras$", 20)
    until("^On the screen$", 10)
    held = core.parse_roles(sh("dumpsys role"))  # what Molt reads on Android 12 and older, where "cmd role" cannot name the holders
    print("roles:", held)
    step("the apps for calls and messages are found", held.get("DIALER") and held.get("SMS"), stop=False)
    step("Circle to Search can be turned on", switch("Circle to Search") and until("^Running$", 60))
    if there:
        step("the Google app becomes the voice service", soon(lambda: sh(setting).startswith(google + "/")))
        sh("settings put secure voice_interaction_service ''")
        step("the ROM can turn the service off again", soon(lambda: "No active implementation" in sh("dumpsys voiceinteraction")))
        sh("am start -a android.settings.SETTINGS")
        time.sleep(4)
        two_fingers_hold()
        again = soon(lambda: sh(setting).startswith(google + "/") and "No active implementation" not in sh("dumpsys voiceinteraction"), 30)
        time.sleep(6)
        shot("circle to search")
        print("circle:", sh("logcat -d | grep -iE 'Molt.*circle|Omni invocation|VoiceInteractionManager|contextual|showSession' | tail -8; tail -n 20 /data/local/tmp/molt/helper.log; dumpsys voiceinteraction | head -8"))
        step("a hold starts the voice service again", again)
        sh("input keyevent 4")
        sh("am start -n %s/.MainActivity" % APP)
    else:
        step("without the Google app the page says so", until("needs the Google app", 20))
        step("nothing was changed for it", google not in sh(setting))
    for _ in range(3):
        sh("input swipe 360 500 360 1200 200")
    switch("Circle to Search")
    step("the old value comes back with the switch", soon(lambda: sh(setting).strip() in ("", "null")))
    sh("input keyevent 4")


def restart(done):
    """Presses "Restart now", waits for the device and opens Molt again. done: what Molt shows when it is ready."""
    boot = sh("cat /proc/sys/kernel/random/boot_id")
    tap("^Restart now$")
    end = time.time() + 300
    while time.time() < end and (sh("cat /proc/sys/kernel/random/boot_id", 30) == boot or sh("getprop sys.boot_completed").strip() != "1"):
        time.sleep(3)
    time.sleep(25)
    sh("input keyevent 82")
    sh("am start -n %s/.MainActivity" % APP)
    if tap(r"(?i)always allow on this network|" + done, 150):  # this emulator forgets the network. A device that was told to remember it does not ask
        tap(r"^(Allow|ALLOW)$", 6)
        time.sleep(3)
        sh("am start -n %s/.MainActivity" % APP)


def synchronize():
    """The PC side of this repository talks to the app, as Molt on a PC does."""
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from molt import core, knowledge, sync
    ws = core.Workspace(tempfile.mkdtemp())
    ws.ensure()
    core.write_json(core.os.path.join(ws.config_dir, "catalog_user.json"), {"schema": "molt-catalog/1", "entries": [], "notes": [{"package": "com.example.from.the.pc", "name": "From the PC", "does": "A test.", "lose": "Nothing.", "source": "https://example.com", "keep": False}]})
    pc = core.Adb({"adb_command": ["adb"]})
    first = sync.run(ws, pc, "emulator")
    print("sync:", first)
    step("the PC takes what the app learned", first["state"] == "done" and first["got"]["devices"] == 1 and knowledge.imported(ws))
    step("the app takes what the PC learned", first["sent"])
    time.sleep(6)
    step("the entry of the PC is in the app", "com.example.from.the.pc" in sh("run-as %s cat files/molt/config/catalog_user.json" % APP))
    for _ in range(3):
        last = sync.run(ws, pc, "emulator")
        time.sleep(3)
    step("then both sides are quiet", last["state"] == "same")
    print("refused by this Android:", sh("run-as %s sh -c 'grep -rhiE \"unknown (command|option|argument)|SecurityException|inaccessible or not found\" files/molt/logs | cut -c1-200 | sort | uniq -c | sort -rn | head -40'" % APP))


def get_apps(sdk):
    """One app over ADB, and one with Android's own installer while Wireless debugging is off."""
    tap("^Tweaks$", 10)
    tap("^Get apps$", 20)
    step("the free apps are listed", until("^Fossify Gallery$", 60))

    def install(name, package, confirm):
        tap("^Search$", 10)
        sh("input text " + name)
        time.sleep(2)
        sh("input keyevent 4")  # closes the keyboard
        time.sleep(1)
        tap("^Install$", 20)
        if confirm:
            tap("(?i)^install$|^Continue$", 90)
        end = time.time() + 120
        while time.time() < end and "package:" not in sh("pm path " + package):
            time.sleep(3)
        return "package:" in sh("pm path " + package)
    step("Molt loads and installs a free app over ADB", install("Compass", "com.bobek.compass", False))
    sh("input keyevent 4")
    sh("appops set %s REQUEST_INSTALL_PACKAGES allow; settings put global adb_wifi_enabled 0; am force-stop %s; am start -n %s/.MainActivity" % (APP, APP, APP))
    until("^(Get apps|Set up Molt|Device)$", 60)
    tap("^Device$", 10)
    tap("^Get apps$", 20, scroll=True)
    step("the free apps are listed without a connection", until("^Fossify Gallery$", 60))
    step("Android's own installer installs one", install("Transistor", "org.y20k.transistor", True))
    sh("settings put global adb_wifi_enabled 1; pm uninstall org.y20k.transistor; pm uninstall com.bobek.compass")
    tap(r"(?i)always allow on this network", 10)
    tap(r"^(Allow|ALLOW)$", 6)
    sh("am force-stop %s; am start -n %s/.MainActivity" % (APP, APP))
    step("the app connects again", until("^Check for bloat$", 120))


def device_test():
    tap("^Device$", 10)  # Home has no button for the tools
    tap("^Tools$", 20, scroll=True)
    tap("^Test$", 20, scroll=True)
    step("the device test starts", tap("^Start the test$", 20))
    step("the test makes its changes and asks for the restart", until("^Restart now$", 900))
    restart("^The test is done$")
    step("the test ends after the restart", until("^The test is done$", 300))
    steps_seen = [n[0] for n in nodes() if n[3].get("package") == APP]
    print("test:", steps_seen)
    tap("^Done$", 10)


def alone(part, *given):
    """Runs a part of the test. When it fails, Molt starts again for the next one."""
    try:
        part(*given)
        return True
    except Stopped:
        sh("settings put global adb_wifi_enabled 1; am force-stop %s; am start -n %s/.MainActivity" % (APP, APP))
        until("^Check for bloat$|^Check again$", 90)
        return False


def whole_run():
    tap("^High$")
    time.sleep(2)
    step("a level selects apps", until("^Review$", 15))
    tap("^Review$")
    step("the plan is shown", until("^Apply$", 120))
    before = set(sh("pm list packages -d").split())
    tap("^Apply$")
    step("the changes are made", until("^Restart now$", 400))
    off = set(sh("pm list packages -d").split()) - before
    print("off:", sorted(off))
    step("apps are off on the device", off)
    restart(r"changes? made$")
    step("after the restart the app connects by itself and checks the run", until("changes? made$", 240))
    tap("^Something broke$", 20, scroll=True)
    step("Undo lists the changes", until("^(Undo all|Bring back)$", 60))
    if not tap("^Undo all$", 5):
        tap("^Bring back$")
    step("everything is undone", until("nothing to undo", 240))
    # The restart can also turn off an app that Molt never touched. Android does that itself, so only the apps of the run count.
    still = set(sh("pm list packages -d").split()) - before
    print("off after the undo:", sorted(still), "of these changed by Molt:", sorted(still & off))
    step("the apps are on again on the device", not still & off)
    tap("^Tweaks$")
    step("the tweaks are read", until("^Display$", 90))
    tap("^Help for this page$", 10)
    step("the manual opens at the chapter of the page", until("^Several at once|Each switch shows", 20))
    for _ in range(3):  # the page moved to the chapter, and the tabs are at its top
        sh("input swipe 360 500 360 1200 200")
    tap("^Tools$", 10)
    step("the tools are there", until("^Include the apps", 10))
    for name, size in (("tablet", "2000x1400"), ("foldable", "1330x1210"), ("low", "1600x720")):  # the page stays while the window changes
        sh("wm size " + size)
        time.sleep(4)
        step("the page stays in the window size " + name, until("^Export for an AI$", 20) and until("^(Export|Save)$", 5))
    sh("wm size 720x1600")
    time.sleep(4)
    tap("^Tweaks$", 10)
    until("^Display$", 60)


def introduction():
    """The first start: the splash screen, then Home with the introduction on top. It leads to Setup."""
    if not until("^Step 1 of 3$", 120):
        return False
    tap("^Next$", 10)
    adb_step = until("^ADB is already here$", 10)
    tap("^Next$", 10)
    until("^Step 3 of 3$", 10)
    hits = [n for n in nodes() if n[0] == "Start setup"]  # Home below has a button with this name too. The introduction is drawn later
    if hits:
        sh("input tap %d %d" % hits[-1][1:3])
    return adb_step and until("^Pair Molt with this device$", 15)


def main():
    sdk = int(sh("getprop ro.build.version.sdk").strip())
    print(adb("install", "-r", APK, timeout=300).strip()[-200:])
    # Fewer pixels, because the processor draws them here, and no windows about slow programs in the way of the test.
    sh("settings put global hide_error_dialogs 1; settings put global animator_duration_scale 0; wm size 720x1600; wm density 280")
    for _ in range(20):  # a fresh emulator is busy with itself for some minutes
        load = float(sh("cat /proc/loadavg").split()[0])
        print("load", load, flush=True)
        if load < 6:
            break
        time.sleep(15)
    sh("logcat -c")
    sh("am start -n %s/.MainActivity" % APP)
    step("the introduction of the first start leads to Setup", introduction())
    pair(sdk)
    if not until("^Check the device$", 5):
        tap("^Check the device$", 10)
    step("the app is connected", until("^Check the device$", 40))
    if not find("(?i)Molt reads the model"):
        tap("^Check the device$")
    time.sleep(3)
    sh("input tap %d %d" % bring_up(lambda n: n[0] == "Check the device"))
    time.sleep(1)
    shot("checking the device")
    step("the setup ends", until("is set up$", 120))
    tap("^Device$", 10)
    step("the first page shows the device", until("^Check for bloat$", 20))
    tap("^Check for bloat$")
    step("the apps are listed", until("^Medium$", 30) and until(r"\d+ of \d+", 240))
    if os.environ.get("MOLT_TEST") != "short":
        whole_run()
        extras(sdk)
    # Each of these parts stands alone, so one run shows the faults of all.
    for part, given in (*[(circle_to_search, ())] * (os.environ.get("MOLT_TEST") != "short"), (synchronize, ()), (get_apps, (sdk,)), (device_test, ())):
        alone(part, *given)
    step("no crash", APP not in "".join(x for x in adb("logcat", "-d", "-b", "crash").split("\n\n")), stop=False)
    if len(sys.argv) > 3:  # the small release build, which has other names inside
        adb("uninstall", APP)
        said = adb("install", sys.argv[3], timeout=300)
        step("the signed release build can be installed", "Success" in said)
        sh("am start -n %s/.MainActivity" % APP)
        step("the release build starts", introduction())
        for _ in range(3):
            sh("input swipe 360 1150 360 700 250")
        until("^Check the device$", 40)
        if not find("(?i)Molt reads the model"):
            tap("^Check the device$", 10)
        sh("input tap %d %d" % bring_up(lambda n: n[0] == "Check the device"))
        step("the release build reads the device", until("is set up$", 120))
        sh("settings put global animator_duration_scale 1; am force-stop %s; logcat -c -b crash; am start -n %s/.MainActivity" % (APP, APP))
        time.sleep(40)
        step("it draws with light and motion", APP not in adb("logcat", "-d", "-b", "crash"))


try:
    main()
except Stopped:
    pass
sys.exit(finish())
