#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Runs Molt end to end against SIMULATED devices (mock_adb.py).
Nothing touches a real device, the real workspace or the internet.
Usage:  py -3 molt-cli.py selftest        (Windows)
        python3 molt-cli.py selftest      (Linux, macOS)
Exit code 0 = every check passed.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# The packaged program has no Python. Its command line starts the simulated adb and Molt itself.
FROZEN = getattr(sys, "frozen", False)
CLI = os.path.join(os.path.dirname(sys.executable), "molt-cli.exe" if os.name == "nt" else "molt-cli")
MOCK = [CLI, "--mock-adb"] if FROZEN else [sys.executable, os.path.join(HERE, "mock_adb.py")]
PY = [CLI] if FROZEN else [sys.executable, "-m", "molt"]

PASSED, FAILED = [], []


def check(cond, label):
    (PASSED if cond else FAILED).append(label)
    print(("  PASS  " if cond else "  FAIL  ") + label, flush=True)


def pkg(path, system=True, uid=10100, installed=True, enabled=0, **kw):
    d = {"path": path, "system": system, "uid": uid, "installed": installed, "enabled": enabled,
         "appops": {}, "bucket": 10, "notif_granted": True, "pss_kb": 20000, "data_kb": 50000}
    d.update(kw)
    return d


def vivo_state():
    P = {}
    P["com.android.camera"] = pkg("/system/priv-app/Camera/Camera.apk", uid=10010)
    P["com.vivo.gallery"] = pkg("/system/app/Gallery/Gallery.apk", uid=10011)
    P["com.vivo.thermal.daemon"] = pkg("/system/priv-app/PEM/PEM.apk", uid=1000, shared_user="android.uid.system")
    P["com.bbk.launcher2"] = pkg("/system/priv-app/Launcher/Launcher.apk", uid=10012)
    P["com.google.android.inputmethod.latin"] = pkg("/data/app/~~a/com.google.android.inputmethod.latin-1/base.apk", system=False, uid=10200)
    P["com.android.vending"] = pkg("/system/priv-app/Phonesky/Phonesky.apk", uid=10013)
    P["com.google.android.gms"] = pkg("/system/priv-app/GmsCore/GmsCore.apk", uid=10014)
    P["com.google.android.webview"] = pkg("/system/app/WebViewGoogle/WebViewGoogle.apk", uid=10015)
    P["com.vivo.magazine"] = pkg("/system/app/Magazine/Magazine.apk", uid=10101, refuse_uninstall="Failure [DELETE_FAILED_INTERNAL_ERROR]",
                                 reenable_on_boot=1, pss_kb=60000)
    P["com.vivo.appstore"] = pkg("/system/app/AppStore/AppStore.apk", uid=10102, refuse_uninstall="Failure [DELETE_FAILED_USER_RESTRICTED]",
                                 refuse_disable="noroot", pss_kb=90000, appops={"SYSTEM_ALERT_WINDOW": "allow"}, revert_ops=["POST_NOTIFICATION"])
    P["com.vivo.game"] = pkg("/system/app/Game/Game.apk", uid=10103, appops={"SYSTEM_ALERT_WINDOW": "allow"}, launcher=True)
    P["com.ss.android.ugc.aweme"] = pkg("/data/app/~~b/com.ss.android.ugc.aweme-1/base.apk", system=False, uid=10201, pss_kb=150000,
                                         pss_sub_kb=40000, data_kb=900000, cpu=45.0)
    P["com.vivo.browser"] = pkg("/system/app/Browser/Browser.apk", uid=10104, refuse_uninstall="Failure [DELETE_FAILED_USER_RESTRICTED]")
    P["com.bbk.iqoo.logsystem"] = pkg("/system/app/LogSystem/LogSystem.apk", uid=10105, refuse_uninstall="Failure [DELETE_FAILED_USER_RESTRICTED]",
                                      refuse_disable="noroot", cpu=25.0)
    P["com.vivo.pushservice"] = pkg("/system/app/Push/Push.apk", uid=10106, refuse_uninstall="Failure [DELETE_FAILED_USER_RESTRICTED]", refuse_disable="noroot")
    P["com.vivo.dep.base"] = pkg("/system/app/DepBase/DepBase.apk", uid=10107)
    P["com.vivo.dep.user"] = pkg("/system/app/DepUser/DepUser.apk", uid=10108, queries=["com.vivo.dep.base"])
    P["com.vivo.feedback"] = pkg("/system/custom/app/Feedback/Feedback.apk", system=True, uid=10109)
    P["com.taobao.taobao"] = pkg("/data/app/~~c/com.taobao.taobao-1/base.apk", system=False, uid=10202, bucket=10)
    P["com.vivo.weather"] = pkg("/system/app/Weather/Weather.apk", uid=10110, appops={"SYSTEM_ALERT_WINDOW": "allow"})
    P["com.vivo.expertthing"] = pkg("/system/app/Expert/Expert.apk", uid=10111)
    P["com.vivo.daemonService"] = pkg("/system/priv-app/Daemon/Daemon.apk", uid=1000, shared_user="android.uid.system")
    return {
        "serial": "MOCKSERIAL0001", "device_count": 1,
        "props": {"ro.product.manufacturer": "vivo", "ro.product.brand": "vivo", "ro.product.model": "V2547A",
                  "ro.build.version.release": "16", "ro.build.version.sdk": "36", "ro.build.display.id": "PD2547_A_16.0.15.6.W10",
                  "ro.vivo.os.name": "OriginOS", "ro.vivo.os.version": "6.0", "ro.vivo.os.build.display.id": "OriginOS 6",
                  "ro.product.marketname": "X300 Ultra", "ro.build.version.security_patch": "2026-10-01"},
        "packages": P, "home": "com.bbk.launcher2", "camera": "com.android.camera", "gallery": "com.vivo.gallery",
        "roles": {"DIALER": ["com.android.dialer"], "SMS": ["com.android.mms"], "BROWSER": ["com.android.chrome"], "ASSISTANT": [], "HOME": ["com.bbk.launcher2"]},
        "settings": {"global": {"wifi_scan_always_enabled": "1"},
                     "secure": {"default_input_method": "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME",
                                "enabled_input_methods": "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME",
                                "enabled_accessibility_services": "null", "switch_quick_app_service": "1"}},
        "uptime": 50000.0, "df_total": 236000000, "df_base_used": 60000000, "ram_total": 16000000, "ram_base_used": 7000000,
        "crash_log": "--------- beginning of crash\n11-28 21:50:00.000  4100  4100 E AndroidRuntime: FATAL EXCEPTION: main\n11-28 21:50:00.000  4100  4100 E AndroidRuntime: Process: com.vivo.weather, PID: 4100\n",
        "ota_reenable": ["com.vivo.browser"], "ota_reset_ops": ["com.bbk.iqoo.logsystem"],
    }


def coloros_state():
    P = {}
    P["com.oplus.camera"] = pkg("/system/priv-app/OplusCamera/OplusCamera.apk", uid=10010)
    P["com.coloros.gallery3d"] = pkg("/system/app/Gallery/Gallery.apk", uid=10011)
    P["com.android.launcher"] = pkg("/system/priv-app/Launcher/Launcher.apk", uid=10012)
    P["com.heytap.market"] = pkg("/system/app/Market/Market.apk", uid=10120, refuse_uninstall="Failure [DELETE_FAILED_INTERNAL_ERROR]", refuse_disable="default")
    P["com.heytap.pictorial"] = pkg("/my_stock/app/Pictorial/Pictorial.apk", uid=10121)
    P["com.oplus.olc"] = pkg("/system_ext/app/OLC/OLC.apk", uid=1000, shared_user="android.uid.system",
                             refuse_uninstall="Failure [DELETE_FAILED_INTERNAL_ERROR]", refuse_disable="enabled")
    P["com.opos.ads"] = pkg("/system/app/Ads/Ads.apk", uid=10122, refuse_disable="enabled", unsuspend_on_boot=True)
    P["com.nearme.gamecenter"] = pkg("/my_stock/del-app/GameCenter/GameCenter.apk", system=False, uid=10203)
    P["com.heytap.browser"] = pkg("/system/app/Browser/Browser.apk", uid=10123)
    P["com.google.android.inputmethod.latin"] = pkg("/data/app/~~a/latin/base.apk", system=False, uid=10200)
    P["moe.shizuku.privileged.api"] = pkg("/data/app/~~Zx9_ab==/moe.shizuku.privileged.api-Qw12==/base.apk", system=False, uid=10300)
    return {
        "serial": "MOCKSERIAL0002", "device_count": 1,
        "props": {"ro.product.manufacturer": "OnePlus", "ro.product.brand": "OnePlus", "ro.product.model": "OPD2404",
                  "ro.build.version.release": "16", "ro.build.version.sdk": "36", "ro.build.display.id": "OPD2404_16.0.2.400(CN01)",
                  "ro.build.version.oplusrom.display": "16.0.2", "ro.vendor.oplus.market.name": "OnePlus Pad Pro"},
        "packages": P, "home": "com.android.launcher", "camera": "com.oplus.camera", "gallery": "com.coloros.gallery3d",
        "roles": {"HOME": ["com.android.launcher"]},
        "settings": {"global": {}, "secure": {"default_input_method": "com.google.android.inputmethod.latin/x.LatinIME"}},
        "uptime": 9000.0, "df_total": 470000000, "df_base_used": 90000000, "ram_total": 12000000, "ram_base_used": 6000000,
        "crash_log": "", "appops_blocked": True, "shizuku_pid": "", "chain3": True,
    }


def fixture_upstream(dirpath, variant=1):
    os.makedirs(dirpath, exist_ok=True)
    uad = {"com.example.filler%d" % i: {"list": "Misc", "description": "filler", "dependencies": [], "neededBy": [], "labels": [], "removal": "Recommended"} for i in range(600)}
    uad.update({
        "com.vivo.magazine": {"list": "Oem", "description": "Lock screen magazine", "dependencies": [], "neededBy": [], "labels": [], "removal": "Recommended"},
        "com.vivo.dep.base": {"list": "Oem", "description": "base lib", "dependencies": [], "neededBy": ["com.vivo.dep.user"], "labels": [], "removal": "Recommended"},
        "com.vivo.dep.user": {"list": "Oem", "description": "user of base", "dependencies": ["com.vivo.dep.base"], "neededBy": [], "labels": [], "removal": "Advanced"},
        "com.vivo.browser": {"list": "Oem", "description": "vivo browser", "dependencies": [], "neededBy": [], "labels": [], "removal": "Recommended"},
        "COM.VIVO.BROWSER": {"list": "Oem", "description": "case duplicate key", "dependencies": [], "neededBy": [], "labels": [], "removal": "Recommended"},
    })
    if variant == 2:
        uad["com.example.added"] = {"list": "Misc", "description": "added", "dependencies": [], "neededBy": [], "labels": [], "removal": "Expert"}
    json.dump(uad, open(os.path.join(dirpath, "uad_lists.json"), "w", encoding="utf-8"))


def file_url(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "file:///" + p.lstrip("/")


class Env(object):
    def __init__(self, keep=False):
        self.root = tempfile.mkdtemp(prefix="molt_selftest_")
        self.auto_setup = True  # finish the setup of a new device before the first command that needs it
        self.keep = keep
        os.makedirs(os.path.join(self.root, "config"))
        self.fx = os.path.join(self.root, "_fixtures")
        fixture_upstream(self.fx)
        self.state = os.path.join(self.root, "_device_state.json")
        self.settings_path = os.path.join(self.root, "config", "settings.json")
        # an "adb" on the PATH that talks to the simulated device, so the rollback scripts run for real
        self.bin = os.path.join(self.root, "_bin")
        os.makedirs(self.bin)
        if os.name == "nt":
            with open(os.path.join(self.bin, "adb.bat"), "w", encoding="utf-8", newline="") as f:
                f.write('@"%s" "%s" --state "%s" %%*\r\n' % (MOCK[0], MOCK[1], self.state))
        else:
            shim = os.path.join(self.bin, "adb")
            with open(shim, "w", encoding="utf-8") as f:
                f.write('#!/bin/sh\nexec "%s" "%s" --state "%s" "$@"\n' % (MOCK[0], MOCK[1], self.state))
            os.chmod(shim, 0o755)

    def use_device(self, st):
        json.dump(st, open(self.state, "w", encoding="utf-8"), indent=1)
        s = {"schema": "molt-settings/1", "adb_path": "", "adb_command": MOCK + ["--state", self.state],
             "fast_mode": True,
             "upstream": {"uad_url": file_url(os.path.join(self.fx, "uad_lists.json"))},
             "devices": {}, "shizuwall": {"package": "com.arslan.shizuwall", "mode": "manual",
                                          "broadcast_block": "am broadcast -a shizuwall.CONTROL -n com.arslan.shizuwall/.receivers.FirewallControlReceiver --ez state true --es apps {apps}",
                                          "broadcast_unblock": "am broadcast -a shizuwall.CONTROL -n com.arslan.shizuwall/.receivers.FirewallControlReceiver --ez state false --es apps {apps}"}}
        if os.path.exists(self.settings_path):
            old = json.load(open(self.settings_path, encoding="utf-8"))
            s["devices"] = old.get("devices", {})
        json.dump(s, open(self.settings_path, "w", encoding="utf-8"), indent=1)

    def dev(self):
        return json.load(open(self.state, encoding="utf-8"))

    def patch(self, fn):
        st = self.dev()
        fn(st)
        json.dump(st, open(self.state, "w", encoding="utf-8"), indent=1)

    def run(self, *args):
        env = dict(os.environ)
        env["MOLT_HOME"] = self.root
        env["PYTHONPATH"] = os.path.dirname(HERE)
        env["PYTHONIOENCODING"] = "utf-8"
        if self.auto_setup and args[0] in ("snapshot", "reconcile"):
            subprocess.run(PY + ["doctor"] + [x for i, x in enumerate(args) if x == "--device-id" or args[i - 1] == "--device-id"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        p = subprocess.run(PY + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace")

    def run_dir(self, did, suffix=None):
        rd = os.path.join(self.root, "devices", did, "runs")
        names = sorted(os.listdir(rd))
        if suffix:
            names = [n for n in names if n.endswith(suffix)]
        return os.path.join(rd, names[-1])

    def cleanup(self):
        if not self.keep:
            shutil.rmtree(self.root, ignore_errors=True)
        else:
            print("Kept test folder: " + self.root)


def run_rollback(env, folder):
    """Run rollback.bat (Windows) or rollback.sh (elsewhere) of a run folder against the simulated device."""
    e = dict(os.environ, PATH=env.bin + os.pathsep + os.environ.get("PATH", ""))
    cmd = ["cmd", "/d", "/c", os.path.join(folder, "rollback.bat"), "nopause"] if os.name == "nt" else ["sh", os.path.join(folder, "rollback.sh")]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=e)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def scenario_vivo(env):
    print("\n--- Scenario 1: vivo OriginOS 6, network profile A, first run, restart, re-run ---")
    env.use_device(vivo_state())
    rc, o = env.run("init")
    check(rc == 0 and "Init OK" in o, "init finds the (simulated) adb and the rules file")
    rc, o = env.run("doctor")
    check(rc == 0 and "Doctor OK" in o and "V2547A" in o, "doctor identifies the device")
    rc, o = env.run("snapshot", "--profile", "A")
    check(rc == 0 and "REVIEW BUNDLE" in o, "snapshot succeeds")
    did = "vivo_v2547a"
    rd = env.run_dir(did)
    b = os.path.join(rd, "review_bundle")
    files = sorted(os.listdir(b))
    check("00_README_FIRST.md" in files and "02_packages.csv" in files and "06_PLANNER_PROMPT.md" in files and "13_KNOWLEDGE_NETWORK.md" in files, "review bundle has README, packages.csv, the planner prompt and the network knowledge")
    check("09_drift_report.md" not in files, "first run has no drift report")
    summ = json.load(open(os.path.join(rd, "snapshot", "device_summary.json"), encoding="utf-8"))
    check(summ["counts"]["installed_user0"] == 22, "package count read correctly (%s)" % summ["counts"]["installed_user0"])
    check(summ["protected_roles"].get("com.bbk.launcher2") == "home screen", "home screen protected by role")
    check("com.google.android.inputmethod.latin" in summ["protected_roles"], "keyboard protected by role")
    check("com.google.android.gms" in summ["protected_roles"], "device admin (from 'Enabled Device Admins' lines) protected")
    check(summ["skin"] == "OriginOS 6", "skin read from ro.vivo.os.build.display.id")
    rc, o = env.run("inspect", "--packages", "com.vivo.dep.user,com.vivo.magazine")
    check(rc == 0 and "queriesPackages=[com.vivo.dep.base]" in o and "12_inspect_" in o, "inspect shows the manifest queries (queriesPackages) and saves a file for upload")
    rows = open(os.path.join(rd, "snapshot", "packages.csv"), encoding="utf-8").read()
    check("Private Owner Name" not in open(os.path.join(rd, "snapshot", "device_summary.json"), encoding="utf-8").read(), "owner name is not saved")
    check("MOCKSERIAL" not in "".join(open(os.path.join(b, f), encoding="utf-8", errors="replace").read() for f in files), "serial number is not in the upload bundle")
    check(re.search(r"com\.vivo\.feedback,enabled,yes", rows) is not None, "/system/custom/app package marked downloaded-type (†)")
    check(re.search(r"com\.vivo\.thermal\.daemon,.*hard denylist", rows) is not None, "com.vivo.thermal.daemon marked protected in packages.csv")
    check(re.search(r"com\.ss\.android\.ugc\.aweme,.*,185\.5,", rows) is not None, "PSS includes ':remote' sub-process (150,000+40,000 KB = 185.5 MB)")
    run = json.load(open(os.path.join(rd, "run.json"), encoding="utf-8"))
    base = {"plan_schema": "molt-plan/1", "device_id": did, "run_id": run["run_id"], "snapshot_sha256": run["snapshot_sha256"],
            "network_profile": "A", "if_refused": "restrict", "approval_text": "selftest"}
    bad = dict(base, items=[
        {"id": "R1", "package": "com.vivo.thermal.daemon", "action": "disable", "group": "R"},
        {"id": "E1", "package": "com.vivo.expertthing", "action": "uninstall", "group": "E"},
        {"id": "C1", "package": "com.taobao.taobao", "action": "bg_restrict", "group": "C", "network_block": True},
        {"id": "R2", "package": "com.not.on.device", "action": "uninstall", "group": "R"},
        {"id": "R3", "package": "com.vivo.browser; rm -rf /", "action": "uninstall", "group": "R"}],
        settings=[{"id": "S1", "namespace": "global", "key": "adb_enabled", "value": "0"}])
    bp = os.path.join(env.root, "bad_plan.json")
    json.dump(bad, open(bp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", bp)
    check(rc == 2 and "NOT saved" in o, "a bad plan is rejected")
    check("REFUSED by local protection" in o, "  ... protected package refused even if the plan asks")
    check("Expert items" in o, "  ... Expert uninstall refused")
    check("network_block needs network profile B" in o, "  ... network_block refused on profile A")
    check("not on this device" in o, "  ... unknown package refused")
    check("invalid package name" in o, "  ... shell-injection package name refused")
    check("only global wifi_scan" in o, "  ... non-allowlisted setting refused")
    good = dict(base, items=[
        {"id": "A1", "package": "com.vivo.magazine", "action": "disable", "group": "A1", "name": "Lock screen magazine", "evidence": "PROVEN-CN"},
        {"id": "A2", "package": "com.vivo.appstore", "action": "uninstall", "group": "A4", "name": "V-Appstore"},
        {"id": "A3", "package": "com.vivo.game", "action": "restrict_overlay", "group": "A3", "name": "Game center pop-ups"},
        {"id": "R1", "package": "com.ss.android.ugc.aweme", "action": "uninstall", "group": "R", "name": "Douyin"},
        {"id": "R2", "package": "com.vivo.browser", "action": "disable", "group": "R", "name": "vivo Browser"},
        {"id": "R3", "package": "com.bbk.iqoo.logsystem", "action": "disable", "group": "R", "name": "Log system"},
        {"id": "R4", "package": "com.vivo.dep.base", "action": "disable", "group": "R", "name": "dep base"},
        {"id": "C1", "package": "com.taobao.taobao", "action": "bg_restrict", "group": "C", "name": "Taobao"}],
        settings=[{"id": "S1", "namespace": "global", "key": "wifi_scan_always_enabled", "value": "0"},
                  {"id": "S2", "namespace": "secure", "key": "switch_quick_app_service", "value": "0"}],
        optimize={"bg_dexopt": True})
    gp = os.path.join(env.root, "good_plan.txt")
    open(gp, "w", encoding="utf-8").write("Here is the plan:\n```json\n" + json.dumps(good, indent=2) + "\n```\n")
    rc, o = env.run("save-plan", "--file", gp)
    check(rc == 0 and "Plan saved" in o, "a good plan pasted with surrounding chat text is accepted")
    before = json.dumps(env.dev()["packages"], sort_keys=True)
    rc, o = env.run("apply")
    after = json.dumps(env.dev()["packages"], sort_keys=True)
    check(rc == 0 and "DRY RUN" in o and before == after, "dry run changes nothing on the device")
    check(not os.path.exists(os.path.join(rd, "rollback.bat")), "dry run writes no rollback file")
    rc, o = env.run("apply", "--execute")
    check(rc == 0 and "Rollback files" in o, "apply --execute runs")
    d = env.dev()["packages"]
    check(d["com.vivo.magazine"]["enabled"] == 3, "A1 magazine disabled (uninstall not even tried: disable-first)")
    check(d["com.vivo.appstore"]["notif_granted"] is False and d["com.vivo.appstore"]["notif_flags"] == "USER_SET|USER_FIXED", "A4 store: uninstall refused -> muted automatically (notification permission revoked + locked)")
    check(d["com.vivo.appstore"]["appops"].get("RUN_ANY_IN_BACKGROUND") == "ignore", "  ... and its background app-ops set to ignore")
    check(d["com.vivo.game"]["appops"].get("SYSTEM_ALERT_WINDOW") == "ignore", "A3 overlay restricted")
    check(d["com.ss.android.ugc.aweme"].get("deleted") is True, "R1 downloaded-type (†) app uninstalled")
    check(d["com.vivo.browser"]["enabled"] == 3, "R2 disabled")
    check(d["com.bbk.iqoo.logsystem"]["appops"].get("RUN_IN_BACKGROUND") == "ignore" and d["com.bbk.iqoo.logsystem"]["bucket"] == 45,
          "R3 disable refused ('no root permission') -> background-restricted (policy restrict)")
    check(d["com.vivo.dep.base"]["enabled"] == 0, "R4 kept: a staying app depends on it (UAD-ng neededBy)")
    check(env.dev()["settings"]["global"]["wifi_scan_always_enabled"] == "0", "S1 setting applied")
    check(env.dev()["settings"]["secure"]["switch_quick_app_service"] == "0", "S2 vivo Quick App switch applied")
    bat = open(os.path.join(rd, "rollback.bat"), "rb").read()
    sh = open(os.path.join(rd, "rollback.sh"), "rb").read()
    check(not bat.startswith(b"\xef\xbb\xbf") and bat.startswith(b"@echo off\r\n"), "rollback.bat has no BOM and starts with @echo off + CRLF")
    check(b"\r\n" not in sh and sh.startswith(b"#!/bin/sh\n"), "rollback.sh uses LF only")
    btxt = bat.decode("utf-8")
    check(btxt.index("[S2]") < btxt.index("[C1]") < btxt.index("[A1]"), "rollback.bat lists the newest change first")
    check('if /i not "%MODEL%"=="V2547A"' in btxt, "rollback.bat refuses to run on a different model")
    check("MOCKSERIAL" not in btxt, "rollback.bat contains no serial number")
    check("reinstall com.ss.android.ugc.aweme from the app store" in btxt, "rollback.bat explains the † app cannot be restored")
    log = open(os.path.join(rd, "removal_log.csv"), encoding="utf-8").read()
    check(log.startswith("time,package,group,action,result"), "removal_log.csv has the upstream header")
    rc, o = env.run("apply", "--execute")
    check(rc == 2 and "already applied" in o, "applying the same run twice is refused")
    rc, o = env.run("finish", "--health-minutes", "2")
    check(rc == 0 and "Debloat report" in o, "finish (restart, verify, measure, report) runs")
    d = env.dev()["packages"]
    check(env.dev()["boots"] == 1, "exactly one restart")
    check(d["com.vivo.magazine"]["enabled"] == 3, "magazine turned itself back on at boot and was disabled again (one retry)")
    rep = open(os.path.join(rd, "report.md"), encoding="utf-8").read()
    check("| Apps installed for user 0 | 22 | 21 | -1 |" in rep, "report: app count before/after measured")
    check("RAM used by removed/disabled apps (PSS) | 263.7 MB" in rep, "report: PSS of removed/disabled apps summed from meminfo (%s)" % re.findall(r"removed/disabled apps \(PSS\) \| ([^|]+)", rep))
    check("com.vivo.weather" in rep and "crashes in apps changed by this run: none" in rep, "report: crash buffer read; unrelated crash not blamed on the run")
    check("com.ss.android.ugc.aweme" in rep.split("## Undo")[1], "report lists the † app that cannot be restored")
    ds = json.load(open(os.path.join(env.root, "devices", did, "desired_state.json"), encoding="utf-8"))
    check(ds["packages"]["com.vivo.appstore"]["desired_action"] == "mute", "desired_state records what was really achieved (store: mute)")
    check(ds["packages"]["com.bbk.iqoo.logsystem"]["desired_action"] == "bg_restrict", "desired_state records the fallback (bg_restrict)")
    check("com.vivo.dep.base" not in ds["packages"], "kept-for-dependency package is not in desired_state")
    hist = json.load(open(os.path.join(env.root, "devices", did, "run_history.json"), encoding="utf-8"))
    check(len(hist["runs"]) == 1 and hist["runs"][0]["planner_prompt_sha256"], "run_history.json has the run with the hash of the planner prompt")
    check(os.path.exists(os.path.join(env.root, "devices", did, "ROLLBACK_ALL.bat")), "ROLLBACK_ALL.bat written")
    rc, o = env.run("reconcile")
    check(rc == 0 and "COMPLIANT: nothing to re-apply" in o, "reconcile right after the run: compliant")
    subprocess.run(MOCK + ["--state", env.state, "--hook", "ota"])
    rc, o = env.run("reconcile")
    check(rc == 0 and "com.vivo.browser: wanted disable, enabled again" in o, "after a simulated OTA: re-enabled app detected (REGRESSED)")
    check("com.bbk.iqoo.logsystem: wanted bg_restrict" in o, "  ... reset app-ops / bucket detected (REGRESSED)")
    check("- com.vivo.newpromo" in o, "  ... new package detected (NEW_SINCE_LAST_RUN)")
    check("MINOR_UPDATE" in o, "  ... build change classified as MINOR_UPDATE")
    check("DRY RUN" in o and env.dev()["packages"]["com.vivo.browser"]["enabled"] == 0, "  ... reconcile without --execute changes nothing")
    rc, o = env.run("snapshot")
    rd2 = env.run_dir(did)
    check(os.path.exists(os.path.join(rd2, "review_bundle", "09_drift_report.md")), "re-run snapshot includes the drift report")
    rc, o = env.run("reconcile", "--execute")
    check(rc == 0 and "Re-applied" in o, "reconcile --execute re-applies only the regressed items")
    check(env.dev()["packages"]["com.vivo.browser"]["enabled"] == 3, "  ... browser disabled again")
    rr = env.run_dir(did, "_reconcile")
    rc, o = env.run("finish", "--run", os.path.basename(rr))
    check(rc == 0, "finish after reconcile")
    rc, o = env.run("reconcile")
    check("COMPLIANT: nothing to re-apply" in o, "compliant again after the re-run")
    # undo everything from the FIRST run via its rollback.sh (newest first, executed like a user would)
    run_rollback(env, rr)
    run_rollback(env, rd)
    d = env.dev()
    P = d["packages"]
    check(P["com.vivo.magazine"]["enabled"] == 1 and P["com.vivo.browser"]["enabled"] == 1, "rollback: disabled apps enabled again")
    check(P["com.vivo.appstore"]["notif_granted"] is True and P["com.vivo.appstore"]["notif_flags"] == "", "rollback: store notification permission restored and unlocked")
    check("RUN_ANY_IN_BACKGROUND" not in P["com.vivo.appstore"]["appops"], "rollback: store app-ops back to default")
    check(P["com.vivo.game"]["appops"].get("SYSTEM_ALERT_WINDOW") == "allow", "rollback: overlay permission back to its recorded mode (allow)")
    check(P["com.bbk.iqoo.logsystem"]["bucket"] == 10, "rollback: standby bucket back to its recorded value (active)")
    check(d["settings"]["global"]["wifi_scan_always_enabled"] == "1" and d["settings"]["secure"]["switch_quick_app_service"] == "1", "rollback: settings restored to recorded values")
    check(P["com.ss.android.ugc.aweme"].get("deleted") is True, "rollback: † app stays gone (expected; reinstall from the store)")
    # set-keep and restore
    rc, o = env.run("set-keep", "--package", "com.vivo.browser", "--device-id", did)
    ds = json.load(open(os.path.join(env.root, "devices", did, "desired_state.json"), encoding="utf-8"))
    check(rc == 0 and "com.vivo.browser" in ds["protected_overrides"], "set-keep adds the package to protected_overrides")
    rc, o = env.run("snapshot")
    rd3 = env.run_dir(did)
    run3 = json.load(open(os.path.join(rd3, "run.json"), encoding="utf-8"))
    p3 = dict(base, run_id=run3["run_id"], snapshot_sha256=run3["snapshot_sha256"], items=[{"id": "R1", "package": "com.vivo.browser", "action": "disable", "group": "R"}])
    json.dump(p3, open(bp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", bp)
    check(rc == 2 and "protected_overrides" in o, "a kept package is refused in later plans")
    # stale plan for a different snapshot
    json.dump(dict(good), open(bp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", bp)
    check(rc == 2 and "different snapshot" in o, "a plan made for an older snapshot is refused")


def scenario_coloros(env):
    print("\n--- Scenario 2: OnePlus Pad Pro ColorOS 16 CN, app-ops blocked, network profile B ---")
    env.use_device(coloros_state())
    rc, o = env.run("doctor")
    check(rc == 0 and "chain3    : available" in o and "Shizuku   : not running" in o, "doctor reports chain3 and that Shizuku is not running")
    rc, o = env.run("shizuku-start")
    check(rc == 0 and "lib/arm64/libshizuku.so" in o and "Shizuku is running" in o, "shizuku-start finds the install-specific libshizuku.so path and starts Shizuku")
    rc, o = env.run("snapshot", "--profile", "B")
    check(rc == 0 and "Disable permission monitoring" in o, "snapshot prints the ColorOS platform notes")
    did = "oneplus_opd2404"
    rd = env.run_dir(did)
    run = json.load(open(os.path.join(rd, "run.json"), encoding="utf-8"))
    rows = open(os.path.join(rd, "snapshot", "packages.csv"), encoding="utf-8").read()
    check(re.search(r"com\.oplus\.olc,.*,1000,android\.uid\.system,no,", rows) is not None, "system-UID package marked not blockable by chain3")
    plan = {"plan_schema": "molt-plan/1", "device_id": did, "run_id": run["run_id"], "snapshot_sha256": run["snapshot_sha256"],
            "network_profile": "B", "if_refused": "suspend", "approval_text": "selftest",
            "items": [
                {"id": "A1", "package": "com.heytap.pictorial", "action": "disable", "group": "A1"},
                {"id": "A2", "package": "com.heytap.market", "action": "uninstall", "group": "A4", "network_block": True},
                {"id": "A3", "package": "com.opos.ads", "action": "disable", "group": "A2", "network_block": True},
                {"id": "R1", "package": "com.nearme.gamecenter", "action": "uninstall", "group": "R"},
                {"id": "R2", "package": "com.oplus.olc", "action": "bg_restrict", "group": "R", "network_block": True}]}
    pp = os.path.join(env.root, "plan_b.json")
    json.dump(plan, open(pp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", pp)
    check(rc == 2 and "Google Play is not installed" in o, "no Google Play: uninstalling the app store is refused (stores may only be muted)")
    plan["items"][1]["action"] = "mute"
    json.dump(plan, open(pp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", pp)
    check(rc == 0, "profile B plan accepted")
    rc, o = env.run("apply", "--execute")
    d = env.dev()["packages"]
    check(d["com.heytap.pictorial"]["enabled"] == 3, "A1 lock-screen magazine disabled")
    check(d["com.heytap.market"]["notif_granted"] is False, "A4 store refused -> muted (permission revoke works even though app-ops are blocked)")
    check(d["com.opos.ads"].get("suspended") is True, "disable silently refused ('new state: enabled') + app-ops blocked -> suspended (policy suspend)")
    check(d["com.nearme.gamecenter"].get("deleted") is True, "/my_stock/del-app game center uninstalled")
    res = json.load(open(os.path.join(rd, "results.json"), encoding="utf-8"))
    check(res["appops_blocked"] is True, "results record that this ROM blocks app-op changes")
    check(open(os.path.join(rd, "shizuwall_targets.txt"), encoding="utf-8").read().split() == ["com.heytap.market", "com.opos.ads"],
          "ShizuWall targets: apps that can still run (muted store, and suspended ads app because suspension can reset), system-UID olc excluded")
    check(any("system or shared UID" in x[1] for x in res["network_skipped"]), "system-UID app reported as impossible to network-block")
    rc, o = env.run("finish", "--skip-wait")
    check(rc == 0, "finish on ColorOS")
    rj = json.load(open(os.path.join(rd, "run.json"), encoding="utf-8"))
    rj["status"] = "finishing"
    json.dump(rj, open(os.path.join(rd, "run.json"), "w", encoding="utf-8"))
    boots = env.dev().get("boots", 0)
    rc2, o2 = env.run("finish", "--skip-wait")
    check(rc2 == 0 and env.dev().get("boots", 0) == boots and "will NOT restart it again" in o2, "finish started twice (e.g. a tool time-out) never restarts the device a second time")
    if rc != 0:
        print(o[-2500:])
    check(env.dev()["packages"]["com.opos.ads"].get("suspended") is True, "suspension reset by the restart was re-applied once")
    ds = json.load(open(os.path.join(env.root, "devices", did, "desired_state.json"), encoding="utf-8"))
    check(ds["packages"].get("com.opos.ads", {}).get("desired_action") == "suspend", "suspension recorded in desired_state")
    check(ds.get("appops_blocked") is True, "desired_state remembers that this ROM blocks app-op writes")
    rc, o = env.run("reconcile")
    check("network profile B blocks are missing" in o and "COMPLIANT: nothing" not in o, "profile B: never says COMPLIANT while ShizuWall blocks are missing")
    env.patch(lambda st: st.update({"net_blocked": ["com.heytap.market", "com.opos.ads"]}))
    rc, o = env.run("reconcile")
    check("COMPLIANT: nothing to re-apply" in o, "ColorOS with blocked app-ops: compliant right after finish (only achieved parts are checked)")
    env.patch(lambda st: st["packages"]["com.opos.ads"].update({"suspended": False}))
    rc, o = env.run("reconcile")
    check("com.opos.ads: wanted suspend, suspension was reset" in o, "a reset suspension is detected as REGRESSED")
    rc, o = env.run("reconcile", "--execute")
    check(rc == 0 and env.dev()["packages"]["com.opos.ads"].get("suspended") is True, "reconcile --execute suspends it again")
    rr = env.run_dir(did, "_reconcile")
    env.run("finish", "--run", os.path.basename(rr), "--skip-wait")
    rc, o = env.run("reconcile")
    check("com.heytap.market: blocked" in o, "reconcile reads the live chain3 block state (real 'pkg:deny' format)")
    env.patch(lambda st: st.update({"net_blocked": []}))
    rc, o = env.run("reconcile")
    check("NOT blocked" in o and "Auto-enable firewall when Shizuku starts" in o, "reconcile explains what to do when ShizuWall blocks were lost at restart")
    rc, o = env.run("snapshot", "--profile", "A")
    md = open(os.path.join(env.run_dir(did), "drift_report.md"), encoding="utf-8").read()
    check(rc == 0 and "Switching to network profile A" in md and "Network profile B: ShizuWall" not in md,
          "switching B to A (Part SA): the re-run's drift report does not ask to re-enable the old ShizuWall blocks")
    rc, o = env.run("reconcile")
    check("network profile B blocks are missing" in o, "reconcile (no profile given) still checks ShizuWall blocks while the approved state is profile B")


def scenario_errors(env):
    print("\n--- Scenario 3: connection safety checks ---")
    st = vivo_state()
    env.use_device(st)
    env.patch(lambda s: s.update({"device_count": 2}))
    rc, o = env.run("snapshot")
    check(rc == 2 and "More than one device" in o, "two devices connected -> stop")
    env.patch(lambda s: s.update({"device_count": 1, "unauthorized": True}))
    rc, o = env.run("snapshot")
    check(rc == 2 and "NOT authorized" in o, "unauthorized device -> stop with the Allow instruction")
    env.patch(lambda s: s.update({"unauthorized": False, "owners": [{"kind": "device", "user": 0, "package": "com.corp.mdm"}]}))
    rc, o = env.run("snapshot", "--skip-upstream")
    check(rc == 2 and "com.corp.mdm" in o and "IT department" in o, "device with a device owner -> stop, and the app is named")
    env.patch(lambda s: s.update({"owners": []}))
    rc, o = env.run("reconcile", "--device-id", "oneplus_opd2404")
    check(rc == 2 and "registered for model" in o, "reconcile with another device's id -> stop (model mismatch)")
    fixture_upstream(env.fx, variant=2)
    rc, o = env.run("upstream")
    check(rc == 0 and "changed" in o, "a changed UAD-ng list is detected")
    check(len(os.listdir(os.path.join(env.root, "upstream", "history"))) >= 1, "the earlier UAD-ng list is archived")


def scenario_safety(env):
    print("\n--- Scenario 4: interruption, rollback awareness, new-package tracking, OriginOS 7 ---")
    env.use_device(vivo_state())
    env.run("snapshot", "--profile", "A")
    did = "vivo_v2547a"
    rd = env.run_dir(did)
    run = json.load(open(os.path.join(rd, "run.json"), encoding="utf-8"))
    plan = {"plan_schema": "molt-plan/1", "device_id": did, "run_id": run["run_id"], "snapshot_sha256": run["snapshot_sha256"],
            "network_profile": "A", "if_refused": "restrict", "approval_text": "selftest",
            "items": [{"id": "A1", "package": "com.vivo.magazine", "action": "disable", "group": "A1"},
                      {"id": "C1", "package": "com.taobao.taobao", "action": "bg_restrict", "group": "C"},
                      {"id": "R2", "package": "com.vivo.expertthing", "action": "disable", "group": "R"},
                      {"id": "R9", "package": "com.vivo.weather", "action": "disable", "group": "R"}]}
    pp = os.path.join(env.root, "plan_s.json")
    json.dump(plan, open(pp, "w", encoding="utf-8"))
    env.run("save-plan", "--file", pp)
    # simulate a USB disconnect in the middle of the run: the mock refuses everything for com.vivo.browser
    env.patch(lambda st: st.update({"disconnect_on": "com.vivo.expertthing"}))
    rc, o = env.run("apply", "--execute")
    check(rc == 2 and "disconnected" in o, "a disconnect stops the run with a clear message")
    env.patch(lambda st: st.update({"disconnect_on": ""}))
    rc, o = env.run("apply", "--execute")
    check(rc == 0 and "Resuming" in o, "running apply --execute again resumes the interrupted run")
    rb = json.load(open(os.path.join(rd, "rollback.json"), encoding="utf-8"))
    pk = [e["package"] for e in rb["entries"]]
    check("com.vivo.magazine" in pk and "com.taobao.taobao" in pk and "com.vivo.expertthing" in pk,
          "undo lines written before the interruption are kept after resuming")
    env.run("finish", "--skip-wait")
    # rollback by the user, then reconcile must not re-apply it
    run_rollback(env, rd)
    rc, o = env.run("reconcile")
    check("ROLLED_BACK_BY_USER" in o and "COMPLIANT: nothing to re-apply" in o, "after the user runs rollback, reconcile does not offer to re-apply it")
    if "COMPLIANT: nothing to re-apply" not in o:
        print(o[o.find("REGRESSED"):][:1500])
    os.remove(os.path.join(rd, "ROLLED_BACK.txt"))
    # restore one package without --keep removes it from the approved state
    env.run("snapshot", "--profile", "A")
    rc, o = env.run("restore", "--package", "com.vivo.weather")
    ds = json.load(open(os.path.join(env.root, "devices", did, "desired_state.json"), encoding="utf-8"))
    check("com.vivo.weather" not in ds["packages"], "restore without --keep removes the package from the approved state")
    # an OTA adds a package; reconcile + finish must NOT make it 'known'
    subprocess.run(MOCK + ["--state", env.state, "--hook", "ota"])
    env.patch(lambda st: st["packages"]["com.vivo.magazine"].update({"enabled": 0}))
    env.run("reconcile", "--execute")
    rr = env.run_dir(did, "_reconcile")
    env.run("finish", "--run", os.path.basename(rr), "--skip-wait")
    rc, o = env.run("reconcile")
    check("- com.vivo.newpromo" in o, "a new package stays NEW_SINCE_LAST_RUN after a reconcile run (never silently absorbed)")
    # a bucket lifted by opening the app is a note, not drift
    env.patch(lambda st: st["packages"]["com.taobao.taobao"].update({"bucket": 10}))
    rc, o = env.run("reconcile")
    check("opening the app lifts it" in o and "com.taobao.taobao: wanted" not in o, "an app opened by the user (bucket lifted) is a note, not drift")
    # second space / other user active -> stop
    env.patch(lambda st: st.update({"current_user": 999}))
    rc, o = env.run("doctor")
    check(rc == 2 and "another user" in o, "device in second space / another user -> stop")
    env.patch(lambda st: st.update({"current_user": 0}))
    # MAJOR upgrade: reconcile --execute refused
    env.patch(lambda st: st["props"].update({"ro.build.version.sdk": "37", "ro.build.version.release": "17", "ro.build.display.id": "PD2547_A_17.1.9.2"}))
    env.patch(lambda st: st["packages"]["com.vivo.expertthing"].update({"enabled": 0}))
    rc, o = env.run("reconcile", "--execute")
    check(rc == 2 and "MAJOR upgrade" in o, "reconcile refuses to re-apply automatically after a MAJOR upgrade")


def scenario_originos7(env):
    print("\n--- Scenario 5: OriginOS 7 (Android 17): every vivo system-app action refused ---")
    st = vivo_state()
    st["props"].update({"ro.build.version.sdk": "37", "ro.build.version.release": "17", "ro.vivo.os.build.display.id": "OriginOS 7",
                        "ro.build.display.id": "PD2547C_A_17.1.9.2.W10"})
    st["a17_root_only"] = True
    st["no_pss"] = True
    for name, p in st["packages"].items():
        if p.get("system") and not name.startswith("com.google") and name != "com.android.vending":
            p["refuse_disable"] = "noroot"
            p["refuse_suspend"] = True
    env.use_device(st)
    shutil.rmtree(os.path.join(env.root, "devices"), ignore_errors=True)
    rc, o = env.run("snapshot", "--profile", "A")
    check(rc == 0 and "OriginOS 7" in o and "Cannot suspend" in o, "snapshot explains what OriginOS 7 refuses")
    did = "vivo_v2547a"
    rd = env.run_dir(did)
    run = json.load(open(os.path.join(rd, "run.json"), encoding="utf-8"))
    plan = {"plan_schema": "molt-plan/1", "device_id": did, "run_id": run["run_id"], "snapshot_sha256": run["snapshot_sha256"],
            "network_profile": "A", "if_refused": "suspend", "approval_text": "selftest",
            "items": [{"id": "A1", "package": "com.vivo.magazine", "action": "disable", "group": "A1"},
                      {"id": "R1", "package": "com.ss.android.ugc.aweme", "action": "uninstall", "group": "R"},
                      {"id": "R2", "package": "com.vivo.browser", "action": "uninstall", "group": "R"}],
            "settings": [{"id": "S1", "namespace": "secure", "key": "switch_quick_app_service", "value": "0"}]}
    pp = os.path.join(env.root, "plan_o7.json")
    json.dump(plan, open(pp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", pp)
    rc, o = env.run("apply", "--execute")
    d = env.dev()["packages"]
    check(d["com.ss.android.ugc.aweme"].get("deleted") is True, "partner app (†) still uninstalls on OriginOS 7")
    check(d["com.vivo.browser"]["installed"] and d["com.vivo.browser"]["appops"].get("RUN_ANY_IN_BACKGROUND") == "ignore",
          "system app: uninstall refused (only root...) -> disable refused -> background-restricted")
    check(d["com.vivo.magazine"].get("suspended") is not True and d["com.vivo.magazine"]["appops"].get("RUN_IN_BACKGROUND") == "ignore",
          "suspend also refused -> background restriction kept as the result")
    check(env.dev()["settings"]["secure"]["switch_quick_app_service"] == "0", "Quick App switch applied on OriginOS 7")
    rc, o = env.run("finish", "--skip-wait")
    rep = open(os.path.join(rd, "report.md"), encoding="utf-8").read()
    check(rc == 0 and "RAM used by removed/disabled apps (PSS) | not measured" in rep, "no PSS section in meminfo -> report says 'not measured' (never 0.0 MB)")


def scenario_fresh(env):
    print("\n--- Scenario 6: snapshot as the very first command on a fresh workspace ---")
    for d in ("devices", "upstream"):
        shutil.rmtree(os.path.join(env.root, d), ignore_errors=True)
    env.use_device(vivo_state())
    rc, o = env.run("snapshot", "--profile", "A")
    check(rc == 0 and "REVIEW BUNDLE" in o, "snapshot works before init on a fresh workspace")
    sp = os.path.join(env.root, "config", "settings.json")
    s = json.load(open(sp, encoding="utf-8"))
    keep_cmd = s.get("adb_command")
    s.setdefault("shizuwall", {})["_mode_help"] = "OLD help text (see the manual before switching)."
    s["shizuwall"]["mode"] = "manual"
    json.dump(s, open(sp, "w", encoding="utf-8"))
    rc, o = env.run("init")
    s2 = json.load(open(sp, encoding="utf-8"))
    check(rc == 0 and "see the manual before switching" not in json.dumps(s2) and s2.get("adb_command") == keep_cmd and s2["shizuwall"]["mode"] == "manual",
          "init on an older settings.json refreshes the help texts and keeps the user's values")


def plan_for(env, did, items, settings=None, policy="restrict", profile="A"):
    """Snapshot, save a plan and return the run folder."""
    env.run("snapshot", "--profile", profile, "--device-id", did)
    rd = env.run_dir(did)
    run = json.load(open(os.path.join(rd, "run.json"), encoding="utf-8"))
    plan = {"plan_schema": "molt-plan/1", "device_id": did, "run_id": run["run_id"], "snapshot_sha256": run["snapshot_sha256"],
            "network_profile": profile, "if_refused": policy, "approval_text": "selftest", "items": items, "settings": settings or []}
    pp = os.path.join(env.root, "plan_%s.json" % run["run_id"])
    json.dump(plan, open(pp, "w", encoding="utf-8"))
    rc, o = env.run("save-plan", "--file", pp)
    if rc:
        print(o)
    return rd


def state_of(env, did):
    return json.load(open(os.path.join(env.root, "devices", did, "desired_state.json"), encoding="utf-8"))


def scenario_regressions():
    print("\n--- Scenario 7: every defect found in cndebloat 1.0.1 ---")
    magazine = {"id": "A1", "package": "com.vivo.magazine", "action": "disable", "group": "A1"}
    browser = {"id": "R1", "package": "com.vivo.browser", "action": "disable", "group": "R"}
    did = "vivo_v2547a"
    env = Env()
    try:
        env.use_device(vivo_state())
        # rollback of the original run after a reconcile run
        env.run("snapshot", "--profile", "A", "--device-id", did)
        rd = plan_for(env, did, [magazine, browser], [{"id": "S1", "namespace": "global", "key": "wifi_scan_always_enabled", "value": "0"}])
        env.run("apply", "--execute")
        # the restart is followed by a locked screen
        env.patch(lambda s: s.update({"locked": True}))
        rc, o = env.run("finish", "--skip-wait")
        boots = env.dev()["boots"]
        check(rc == 2 and "not unlocked" in o, "finish waits for the first unlock after the restart")
        env.patch(lambda s: s.update({"locked": False}))
        rc, o = env.run("finish", "--skip-wait")
        check(rc == 0 and env.dev()["boots"] == boots, "  ... and continues without a second restart")
        env.patch(lambda s: s["packages"]["com.vivo.browser"].update({"enabled": 0}))
        env.run("reconcile", "--execute")
        env.run("finish", "--run", os.path.basename(env.run_dir(did, "_reconcile")), "--skip-wait")
        check(len(state_of(env, did)["packages"]["com.vivo.browser"]["run_ids"]) == 2, "the state remembers every run that holds undo lines")
        # a rollback in which every command fails
        env.patch(lambda s: s.update({"shell_broken": True}))
        rc, o = run_rollback(env, rd)
        check(rc == 1 and not os.path.exists(os.path.join(rd, "ROLLED_BACK.txt")), "rollback that cannot reach the device: error code, no success marker")
        env.patch(lambda s: s.update({"shell_broken": False}))
        gone = env.dev()["packages"]["com.vivo.magazine"]
        env.patch(lambda s: s["packages"]["com.vivo.browser"].update({"refuse_enable": True}))
        rc, o = run_rollback(env, rd)
        check(rc == 2 and "1 failed" in o and os.path.exists(os.path.join(rd, "ROLLED_BACK_PARTLY.txt")), "rollback with one failed line: says so and exits with 2")
        os.remove(os.path.join(rd, "ROLLED_BACK_PARTLY.txt"))
        env.patch(lambda s: s["packages"]["com.vivo.browser"].pop("refuse_enable"))
        rc, o = run_rollback(env, rd)
        check(rc == 0 and os.path.exists(os.path.join(rd, "ROLLED_BACK.txt")) and gone is not None, "rollback without errors: exit 0 and the marker")
        rc, o = env.run("reconcile")
        check("ROLLED_BACK_BY_USER" in o and "com.vivo.browser: wanted" not in o, "after that rollback, an earlier reconcile run does not bring the change back")
        # approving it again makes it count again
        plan_for(env, did, [browser])
        env.run("apply", "--execute")
        env.run("finish", "--skip-wait")
        env.patch(lambda s: s["packages"]["com.vivo.browser"].update({"enabled": 0}))
        rc, o = env.run("reconcile")
        check("com.vivo.browser: wanted disable" in o, "a new approval after the rollback is tracked again")
        # same model, other device
        twin = vivo_state()
        twin["serial"] = "MOCKSERIAL0009"
        env.use_device(twin)
        rc, o = env.run("reconcile", "--execute")
        check(rc == 2 and "vivo_v2547a_2" in o and env.dev()["packages"]["com.vivo.browser"]["enabled"] == 0, "a second device of the same model gets its own state")
        rc, o = env.run("reconcile", "--execute", "--device-id", did)
        check(rc == 2 and "another V2547A" in o, "  ... and cannot use the first one's id")
        check("MOCKSERIAL" not in open(env.settings_path, encoding="utf-8").read(), "  ... without the serial number being stored")
        # settings and downloaded apps in restore
        env.use_device(vivo_state())
        env.run("doctor")
        plan_for(env, did, [{"id": "R2", "package": "com.ss.android.ugc.aweme", "action": "uninstall", "group": "R"}],
                 [{"id": "S1", "namespace": "global", "key": "wifi_scan_always_enabled", "value": "0"}])
        env.run("apply", "--execute")
        env.run("finish", "--skip-wait")
        rc, o = env.run("restore", "--setting", "wifi_scan_always_enabled")
        check(rc == 0 and env.dev()["settings"]["global"]["wifi_scan_always_enabled"] == "1" and "wifi_scan_always_enabled" not in state_of(env, did)["settings"], "restore works for one setting")
        rc, o = env.run("restore", "--package", "com.ss.android.ugc.aweme")
        check(rc == 1 and "from its app store" in o, "restore of a downloaded app says how to get it back")
        plan_for(env, did, [browser])
        env.run("apply", "--execute")
        env.run("finish", "--skip-wait")
        env.patch(lambda s: s["packages"]["com.vivo.browser"].update({"refuse_enable": True}))
        rc, o = env.run("restore", "--package", "com.vivo.browser")
        check(rc == 2 and "com.vivo.browser" in state_of(env, did)["packages"], "a failed restore reports the error and keeps the state")
        env.patch(lambda s: s["packages"]["com.vivo.browser"].pop("refuse_enable"))
        # a dependant that is already off
        env.patch(lambda s: s["packages"]["com.vivo.dep.user"].update({"enabled": 3}))
        plan_for(env, did, [{"id": "R4", "package": "com.vivo.dep.base", "action": "disable", "group": "R"}])
        env.run("apply", "--execute")
        check(env.dev()["packages"]["com.vivo.dep.base"]["enabled"] == 3, "a dependant that is already disabled no longer keeps a package")
        # an update that changes only the incremental version
        rd = plan_for(env, did, [magazine])
        env.patch(lambda s: s["props"].update({"ro.build.version.incremental": "changed"}))
        rc, o = env.run("apply", "--execute")
        check(rc == 2 and "build changed" in o, "an update that keeps the display id is noticed")
        # forecast in the dry run
        env.patch(lambda s: (s["props"].update({"ro.build.version.sdk": "37", "ro.vivo.os.build.display.id": "OriginOS 7"})))
        plan_for(env, did, [dict(magazine, action="uninstall")])
        rc, o = env.run("apply")
        check("expected: OriginOS 7 refuses to uninstall" in o, "the dry run says what the ROM is expected to refuse")
        # user rules survive an update of the shipped rules
        json.dump({"exact": ["com.vivo.game"]}, open(os.path.join(env.root, "config", "protect_user.json"), "w", encoding="utf-8"))
        env.run("snapshot", "--profile", "A")
        check(re.search(r"com\.vivo\.game,.*hard denylist", open(os.path.join(env.run_dir(did), "snapshot", "packages.csv"), encoding="utf-8").read()) is not None, "the user's own protection rules are added to the shipped ones")
    finally:
        env.cleanup()
    env = Env()
    try:
        # network targets
        did = "oneplus_opd2404"
        env.use_device(coloros_state())
        env.run("snapshot", "--profile", "B")
        plan_for(env, did, [{"id": "A2", "package": "com.heytap.market", "action": "mute", "group": "A4", "network_block": True}], profile="B")
        env.run("apply", "--execute")
        env.run("finish", "--skip-wait")
        check(state_of(env, did)["network_targets"] == ["com.heytap.market"], "network target recorded")
        undo = open(os.path.join(env.run_dir(did), "rollback.sh"), encoding="utf-8").read()
        check("pm grant" in undo and "appops set" not in undo, "no undo line is kept for a change that the ROM refused")
        env.run("restore", "--package", "com.heytap.market")
        check(state_of(env, did)["network_targets"] == [], "restore also removes the network target")
        rc, o = env.run("reconcile")
        check("COMPLIANT: nothing to re-apply" in o, "  ... so the profile can become compliant again")
        # an incomplete scan
        env.patch(lambda s: s.update({"list_broken": True}))
        rc, o = env.run("reconcile")
        check(rc == 2 and "complete app list" in o and "REMOVED_BY_OTA" not in o, "a failed app list stops the run and is not read as removed apps")
        env.patch(lambda s: s.update({"list_broken": False}))
        # owners
        env.patch(lambda s: s.update({"owners": [{"kind": "profile", "user": 10, "package": "com.example.island"}]}))
        rc, o = env.run("doctor")
        check(rc == 0 and "manages only user 10" in o, "an app that manages only a work profile does not stop Molt")
        env.patch(lambda s: s.update({"owners": [], "policy_extra": "  Device Owner Type: 0\n  Profile Owner: null\n"}))
        rc, o = env.run("doctor")
        check(rc == 0, "extra ROM lines without a registered owner do not stop Molt")
        env.patch(lambda s: s.update({"no_list_owners": True}))
        rc, o = env.run("doctor")
        check(rc == 0, "ColorOS 17 prints nothing for dpm list-owners: the user record settles it")
        env.patch(lambda s: s.update({"no_user_dump": True}))
        rc, o = env.run("doctor")
        check(rc == 2 and "Device Owner Type: 0" in o, "an unreadable entry without any other source stops Molt and is shown")
        env.patch(lambda s: s.update({"no_user_dump": False, "policy_extra": "", "managed_flag": True}))
        rc, o = env.run("doctor")
        check(rc == 2 and "no app is named" in o, "a managed device whose ROM hides the app still stops Molt")
        env.patch(lambda s: s.update({"managed_flag": False, "no_list_owners": False, "owners": [{"kind": "device", "user": 0, "package": "com.example.dhizuku"}]}))
        rc, o = env.run("owners")
        check(rc == 1 and "com.example.dhizuku" in o and "--confirm-own-device" in o, "owners names the app and the way out")
        rc, o = env.run("owners", "--confirm-own-device", "com.example.other")
        check(rc == 2, "a wrong package name is not accepted")
        rc, o = env.run("owners", "--confirm-own-device", "com.example.dhizuku")
        rc2, o2 = env.run("doctor")
        check(rc == 0 and rc2 == 0 and "You confirmed" in o2, "a self-installed owner app can be confirmed once")
        env.patch(lambda s: s.update({"owners": [{"kind": "device", "user": 0, "package": "com.microsoft.windowsintune.companyportal"}]}))
        rc, o = env.run("owners", "--confirm-own-device", "com.microsoft.windowsintune.companyportal")
        check(rc == 2 and "company or school" in o, "a known company management app cannot be confirmed away")
        env.patch(lambda s: s.update({"owners": []}))
        # two commands at once
        sys.path.insert(0, os.path.dirname(HERE))
        from molt import core
        with core.workspace_lock(core.Workspace(env.root)):
            rc, o = env.run("doctor")
        check(rc == 2 and "Another Molt command" in o, "two commands cannot run at the same time")
        # no package list at all
        shutil.rmtree(os.path.join(env.root, "upstream"))
        os.remove(os.path.join(env.fx, "uad_lists.json"))
        rc, o = env.run("snapshot", "--profile", "B")
        check(rc == 0 and "The copy that ships with Molt is used" in o, "a snapshot works when the package list cannot be downloaded")
    finally:
        env.cleanup()


def scenario_without_llm():
    print("\n--- Scenario 8: from snapshot to report without an LLM and without a network ---")
    env = Env()
    try:
        env.use_device(coloros_state())
        os.remove(os.path.join(env.fx, "uad_lists.json"))
        did = "oneplus_opd2404"
        env.patch(lambda s: (s["props"].update({"ro.build.version.sdk": "37", "ro.build.version.release": "17", "ro.build.version.oplusrom.display": "17.0"}),
                             s["packages"].update({"com.unknown.oem.thing": pkg("/system/app/U/U.apk", uid=10400), "com.taobao.taobao": pkg("/my_stock/del-app/T/T.apk", system=False, uid=10401)})))
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--no-open")
        rd = env.run_dir(did)
        page = open(os.path.join(rd, "review.html"), encoding="utf-8").read()
        check(rc == 0 and "Nothing is selected yet" in o and not os.path.exists(os.path.join(rd, "plan.json")), "plan shows a review page and selects nothing by itself")
        check("com.heytap.pictorial" in page and "data:image/png;base64," in page and "http" not in re.sub(r"https?://www.w3.org\S*", "", page.split("DATA END")[1]), "the review page holds the device's apps and needs no network")
        check("com.unknown.oem.thing" in open(os.path.join(rd, "unknown_packages.json"), encoding="utf-8").read() and "com.unknown.oem.thing" in page.split("const DATA")[1].split('"unknown"')[1], "an unknown package is listed for research and offered in its own section only")
        rc, o = env.run("plan", "--code", "Remove: A9-A99")
        check(rc == 2 and "one snapshot only" in o, "ids of another review are refused")
        rc, o = env.run("plan", "--add", "com.unknown.oem.thing")
        check(rc == 2, "an unknown package cannot be added")
        rc, o = env.run("plan", "--level", "minimal", "--no-open")
        plan = json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))
        acts = {i["package"]: i["action"] for i in plan["items"]}
        check(acts.get("com.heytap.pictorial") == "disable" and acts.get("com.heytap.market") == "mute" and acts.get("com.opos.ads") == "disable" and "com.heytap.browser" not in acts, "level minimal: feeds, ads and stores")
        rc, o = env.run("plan", "--level", "recommended", "--no-open")
        acts = {i["package"]: i["action"] for i in json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))["items"]}
        check("com.heytap.browser" in acts and "com.taobao.taobao" not in acts, "level recommended: adds safe leftovers, never a downloaded app")
        ids = re.findall(r'"id": "(\w\d+)",\s+"name": "Taobao"', page)
        rc, o = env.run("plan", "--level", "recommended", "--code", "Remove: %s | If refused: restrict" % ids[0], "--skip", "com.heytap.browser", "--no-open")
        acts = {i["package"]: i["action"] for i in json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))["items"]}
        check(acts.get("com.taobao.taobao") == "uninstall" and "com.heytap.browser" not in acts, "the code of the page adds an app, and skip leaves one out")
        env.run("apply")
        rc, o = env.run("apply", "--execute")
        rc2, o2 = env.run("finish", "--skip-wait")
        rep = open(os.path.join(rd, "report.md"), encoding="utf-8").read()
        check(rc == 0 and rc2 == 0 and env.dev()["packages"]["com.heytap.pictorial"]["enabled"] == 3 and "Check these on the device" in rep, "apply, finish and report work with that plan")
        rc, o = env.run("reconcile")
        check(rc == 0 and "COMPLIANT: nothing to re-apply" in o, "drift check works with that plan")
        # an app that the user restored is not suggested again
        env.run("restore", "--package", "com.heytap.pictorial")
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--level", "minimal", "--no-open")
        text = open(os.path.join(env.run_dir(did), "review.md"), encoding="utf-8").read()
        check(rc == 0 and "Nothing to change" in o and not os.path.exists(os.path.join(env.run_dir(did), "plan.json")), "an app that the user restored is not selected again, and applied changes are not planned twice")
        check("App Market: Silent, changed by Molt" in text or re.search(r": Silent, changed by Molt \(`com.heytap.market`\)", text), "  ... the review names what is in place and who did it")
        # unknown apps: limits, locks, prompt and answer
        env.patch(lambda s: s["packages"].update({"com.unknown.oem.sync": pkg("/system/app/S/S.apk", uid=10410), "com.unknown.oem.core": pkg("/system/priv-app/K/K.apk", uid=1000, shared_user="android.uid.system"),
                                                  "com.unknown.oem.always": pkg("/system/app/W/W.apk", uid=10411, persistent=True), "com.unknown.oem.skin": pkg("/product/overlay/O.apk", uid=10412),
                                                  "com.unknown.mine": pkg("/data/app/m/base.apk", system=False, uid=10413)}))
        env.run("snapshot", "--profile", "A")
        rd = env.run_dir(did)
        rc, o = env.run("unknown", "--copy")
        ask = open(os.path.join(rd, "unknown_prompt.txt"), encoding="utf-8").read()
        check(rc == 0 and "com.unknown.oem.thing" in ask and "(OPD2404)" in ask and env.dev()["serial"] not in ask and "com.unknown.mine" not in ask, "unknown writes a prompt without the serial number and without the apps that the owner installed")
        check(all(re.search(re.escape(p) + r"\s+\(", o) for p in ("com.unknown.oem.core", "com.unknown.oem.always", "com.unknown.oem.skin")), "parts that share the system identity, always run or are overlays are locked")
        for p in ("com.unknown.oem.core", "com.unknown.oem.always", "com.unknown.oem.skin"):
            rc, o = env.run("plan", "--limit", p, "--no-open")
            check(rc == 2 and "stays as it is" in o, "  ... %s gets no action" % p)
        rc, o = env.run("plan", "--turn-off", "com.unknown.oem.thing,com.unknown.oem.sync", "--no-open")
        check(rc == 2 and "one unknown system app per run" in o, "two unknown system apps cannot be turned off in one run")
        rc, o = env.run("plan", "--turn-off", "com.oplus.camera", "--no-open")
        check(rc == 2, "a protected package is not an unknown app")
        rc, o = env.run("plan", "--turn-off", "com.unknown.oem.thing", "--limit", "com.unknown.oem.sync", "--no-open")
        plan = json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))
        acts = {i["package"]: (i["action"], i["group"]) for i in plan["items"]}
        check(rc == 0 and acts == {"com.unknown.oem.thing": ("disable", "U"), "com.unknown.oem.sync": ("bg_restrict", "U")}, "an unknown app can be turned off or limited, and is never uninstalled")
        bad = dict(plan, items=[dict(i, action="uninstall") for i in plan["items"]])
        bp = os.path.join(env.root, "bad.json")
        json.dump(bad, open(bp, "w", encoding="utf-8"))
        rc, o = env.run("save-plan", "--file", bp)
        check(rc == 2 and "may only be limited or turned off" in o, "  ... also when a plan comes from outside")
        env.run("plan", "--code", "Limit unknown: U1 | Turn off unknown: U2", "--no-open")
        check(len(json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))["items"]) == 2, "the code of the page carries the choices for unknown apps")
        env.run("plan", "--turn-off", "com.unknown.oem.thing", "--limit", "com.unknown.oem.sync", "--no-open")
        env.run("apply", "--execute")
        rc, o = env.run("finish", "--skip-wait")
        check(rc == 0 and env.dev()["packages"]["com.unknown.oem.thing"]["enabled"] == 3, "the change is applied and checked")
        rc, o = env.run("restore", "--package", "com.unknown.oem.thing")
        check(rc == 0 and env.dev()["packages"]["com.unknown.oem.thing"]["enabled"] != 3, "  ... and undone")
        env.run("snapshot", "--profile", "A")
        rd = env.run_dir(did)
        env.run("plan", "--no-open")
        text = open(os.path.join(rd, "review.md"), encoding="utf-8").read()
        check("`com.unknown.oem.sync`: Now: Limited, changed by Molt" in text and "com.unknown.oem.sync" in open(os.path.join(rd, "review.html"), encoding="utf-8").read().split('"unknown"')[1], "a limited unknown app shows its state and can still be researched or turned off")
        answer = os.path.join(env.root, "answer.txt")
        open(answer, "w", encoding="utf-8").write("Here is the list [1]:\n```json\n" + json.dumps([
            {"package": "com.unknown.oem.thing", "name": "Offer <b>sync</b>", "does": "Loads offers.", "lose": "Offers.", "kind": "ads", "safe": "yes", "source": "https://example.com/a"},
            {"package": "com.unknown.oem.sync", "name": "Pen helper", "does": "Pairs the pen.", "lose": "The pen.", "kind": "system", "safe": "no", "source": "https://example.com/b"},
            {"package": "com.unknown.mine", "name": "Mine", "does": "A game.", "lose": "The game.", "kind": "feature", "safe": "yes", "source": ""},
            {"package": "com.oplus.camera", "name": "Camera", "does": "Ads.", "lose": "Nothing.", "kind": "ads", "safe": "yes", "source": "https://example.com/c"}]) + "\n```\nDone.")
        rc, o = env.run("unknown", "--add-answer", answer)
        lib = json.load(open(os.path.join(env.root, "config", "catalog_user.json"), encoding="utf-8"))
        check(rc == 0 and [e["match"] for e in lib["entries"]] == ["com.unknown.oem.thing"] and len(lib["notes"]) == 1 and "com.oplus.camera: not an unknown app" in o, "the answer is added, and it cannot name a protected package")
        rc, o = env.run("plan", "--level", "recommended", "--no-open")
        acts = {i["package"] for i in json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))["items"]}
        page = open(os.path.join(rd, "review.html"), encoding="utf-8").read()
        check(not acts & {"com.unknown.oem.thing", "com.unknown.oem.sync", "com.unknown.mine"} and "Offer <b>sync" in page, "an added app is offered with its description and never selected in advance")
        rc, o = env.run("plan", "--limit", "com.unknown.oem.sync", "--no-open")
        check(rc == 2 and "research says to keep it" in o, "an app that research calls unsafe is locked")
        open(answer, "w", encoding="utf-8").write("I could not find anything.")
        rc, o = env.run("unknown", "--add-answer", answer)
        check(rc == 2 and "No list was found" in o, "an answer without a list is refused")
        os.remove(os.path.join(env.root, "config", "catalog_user.json"))
        # research from outside
        good = {"schema": "molt-catalog/1", "entries": [{"match": "com.unknown.oem.sync", "name": "Thing", "group": "R", "action": "disable", "level": 2, "risk": "safe", "does": "Test.", "lose": "Nothing.", "evidence": "proven-cn", "source": "test"},
                                                        {"match": "com.oplus.appplatform", "name": "Camera", "group": "R", "action": "disable", "level": 0, "risk": "use", "does": "Test.", "lose": "Camera.", "evidence": "unverified", "source": "test"}]}
        cp = os.path.join(env.root, "cat.json")
        json.dump(good, open(cp, "w", encoding="utf-8"))
        rc, o = env.run("catalog", "--add-file", cp)
        check(rc == 0 and "Not added, because the protection rules cover it: com.oplus.appplatform" in o, "researched packages can be added, but not against the protection rules")
        env.run("plan", "--level", "recommended", "--no-open")
        acts = [i["package"] for i in json.load(open(os.path.join(env.run_dir(did), "plan.json"), encoding="utf-8"))["items"]]
        check("com.unknown.oem.sync" in acts, "  ... and the next plan uses them")
        good["entries"][0].update({"evidence": "unverified"})
        json.dump(good, open(cp, "w", encoding="utf-8"))
        rc, o = env.run("catalog", "--add-file", cp)
        check(rc == 2 and "only a safe and verified entry" in o, "an unverified entry cannot select itself")
    finally:
        env.cleanup()
    env = Env()
    try:
        # a device that did not exist when Molt was written
        st = coloros_state()
        st["serial"] = "MOCKSERIAL0077"
        st["props"] = {"ro.product.manufacturer": "Acme", "ro.product.brand": "Acme", "ro.product.model": "A-99", "ro.build.version.release": "19", "ro.build.version.sdk": "39", "ro.build.display.id": "ACME19"}
        st["appops_blocked"], st["reset_buckets_on_boot"] = False, True
        st["packages"].update({"com.acme.magazine": pkg("/system/app/M/M.apk", uid=10500), "com.facebook.appmanager": pkg("/system/app/F/F.apk", uid=10501),
                               "com.acme.radio": pkg("/system/app/R/R.apk", uid=10502), "com.shop.busy": pkg("/data/app/x/base.apk", system=False, uid=10503, cpu=55.0)})
        env.use_device(st)
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--level", "minimal", "--add", "com.shop.busy", "--no-open")
        rd = env.run_dir("acme_a_99")
        acts = {i["package"]: i["action"] for i in json.load(open(os.path.join(rd, "plan.json"), encoding="utf-8"))["items"]}
        check(rc == 0 and acts.get("com.acme.magazine") == "disable" and acts.get("com.facebook.appmanager") == "disable" and "com.acme.radio" not in acts, "an unknown brand on a future Android gets suggestions from names and the public list")
        check(acts.get("com.shop.busy") == "bg_restrict", "  ... and a limit for an app that was busy")
        env.run("apply", "--execute")
        rc, o = env.run("finish", "--skip-wait")
        check(rc == 0 and env.dev()["packages"]["com.shop.busy"]["bucket"] == 45, "  ... whose standby bucket is set again after the restart")
    finally:
        env.cleanup()


def scenario_state_and_wifi():
    print("\n--- Scenario 9: setup of each device, changes that are in place, Wi-Fi, log ---")
    env = Env()
    env.auto_setup = False
    try:
        st = coloros_state()
        st["appops_blocked"] = False
        env.use_device(st)
        did = "oneplus_opd2404"
        before = env.dev()["packages"]
        for cmd in (("snapshot",), ("reconcile",)):
            rc, o = env.run(*cmd)
            check(rc == 2 and ("setup of this device is not finished" in o or "No desired_state" in o), "%s waits for the setup of the device" % cmd[0])
        env.patch(lambda s: s.update(screen=[2120, 3000, 320]))
        rc, o = env.run("doctor")
        info = json.load(open(env.settings_path, encoding="utf-8"))["devices"][did]
        check(rc == 0 and info["setup"]["limits"] == "accepted" and info["setup"]["form"] == "tablet", "doctor finishes the setup, tests a limit and recognizes a tablet")
        check(env.dev()["packages"] == before and env.dev()["shell_app"]["appops"] == {}, "  ... and leaves every app as it was")
        env.patch(lambda s: s.update(appops_blocked=True))
        rc, o = env.run("doctor")
        check(rc == 0 and "limits    : REFUSED" in o, "doctor reports a ROM that refuses limits")
        env.patch(lambda s: s.update(appops_blocked=False))
        env.run("doctor")
        env.patch(lambda s: (s["packages"]["com.heytap.pictorial"].update(enabled=3), s["settings"]["global"].update(wifi_scan_always_enabled="0"),
                             s["packages"]["com.heytap.market"].update(notif_granted=False, appops={"RUN_ANY_IN_BACKGROUND": "ignore", "RUN_IN_BACKGROUND": "ignore"})))
        rc, o = env.run("snapshot", "--profile", "A")
        env.run("plan", "--no-open")
        text = open(os.path.join(env.run_dir(did), "review.md"), encoding="utf-8").read()
        done = text.split("## No change needed")[1].split("##")[0]
        check(rc == 0 and all(x in done for x in ("com.heytap.pictorial", "com.heytap.market", "wifi_scan_always_enabled")) and "Molt" not in done, "changes made outside Molt are shown as in place")
        rc, o = env.run("plan", "--level", "minimal", "--no-open")
        plan = json.load(open(os.path.join(env.run_dir(did), "plan.json"), encoding="utf-8"))
        check({i["package"] for i in plan["items"]} == {"com.opos.ads", "com.nearme.gamecenter"}, "  ... and are not planned again")
        rc, o = env.run("plan", "--add", "com.heytap.market", "--no-open")
        check(rc == 2 and "needs no change" in o, "  ... and cannot be added by hand")
        rc, o = env.run("plan", "--code", "Settings: S1", "--no-open")
        check(rc == 2, "  ... and a setting that is in place has no id")
        # Wi-Fi
        env.patch(lambda s: s.update(wifi={"address": "192.168.1.24:37313", "pair_address": "192.168.1.24:41235", "code": "482913", "on": True}))
        rc, o = env.run("pair", "192.168.1.24:41235", "000000")
        check(rc == 2 and "Pairing failed" in o, "a wrong pairing code is reported")
        rc, o = env.run("pair", "192.168.1.24:41235", "482 913")
        check(rc == 0 and "Paired" in o, "pairing with the code of the device")
        rc, o = env.run("connect")
        check(rc == 0 and "by cable" in o, "cable and Wi-Fi of the same device count once, and the cable is used")
        env.patch(lambda s: s.update(usb=False))
        rc, o = env.run("doctor")
        check(rc == 0 and "connected by Wi-Fi" in o and "Registered new" not in o, "without the cable the same device is used over Wi-Fi")
        env.patch(lambda s: s.update(hide_serial=True))
        rc, o = env.run("doctor")
        check(rc == 2 and "which device it is" in o, "a device that hides its serial number is not guessed over Wi-Fi")
        env.patch(lambda s: s.update(hide_serial=False))
        env.patch(lambda s: s["wifi"].update(connected=False))
        rc, o = env.run("doctor")
        check(rc == 0 and "connected by Wi-Fi" in o, "a device that was used over Wi-Fi is found again by itself")
        env.run("snapshot", "--profile", "A")
        env.run("plan", "--level", "recommended", "--no-open")
        rc, o = env.run("apply", "--execute")
        boots = env.dev()["boots"] if "boots" in env.dev() else 0
        rc2, o2 = env.run("finish", "--skip-wait")
        check(rc == 0 and rc2 == 0 and env.dev()["boots"] == boots + 1 and env.dev()["wifi"]["address"].endswith(":38424"), "a whole run works over Wi-Fi, also with the new port after the restart")
        env.run("restore", "--package", "com.heytap.browser")
        env.patch(lambda s: s["wifi"].update(off_after_reboot=True))
        env.run("snapshot", "--profile", "A")
        env.run("plan", "--add", "com.heytap.browser", "--no-open")
        env.run("apply", "--execute")
        rc, o = env.run("finish", "--skip-wait")
        check(rc == 2 and "turn on Wireless debugging" in o, "finish says what to do when the restart turned Wireless debugging off")
        env.patch(lambda s: s["wifi"].update(on=True))
        boots = env.dev()["boots"]
        rc, o = env.run("finish", "--skip-wait")
        check(rc == 0 and env.dev()["boots"] == boots, "  ... and continues without a second restart")
        env.patch(lambda s: s["wifi"].update(on=False, connected=False))
        rc, o = env.run("connect")
        check(rc == 2 and "No paired device" in o, "connect explains why nothing was found")
        rc, o = env.run("connect", "192.168.1.24")
        check(rc == 2 and "address with a port" in o, "an address without a port is refused")
        # keyboards
        env.patch(lambda s: s.update(usb=True))
        sogou, gboard = "com.sohu.inputmethod.sogouoem/.SogouIME", "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME"
        env.patch(lambda s: (s["packages"].update({"com.sohu.inputmethod.sogouoem": pkg("/system/app/Sogou/Sogou.apk", uid=10420)}), s.update(lock_on_boot=True, keyboards={sogou: {"boot": True, "on": True}, gboard: {"boot": True}}),
                             s["settings"]["secure"].update(default_input_method=sogou)))
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--add", "com.sohu.inputmethod.sogouoem", "--no-open")
        check(rc == 2 and "current keyboard" in o, "the keyboard in use cannot be turned off")
        rc, o = env.run("keyboard", "--use", "com.google.android.inputmethod.latin")
        check(rc == 0 and env.dev()["settings"]["secure"]["default_input_method"] == gboard, "Molt can choose the replacement")
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--add", "com.sohu.inputmethod.sogouoem", "--no-open")
        check(rc == 2 and "Test Gboard on the lock screen first" in o, "  ... and asks for the test before the old keyboard can go")
        rc, o = env.run("keyboard", "--test")
        check(rc == 0 and "offers this keyboard on the lock screen" in o, "the test proves the keyboard before the unlock")
        env.patch(lambda s: s.update(locked=False, lock_on_boot=False))
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--add", "com.sohu.inputmethod.sogouoem", "--no-open")
        rc2, o2 = env.run("apply", "--execute")
        check(rc == 0 and rc2 == 0 and env.dev()["packages"]["com.sohu.inputmethod.sogouoem"]["enabled"] == 3, "  ... then the preinstalled keyboard can be turned off")
        env.run("finish", "--skip-wait")
        env.patch(lambda s: s["packages"]["com.sohu.inputmethod.sogouoem"].update(enabled=1))
        env.run("snapshot", "--profile", "A")
        env.run("plan", "--add", "com.sohu.inputmethod.sogouoem", "--no-open")
        env.patch(lambda s: s["settings"]["secure"].update(default_input_method=sogou))
        rc, o = env.run("apply", "--execute")
        check(env.dev()["packages"]["com.sohu.inputmethod.sogouoem"]["enabled"] == 1 and "BLOCKED" in o, "a keyboard that is in use again is blocked at the last moment")
        # choice of the action
        env.patch(lambda s: s["packages"].update({"com.example.mine": pkg("/data/app/~~x==/com.example.mine-x==/base.apk", system=False, uid=10430)}) or s["packages"]["com.heytap.browser"].update(enabled=1))
        env.run("snapshot", "--profile", "A")
        rc, o = env.run("plan", "--action", "com.example.mine=mute,com.heytap.browser=limit", "--no-open")
        acts = {i["package"]: i["action"] for i in json.load(open(os.path.join(env.run_dir(did), "plan.json"), encoding="utf-8"))["items"]}
        check(rc == 0 and acts == {"com.example.mine": "mute", "com.heytap.browser": "bg_restrict"}, "every app can get another action")
        rc, o = env.run("plan", "--action", "com.heytap.market=off", "--no-open")
        check(rc == 2, "  ... but an app store is only silenced or limited")
        # log
        rc, o = env.run("-v", "doctor")
        log = open(os.path.join(env.root, "logs", "adb.log"), encoding="utf-8").read()
        lines = log.strip().split("\n")
        check(rc == 0 and all(re.match(r"^\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} +\d+ +\d+ [IWE] \S+ *: ", x) for x in lines), "the log has the format of logcat -v threadtime (%d lines)" % len(lines))
        check(lines[-1] in o and "adb shell getprop ro.serialno" in o, "  ... and --verbose shows the same lines")
        check(not any(x in log + o for x in ("MOCKSERIAL", "192.168.", "482913", "482 913", "Private Owner")), "  ... without serial number, address, pairing code or user name")
    finally:
        env.cleanup()


def main():
    keep = "--keep" in sys.argv
    print("Molt self-test (simulated devices only; nothing real is touched)")
    env = Env(keep)
    try:
        scenario_vivo(env)
        scenario_coloros(env)
        scenario_errors(env)
        scenario_safety(env)
        scenario_originos7(env)
        scenario_fresh(env)
    finally:
        env.cleanup()
    scenario_regressions()
    scenario_without_llm()
    scenario_state_and_wifi()
    print("\nRESULT: %d passed, %d failed" % (len(PASSED), len(FAILED)))
    for f in FAILED:
        print("  FAILED: " + f)
    return 0 if not FAILED else 1


if __name__ == "__main__":
    sys.exit(main())
