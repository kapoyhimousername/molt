#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mock_adb.py - a simulated Android device that answers like adb, for selftest.py.
It never talks to a real phone. Usage: mock_adb.py --state STATE.json <adb arguments...>
Special hooks (not real adb): --hook ota   (simulate a system update that undoes some changes)
"""
import json
import os
import re
import shlex
import sys

BUCKETS = {"active": 10, "working_set": 20, "frequent": 30, "rare": 40, "restricted": 45}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, st):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=1)
    os.replace(tmp, path)


def out(text):
    sys.stdout.write(text if text.endswith("\n") or not text else text + "\n")


def err(text):
    sys.stderr.write(text + "\n")


def pkg_block(name, p):
    lines = ["  Package [%s] (1a2b3c):" % name, "    userId=%d" % p["uid"]]
    if p.get("shared_user"):
        lines.append("    sharedUser=SharedUserSetting{9f8e7d %s/%d}" % (p["shared_user"], p["uid"]))
    lines += ["    pkg=Package{4d5e6f %s}" % name, "    codePath=%s" % os.path.dirname(p["path"]),
              "    versionName=%s" % p.get("version", "1.0"),
              "    pkgFlags=[ %s%sHAS_CODE ALLOW_CLEAR_USER_DATA ]" % ("SYSTEM " if p.get("system") else "", "PERSISTENT " if p.get("persistent") else ""),
              ] + (["    queriesPackages=[%s]" % ", ".join(p["queries"])] if p.get("queries") else []) + [
              "    User 0: ceDataInode=123 installed=%s hidden=false suspended=%s distractionFlags=0 stopped=false notLaunched=false enabled=%d instant=false virtual=false"
              % (str(p["installed"]).lower(), str(p.get("suspended", False)).lower(), p.get("enabled", 0)),
              "      runtime permissions:"]
    if p.get("notif_granted") is not None:
        lines.append("        android.permission.POST_NOTIFICATIONS: granted=%s, flags=[ %s]" % (
            str(p["notif_granted"]).lower(), (p.get("notif_flags", "") + " ") if p.get("notif_flags") else ""))
    lines.append("        android.permission.INTERNET: granted=true, flags=[ GRANTED_BY_DEFAULT ]")
    if p.get("installed") is False and False:
        pass
    lines.append("    User 999: ceDataInode=0 installed=false hidden=false suspended=false distractionFlags=0 stopped=true notLaunched=true enabled=0")
    return lines


def handle_shell(st, cmd):
    """Answers one shell command from the simulated state, with the exact words of a real device."""
    pk = st["packages"]
    if st.get("disconnect_on") and st["disconnect_on"] in cmd and not cmd.startswith(("pm list", "dumpsys", "cmd appops get", "am get")):
        return err("error: closed"), 255
    if cmd.startswith("df ") and "; " in cmd:
        for part in cmd.split("; "):
            sys.stdout.write("@@\n") if part.startswith("echo") else handle_shell(st, part.split(" | ")[0])
        return None, 0
    loop = re.match(r"^for p in (.*?); do (.*); done$", cmd)
    if loop:
        for name in loop.group(1).split():
            for part in loop.group(2).split(";"):
                part = part.replace("2>&1", "").strip()
                m = re.match(r'^echo "\$p=\$\(getprop \$p\)"$', part)
                if m:
                    sys.stdout.write(name + "=")
                    if handle_shell(st, "getprop " + name)[1] or not st["props"].get(name):
                        sys.stdout.write("\n")
                elif part.startswith("echo "):
                    out(part[5:].strip().strip('"').replace("$p", name))
                else:
                    handle_shell(st, part.replace("$p", name))
        return None, 0
    st["uptime"] = st.get("uptime", 1000.0) + 0.5
    try:
        a = shlex.split(cmd)
    except ValueError:
        return out("/system/bin/sh: syntax error: unterminated quoted string"), 1
    if not a:
        return None, 0
    # real commands accept "--user 0" in different positions; remember it and remove it
    clean = []
    i = 0
    while i < len(a):
        if a[i] == "--user" and i + 1 < len(a):
            if a[i + 1] != "0":
                return err("mock: only user 0 exists"), 1
            i += 2
            continue
        clean.append(a[i])
        i += 1
    a = clean

    def g(i):
        return a[i] if len(a) > i else ""
    if a[0] == "getprop":
        if g(1) == "sys.boot_completed":
            return out("1"), 0
        if g(1) == "ro.serialno" and not st.get("hide_serial"):
            return out(st["serial"]), 0
        return out(st["props"].get(g(1), "")), 0
    if a[0] == "ime":
        kb = st.get("keyboards", {})
        off = [n for n in kb if not pk.get(n.split("/")[0], {}).get("installed") or pk[n.split("/")[0]].get("enabled", 0) in (2, 3, 4)]
        seen = {n: k for n, k in kb.items() if n not in off and (k.get("boot") or not st.get("locked"))}
        if g(1) == "list" and "-a" in a:
            return out("\n".join("%s:\n  mId=%s mSettingsActivityName=null\n  Service:\n    priority=0\n    ServiceInfo:\n      name=x\n      enabled=true exported=true directBootAware=%s" % (
                n, n, str(bool(k.get("boot"))).lower()) for n, k in kb.items() if n not in off)), 0
        if g(1) == "list":
            return out("\n".join(n for n, k in seen.items() if k.get("on"))), 0
        if g(1) == "enable" and g(2) in kb:
            kb[g(2)]["on"] = True
            return out("Input method %s: now enabled for user #0" % g(2)), 0
        if g(1) == "set" and g(2) in kb:
            st["settings"]["secure"]["default_input_method"] = g(2)
            return out("Input method %s selected for user #0" % g(2)), 0
    if a[0] == "wm":
        w, h, dpi = st.get("screen", [1440, 3168, 560])
        return out("Physical size: %dx%d" % (w, h) if g(1) == "size" else "Physical density: %d" % dpi), 0
    if a[0] == "pm" and g(1) == "list" and g(2) == "features":
        return out("feature:android.hardware.wifi" + ("\nfeature:android.hardware.sensor.hinge_angle" if st.get("hinge") else "")), 0
    if a[0] == "cat" and g(1) == "/proc/sys/kernel/random/boot_id":
        return out("b00t-%04d-aaaa" % st.get("boots", 0)), 0
    if a[0] == "dpm" and g(1) == "list-owners":
        rows = st.get("owners", [])
        if st.get("no_list_owners"):
            return None, 0  # as on ColorOS 17: no text at all
        if not rows:
            return out("no owners"), 0
        return out("%d owner%s:\n" % (len(rows), "s" if len(rows) > 1 else "") + "\n".join("User %2d: admin=%s/.Admin,%s" % (
            o.get("user", 0), o["package"], "DeviceOwner" if o["kind"] == "device" else ("ProfileOwner" if o["user"] == 0 else "ManagedProfileOwner(parentUserId=0)")) for o in rows)), 0
    if a[0] == "am" and g(1) == "get-started-user-state":
        return out("RUNNING_LOCKED" if st.get("locked") else "RUNNING_UNLOCKED"), 0
    if a[0] == "am" and g(1) == "get-current-user":
        return out(str(st.get("current_user", 0))), 0
    if a[0] == "sleep":
        st["uptime"] += float(g(1) or 0)
        return None, 0
    if a[0] == "cat" and g(1) == "/proc/uptime":
        return out("%.2f %.2f" % (st["uptime"], st["uptime"] * 3)), 0
    if a[0] == "cat" and "cpufreq" in cmd:
        return out("1800000\n1800000\n2400000\n3200000"), 0
    if a[0] == "pm" and g(1) == "path":
        if g(2) in pk:
            return out("package:/data/app/~~Zx9_ab==/moe.shizuku.privileged.api-Qw12==/base.apk"), 0
        return None, 1
    if a[0].endswith("/libshizuku.so"):
        st["shizuku_pid"] = "5555"
        return out("info: starter begin\ninfo: shizuku_starter exit with 0"), 0
    if a[0] == "pidof":
        return out(st.get("shizuku_pid", "")), (0 if st.get("shizuku_pid") else 1)
    if a[0] == "df":
        used = st["df_base_used"] + sum(p.get("data_kb", 0) for p in pk.values() if p["installed"])
        total = st["df_total"]
        return out("Filesystem       1K-blocks      Used Available Use%% Mounted on\n/dev/block/dm-48 %d %d %d %d%% /data" % (
            total, used, total - used, used * 100 // total)), 0
    if a[0] == "top":
        rows = ["Tasks: 712 total,   1 running, 711 sleeping,   0 stopped,   0 zombie",
                "  Mem:  11.2G total,   9.1G used,   2.1G free,   12M buffers",
                "800%cpu  20%user   0%nice  15%sys 765%idle   0%iow   0%irq   0%sirq   0%host",
                "  PID USER         PR  NI VIRT  RES  SHR S[%CPU] %MEM     TIME+ ARGS"]
        pid = 3000
        for n, p in sorted(pk.items()):
            if p["installed"] and p.get("enabled", 0) in (0, 1) and p.get("cpu", 0) > 0 and not p.get("suspended"):
                pid += 1
                rows.append("%5d u0_a%-7d 20   0  15G 200M 100M S %5.1f   1.7   1:23.45 %s" % (pid, p["uid"] - 10000, p["cpu"], n))
        rows.append(" 9999 shell        20   0  10G 4.0M 3.0M R   3.0   0.0   0:00.02 top -b -n 1 -m 15")
        return out("\n".join(rows)), 0
    if a[0] == "logcat":
        if "crash" in a:
            return out(st.get("crash_log", "")), 0
        return out("11-28 21:40:00.000  1234  1234 E SomeTag: harmless error line"), 0
    if a[0] == "settings":
        ns, key = g(2), g(3)
        tab = st["settings"].setdefault(ns, {})
        if g(1) == "get":
            return out(tab.get(key, "null")), 0
        if g(1) == "list":
            return out("\n".join("%s=%s" % kv for kv in sorted(tab.items()))), 0
        if g(1) == "put":
            tab[key] = g(4)
            return None, 0
        if g(1) == "delete":
            tab.pop(key, None)
            return out("Deleted 1 rows"), 0
    if a[0] == "am":
        if g(1) == "get-standby-bucket":
            p = pk.get(g(2))
            return out(str(p.get("bucket", 10)) if p else "Unknown package"), 0
        if g(1) == "set-standby-bucket":
            p = pk.get(g(2))
            if p and not p.get("bucket_locked"):
                p["bucket"] = BUCKETS.get(g(3), p.get("bucket", 10))
            return None, 0
        if g(1) == "broadcast":
            st.setdefault("broadcasts", []).append(cmd)
            return out("Broadcasting: Intent { act=%s }\nBroadcast completed: result=0" % g(3)), 0
    if a[0] == "cmd" and g(1) == "uimode":
        if g(3):
            st["night"] = g(3)
        return out("Night mode: %s" % st.get("night", "no")), 0
    if a[0] == "cmd" and g(1) == "window" and g(2) == "density":
        if g(3):
            st["density"] = 0 if g(3) == "reset" else int(g(3))
            return None, 0
        return out("Physical density: %d" % st.get("screen", [1440, 3168, 560])[2] + ("\nOverride density: %d" % st["density"] if st.get("density") else "")), 0
    if a[0] == "cmd" and g(1) == "overlay":
        now = st.setdefault("navbar", "gestural")
        if g(2) == "enable-exclusive":
            st["navbar"] = a[-1].split(".")[-1]
            return None, 0
        return out("android\n" + "\n".join("[%s] com.android.internal.systemui.navbar.%s" % ("x" if n == now else " ", n) for n in ("threebutton", "gestural"))), 0
    if a[0] == "content" and g(1) in ("insert", "delete"):
        ns, bound = g(3).split("/")[-1], [x for x in a if x.startswith(("name:s:", "value:s:"))]
        if g(1) == "insert" and len(bound) == 2:
            st["settings"].setdefault(ns, {})[bound[0][7:]] = bound[1][8:].replace("\\:", ":")
        elif g(1) == "delete":
            st["settings"].setdefault(ns, {}).pop(re.search(r"name='([^']+)'", cmd).group(1), None)
        return None, 0
    if a[0] == "cmd" and g(1) == "connectivity":
        if g(2) == "help":
            return out("Connectivity service commands:\n  set-chain3-enabled [true|false]\n  set-package-networking-enabled [true|false] [package name]\n  get-package-networking-enabled [package name]"), 0
        if g(2) == "get-chain3-enabled":
            return out("chain:%s" % ("enabled" if st.get("chain3") else "disabled")), 0
        if g(2) == "get-package-networking-enabled":
            return out("%s:%s" % (g(3), "deny" if g(3) in st.get("net_blocked", []) else "allow")), 0
    if a[0] == "cmd" and g(1) == "role":
        role = g(3).split(".")[-1]
        return out(";".join(st.get("roles", {}).get(role, []))), 0
    if a[0] == "cmd" and g(1) == "appops":
        sub = g(2)
        if sub == "query-op":
            return out("\n".join(n for n, p in sorted(pk.items()) if p["installed"] and p.get("appops", {}).get(g(3)) == g(4))), 0
        name, op = g(3), g(4)
        p = pk.get(name) or (st.setdefault("shell_app", {"appops": {}}) if name == "com.android.shell" else None)
        if p is None:
            return err("Error: No UID for %s in user 0" % name), 1
        if sub == "get" and not op:
            rows = ["%s: %s; time=+1h2m3s ago" % kv for kv in sorted(p.get("appops", {}).items())]
            return out("\n".join(rows) or "No operations."), 0
        if sub == "get":
            if op in p.get("appops", {}):
                return out("%s: %s; time=+1h2m3s ago" % (op, p["appops"][op])), 0
            return out("No operations."), 0
        if sub == "set":
            if st.get("appops_blocked"):
                return err("Exception occurred while executing 'set':\njava.lang.SecurityException: uid 2000 does not have android.permission.MANAGE_APP_OPS_MODES."), 255
            if op in p.get("revert_ops", []):
                return None, 0
            mode = g(5)
            if mode == "default":
                p.setdefault("appops", {}).pop(op, None)
            else:
                p.setdefault("appops", {})[op] = mode
            return None, 0
    if a[0] == "cmd" and g(1) == "package":
        if g(2) == "install-existing":
            name = a[-1]
            p = pk.get(name)
            if not p or p.get("deleted"):
                return err("android.content.pm.PackageManager$NameNotFoundException: Package %s doesn't exist" % name), 1
            p["installed"] = True
            return out("Package %s installed for user: 0" % name), 0
        if g(2) == "resolve-activity":
            if "android.intent.category.HOME" in a:
                return out("priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=true\n%s/.Launcher" % st["home"]), 0
            if "android.media.action.IMAGE_CAPTURE" in a:
                return out("priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=true\n%s/.CameraActivity" % st["camera"]), 0
            if "android.intent.action.VIEW" in a:
                return out("priority=0 preferredOrder=0 match=0x208000 specificIndex=-1 isDefault=true\n%s/.Viewer" % st["gallery"]), 0
            if "android.intent.category.LAUNCHER" in a:
                name = a[-1]
                p = pk.get(name)
                if p and p.get("launcher"):
                    return out("priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=false\n%s/.Main" % name), 0
                return out("No activity found"), 0
        if g(2) == "bg-dexopt-job":
            return out("Success"), 0
    if a[0] == "dumpsys":
        what = g(1)
        if what == "package":
            if g(2) == "packages":
                lines = ["Database versions:", "  Internal:", "    sdkVersion=%s" % st["props"]["ro.build.version.sdk"], "", "Packages:"]
                for n, p in sorted(pk.items()):
                    if not p.get("deleted"):
                        lines += pkg_block(n, p)
                lines += ["", "Hidden system packages:"]
                for n, p in sorted(pk.items()):
                    if p.get("updated_system") and not p.get("deleted"):
                        lines += ["  Package [%s] (aaaaaa):" % n, "    userId=%d" % p["uid"], "    codePath=/system/app/OLD", "    pkgFlags=[ SYSTEM ]",
                                  "    User 0: ceDataInode=0 installed=true hidden=false suspended=false distractionFlags=0 stopped=false notLaunched=false enabled=0"]
                lines += ["", "Queries:", "  system apps queryable: false"]
                return out("\n".join(lines)), 0
            if g(2) == "dexopt":
                return out("[com.example]\n  path: /data/app/x/base.apk\n    arm64: [status=verify] [reason=install]"), 0
            if g(2) == "queries":
                return out("Queries:\n  queries via package name:\n    com.vivo.dep.user:\n      com.vivo.dep.base"), 0
            name = g(2)
            p = pk.get(name)
            if not p or p.get("deleted"):
                return out("Unable to find package: %s" % name), 0
            return out("\n".join(["Packages:"] + pkg_block(name, p))), 0
        if what == "meminfo":
            used_pss = 0
            rows = ["Total PSS by process:"] if not st.get("no_pss") else ["Total RSS by process (pss not shown):"]
            for n, p in sorted(pk.items(), key=lambda kv: -kv[1].get("pss_kb", 0)):
                if p["installed"] and p.get("enabled", 0) in (0, 1) and p.get("pss_kb") and not p.get("suspended"):
                    used_pss += p["pss_kb"]
                    rows.append("    {:,}K: {} (pid {})".format(p["pss_kb"], n, 4000 + (p["uid"] % 1000)))
                    if p.get("pss_sub_kb"):
                        rows.append("    {:,}K: {}:remote (pid {})".format(p["pss_sub_kb"], n, 5000 + (p["uid"] % 1000)))
                        used_pss += p["pss_sub_kb"]
            used = st["ram_base_used"] + used_pss
            total = st["ram_total"]
            head = ["Applications Memory Usage (in Kilobytes):", "Uptime: %d Realtime: %d" % (st["uptime"] * 1000, st["uptime"] * 1000), "",
                    "Total RSS by process:", "    999,999K: system (pid 1500)", ""]
            tail = ["", "Total RAM: {:,}K (status normal)".format(total),
                    " Free RAM: {:,}K (  800,000K cached pss + {:,}K cached kernel + 100,000K free)".format(total - used, total - used - 900000),
                    " Used RAM: {:,}K ({:,}K used pss + 1,000,000K kernel)".format(used, used - 1000000),
                    " Lost RAM: 100,000K", "     ZRAM: 50,000K physical used for 200,000K in swap (8,000,000K total swap)"]
            return out("\n".join(head + rows + tail)), 0
        if what == "lock_settings":
            return out("Current lock settings service state:\n\nUser State:\n  User 0\n    LSKF-based SP protector ID: 1\n    CredentialType: %s\n  User 999\n    CredentialType: NONE" % st.get("lock", "PASSWORD")), 0
        if what == "battery":
            return out("Current Battery Service state:\n  AC powered: false\n  USB powered: true\n  status: 2\n  health: 2\n  present: true\n  level: %d\n  scale: 100\n  voltage: 4200\n  temperature: %d\n  technology: Li-poly" % (
                st.get("battery_level", 80), st.get("battery_temp", 312))), 0
        if what == "thermalservice":
            return out("IsStatusOverride: false\nThermal Status: %d\nCached temperatures:" % st.get("thermal", 0)), 0
        if what == "device_policy":
            text = "Current Device Policy Manager state:\n  Immutable state:\n    mHasFeature=true\n"
            for o in st.get("owners", []):
                if o["kind"] == "device":
                    text += "  Device Owner: \n    admin=ComponentInfo{%s/%s.Admin}\n    package=%s\n    isOrganizationOwnedDevice=true\n    User ID: 0\n\n" % ((o["package"],) * 3)
                else:
                    text += "  Profile Owner (User %d): \n    admin=ComponentInfo{%s/%s.Admin}\n    package=%s\n    isOrganizationOwnedDevice=%s\n\n" % (
                        o["user"], o["package"], o["package"], o["package"], str(bool(o.get("org"))).lower())
            text += st.get("policy_extra", "")
            text += "\n  Enabled Device Admins (User 0, provisioningState: 3):\n    com.google.android.gms/.mdm.receivers.MdmDeviceAdminReceiver:\n      uid=10050\n      testOnlyAdmin=false\n"
            return out(text), 0
        if what == "user":
            if st.get("no_user_dump"):
                return out("Users:"), 0
            own = st.get("owners", [])
            return out("Current user: 0\n\nUsers:\n  UserInfo{0:Private Owner Name:c13} serialNo=0 isPrimary=true\n    Has profile owner: %s\n  UserInfo{10:Work:1030} serialNo=10\n    Has profile owner: %s\n\nDevice properties:\n\n  Device managed: %s" % tuple(
                str(x).lower() for x in (any(o["kind"] == "profile" and o["user"] == 0 for o in own), any(o["kind"] == "profile" and o["user"] == 10 for o in own),
                                         any(o["kind"] == "device" for o in own) or bool(st.get("managed_flag"))))), 0
        if what == "webviewupdate":
            return out("Current WebView Update Service state\n  Current WebView package (name, version): (com.google.android.webview, 140.0.1)"), 0
        if what == "diskstats":
            return out("Latency: 1ms [512B Data Write]\nData-Free: 100000000K / 236000000K total = 42% free\nSystem-Free: 0K / 8000000K total = 0% free"), 0
    if a[0] == "pm":
        sub = g(1)
        if sub == "list" and g(2) == "users":
            return out("Users:\n\tUserInfo{0:Private Owner Name:c13} running\n\tUserInfo{999:Clone:4001010} running"), 0
        if sub == "list" and g(2) == "packages" and st.get("list_broken"):
            return err("cmd: Failure calling service package: Broken pipe (32)"), 224
        if sub == "list" and g(2) == "packages":
            flags = set(x for x in a[3:] if x.startswith("-"))
            rest = [x for x in a[3:] if not x.startswith("-") and x != "0"]
            filt = rest[0] if rest else ""
            res = []
            for n, p in sorted(pk.items()):
                if p.get("deleted"):
                    continue
                if not p["installed"] and "-u" not in flags:
                    continue
                if "-s" in flags and not p.get("system"):
                    continue
                if "-3" in flags and p.get("system"):
                    continue
                if "-d" in flags and (p.get("enabled", 0) not in (2, 3, 4) or not p["installed"]):
                    continue
                if filt and filt not in n:
                    continue
                res.append("package:%s=%s" % (p["path"], n) if "-f" in flags else "package:" + n)
            return out("\n".join(res)), 0
        name = a[2] if sub in ("revoke", "grant", "set-permission-flags", "clear-permission-flags") else a[-1]
        p = pk.get(name)
        if sub == "uninstall":
            if not p or p.get("deleted") or not p["installed"]:
                return out("Failure [not installed for 0]"), 1
            if p.get("refuse_uninstall"):
                return out(p["refuse_uninstall"]), 1
            if st.get("a17_root_only") and p.get("system"):
                return out("Failure [only root can delete system app for a particular user]"), 1
            if not p.get("system"):
                p["deleted"] = True
            p["installed"] = False
            return out("Success"), 0
        if sub == "disable-user":
            if not p or p.get("deleted"):
                return err("Error: Unknown package: " + name), 1
            r = p.get("refuse_disable", "")
            if r == "noroot":
                return err("Exception occurred while executing 'disable-user':\njava.lang.SecurityException: Cannot disable %s no root permission" % name), 255
            if r == "default":
                return out("Package %s new state: default" % name), 0
            if r == "enabled":
                return out("Package %s new state: enabled" % name), 0
            if r == "nondisable":
                return err("Exception occurred while executing 'disable-user':\njava.lang.SecurityException: Cannot disable a protected package: " + name), 255
            p["enabled"] = 3
            return out("Package %s new state: disabled-user" % name), 0
        if sub == "enable":
            if p and p.get("refuse_enable"):
                return err("Exception occurred while executing 'enable':\njava.lang.SecurityException: Shell cannot change component state for " + name), 255
            if p and not p.get("deleted"):
                p["enabled"] = 1
                return out("Package %s new state: enabled" % name), 0
            return err("Error: Unknown package: " + name), 1
        if sub == "suspend":
            if p and p.get("refuse_suspend"):
                return err("Exception occurred while executing 'suspend':\njava.lang.SecurityException: Cannot suspend %s, no root permission" % name), 255
            if p:
                p["suspended"] = True
                return out("Package %s new suspended state: true" % name), 0
        if sub == "unsuspend":
            if p:
                p["suspended"] = False
                return out("Package %s new suspended state: false" % name), 0
        if sub == "revoke" and p:
            p["notif_granted"] = False
            return None, 0
        if sub == "grant" and p:
            p["notif_granted"] = True
            return None, 0
        if sub == "set-permission-flags" and p:
            p["notif_flags"] = "USER_SET|USER_FIXED"
            return None, 0
        if sub == "clear-permission-flags" and p:
            p["notif_flags"] = ""
            return None, 0
    return err("/system/bin/sh: %s: inaccessible or not found" % a[0]), 127


def reboot(st):
    """Forgets what a real restart forgets."""
    if st.get("reset_buckets_on_boot"):
        for p in st["packages"].values():
            if p.get("bucket") == 45:
                p["bucket"] = 10
    for op in st.get("reset_ops_on_boot", []):  # HyperOS 3 lifts RUN_ANY_IN_BACKGROUND
        for p in st["packages"].values():
            if op in (p.get("appops") or {}):
                p["appops"][op] = "allow"
    st["boots"] = st.get("boots", 0) + 1
    if st.get("lock_on_boot"):
        st["locked"] = True
    wifi = st.get("wifi")
    if wifi:
        # a restart ends the connection, and Android opens another port when it turns wireless debugging on again
        wifi["connected"] = False
        host, port = wifi["address"].rsplit(":", 1)
        wifi["address"] = "%s:%d" % (host, int(port) + 1111)
        wifi["on"] = not wifi.get("off_after_reboot")
    st["uptime"] = 25.0
    for p in st["packages"].values():
        if p.get("reenable_on_boot") and p.get("enabled") == 3 and st["boots"] == p.get("reenable_on_boot"):
            p["enabled"] = 0
        if p.get("unsuspend_on_boot") and p.get("suspended"):
            p["suspended"] = False
            p["unsuspend_on_boot"] = False


def hook_ota(st):
    """A system update: re-enables some disabled apps, reinstalls one uninstalled system app, resets app-ops, adds a new package."""
    for name in st.get("ota_reenable", []):
        p = st["packages"].get(name)
        if p:
            p["enabled"] = 0
    for name in st.get("ota_reinstall", []):
        p = st["packages"].get(name)
        if p and p.get("system"):
            p["installed"] = True
    for name in st.get("ota_reset_ops", []):
        p = st["packages"].get(name)
        if p:
            p["appops"] = {}
            p["bucket"] = 10
    st["packages"]["com.vivo.newpromo"] = {"path": "/system/app/NewPromo/NewPromo.apk", "system": True, "uid": 10333, "installed": True,
                                           "enabled": 0, "pss_kb": 30000, "appops": {}, "bucket": 10, "notif_granted": True}
    st["props"]["ro.build.display.id"] = st["props"]["ro.build.display.id"] + "_OTA2"


def main(argv):
    """Stands in for the adb program: the state of the device is a JSON file."""
    if len(argv) < 3 or argv[1] != "--state":
        err("usage: mock_adb.py --state STATE.json <adb args>")
        return 2
    path = argv[2]
    st = load(path)
    args = argv[3:]
    if args[:2] == ["--hook", "ota"]:
        hook_ota(st)
        save(path, st)
        return 0
    wifi = st.get("wifi") or {}
    if args[:1] == ["-s"]:
        if args[1] not in ([st.get("serial")] if st.get("usb", True) else []) + ([wifi["address"]] if wifi.get("connected") else []):
            err("adb: device '%s' not found" % args[1])
            return 1
        args = args[2:]
    if not args:
        return 1
    c = args[0]
    if c == "version":
        out("Android Debug Bridge version 1.0.41\nVersion 36.0.0-mock (simulated device for selftest)\nInstalled as mock_adb.py")
        return 0
    if c == "devices":
        rows = ["List of devices attached"]
        for i in range(st.get("device_count", 1) if st.get("usb", True) else 0):
            state = "unauthorized" if st.get("unauthorized") else "device"
            rows.append("%s\t%s product:mock model:%s device:mock transport_id:%d" % (st["serial"] if i == 0 else "OTHER%d" % i, state, st["props"]["ro.product.model"], i + 1))
        if wifi.get("connected"):
            rows.append("%s\tdevice product:mock model:%s device:mock transport_id:9" % (wifi["address"], st["props"]["ro.product.model"]))
        out("\n".join(rows) + "\n")
        return 0
    if c == "pair":
        if wifi.get("on") and args[1:] == [wifi.get("pair_address"), wifi.get("code")]:
            wifi["paired"] = True
            save(path, st)
            out("Successfully paired to %s [guid=adb-%s-aB3dEf]" % (args[1], st["serial"]))
            return 0
        out("Failed: Unable to start pairing client.")
        return 1
    if c == "mdns":
        out("List of discovered mdns services" + ("\nadb-%s-aB3dEf\t%s\t%s" % (st["serial"], "_adb-tls-connect._tcp", wifi["address"]) if wifi.get("on") and wifi.get("announce", True) else ""))
        return 0
    if c == "connect":
        # like adb, this prints a failure on stdout and returns 0
        if wifi.get("on") and wifi.get("paired") and args[1] == wifi["address"]:
            wifi["connected"] = True
            save(path, st)
            out("connected to " + args[1])
        else:
            out("failed to connect to " + args[1])
        return 0
    if c == "disconnect":
        if wifi.get("connected"):
            wifi["connected"] = False
            save(path, st)
        out("disconnected " + (args[1] if len(args) > 1 else "everything"))
        return 0
    if c == "get-state":
        if st.get("device_count", 1) != 1:
            err("error: more than one device/emulator")
            return 1
        out("device")
        return 0
    if c == "wait-for-device":
        return 0
    if c == "reboot":  # a hard restart: Android has not written yet which apps are off
        for p in st["packages"].values():
            if p.get("enabled") == 3 and not p.get("written"):
                p["enabled"] = 0
        reboot(st)
        save(path, st)
        return 0
    if c == "shell":
        cmd = " ".join(args[1:])
        if cmd == "svc power reboot" and not st.get("no_svc"):
            reboot(st)
            save(path, st)
            return 0
        if st.get("shell_broken") and not cmd.startswith("getprop"):
            err("error: closed")
            return 255
        _, rc = handle_shell(st, cmd)
        save(path, st)
        return rc
    err("mock adb: unsupported command " + c)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
