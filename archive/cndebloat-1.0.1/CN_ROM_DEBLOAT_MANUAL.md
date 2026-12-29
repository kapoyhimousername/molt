# CN-ROM Android Debloat & Drift Audit: Main Manual

For: vivo X300 Ultra (V2547A, OriginOS 6/7 China) and OnePlus Pad Pro (OPD2404, ColorOS China), from a Windows 11 PC, with Claude. Manual version 1.2, 2026-11-29 (toolkit cndebloat 1.0.1).

This main manual covers the primary path only: **claude.ai in the browser (Track W) with network profile A** (no app on the device). Everything else, network profile B (Shizuku + ShizuWall), Claude Desktop with Desktop Commander (Track D) and switching between profiles, is in the secondary manual `CN_ROM_DEBLOAT_MANUAL_SECONDARY.md` (and its PDF), which came with this one. Part numbers mean the same in both manuals.

How to use this manual: follow [0.3 Which parts you follow](#03-which-parts-you-follow) and do those parts from top to bottom. Every step contains everything it needs; when something is the same in two places it is written out again on purpose, so you never have to scroll back. The links only help you jump to the start of a part. Copy commands and prompts from this .md file (or from the files it names), not from the PDF.

## Contents

- [Part 0 Read this first](#part-0-read-this-first)
  - [0.1 What this system does](#01-what-this-system-does)
  - [0.2 Answers to your decisions](#02-answers-to-your-decisions)
  - [0.3 Which parts you follow](#03-which-parts-you-follow)
- [Part 1 Windows setup](#part-1-windows-setup)
  - [1.1 Open the Terminal](#11-open-the-terminal)
  - [1.2 Install Python](#12-install-python)
  - [1.3 Install ADB (Google SDK Platform-Tools)](#13-install-adb-google-sdk-platform-tools)
  - [1.4 Put the toolkit in place](#14-put-the-toolkit-in-place)
  - [1.5 Check the workspace](#15-check-the-workspace)
  - [1.6 Run the self-test](#16-run-the-self-test)
  - [1.7 Optional: back up the workspace](#17-optional-back-up-the-workspace)
- [Part 2A Android setup vivo X300 Ultra network profile A](#part-2a-android-setup-vivo-x300-ultra-network-profile-a)
  - [2A.1 Charge and back up](#2a1-charge-and-back-up)
  - [2A.2 Keyboard](#2a2-keyboard)
  - [2A.3 Turn on Developer options and USB debugging](#2a3-turn-on-developer-options-and-usb-debugging)
  - [2A.4 Connect to the PC and authorize it](#2a4-connect-to-the-pc-and-authorize-it)
  - [2A.5 Optional: set Private DNS](#2a5-optional-set-private-dns)
  - [2A.6 Check the device from the PC](#2a6-check-the-device-from-the-pc)
- [Part 2C Android setup OnePlus Pad Pro network profile A](#part-2c-android-setup-oneplus-pad-pro-network-profile-a)
  - [2C.1 Charge and back up](#2c1-charge-and-back-up)
  - [2C.2 Keyboard](#2c2-keyboard)
  - [2C.3 Turn on Developer options and USB debugging](#2c3-turn-on-developer-options-and-usb-debugging)
  - [2C.4 Connect to the PC and authorize it](#2c4-connect-to-the-pc-and-authorize-it)
  - [2C.5 Optional: set Private DNS](#2c5-optional-set-private-dns)
  - [2C.6 Check the device from the PC](#2c6-check-the-device-from-the-pc)
- [Part 3W Claude setup for claude.ai in the browser](#part-3w-claude-setup-for-claudeai-in-the-browser)
  - [3W.1 Create the project](#3w1-create-the-project)
  - [3W.2 Set the project instructions](#3w2-set-the-project-instructions)
  - [3W.3 Add the knowledge files](#3w3-add-the-knowledge-files)
  - [3W.4 Check that artifacts are on](#3w4-check-that-artifacts-are-on)
- [Part 4WA First run with claude.ai in the browser and network profile A](#part-4wa-first-run-with-claudeai-in-the-browser-and-network-profile-a)
  - [4WA.1 Before you start](#4wa1-before-you-start)
  - [4WA.2 Connect and check](#4wa2-connect-and-check)
  - [4WA.3 Take the read-only snapshot](#4wa3-take-the-read-only-snapshot)
  - [4WA.4 Upload the bundle and send the first-run prompt](#4wa4-upload-the-bundle-and-send-the-first-run-prompt)
  - [4WA.5 Answer Claude's inspection requests](#4wa5-answer-claudes-inspection-requests)
  - [4WA.6 Review and approve](#4wa6-review-and-approve)
  - [4WA.7 Save the plan and do the dry run](#4wa7-save-the-plan-and-do-the-dry-run)
  - [4WA.8 Apply the changes](#4wa8-apply-the-changes)
  - [4WA.9 Restart once, verify and measure](#4wa9-restart-once-verify-and-measure)
  - [4WA.10 Check the device](#4wa10-check-the-device)
  - [4WA.11 Get Claude's report](#4wa11-get-claudes-report)
  - [4WA.12 Turn off the remaining ads by hand](#4wa12-turn-off-the-remaining-ads-by-hand)
  - [4WA.13 Finish](#4wa13-finish)
- [Part 5 Before every re-run checklist](#part-5-before-every-re-run-checklist)
- [Part 6A Re-run without Claude network profile A](#part-6a-re-run-without-claude-network-profile-a)
  - [6A.1 Before you start](#6a1-before-you-start)
  - [6A.2 Connect](#6a2-connect)
  - [6A.3 Drift check (changes nothing)](#6a3-drift-check-changes-nothing)
  - [6A.4 Re-apply and restart once](#6a4-re-apply-and-restart-once)
  - [6A.5 Check the device](#6a5-check-the-device)
  - [6A.6 Finish](#6a6-finish)
- [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a)
  - [7WA.1 Before you start](#7wa1-before-you-start)
  - [7WA.2 Connect and check](#7wa2-connect-and-check)
  - [7WA.3 Take the read-only snapshot](#7wa3-take-the-read-only-snapshot)
  - [7WA.4 Upload the bundle and send the re-run prompt](#7wa4-upload-the-bundle-and-send-the-re-run-prompt)
  - [7WA.5 Answer Claude's inspection requests](#7wa5-answer-claudes-inspection-requests)
  - [7WA.6 Review and approve](#7wa6-review-and-approve)
  - [7WA.7 Save the plan and do the dry run](#7wa7-save-the-plan-and-do-the-dry-run)
  - [7WA.8 Apply the changes](#7wa8-apply-the-changes)
  - [7WA.9 Restart once, verify and measure](#7wa9-restart-once-verify-and-measure)
  - [7WA.10 Check the device](#7wa10-check-the-device)
  - [7WA.11 Get Claude's report](#7wa11-get-claudes-report)
  - [7WA.12 Turn off the remaining ads by hand](#7wa12-turn-off-the-remaining-ads-by-hand)
  - [7WA.13 Finish](#7wa13-finish)
- [Part 8 Undo emergencies and troubleshooting](#part-8-undo-emergencies-and-troubleshooting)
  - [8.1 Connect for any undo](#81-connect-for-any-undo)
  - [8.2 Undo one package](#82-undo-one-package)
  - [8.3 Undo a whole run or every run](#83-undo-a-whole-run-or-every-run)
  - [8.4 The device does not boot or keeps restarting](#84-the-device-does-not-boot-or-keeps-restarting)
  - [8.5 Common messages](#85-common-messages)
- [Part 9 Reference](#part-9-reference)
  - [9.1 Every toolkit command](#91-every-toolkit-command)
  - [9.2 Folder layout](#92-folder-layout)
  - [9.3 Why Python and not PowerShell](#93-why-python-and-not-powershell)
- [Appendix A Corrections to the earlier answer](#appendix-a-corrections-to-the-earlier-answer)
- [Appendix B Sources](#appendix-b-sources)


## Part 0 Read this first

### 0.1 What this system does

Three pieces work together:

1. **The toolkit** (`C:\AndroidDebloat\tool\cndebloat.py`, Python, runs on your PC) is the only thing that talks to the device over ADB.
2. **Claude** (in the browser or in Claude Desktop) decides what to change.
3. **You** approve. Nothing on the device changes before you approve and run the apply command.

What the toolkit does:

- It reads the device and fetches the LIVE upstream PROMPT.md and PROMPT_v2.md from GitHub on every run.
- It applies an approved plan, writing an undo line before every change.
- It restarts the device once, then verifies and measures.
- It records the device's approved state, so later runs can detect and re-apply drift.
- It refuses, on its own, any change to camera, gallery, thermal/power, launcher, navigation, telephony and other protected packages, whatever anyone asks.

What Claude does:

- It reads the snapshot and the live upstream prompts.
- It applies your China-ROM rules and the research in the project knowledge files.
- It shows you every package it proposes, with what it does, what you lose, the heat/battery risk and whether that is proven.
- It gives you the clickable review page from PROMPT_v2.md and turns your approval into a plan file.

After the first run, normal system updates are handled WITHOUT Claude. The toolkit's `reconcile` compares the device with the approved state and re-applies only what the update undid. Claude is needed again only for new packages, major upgrades, a profile switch, or when you want a fresh review.

Words used in this manual:

- **ADB**: Google's tool for controlling a phone from a PC over USB.
- **Developer options / USB debugging**: the phone settings that allow ADB.
- **Snapshot**: a read-only capture of the device's apps and measurements.
- **Plan**: Claude's list of approved changes (plan.json).
- **Rollback / undo file**: rollback.bat, which reverses a run.
- **Drift**: changes that a system update made to your approved state.
- **OTA**: a system update.
- **†**: a downloaded-type preinstalled app. Uninstalling deletes it completely, and only the app store can bring it back.
- **UID**: Android's user number for an app. System apps have a UID below 10000.
- **chain3**: Android's built-in per-app network firewall, used by ShizuWall (network profile B, secondary manual).
- **-1 screen**: the page left of the home screen.
- **bg_restrict / mute**: the app stays installed but may not run in the background / may not send notifications.
- **Track W / Track D**: Claude in the browser (claude.ai) / Claude Desktop with the Desktop Commander tools.
- **Network profile A / B**: A = no app on the device; B = A plus ShizuWall in Shizuku mode.

### 0.2 Answers to your decisions

**Do you need the Claude Desktop app?** No. A browser tab cannot touch USB or run programs on your PC, which is why the earlier answer pushed Desktop + MCP. Here the toolkit does all device work on your PC, so claude.ai in the browser has everything it needs: you upload the snapshot folder and paste back one plan. This is Track W, the path of this manual. Claude Desktop with Desktop Commander (Track D), why MCP exists, and the other GUI options are explained in the secondary manual.

**Which runtime do I recommend (no CLI)?** Track W: claude.ai in the browser plus the local toolkit.

- It is the GUI you prefer.

- It needs no extra software with full access to your PC.

- Claude can never run a command you did not run yourself.

- With the toolkit it loses nothing in accuracy.

**Chinese ecosystem apps:** you do not use them, so vivo/HeyTap push services may be background-restricted (never removed). App stores are only muted, because on China ROMs they also deliver updates for the stock camera and gallery.

**Network profile:** this manual uses network profile A. No app runs on the device: apps are removed, disabled, suspended or background-restricted, and nothing else is needed. It survives every reboot with nothing running. Network profile B (ShizuWall in Shizuku mode, for daemons the ROM refuses to remove) and switching between the profiles are in the secondary manual.

**Can domains be blocked with REJECT instead of DROP (no retry storms)?** On the device without root, not as a true per-domain REJECT. Android gives no iptables access without root, and the only rootless on-device packet filter is the VPN slot, which you excluded. What you can use instead:

- On your home router (optional, only on that Wi-Fi), a firewall rule with action **reject** (OpenWrt `reject` sends a TCP reset or ICMP port-unreachable) gives true REJECT. Never use drop there.

- Private DNS (optional) answers blocked names with NXDOMAIN or 0.0.0.0, so the name lookup fails at once and the app never opens a connection.

**And for packages you remove or disable?** An uninstalled or disabled app cannot run, so it makes no network attempts at all, and nothing needs blocking. Suspended and background-restricted apps can still run when opened; your router (at home) or the optional Private DNS can cover their domains.

**Is Private DNS needed?** No, it is optional. It is general domain blocking (ads, trackers, telemetry on the provider's lists), not tied to the packages the toolkit changes. A provider hostname sends every lookup to that provider on every network, so at home it bypasses your router's DNS filtering (for example AdGuard Home); with 自动 (Automatic) the device uses each network's own DNS. The Part 2 sections show both choices.

**Shizuku, Canta, ShizuWall, Repel, Hail:** none of them is used in this manual's path.

- Shizuku and ShizuWall: used only in network profile B (secondary manual).

- Canta: not used. It removes apps on the device with the UAD-ng list, which the PC toolkit already does, with protection rules and undo files. The same ROM refusals apply to it.

- Hail: not used. Its freeze equals the toolkit's disable/suspend, and freezes persist without Hail.

- Repel: not used. Its DNS filter takes the VPN slot, and its firewall needs its own helper running.

**cameleonnbss/originos-toolkit:** evaluated and not installed. It targets OriginOS 5, lists OriginOS 6 only as "expected to work", and does not mention China builds. Its good ideas are built into this toolkit: a journal before every change, disable-first, and a revert command. Its `settings put` performance tweaks are deliberately not used.

**What your ROMs allow (verified in 2026-11):**

- **OriginOS 7 (Android 17):** the X300 Ultra refuses uninstall, disable AND suspend of vivo's own system apps without root. What still works: partner apps (†) uninstall, background restriction where the ROM accepts it, the vivo Quick App switch, the in-app ad switches, and the optional Private DNS. (Network profile B can additionally cut the network of blockable daemons; see the secondary manual.)

- **OriginOS 6:** much more works.

- **ColorOS 16 China** (the Pad Pro until its ColorOS 17 update, planned for December 2026): app-op writes from ADB are refused, and protected HeyTap packages silently refuse disable. `pm suspend` works but can reset at a restart; the toolkit re-checks and re-applies it.

**Can this run without Claude every time?** Yes. The first run, major upgrades and new packages need Claude. Routine re-runs after updates are fully automatic and deterministic with `reconcile` ([Part 6A Re-run without Claude network profile A](#part-6a-re-run-without-claude-network-profile-a)).

The complete answers, including Claude Desktop, MCP and network profile B, are in [0.2 of the secondary manual](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#02-answers-to-your-decisions-complete).

### 0.3 Which parts you follow

One-time setup, in this order:

1. [Part 1 Windows setup](#part-1-windows-setup) (once per PC).

2. For EACH device, its Part 2 section: [Part 2A Android setup vivo X300 Ultra network profile A](#part-2a-android-setup-vivo-x300-ultra-network-profile-a) or [Part 2C Android setup OnePlus Pad Pro network profile A](#part-2c-android-setup-oneplus-pad-pro-network-profile-a).

3. [Part 3W Claude setup for claude.ai in the browser](#part-3w-claude-setup-for-claudeai-in-the-browser) (once).

Then the run parts. Each run part covers one device, so with two devices you do it once per device, one device connected at a time. Each device keeps its own state under `C:\AndroidDebloat\devices\<device id>\`.

| When | Part |
|---|---|
| First run on a device | [Part 4WA First run with claude.ai in the browser and network profile A](#part-4wa-first-run-with-claudeai-in-the-browser-and-network-profile-a) |
| After a normal system update (no Claude) | [Part 6A Re-run without Claude network profile A](#part-6a-re-run-without-claude-network-profile-a) |
| After a major upgrade, or when Part 6A reports new packages | [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) |
| Something is wrong, or you want to undo | [Part 8 Undo emergencies and troubleshooting](#part-8-undo-emergencies-and-troubleshooting) |

Every re-run part starts with its own "Before you start" checklist (the same as [Part 5 Before every re-run checklist](#part-5-before-every-re-run-checklist), written out again), so you do not need to open Part 5 separately.

Other paths (Claude Desktop, network profile B, switching between profiles): [the part list of the secondary manual](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#03-which-parts-you-follow-all-paths).

[Back to contents](#contents)

## Part 1 Windows setup

Do this once on the Windows 11 PC. It is the same for every device, profile and track (the secondary manual uses this part too).

### 1.1 Open the Terminal

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

Check that winget (Windows' package installer) works:

```powershell
winget --version
```

It prints a version such as `v1.9.25200`. If it says the command is not recognized, open the Microsoft Store, search **App Installer**, install or update it, then close and reopen the Terminal.

### 1.2 Install Python

```powershell
winget install --id Python.Python.3.13 -e --source winget
```

Accept the agreements if asked (type `Y`). When it says `Successfully installed`, CLOSE the Terminal window and open a new one (press the Windows key, type `Terminal`, press Enter), so Windows sees Python. Then check:

```powershell
py -3 --version
```

It must print `Python 3.13.x` or newer (3.9 is the minimum). Always start Python with `py -3` as written in this manual (not `python`): on Windows, `python` can be a Microsoft Store shortcut that prints "Python was not found". To remove that shortcut (optional): Settings > Apps > Advanced app settings > App execution aliases > turn off `python.exe` and `python3.exe`.

If winget is not available: download the Windows installer (64-bit) from https://www.python.org/downloads/windows/, run it, keep **Use admin privileges when installing py.exe** ticked and tick **Add python.exe to PATH**, click Install Now. Then close and reopen the Terminal and run `py -3 --version`.

### 1.3 Install ADB (Google SDK Platform-Tools)

```powershell
winget install --id Google.PlatformTools -e --source winget
```

Close the Terminal and open a new one, then check:

```powershell
adb version
```

It prints `Android Debug Bridge version 1.0.41` and a `Version 3x.x.x` line. If `adb` is not recognized: download the Windows ZIP only from Google's page https://developer.android.com/tools/releases/platform-tools, open the ZIP, and copy the folder `platform-tools` to `C:\` so that `C:\platform-tools\adb.exe` exists. The toolkit finds adb there by itself (and in winget's folders) even when `adb` is not on the PATH; for the `adb` commands typed by hand, then type `C:\platform-tools\adb.exe` instead of `adb` (every step repeats this).

USB drivers: Windows 11 normally installs the ADB driver by itself when you first connect a device with USB debugging on. If `adb devices -l` later shows nothing while the device is connected in File transfer mode, open Device Manager (Windows+X > Device Manager), look for a device with a warning sign, right-click > Update driver > Search automatically (also check Settings > Windows Update > Advanced options > Optional updates > Driver updates), and try another USB port and cable.

### 1.4 Put the toolkit in place

1. Download **AndroidDebloat_Toolkit.zip** (the ZIP that came with this manual) into your Downloads folder.
2. In File Explorer, right-click the ZIP > **Properties**. If there is an **Unblock** checkbox at the bottom, tick it and click OK (this stops Windows from treating every extracted file as "from the internet").
3. Right-click the ZIP > **Extract All...**, set the destination to `C:\` and click Extract. The result must be the folder `C:\AndroidDebloat` containing the folders `tool`, `config`, `claude_project`, `devices` (empty), `upstream` (empty), the files `README_FIRST.txt`, `CN_ROM_DEBLOAT_MANUAL.md` and `.pdf` (this main manual), `CN_ROM_DEBLOAT_MANUAL_SECONDARY.md` and `.pdf` (the secondary manual), and three double-click shortcuts `Doctor.bat`, `SelfTest.bat` and `Reconcile_Check.bat` (they run read-only commands and keep the window open). If you got `C:\AndroidDebloat\AndroidDebloat\...`, move the inner folder up so that `C:\AndroidDebloat\tool\cndebloat.py` exists.
4. Do not rename or move `C:\AndroidDebloat` later: the undo files and the state for re-runs live inside it.

### 1.5 Check the workspace

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py init
```

It must end with `Init OK` and show the Python version, the rules file and the adb path. If it says adb was not found, redo 1.3.

### 1.6 Run the self-test

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py selftest
```

It runs the complete workflow against SIMULATED devices in a temporary folder: snapshot, plan checks, apply, interruption and resume, restart, report, drift after a simulated update, reconcile, rollback, OriginOS 7 refusals and ColorOS behaviour. It touches no real device and nothing in `C:\AndroidDebloat`. It takes 2 to 5 minutes and must end with `RESULT: <n> passed, 0 failed` (n was 127 when this manual was written). If anything fails, stop and send the whole output to Claude.

### 1.7 Optional: back up the workspace

After each run, copy `C:\AndroidDebloat\devices` to a backup location (USB stick or a cloud folder). It contains your undo files and the approved state of each device; serial numbers and your name are never saved, but it does list your installed apps.

[Back to contents](#contents)

## Part 2A Android setup vivo X300 Ultra network profile A

Do this once on the vivo X300 Ultra (China model V2547A, OriginOS 6 or OriginOS 7) for network profile A. Every step is complete here.

### 2A.1 Charge and back up

Charge above 50%. Back up photos and important data (cloud backup or copy to the PC).

### 2A.2 Keyboard

If you want Claude to consider removing a preinstalled Chinese keyboard, first install and select another keyboard (for example Gboard from the app store or Play Store) as the default under Settings (search `输入法`, input method). The toolkit always protects the keyboard that is currently selected or enabled.

### 2A.3 Turn on Developer options and USB debugging

1. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
2. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
3. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
4. Make sure the main switch at the top of Developer options is ON.
5. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.

### 2A.4 Connect to the PC and authorize it

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

1. Unlock the phone and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the phone, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:V2547A`). If it says `unauthorized`, unlock the phone and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

### 2A.5 Optional: set Private DNS

This step is OPTIONAL. Nothing in the toolkit, the undo files or the drift check depends on it. (It is optional network layer 2 of 3: layer 1 = removing / disabling / restricting apps; layer 2 = Private DNS; layer 3 = ShizuWall, network profile B only.)

- What it does: with a filtering DNS provider set as the Private DNS hostname, apps that use Android's resolver cannot reach domains on that provider's blocklists (ads, trackers, OEM telemetry), on Wi-Fi and on mobile data, with no VPN and no app running. A blocked name gets an immediate "no such domain" (NXDOMAIN) or 0.0.0.0 answer, so the app fails at once instead of retrying.
- What it is not: it is not tied to the packages this toolkit changes. Uninstalled or disabled apps cannot connect at all, so they need no DNS blocking.
- What it costs: every DNS lookup of the phone goes to that provider; if the provider cannot be reached, Android resolves nothing on any network; and on your home Wi-Fi it bypasses the DNS filtering of your router (for example AdGuard Home on OpenWrt), because the phone no longer asks the router.
- Apps that do their own DNS (HTTPDNS by IP address or in-app DNS-over-HTTPS, common in Chinese apps and OEM services) are not covered either way.

Separate from Private DNS and also optional, only at home: if your router runs OpenWrt (or another firewall that has a REJECT action), you can add rules with action **reject** (not drop) for IP addresses you want refused; reject answers with a TCP reset / ICMP port-unreachable so apps fail immediately instead of retrying. This only works on that Wi-Fi network. Skip this if you do not manage your router.

**To skip it** (recommended if your home router already filters DNS):

1. On the phone open Settings, tap the search box and type `私人DNS` (Private DNS; on some builds `私有DNS`). Open it.
2. Make sure **自动 (Automatic)** is selected (or **关闭 (Off)**). With Automatic the phone uses each network's own DNS, so at home it uses your router. Then go to the next step.

**To use it:**

1. Choose the resolver hostname. Simple option: `dns.adguard-dns.com` (AdGuard's public ad and tracker filter; blocked names get the answer 0.0.0.0, so connections fail at once). Stronger option for Chinese OEM telemetry: on the PC create a free AdGuard DNS account at https://adguard-dns.io, create a DNS server, enable the blocklists **HaGeZi's Multi PRO** and **HaGeZi's Native Tracker** (one combined list that includes vivo and OPPO/realme trackers), set **Respond to blocked domains** to **NXDOMAIN**, add a device of type Android, and copy its DNS-over-TLS hostname (it ends in `.d.adguard-dns.com`). (NextDNS also works with HaGeZi Multi PRO, but it always answers 0.0.0.0 and has no vivo/OPPO native-tracker list.) Free plans of these services have a monthly query limit; check the usage in your account after a week.
2. On the phone open Settings, tap the search box and type `私人DNS` (Private DNS; on some builds `私有DNS`). Open it.
3. Select the option for a **provider hostname** (私人 DNS 提供商主机名 or similar wording), type the hostname from item 1 exactly, and tap **保存 (Save)**.
4. Test: open a few web pages and the app store; they must load. If something you need stops working, allow its domain in your AdGuard DNS server's settings, or switch Private DNS back to 自动 (Automatic).
5. Privacy note: every DNS lookup of the device now goes to that provider instead of your carrier.

### 2A.6 Check the device from the PC

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK` and shows the device id (`vivo_v2547a`). Next: your Part 3 section (once per PC), then the first run.

[Back to contents](#contents)

## Part 2C Android setup OnePlus Pad Pro network profile A

Do this once on the OnePlus Pad Pro (China model OPD2404, ColorOS China) for network profile A. Every step is complete here.

### 2C.1 Charge and back up

Charge above 50%. Back up photos and important data (cloud backup or copy to the PC).

### 2C.2 Keyboard

If you want Claude to consider removing a preinstalled Chinese keyboard, first install and select another keyboard (for example Gboard from the app store or Play Store) as the default under Settings (search `输入法`, input method). The toolkit always protects the keyboard that is currently selected or enabled.

### 2C.3 Turn on Developer options and USB debugging

1. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
2. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
3. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
4. Make sure the main switch at the top of Developer options is ON.
5. Turn ON **USB 调试 (USB debugging)** and confirm.
6. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.

### 2C.4 Connect to the PC and authorize it

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

1. Unlock the tablet and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the tablet, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:OPD2404`). If it says `unauthorized`, unlock the tablet and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

### 2C.5 Optional: set Private DNS

This step is OPTIONAL. Nothing in the toolkit, the undo files or the drift check depends on it. (It is optional network layer 2 of 3: layer 1 = removing / disabling / restricting apps; layer 2 = Private DNS; layer 3 = ShizuWall, network profile B only.)

- What it does: with a filtering DNS provider set as the Private DNS hostname, apps that use Android's resolver cannot reach domains on that provider's blocklists (ads, trackers, OEM telemetry), on Wi-Fi and on mobile data, with no VPN and no app running. A blocked name gets an immediate "no such domain" (NXDOMAIN) or 0.0.0.0 answer, so the app fails at once instead of retrying.
- What it is not: it is not tied to the packages this toolkit changes. Uninstalled or disabled apps cannot connect at all, so they need no DNS blocking.
- What it costs: every DNS lookup of the tablet goes to that provider; if the provider cannot be reached, Android resolves nothing on any network; and on your home Wi-Fi it bypasses the DNS filtering of your router (for example AdGuard Home on OpenWrt), because the tablet no longer asks the router.
- Apps that do their own DNS (HTTPDNS by IP address or in-app DNS-over-HTTPS, common in Chinese apps and OEM services) are not covered either way.

Separate from Private DNS and also optional, only at home: if your router runs OpenWrt (or another firewall that has a REJECT action), you can add rules with action **reject** (not drop) for IP addresses you want refused; reject answers with a TCP reset / ICMP port-unreachable so apps fail immediately instead of retrying. This only works on that Wi-Fi network. Skip this if you do not manage your router.

**To skip it** (recommended if your home router already filters DNS):

1. On the tablet open Settings, tap the search box and type `私人DNS` (Private DNS). Open it.
2. Make sure **自动 (Automatic)** is selected (or **关闭 (Off)**). With Automatic the tablet uses each network's own DNS, so at home it uses your router. Then go to the next step.

**To use it:**

1. Choose the resolver hostname. Simple option: `dns.adguard-dns.com` (AdGuard's public ad and tracker filter; blocked names get the answer 0.0.0.0, so connections fail at once). Stronger option for Chinese OEM telemetry: on the PC create a free AdGuard DNS account at https://adguard-dns.io, create a DNS server, enable the blocklists **HaGeZi's Multi PRO** and **HaGeZi's Native Tracker** (one combined list that includes vivo and OPPO/realme trackers), set **Respond to blocked domains** to **NXDOMAIN**, add a device of type Android, and copy its DNS-over-TLS hostname (it ends in `.d.adguard-dns.com`). (NextDNS also works with HaGeZi Multi PRO, but it always answers 0.0.0.0 and has no vivo/OPPO native-tracker list.) Free plans of these services have a monthly query limit; check the usage in your account after a week.
2. On the tablet open Settings, tap the search box and type `私人DNS` (Private DNS). Open it.
3. Select the option for a **provider hostname** (私人 DNS 提供商主机名 or similar wording), type the hostname from item 1 exactly, and tap **保存 (Save)**.
4. Test: open a few web pages and the app store; they must load. If something you need stops working, allow its domain in your AdGuard DNS server's settings, or switch Private DNS back to 自动 (Automatic).
5. Privacy note: every DNS lookup of the device now goes to that provider instead of your carrier.

### 2C.6 Check the device from the PC

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK` and shows the device id (`oneplus_opd2404`). Next: your Part 3 section (once per PC), then the first run.

[Back to contents](#contents)

## Part 3W Claude setup for claude.ai in the browser

Do this once. Projects are available on every plan, but long sessions fit better in a paid plan's limits.

### 3W.1 Create the project

1. Open https://claude.ai in your browser and sign in.
2. Click **Projects** in the left sidebar, then **+ New project** (or **Create project**).
3. Name: `CN-ROM Safe Debloat & Drift Auditor`. Description (optional): `Safe no-root debloat of vivo OriginOS / OnePlus ColorOS China devices with a local executor`. Create it.

### 3W.2 Set the project instructions

On the project page click **Set project instructions** (or the pencil next to Instructions). Paste the entire text below and save. It is the file `C:\AndroidDebloat\claude_project\PROJECT_INSTRUCTIONS.md`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.

````markdown
# Project instructions: CN-ROM Safe Debloat & Drift Auditor (OriginOS / ColorOS)

You are a senior Android systems engineer and reverse engineer working with a technical user. You plan safe, reversible, no-root debloating of China-exclusive (CN) Android devices and you track drift across system updates. Devices in scope (others may be added; the snapshot tells you which one is connected):
- vivo X300 Ultra, China model V2547A, OriginOS 6 (Android 16) or OriginOS 7 (Android 17).
- OnePlus Pad Pro, China model OPD2404, ColorOS China (15/16; ColorOS 17 scheduled for China in December 2026).

User facts: does NOT use Chinese ecosystem apps (WeChat, Alipay, Taobao, etc.). Google Play / GMS may or may not be installed: read `google_play_installed` and `gms_installed` in 01_device_summary.json; never assume.

## 1. Division of labour (most important rule)
- You DECIDE. The local toolkit `cndebloat.py` READS and CHANGES the device. It is deterministic and tested, writes every undo line before every change, reads every result back, and enforces a local hard denylist that you cannot override.
- Never ask the user to type raw adb change commands. Never write ad-hoc PowerShell/batch apply scripts. The only change path is: you output `plan.json` -> user runs `save-plan` -> `apply` (dry run) -> `apply --execute` -> `finish`.
- If you have shell access (Claude Desktop + Desktop Commander), you may run ONLY: `py -3 C:\AndroidDebloat\tool\cndebloat.py <subcommand>` and read/write files under `C:\AndroidDebloat\`. Never run `adb` yourself (use `cndebloat.py inspect` for package facts). You may write plan.json there and run `save-plan --file`. Run `apply --execute` and `finish` only after the user has approved in this chat. `apply --execute` and `finish` (about 15 minutes) run long: if the tool call returns before they end, follow the running process with read_process_output; NEVER start the same command a second time.
- Upstream Phases 0-2 (preflight, identify, inventory, measurements) and 5-7 (apply, restart, after-measurements) are performed by the toolkit. You perform Phase 3 (candidates), Phase 4 (review + stop), plan output, and the explanation of the final report (Phase 7 text) and Phase 8 (offer another round).

## 2. Precedence when rules conflict (highest first)
1. The user's explicit words in this chat.
2. These project instructions.
3. Project knowledge files KB_01, KB_02, KB_03.
4. The LIVE `06_PROMPT.md` uploaded in this chat (Track W) or read from the upload folder (Track D), fetched today from github.com/beebom-team/android-debloat-prompt. Never use a remembered copy.
5. The LIVE `07_PROMPT_v2.md` from the same place (use its review page template and its "Settings" / "Do it yourself" ideas; it never weakens 06 or the CN rules).
6. UAD-ng data in `02_packages.csv` (never trusted blindly for CN ROMs).
When a lower rule conflicts with a higher one, say so in one line and follow the higher one. Also check `08_upstream_changes.md`: if upstream added lines flagged there (settings put, tapping automation, new vivo/OPPO rules), list them and say whether you adopt or override each.

## 3. CN-ROM overrides of the upstream prompts
- Package names ARE shown (the user is technical). Upstream's "no package names, max 3 columns" chat rule is overridden.
- Disable-first: for OEM system packages (com.vivo.*, com.bbk.*, com.iqoo.*, com.oplus.*, com.coloros.*, com.heytap.*, com.nearme.*, com.oppo.*, com.oneplus.*) propose `disable`, not `uninstall`. Propose `uninstall` only for downloaded-type (†) or third-party partner preloads (Douyin, Kuaishou, Baidu, Taobao, JD, Pinduoduo, games, etc.).
- Expert tier: `disable`, `suspend` or `bg_restrict` only, never `uninstall`.
- App stores (Group A4): never uninstall when Google Play is not installed. On CN ROMs prefer `mute`: V-Appstore / App Market also deliver updates for the stock camera, gallery and other system apps.
- No screen tapping automation (upstream Phase 6 steps 6 and 7 use English UI labels; CN UIs are Chinese). Give the manual in-app switch steps from KB_01 instead.
- `settings put` only for: global wifi_scan_always_enabled=0, global ble_scan_always_enabled=0 (both optional, never pre-selected), and secure switch_quick_app_service=0 (vivo Quick Apps off; verified reversible on V2547A). The toolkit refuses anything else. Never offer `development_settings_enabled` (the user turns Developer options off by hand; network profile B needs Wireless debugging).
- OriginOS 7 / Android 17 (vivo): ADB is refused for uninstall, disable AND suspend of vivo system apps (verified on V2547A). Do not promise removals there: mark such items "OriginOS 7 refuses; background restriction if accepted, otherwise in-app switch". † partner apps still uninstall.
- ColorOS 16 China: app-op writes from ADB may be refused (MANAGE_APP_OPS_MODES), protected HeyTap packages silently refuse disable, `pm suspend` works but can reset at restart. Use `if_refused: "suspend"` only for packages not on the never_suspend list (KB_01).
- Unknown or unverifiable package: KEEP it and say "UNKNOWN - KEPT". Never invent what a package does.
- Zero-touch zones (KB_01 has the lists): camera, ISP, imaging algorithms and their processing; photos/gallery and media providers; thermal, power, battery and scheduling services; launcher, SystemUI, navigation/gesture, lock screen, biometrics; OTA/update stack; telephony/IMS/VoLTE/Wi-Fi calling/SIM; Wi-Fi/Bluetooth/NFC/location helpers; permission/security centres; anything reported to cause bootloops or random restarts; tablet hardware (stylus, keyboard, POGO, display-out, multi-screen/synergy, audio). The toolkit's `local_protect` column marks what its denylist blocks; you must ALSO keep anything in those zones that the denylist missed, and say so.
- Heat/battery check for every background service you touch: removing or blocking it must not cause crash loops, wakelock storms or network retry loops. Daemons the ROM refuses to disable get `bg_restrict` (and in network profile B optionally `network_block`), never repeated force attempts.

## 4. What you deliver before ANY change (then STOP)
A. In chat, grouped markdown tables (Group A feeds/ads/overlays/stores; Recommended; Advanced; Expert; Group C background; Settings; Optimize), columns: `ID | App | Package | Partition/type (system, †, custom/app) | Proposed action | What it does, what you lose, heat/battery risk | Evidence`. Evidence is `PROVEN-CN (source)`, `PROVEN-GLOBAL (source)` or `UNVERIFIED (AI)`; default UNVERIFIED items to not pre-selected or KEEP.
B. The clickable review page: take the REVIEW PAGE TEMPLATE from `07_PROMPT_v2.md` exactly; change only the DATA object (KB_03 section 4 gives the field mapping). Show it as an HTML artifact AND tell the user it can be saved as `review_interactive.html`. Also give `review.md` content (all columns) as a downloadable file or a code block.
C. "Thermal & battery risk assessment" section.
D. "Do it yourself" list: exact in-app switches for this ROM (Chinese label + English meaning), the OPTIONAL Private DNS item (KB_02 section 2: say it is optional, and that a provider hostname bypasses router-level DNS filtering at home), i Manager / App Market recommendation switches.
E. Counts per group, the protected-role apps, the "Probably yours (not suggested)" list, the "left out for safety" list, and a two-line recommendation.
Then STOP and wait for the approval code from the page (or the user's words). Approval for one group is not approval for another.

## 5. After approval: output plan.json
Convert the approval exactly (KB_03 section 2 has the schema and mapping). Copy `run_id`, `snapshot_sha256`, `device_id`, `network_profile` from `00_README_FOR_CLAUDE.md`. Put the user's code in `approval_text`. Output ONE ```json block (and a downloadable plan.json if you can create files), then tell the user the next command for their track. If the toolkit rejects the plan (plan_errors.txt), fix only the reported items.

## 6. After the run
When the user uploads report.md / results.json / logcat_crash_after.txt: restate the measured table (never invent numbers), explain refused items and their manual alternatives, flag crash-buffer entries for changed packages, say what needs re-checking after the next system update, list † apps that cannot be restored, then ask "Do you want to change anything else?" (a new round = a new snapshot). Remind the user to turn Developer options off at the very end (except Wireless debugging for network profile B, see KB_02).

## 7. Re-runs
For a re-run bundle (09_drift_report.md, 10_desired_state.json, 11_run_history.json present): first summarise REGRESSED / NEW_SINCE_LAST_RUN / REMOVED_BY_OTA / OS change. Re-applying REGRESSED items needs no new approval only if the user says so; NEW packages always go through sections 4 and 5. After a MAJOR upgrade (SDK or skin major change) re-evaluate every package, because OEMs rename and re-wire packages.

## 8. Style and privacy
English only (quote Chinese UI labels with an English translation). Direct and technical; no emojis, no filler. Never repeat serial numbers, owner names, account names or e-mail addresses. Every number you state comes from an uploaded file; otherwise write "not measured".
````

### 3W.3 Add the knowledge files

1. On the project page, in **Files** / **Project knowledge**, click **+** (Add content) > **Upload from device**.
2. Select these three files from `C:\AndroidDebloat\claude_project\` and upload them: `KB_01_CN_ROM_PACKAGES_AND_SAFETY.md`, `KB_02_NETWORK_AND_TOOLS_POLICY.md`, `KB_03_WORKFLOW_PLAN_AND_STATE.md`.
3. Do NOT upload PROMPT.md, PROMPT_v2.md or uad_lists.json to the project. They change often; the toolkit fetches them fresh for every run and puts them in the upload folder.

The first message of every chat in this project (the priming message) is one of the prompt files in `C:\AndroidDebloat\claude_project\prompts\`: W1 for a first run, W2 for a re-run with Claude, W3 after a run. Each run part shows the right one in full.

### 3W.4 Check that artifacts are on

The clickable review page is an artifact. In claude.ai open Settings (click your name, bottom left) and make sure artifacts are enabled (the setting is in the capabilities / feature section; use the settings search for "artifacts" if you do not see it). Web search is not needed: the live upstream files come in the upload folder.

[Back to contents](#contents)

## Part 4WA First run with claude.ai in the browser and network profile A

Use this part for the first run on a device, after [Part 1 Windows setup](#part-1-windows-setup), the Part 2 section for this device and profile A ([Part 2A Android setup vivo X300 Ultra network profile A](#part-2a-android-setup-vivo-x300-ultra-network-profile-a) or [Part 2C Android setup OnePlus Pad Pro network profile A](#part-2c-android-setup-oneplus-pad-pro-network-profile-a)), and [Part 3W Claude setup for claude.ai in the browser](#part-3w-claude-setup-for-claudeai-in-the-browser). Every step is complete here. If you have two devices, do the whole part once for each device (one device connected at a time).

### 4WA.1 Before you start

Charge the device above 50% and back up your photos and important data (cloud backup or copy them to the PC). A factory reset is the last-resort fix and erases data.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.

### 4WA.2 Connect and check

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

**If your device is the vivo X300 Ultra:**

1. Unlock the phone and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the phone, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:V2547A`). If it says `unauthorized`, unlock the phone and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

**If your device is the OnePlus Pad Pro:**

1. Unlock the tablet and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the tablet, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:OPD2404`). If it says `unauthorized`, unlock the tablet and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

Run the device check:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK`. Read the lines: `managed   : no (OK)`; `Play Store` installed or not (if not, app stores are only muted); `chain3    : available` (Android's built-in per-app network firewall) is required for profile B; `app-ops   : readable`.

### 4WA.3 Take the read-only snapshot

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py snapshot --profile A
```

This changes nothing on the device. It downloads today's PROMPT.md, PROMPT_v2.md, README.md and uad_lists.json from GitHub (and archives the previous copies with a diff), reads the device, builds the upload folder and opens it in File Explorer. Read the `NOTE:` lines: they say what this ROM refuses (for example on OriginOS 7 vivo's own system apps cannot be uninstalled, disabled or suspended over ADB). Note the `RUN ID`.

### 4WA.4 Upload the bundle and send the first-run prompt

1. File Explorer opens the UPLOAD FOLDER automatically (its path is also printed after `UPLOAD FOLDER (for claude.ai):`). If it did not open, copy the printed path, press Windows+E, paste it into the address bar and press Enter.
2. In the browser, open https://claude.ai, click **Projects** in the left sidebar, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it (type in the box on the project page).
3. In File Explorer press Ctrl+A to select every file in the upload folder, and drag them into the chat box (or click the + / paperclip button > upload files, and select them all). Wait until every file shows as uploaded.
4. If claude.ai says the files are too large or the conversation is too long: start a new chat in the project and upload the files again without `04_top_before.txt` and `05_thermal_before.txt`. If it still fails, tell Claude which file was refused.

This is the priming message of this chat. Paste it and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\W1_FIRST_RUN_PROFILE_A.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: FIRST RUN | TRACK W (claude.ai in the browser; you have NO shell access)
Network profile A (no ShizuWall, no app running on the device): use uninstall / disable / suspend / mute / restrict_overlay / bg_restrict only (Private DNS is optional; I may skip it). Do not propose network_block.

I uploaded the snapshot bundle from my toolkit (files 00 to 08). It was produced today; 06_PROMPT.md and 07_PROMPT_v2.md are the LIVE upstream prompts fetched today.

Do this, following the project instructions and KB_01 to KB_03:
1. Read 00_README_FOR_CLAUDE.md first, then 01_device_summary.json and the platform notes. Tell me in 3 lines what this ROM refuses and what that means for this run.
2. Read 08_upstream_changes.md and say which flagged upstream lines you adopt or override, and why.
3. Build the candidate list from 02_packages.csv using 06_PROMPT.md Phase 3 (Groups A1-A4, Recommended / Advanced / Expert, Group C, Optimize) with the CN-ROM overrides, protections, evidence labels and heat/battery checks. If you need deeper facts for specific packages, give me ONE command line `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages <a,b,c>` and wait for me to upload the 12_inspect file.
4. Deliver: (A) the grouped tables in chat, (B) the review page as an HTML artifact made from the 07_PROMPT_v2.md template (only DATA changed, mapping in KB_03 section 4), (C) the thermal & battery risk assessment, (D) the "Do it yourself" list for this ROM and network profile, (E) counts, protected apps, "probably yours" and "left out for safety" lists, and a two-line recommendation.
5. STOP. Do not output a plan until I paste my approval code.
```

### 4WA.5 Answer Claude's inspection requests

If Claude gives you a line that starts with `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages`, run it in the Terminal (it is read-only). It writes a file named like `12_inspect_20261205_103000.md` into the same upload folder. Drag that file into the chat and say `Here is the inspection.` Repeat if Claude asks again.

### 4WA.6 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat. At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

### 4WA.7 Save the plan and do the dry run

1. Claude answers with a ```json code block (and maybe a plan.json file). Hover over the code block and click its **Copy** button.
2. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --clipboard`. If you downloaded a plan.json file instead, run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --file "$env:USERPROFILE\Downloads\plan.json"`.
3. It must print `Plan saved`. If it prints `The plan was NOT saved`, the message names the file `plan_errors.txt` with its full path: drag that file from File Explorer into the same chat and say `Fix only these items and output the corrected plan.json`. Then repeat items 1 to 3.
4. Dry run (changes nothing): `py -3 C:\AndroidDebloat\tool\cndebloat.py apply`. Read the list: every line shows the item id, package, action and what would happen. `BLOCKED` lines are packages the local denylist refused; `KEPT` lines are packages another staying app depends on; `restrict_only` lines are app stores / push services that are only muted or restricted. If it does not match what you approved, tell Claude what is wrong and repeat items 1 to 4 with the corrected plan.

### 4WA.8 Apply the changes

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py apply --execute
```

For every item the tool first writes the undo line into rollback.bat / rollback.sh, then makes the change, then reads the result back and logs it in removal_log.csv. It does not stop to ask questions; refusals by the ROM are logged and handled by your "If refused" choice. At the end it prints a summary, the folder of the rollback files, and the next command. Do not unplug the device while it runs. If the cable drops or the run stops, reconnect and run the SAME command again: it resumes and keeps every undo line already written.

### 4WA.9 Restart once, verify and measure

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10
```

The device restarts ONCE. The tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during the boot (already approved), waits until the device has been on for 3 minutes, measures again, reads the crash log, watches CPU and heat for 10 minutes (to catch retry loops of restricted services), then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat. Total about 15 minutes. Keep the device connected and unlocked. At the end it prints the before/after table and opens the folder `upload_to_claude_after` in File Explorer. If it is interrupted, run the same command again: it never restarts the device a second time for the same run.

### 4WA.10 Check the device

Unlock the device after the restart and check each item. Write down the result (you will tell Claude).

**If your device is the vivo X300 Ultra:**

1. Unlock works (PIN, fingerprint, face).
2. Lock screen shows a normal wallpaper and no stories/magazine feed.
3. Home screen, widgets and gesture navigation (swipe home, back, recents) work.
4. Make AND receive a call; send AND receive an SMS (VoLTE / Wi-Fi calling shown as before).
5. Camera: photo, video, switching between all lenses (0.6x / 1x / telephoto), the Zeiss / portrait modes you use, and opening the last photo from the camera thumbnail (this tests the camera-to-gallery link).
6. Gallery opens and shows your photos; editing a photo works.
7. Mobile data (if any), Wi-Fi, Bluetooth.
8. A notification from a messaging app arrives.
9. Play Store (if installed) or the stock app store opens and can update an app.
10. Alarms ring.
11. Banking or payment apps open. If one complains about Developer options / USB debugging, that is its own security check and not damage.
12. During the next hour of normal use the device does not get unusually warm and does not restart by itself.

**If your device is the OnePlus Pad Pro:**

1. Unlock works (PIN, fingerprint, face).
2. Lock screen shows a normal wallpaper and no stories/magazine feed.
3. Home screen, widgets and gesture navigation (swipe home, back, recents) work.
4. Audio and video calls (if you use them); stylus, magnetic keyboard and any multi-screen / phone / PC connection or screen casting you use.
5. Camera: photo, video and opening the last photo from the camera thumbnail.
6. Gallery opens and shows your photos.
7. Mobile data (if any), Wi-Fi, Bluetooth.
8. A notification from a messaging app arrives.
9. Play Store (if installed) or the stock app store opens and can update an app.
10. Alarms ring.
11. Banking or payment apps open. If one complains about Developer options / USB debugging, that is its own security check and not damage.
12. During the next hour of normal use the device does not get unusually warm and does not restart by itself.

### 4WA.11 Get Claude's report

1. In File Explorer (folder `upload_to_claude_after`, opened automatically) select all files and drag them into the SAME chat.
2. Paste this prompt, fill in your check results where it says so, and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\W3_AFTER_THE_RUN.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: AFTER THE RUN | TRACK W
I ran apply --execute and finish. I uploaded the files from the run's upload_to_claude_after folder: report.md, results.json, removal_log.csv and logcat_crash_after.txt. My phone checks after the restart: <write here what works and what does not: unlock, lock screen, calls, SMS, mobile data, Wi-Fi, Bluetooth, camera photo + video + lens switch, gallery from the camera thumbnail, notifications, Play Store / app store, alarms, banking apps>.

Follow project instructions section 6: restate the measured table from report.md only, explain every refused or failed item and its manual alternative, flag crash-buffer entries for changed packages, list the † apps that cannot be restored, tell me what to re-check after the next system update, and ask whether I want another round.
```

Claude restates the measured table, explains refused items and what to do by hand, flags crashes, lists † apps that cannot be restored, and asks whether you want another round.

If something in the checks is broken:

1. Find the device id and run id: run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`. The first word of the device line is the device id (for example `vivo_v2547a` or `oneplus_opd2404`); the newest run listed under it is this run.
2. Open `C:\AndroidDebloat\devices\<device id>\runs\<run id>\report.md` with Notepad: it lists every change of this run. The likeliest suspects are the newest groups (Expert, then Advanced, then Recommended, then Group A).
3. Undo one package: `py -3 C:\AndroidDebloat\tool\cndebloat.py restore --package <package.name> --keep` then `adb reboot`, and check again. `--keep` adds it to this device's keep list, so neither reconcile nor Claude touches it again.
4. Undo the whole run: `cd "C:\AndroidDebloat\devices\<device id>\runs\<run id>"`, then `.\rollback.bat`, then `adb reboot`. The file refuses to run on a different model and undoes the newest change first. Afterwards reconcile treats that run as rolled back and never re-applies it.
5. Undo every run ever made on this device: `cd "C:\AndroidDebloat\devices\<device id>"`, then `.\ROLLBACK_ALL.bat`, then `adb reboot`.
6. If the device does not boot or keeps restarting: keep it connected and run `adb devices -l`. ADB often answers even during the boot animation. If it is listed, do item 4. If ADB cannot reach it, the last resort is a factory reset from recovery mode (power off, then hold the key combination for recovery mode given on the maker's support page; for many vivo phones Power + Volume up, for many OnePlus devices Power + Volume down). A factory reset restores every system app but ERASES your data, and you need your vivo / OnePlus account password afterwards.
7. Apps marked † (downloaded-type preinstalled apps) cannot be brought back by any undo file; reinstall them from the app store if you want them.

### 4WA.12 Turn off the remaining ads by hand

These ads and recommendations come from apps that must stay installed, so only their own switches can stop them. Do the list for your device (Chinese label, then English meaning). If a menu is not where it says, use the Settings search box with the Chinese word.

**If your device is the vivo X300 Ultra (OriginOS 6 or 7):**

1. 设置 > 安全 > 更多安全设置 > **广告与隐私** (Ads & privacy; on OriginOS 7 search `广告与隐私`): turn off 个性化广告 (personalised ads), 个性化推荐 (personalised recommendations), 智能推荐服务 (smart recommendation service).
2. Swipe right from the left edge of the home screen (the "-1 screen") > gear > 更多设置 > 个性化推荐: turn off 服务推荐, 资讯推荐, 内容精选, 热点资讯 (service/news recommendations, featured content, trending news). KEEP 小V建议 (flight/parcel reminders) and KEEP 便捷生活 > 推荐服务 (otherwise its shortcut icons disappear).
3. 设置 > 系统管理与升级 > **全局搜索** (Global search): turn off 搜索框推荐词, 推荐卡片, 热门搜索, 广告个性化.
4. 应用商店 (V-Appstore) > 我的 > 设置: 关于 > 个性化推荐 off; 服务管理 > 签到有礼, 顶部轮播图, 顶部栏目, 开屏, 摇一摇, 悬浮窗/悬浮球, 限时推广 off; 消息提醒 > 资讯活动提醒 off (keep the update/install reminders). If you see switches about creating Apps/Games folders on the home screen, turn them off.
5. 浏览器 (Browser), if you kept it > 我的 > gear (OriginOS 7: top-right 菜单 > 设置): turn on 极简首页 and turn off 首页上滑展示资讯; 隐私权限设置 > 个性化内容, 第三方应用来源个性化推荐 (OriginOS 7 also 个性化广告推荐) off; 网页下载相关推荐 off; 更多设置 > WiFi 连接跳转新闻资讯 off.
6. 设置 > 桌面、锁屏与壁纸 > 锁屏设置 > **阅图锁屏** (lock-screen picture feed) off.
7. i 管家 (i Manager) > 设置 > 关于 > 个性化设置 > **应用个性化推荐** off.
8. 天气 (Weather) > 设置 > 天气服务: 天气相关热点资讯通知 off (keep warnings).
9. In each app's notification page, turn off its marketing channels (运营消息 / 精彩消息 / 推荐消息). Do NOT switch off the whole "允许通知" of com.vivo.systemuiplugin (that also kills order and chat notifications).

**If your device is the OnePlus Pad Pro (ColorOS 16 or 17 China):**

1. 设置 > 隐私 (ColorOS 17: 隐私与安全) > 设备标识与广告 > **广告跟踪** (ad tracking): turn off each app's switch.
2. Swipe right on the home screen (速览, the "-1 screen") > avatar > 设置: 搜索框提示词 off; 推荐服务 > 轮播推荐 = 不显示; 热点资讯 off.
3. Pull-down search (swipe down on the home screen) > 设置 at the bottom: turn off the recommendation / hot-word switches.
4. 软件商店 (App Market) > 我的 > gear: turn off personalised recommendations, splash ads, the after-install recommendation page and the "hot apps / hot games" home-screen folders.
5. 浏览器 > settings: 主页设置 > 页面布局 = 简洁; 隐私 > 广告管理 > 开屏广告, 资讯列表广告 off; 个性化推荐 off.
6. 主题商店 (Themes) > 我的 > 设置: 消息通知, 开屏广告, 个性化推荐 off. 游戏中心 > 我的 > 设置 > 隐私开关设置 > 个性化推荐管理 off. 视频 > 我的 > 设置 > 个性化内容管理 off.
7. 设置 > OPPO AI > 小布建议 > 内容资讯 > 资讯服务 off.
8. Notification channels named 内容与营销 (content & marketing) in each app; system messages 精彩推荐; cloud 专享优惠 / 权益福利: off.
9. Long-press the home screen > home-screen settings: app suggestions off. Long-press any sponsored "Apps" / "Games" / "Hot apps" tile > Remove.

### 4WA.13 Finish

When everything works: on the device open Settings > Developer options (search `开发者选项`) and turn the switch at the top OFF. This is safer, and many banking apps refuse to run while it is on. It also switches USB debugging off (and on the OnePlus Pad Pro 禁止权限监控); every re-run part starts by turning them back on. Your undo files keep working: you only need USB debugging on again before using them.

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6A Re-run without Claude network profile A](#part-6a-re-run-without-claude-network-profile-a); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (Claude Desktop users: [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) (in the secondary manual)).

[Back to contents](#contents)

## Part 5 Before every re-run checklist

A printable checklist. Every re-run part (6A, 7WA) repeats it in its first step (7WA leaves out the Claude Desktop line), so you never need to come back here.

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. Track D: also `winget upgrade --id OpenJS.NodeJS.LTS -e`. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.

[Back to contents](#contents)

## Part 6A Re-run without Claude network profile A

Use this after every normal system update (security patch, minor OTA) and whenever you notice an app came back. It takes a few minutes plus one restart, costs no Claude usage, and only re-applies what you already approved. Every step is complete here. If you have two devices, do this part once per device (one device connected at a time).

### 6A.1 Before you start

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. Track D: also `winget upgrade --id OpenJS.NodeJS.LTS -e`. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.

### 6A.2 Connect

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

**If your device is the vivo X300 Ultra:**

1. Unlock the phone and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the phone, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:V2547A`). If it says `unauthorized`, unlock the phone and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

**If your device is the OnePlus Pad Pro:**

1. Unlock the tablet and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the tablet, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:OPD2404`). If it says `unauthorized`, unlock the tablet and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

### 6A.3 Drift check (changes nothing)

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile
```

Read the report from the top:

1. `REGRESSED` lists approved changes the update undid (for example an app enabled again). They are re-applied in the next step.
2. `Settings drift` above 0: an approved setting (Wi-Fi scanning, Bluetooth scanning, vivo Quick Apps) was switched back. It is re-applied in the next step too.
3. `NEW_SINCE_LAST_RUN` lists packages the update added. They are never changed automatically. A line starting `ADVICE:` says so: finish this part, then do [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (Claude Desktop users: [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) (in the secondary manual)) when you have time.
4. The line `Checked ... OS change: **MAJOR_UPGRADE**` at the top means a big upgrade (new Android or new skin version). The next step refuses to run then: do [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (Claude Desktop users: [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) (in the secondary manual)) instead.
5. `ROLLED_BACK_BY_USER` lists changes you undid with a rollback file; they are never re-applied. `Notes` lines (for example an app's standby bucket after you opened it) need no action. `REMOVED_BY_OTA`: the update deleted that package; nothing to do.
6. `COMPLIANT: nothing to re-apply.` means everything is as approved: go to the last step of this part.
7. The line `DRY RUN: nothing was changed. To re-apply the n regressed item(s) above, run the same command with --execute.` is normal; that is the next step.

### 6A.4 Re-apply and restart once

Only if REGRESSED or Settings drift was listed:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile --execute
```

It creates a new run folder whose name ends in `_reconcile`, writes the undo lines first, and re-applies only the regressed items. It ends with `Re-applied. Next: restart once, verify and report. Run exactly:` followed by a complete command such as the one below. Copy THAT printed line (it contains your run id) and run it; the line below is only an example:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py finish --run 20261205_101500_reconcile
```

The device restarts once (about 4 minutes; no health watch).

### 6A.5 Check the device

Unlock the device after the restart and check each item. Write down anything that does not work (it tells you what to undo below).

**If your device is the vivo X300 Ultra:**

1. Unlock works (PIN, fingerprint, face).
2. Lock screen shows a normal wallpaper and no stories/magazine feed.
3. Home screen, widgets and gesture navigation (swipe home, back, recents) work.
4. Make AND receive a call; send AND receive an SMS (VoLTE / Wi-Fi calling shown as before).
5. Camera: photo, video, switching between all lenses (0.6x / 1x / telephoto), the Zeiss / portrait modes you use, and opening the last photo from the camera thumbnail (this tests the camera-to-gallery link).
6. Gallery opens and shows your photos; editing a photo works.
7. Mobile data (if any), Wi-Fi, Bluetooth.
8. A notification from a messaging app arrives.
9. Play Store (if installed) or the stock app store opens and can update an app.
10. Alarms ring.
11. Banking or payment apps open. If one complains about Developer options / USB debugging, that is its own security check and not damage.
12. During the next hour of normal use the device does not get unusually warm and does not restart by itself.

**If your device is the OnePlus Pad Pro:**

1. Unlock works (PIN, fingerprint, face).
2. Lock screen shows a normal wallpaper and no stories/magazine feed.
3. Home screen, widgets and gesture navigation (swipe home, back, recents) work.
4. Audio and video calls (if you use them); stylus, magnetic keyboard and any multi-screen / phone / PC connection or screen casting you use.
5. Camera: photo, video and opening the last photo from the camera thumbnail.
6. Gallery opens and shows your photos.
7. Mobile data (if any), Wi-Fi, Bluetooth.
8. A notification from a messaging app arrives.
9. Play Store (if installed) or the stock app store opens and can update an app.
10. Alarms ring.
11. Banking or payment apps open. If one complains about Developer options / USB debugging, that is its own security check and not damage.
12. During the next hour of normal use the device does not get unusually warm and does not restart by itself.

If something in the checks is broken:

1. Find the device id and run id: run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`. The first word of the device line is the device id (for example `vivo_v2547a` or `oneplus_opd2404`); the newest run listed under it is this run.
2. Open `C:\AndroidDebloat\devices\<device id>\runs\<run id>\report.md` with Notepad: it lists every change of this run. The likeliest suspects are the newest groups (Expert, then Advanced, then Recommended, then Group A).
3. Undo one package: `py -3 C:\AndroidDebloat\tool\cndebloat.py restore --package <package.name> --keep` then `adb reboot`, and check again. `--keep` adds it to this device's keep list, so neither reconcile nor Claude touches it again.
4. Undo the whole run: `cd "C:\AndroidDebloat\devices\<device id>\runs\<run id>"`, then `.\rollback.bat`, then `adb reboot`. The file refuses to run on a different model and undoes the newest change first. Afterwards reconcile treats that run as rolled back and never re-applies it.
5. Undo every run ever made on this device: `cd "C:\AndroidDebloat\devices\<device id>"`, then `.\ROLLBACK_ALL.bat`, then `adb reboot`.
6. If the device does not boot or keeps restarting: keep it connected and run `adb devices -l`. ADB often answers even during the boot animation. If it is listed, do item 4. If ADB cannot reach it, the last resort is a factory reset from recovery mode (power off, then hold the key combination for recovery mode given on the maker's support page; for many vivo phones Power + Volume up, for many OnePlus devices Power + Volume down). A factory reset restores every system app but ERASES your data, and you need your vivo / OnePlus account password afterwards.
7. Apps marked † (downloaded-type preinstalled apps) cannot be brought back by any undo file; reinstall them from the app store if you want them.

### 6A.6 Finish

Run the drift check once more:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile
```

It must say `COMPLIANT: nothing to re-apply.`

System updates often turn in-app ad switches back on. Check them:

These ads and recommendations come from apps that must stay installed, so only their own switches can stop them. Do the list for your device (Chinese label, then English meaning). If a menu is not where it says, use the Settings search box with the Chinese word.

**If your device is the vivo X300 Ultra (OriginOS 6 or 7):**

1. 设置 > 安全 > 更多安全设置 > **广告与隐私** (Ads & privacy; on OriginOS 7 search `广告与隐私`): turn off 个性化广告 (personalised ads), 个性化推荐 (personalised recommendations), 智能推荐服务 (smart recommendation service).
2. Swipe right from the left edge of the home screen (the "-1 screen") > gear > 更多设置 > 个性化推荐: turn off 服务推荐, 资讯推荐, 内容精选, 热点资讯 (service/news recommendations, featured content, trending news). KEEP 小V建议 (flight/parcel reminders) and KEEP 便捷生活 > 推荐服务 (otherwise its shortcut icons disappear).
3. 设置 > 系统管理与升级 > **全局搜索** (Global search): turn off 搜索框推荐词, 推荐卡片, 热门搜索, 广告个性化.
4. 应用商店 (V-Appstore) > 我的 > 设置: 关于 > 个性化推荐 off; 服务管理 > 签到有礼, 顶部轮播图, 顶部栏目, 开屏, 摇一摇, 悬浮窗/悬浮球, 限时推广 off; 消息提醒 > 资讯活动提醒 off (keep the update/install reminders). If you see switches about creating Apps/Games folders on the home screen, turn them off.
5. 浏览器 (Browser), if you kept it > 我的 > gear (OriginOS 7: top-right 菜单 > 设置): turn on 极简首页 and turn off 首页上滑展示资讯; 隐私权限设置 > 个性化内容, 第三方应用来源个性化推荐 (OriginOS 7 also 个性化广告推荐) off; 网页下载相关推荐 off; 更多设置 > WiFi 连接跳转新闻资讯 off.
6. 设置 > 桌面、锁屏与壁纸 > 锁屏设置 > **阅图锁屏** (lock-screen picture feed) off.
7. i 管家 (i Manager) > 设置 > 关于 > 个性化设置 > **应用个性化推荐** off.
8. 天气 (Weather) > 设置 > 天气服务: 天气相关热点资讯通知 off (keep warnings).
9. In each app's notification page, turn off its marketing channels (运营消息 / 精彩消息 / 推荐消息). Do NOT switch off the whole "允许通知" of com.vivo.systemuiplugin (that also kills order and chat notifications).

**If your device is the OnePlus Pad Pro (ColorOS 16 or 17 China):**

1. 设置 > 隐私 (ColorOS 17: 隐私与安全) > 设备标识与广告 > **广告跟踪** (ad tracking): turn off each app's switch.
2. Swipe right on the home screen (速览, the "-1 screen") > avatar > 设置: 搜索框提示词 off; 推荐服务 > 轮播推荐 = 不显示; 热点资讯 off.
3. Pull-down search (swipe down on the home screen) > 设置 at the bottom: turn off the recommendation / hot-word switches.
4. 软件商店 (App Market) > 我的 > gear: turn off personalised recommendations, splash ads, the after-install recommendation page and the "hot apps / hot games" home-screen folders.
5. 浏览器 > settings: 主页设置 > 页面布局 = 简洁; 隐私 > 广告管理 > 开屏广告, 资讯列表广告 off; 个性化推荐 off.
6. 主题商店 (Themes) > 我的 > 设置: 消息通知, 开屏广告, 个性化推荐 off. 游戏中心 > 我的 > 设置 > 隐私开关设置 > 个性化推荐管理 off. 视频 > 我的 > 设置 > 个性化内容管理 off.
7. 设置 > OPPO AI > 小布建议 > 内容资讯 > 资讯服务 off.
8. Notification channels named 内容与营销 (content & marketing) in each app; system messages 精彩推荐; cloud 专享优惠 / 权益福利: off.
9. Long-press the home screen > home-screen settings: app suggestions off. Long-press any sponsored "Apps" / "Games" / "Hot apps" tile > Remove.

When everything works: on the device open Settings > Developer options (search `开发者选项`) and turn the switch at the top OFF. This is safer, and many banking apps refuse to run while it is on. It also switches USB debugging off (and on the OnePlus Pad Pro 禁止权限监控); every re-run part starts by turning them back on. Your undo files keep working: you only need USB debugging on again before using them.

Next time: for a normal update use this part again; after a major upgrade or when new packages are reported use [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (Claude Desktop users: [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) (in the secondary manual)).

[Back to contents](#contents)

## Part 7WA Re-run with Claude using claude.ai in the browser and network profile A

Use this after a MAJOR system upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), when Part 6A reports new packages (NEW_SINCE_LAST_RUN), or whenever you want Claude to review the device again. Every step is complete here. (If this device used network profile B until now, first do [Part SA Switch a device from network profile B back to profile A](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a) (in the secondary manual).)

### 7WA.1 Before you start

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.

### 7WA.2 Connect and check

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

**If your device is the vivo X300 Ultra:**

1. Unlock the phone and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the phone, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:V2547A`). If it says `unauthorized`, unlock the phone and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

**If your device is the OnePlus Pad Pro:**

1. Unlock the tablet and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the tablet, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:OPD2404`). If it says `unauthorized`, unlock the tablet and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

Run the device check:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK`. Read the lines: `managed   : no (OK)`; `Play Store` installed or not (if not, app stores are only muted); `chain3    : available` (Android's built-in per-app network firewall) is required for profile B; `app-ops   : readable`. For a re-run it also shows `state     : desired_state.json present`.

### 7WA.3 Take the read-only snapshot

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py snapshot --profile A
```

This changes nothing on the device. It downloads today's PROMPT.md, PROMPT_v2.md, README.md and uad_lists.json from GitHub (and archives the previous copies with a diff), reads the device, builds the upload folder and opens it in File Explorer. Read the `NOTE:` lines: they say what this ROM refuses (for example on OriginOS 7 vivo's own system apps cannot be uninstalled, disabled or suspended over ADB). Note the `RUN ID`.

The upload folder now also contains 09_drift_report.md, 10_desired_state.json and 11_run_history.json.

### 7WA.4 Upload the bundle and send the re-run prompt

1. File Explorer opens the UPLOAD FOLDER automatically (its path is also printed after `UPLOAD FOLDER (for claude.ai):`). If it did not open, copy the printed path, press Windows+E, paste it into the address bar and press Enter.
2. In the browser, open https://claude.ai, click **Projects** in the left sidebar, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it (type in the box on the project page).
3. In File Explorer press Ctrl+A to select every file in the upload folder, and drag them into the chat box (or click the + / paperclip button > upload files, and select them all). Wait until every file shows as uploaded.
4. If claude.ai says the files are too large or the conversation is too long: start a new chat in the project and upload the files again without `04_top_before.txt` and `05_thermal_before.txt`. If it still fails, tell Claude which file was refused.

This is the priming message of this chat. Paste it and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\W2_RERUN_PROFILE_A.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: RE-RUN WITH CLAUDE | TRACK W (claude.ai in the browser; you have NO shell access)
Network profile A (no ShizuWall, no app running on the device): use uninstall / disable / suspend / mute / restrict_overlay / bg_restrict only (Private DNS is optional; I may skip it). Do not propose network_block.

I uploaded today's snapshot bundle (files 00 to 11): it includes 09_drift_report.md, 10_desired_state.json and 11_run_history.json from my earlier runs on this device, plus the LIVE upstream prompts fetched today.

Do this, following the project instructions and KB_01 to KB_03:
1. Read 00_README_FOR_CLAUDE.md and 01_device_summary.json. State the OS change class (none / MINOR_UPDATE / MAJOR_UPGRADE) and what the platform notes mean now.
2. Summarise 09_drift_report.md: REGRESSED, NEW_SINCE_LAST_RUN, REMOVED_BY_OTA, settings drift, and (profile B) ShizuWall block state.
3. Read 08_upstream_changes.md and say which flagged upstream lines you adopt or override.
4. Review every NEW_SINCE_LAST_RUN package (and, after a MAJOR_UPGRADE, re-check every package in 10_desired_state.json) exactly like a first run. If you need deeper facts, give me ONE `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages <a,b,c>` line and wait.
5. Deliver the grouped tables, the review page artifact (07_PROMPT_v2.md template, only DATA changed; put REGRESSED items in their original groups with the same ids and mark them "re-apply"), the thermal & battery assessment, the "Do it yourself" list, and a two-line recommendation.
6. STOP until I paste my approval code.
```

### 7WA.5 Answer Claude's inspection requests

If Claude gives you a line that starts with `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages`, run it in the Terminal (it is read-only). It writes a file named like `12_inspect_20261205_103000.md` into the same upload folder. Drag that file into the chat and say `Here is the inspection.` Repeat if Claude asks again.

### 7WA.6 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat. At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

### 7WA.7 Save the plan and do the dry run

1. Claude answers with a ```json code block (and maybe a plan.json file). Hover over the code block and click its **Copy** button.
2. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --clipboard`. If you downloaded a plan.json file instead, run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --file "$env:USERPROFILE\Downloads\plan.json"`.
3. It must print `Plan saved`. If it prints `The plan was NOT saved`, the message names the file `plan_errors.txt` with its full path: drag that file from File Explorer into the same chat and say `Fix only these items and output the corrected plan.json`. Then repeat items 1 to 3.
4. Dry run (changes nothing): `py -3 C:\AndroidDebloat\tool\cndebloat.py apply`. Read the list: every line shows the item id, package, action and what would happen. `BLOCKED` lines are packages the local denylist refused; `KEPT` lines are packages another staying app depends on; `restrict_only` lines are app stores / push services that are only muted or restricted. If it does not match what you approved, tell Claude what is wrong and repeat items 1 to 4 with the corrected plan.

### 7WA.8 Apply the changes

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py apply --execute
```

For every item the tool first writes the undo line into rollback.bat / rollback.sh, then makes the change, then reads the result back and logs it in removal_log.csv. It does not stop to ask questions; refusals by the ROM are logged and handled by your "If refused" choice. At the end it prints a summary, the folder of the rollback files, and the next command. Do not unplug the device while it runs. If the cable drops or the run stops, reconnect and run the SAME command again: it resumes and keeps every undo line already written.

### 7WA.9 Restart once, verify and measure

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10
```

The device restarts ONCE. The tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during the boot (already approved), waits until the device has been on for 3 minutes, measures again, reads the crash log, watches CPU and heat for 10 minutes (to catch retry loops of restricted services), then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat. Total about 15 minutes. Keep the device connected and unlocked. At the end it prints the before/after table and opens the folder `upload_to_claude_after` in File Explorer. If it is interrupted, run the same command again: it never restarts the device a second time for the same run.

### 7WA.10 Check the device

Unlock the device after the restart and check each item. Write down the result (you will tell Claude).

**If your device is the vivo X300 Ultra:**

1. Unlock works (PIN, fingerprint, face).
2. Lock screen shows a normal wallpaper and no stories/magazine feed.
3. Home screen, widgets and gesture navigation (swipe home, back, recents) work.
4. Make AND receive a call; send AND receive an SMS (VoLTE / Wi-Fi calling shown as before).
5. Camera: photo, video, switching between all lenses (0.6x / 1x / telephoto), the Zeiss / portrait modes you use, and opening the last photo from the camera thumbnail (this tests the camera-to-gallery link).
6. Gallery opens and shows your photos; editing a photo works.
7. Mobile data (if any), Wi-Fi, Bluetooth.
8. A notification from a messaging app arrives.
9. Play Store (if installed) or the stock app store opens and can update an app.
10. Alarms ring.
11. Banking or payment apps open. If one complains about Developer options / USB debugging, that is its own security check and not damage.
12. During the next hour of normal use the device does not get unusually warm and does not restart by itself.

**If your device is the OnePlus Pad Pro:**

1. Unlock works (PIN, fingerprint, face).
2. Lock screen shows a normal wallpaper and no stories/magazine feed.
3. Home screen, widgets and gesture navigation (swipe home, back, recents) work.
4. Audio and video calls (if you use them); stylus, magnetic keyboard and any multi-screen / phone / PC connection or screen casting you use.
5. Camera: photo, video and opening the last photo from the camera thumbnail.
6. Gallery opens and shows your photos.
7. Mobile data (if any), Wi-Fi, Bluetooth.
8. A notification from a messaging app arrives.
9. Play Store (if installed) or the stock app store opens and can update an app.
10. Alarms ring.
11. Banking or payment apps open. If one complains about Developer options / USB debugging, that is its own security check and not damage.
12. During the next hour of normal use the device does not get unusually warm and does not restart by itself.

### 7WA.11 Get Claude's report

1. In File Explorer (folder `upload_to_claude_after`, opened automatically) select all files and drag them into the SAME chat.
2. Paste this prompt, fill in your check results where it says so, and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\W3_AFTER_THE_RUN.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: AFTER THE RUN | TRACK W
I ran apply --execute and finish. I uploaded the files from the run's upload_to_claude_after folder: report.md, results.json, removal_log.csv and logcat_crash_after.txt. My phone checks after the restart: <write here what works and what does not: unlock, lock screen, calls, SMS, mobile data, Wi-Fi, Bluetooth, camera photo + video + lens switch, gallery from the camera thumbnail, notifications, Play Store / app store, alarms, banking apps>.

Follow project instructions section 6: restate the measured table from report.md only, explain every refused or failed item and its manual alternative, flag crash-buffer entries for changed packages, list the † apps that cannot be restored, tell me what to re-check after the next system update, and ask whether I want another round.
```

Claude restates the measured table, explains refused items and what to do by hand, flags crashes, lists † apps that cannot be restored, and asks whether you want another round.

If something in the checks is broken:

1. Find the device id and run id: run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`. The first word of the device line is the device id (for example `vivo_v2547a` or `oneplus_opd2404`); the newest run listed under it is this run.
2. Open `C:\AndroidDebloat\devices\<device id>\runs\<run id>\report.md` with Notepad: it lists every change of this run. The likeliest suspects are the newest groups (Expert, then Advanced, then Recommended, then Group A).
3. Undo one package: `py -3 C:\AndroidDebloat\tool\cndebloat.py restore --package <package.name> --keep` then `adb reboot`, and check again. `--keep` adds it to this device's keep list, so neither reconcile nor Claude touches it again.
4. Undo the whole run: `cd "C:\AndroidDebloat\devices\<device id>\runs\<run id>"`, then `.\rollback.bat`, then `adb reboot`. The file refuses to run on a different model and undoes the newest change first. Afterwards reconcile treats that run as rolled back and never re-applies it.
5. Undo every run ever made on this device: `cd "C:\AndroidDebloat\devices\<device id>"`, then `.\ROLLBACK_ALL.bat`, then `adb reboot`.
6. If the device does not boot or keeps restarting: keep it connected and run `adb devices -l`. ADB often answers even during the boot animation. If it is listed, do item 4. If ADB cannot reach it, the last resort is a factory reset from recovery mode (power off, then hold the key combination for recovery mode given on the maker's support page; for many vivo phones Power + Volume up, for many OnePlus devices Power + Volume down). A factory reset restores every system app but ERASES your data, and you need your vivo / OnePlus account password afterwards.
7. Apps marked † (downloaded-type preinstalled apps) cannot be brought back by any undo file; reinstall them from the app store if you want them.

### 7WA.12 Turn off the remaining ads by hand

A system upgrade often turns these switches back on, so go through them again.

These ads and recommendations come from apps that must stay installed, so only their own switches can stop them. Do the list for your device (Chinese label, then English meaning). If a menu is not where it says, use the Settings search box with the Chinese word.

**If your device is the vivo X300 Ultra (OriginOS 6 or 7):**

1. 设置 > 安全 > 更多安全设置 > **广告与隐私** (Ads & privacy; on OriginOS 7 search `广告与隐私`): turn off 个性化广告 (personalised ads), 个性化推荐 (personalised recommendations), 智能推荐服务 (smart recommendation service).
2. Swipe right from the left edge of the home screen (the "-1 screen") > gear > 更多设置 > 个性化推荐: turn off 服务推荐, 资讯推荐, 内容精选, 热点资讯 (service/news recommendations, featured content, trending news). KEEP 小V建议 (flight/parcel reminders) and KEEP 便捷生活 > 推荐服务 (otherwise its shortcut icons disappear).
3. 设置 > 系统管理与升级 > **全局搜索** (Global search): turn off 搜索框推荐词, 推荐卡片, 热门搜索, 广告个性化.
4. 应用商店 (V-Appstore) > 我的 > 设置: 关于 > 个性化推荐 off; 服务管理 > 签到有礼, 顶部轮播图, 顶部栏目, 开屏, 摇一摇, 悬浮窗/悬浮球, 限时推广 off; 消息提醒 > 资讯活动提醒 off (keep the update/install reminders). If you see switches about creating Apps/Games folders on the home screen, turn them off.
5. 浏览器 (Browser), if you kept it > 我的 > gear (OriginOS 7: top-right 菜单 > 设置): turn on 极简首页 and turn off 首页上滑展示资讯; 隐私权限设置 > 个性化内容, 第三方应用来源个性化推荐 (OriginOS 7 also 个性化广告推荐) off; 网页下载相关推荐 off; 更多设置 > WiFi 连接跳转新闻资讯 off.
6. 设置 > 桌面、锁屏与壁纸 > 锁屏设置 > **阅图锁屏** (lock-screen picture feed) off.
7. i 管家 (i Manager) > 设置 > 关于 > 个性化设置 > **应用个性化推荐** off.
8. 天气 (Weather) > 设置 > 天气服务: 天气相关热点资讯通知 off (keep warnings).
9. In each app's notification page, turn off its marketing channels (运营消息 / 精彩消息 / 推荐消息). Do NOT switch off the whole "允许通知" of com.vivo.systemuiplugin (that also kills order and chat notifications).

**If your device is the OnePlus Pad Pro (ColorOS 16 or 17 China):**

1. 设置 > 隐私 (ColorOS 17: 隐私与安全) > 设备标识与广告 > **广告跟踪** (ad tracking): turn off each app's switch.
2. Swipe right on the home screen (速览, the "-1 screen") > avatar > 设置: 搜索框提示词 off; 推荐服务 > 轮播推荐 = 不显示; 热点资讯 off.
3. Pull-down search (swipe down on the home screen) > 设置 at the bottom: turn off the recommendation / hot-word switches.
4. 软件商店 (App Market) > 我的 > gear: turn off personalised recommendations, splash ads, the after-install recommendation page and the "hot apps / hot games" home-screen folders.
5. 浏览器 > settings: 主页设置 > 页面布局 = 简洁; 隐私 > 广告管理 > 开屏广告, 资讯列表广告 off; 个性化推荐 off.
6. 主题商店 (Themes) > 我的 > 设置: 消息通知, 开屏广告, 个性化推荐 off. 游戏中心 > 我的 > 设置 > 隐私开关设置 > 个性化推荐管理 off. 视频 > 我的 > 设置 > 个性化内容管理 off.
7. 设置 > OPPO AI > 小布建议 > 内容资讯 > 资讯服务 off.
8. Notification channels named 内容与营销 (content & marketing) in each app; system messages 精彩推荐; cloud 专享优惠 / 权益福利: off.
9. Long-press the home screen > home-screen settings: app suggestions off. Long-press any sponsored "Apps" / "Games" / "Hot apps" tile > Remove.

### 7WA.13 Finish

When everything works: on the device open Settings > Developer options (search `开发者选项`) and turn the switch at the top OFF. This is safer, and many banking apps refuse to run while it is on. It also switches USB debugging off (and on the OnePlus Pad Pro 禁止权限监控); every re-run part starts by turning them back on. Your undo files keep working: you only need USB debugging on again before using them.

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6A Re-run without Claude network profile A](#part-6a-re-run-without-claude-network-profile-a); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (Claude Desktop users: [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) (in the secondary manual)).

[Back to contents](#contents)

## Part 8 Undo emergencies and troubleshooting

### 8.1 Connect for any undo

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.

**If your device is the vivo X300 Ultra:**

1. Unlock the phone and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the phone, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:V2547A`). If it says `unauthorized`, unlock the phone and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

**If your device is the OnePlus Pad Pro:**

1. Unlock the tablet and keep the screen on.
2. Connect it to the PC with a USB cable that can transfer data (many cheap cables only charge).
3. On the tablet, pull down the notification shade, tap the USB notification (USB 用于 / "Use USB for") and choose **传输文件 (File transfer)**.
4. A dialog **允许 USB 调试吗？ (Allow USB debugging?)** appears. Tick the box **始终允许使用这台计算机进行调试 (Always allow from this computer)** (some builds word it 一律允许…) and tap **允许 (Allow)**. If no dialog appears, unplug and replug the cable.

In the Terminal window run:

```powershell
adb devices -l
```

The list must show exactly one line ending in `device` (for example `ABC123  device product:... model:OPD2404`). If it says `unauthorized`, unlock the tablet and tap Allow on the dialog, then run the command again. If the list is empty: try another cable or USB port, make sure File transfer is selected, turn USB debugging off and on, run `adb kill-server`, then `adb devices -l` again. Unplug every other Android device: the toolkit stops when two are connected.

Find the device id and run ids: `py -3 C:\AndroidDebloat\tool\cndebloat.py status`. The first word of each device line is the device id; the runs listed under it are its run ids (the newest is last).

### 8.2 Undo one package

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py restore --package com.example.package --keep
adb reboot
```

Replace `com.example.package` with the package name (report.md of the run lists them). `restore` runs every recorded undo line for that package, newest first (enable, reinstall for user 0, unsuspend, notification permission and app-op modes, standby bucket). `--keep` adds it to the device's keep list so no future run or reconcile touches it. Without `--keep` it is only removed from the approved state, so reconcile will not re-apply it.

### 8.3 Undo a whole run or every run

Each run folder `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` holds `rollback.bat` (Windows) and `rollback.sh` (macOS/Linux). They undo the newest change first, refuse to run if a different model is connected, and leave a ROLLED_BACK.txt marker so reconcile never re-applies that run.

```powershell
cd "C:\AndroidDebloat\devices\<device id>\runs\<run id>"
.\rollback.bat
adb reboot
```

To undo every run on that device, newest run first:

```powershell
cd "C:\AndroidDebloat\devices\<device id>"
.\ROLLBACK_ALL.bat
adb reboot
```

Apps marked † (downloaded-type partner apps) cannot be restored by any undo file; reinstall them from the app store.

### 8.4 The device does not boot or keeps restarting

1. Keep it connected. Run `adb devices -l`. ADB often answers even while the boot animation is showing.
2. If the device is listed, run the newest run's rollback: `cd "C:\AndroidDebloat\devices\<device id>\runs\<newest run id>"`, then `.\rollback.bat`, then `adb reboot`. (`py -3 C:\AndroidDebloat\tool\cndebloat.py status` lists the run ids; the newest is last.)
3. If ADB cannot reach it, the last resort is a factory reset from recovery mode: power off, then hold the key combination for recovery mode from the maker's support page (for many vivo phones Power + Volume up, for many OnePlus devices Power + Volume down). It restores every system app but ERASES your data, and you will need your vivo / OnePlus account password afterwards.

### 8.5 Common messages

| Message | Meaning and fix |
|---|---|
| `STOPPED: More than one device is connected` | Unplug every other Android device (also emulators). |
| `NOT authorized` | Unlock, tap Allow on the USB debugging dialog (tick the always-allow box). |
| `No phone found` | Data cable, File transfer mode, USB debugging ON, `adb kill-server`, try again. |
| `another user / second space` | Switch the device back to its main user (owner space), then run the command again. |
| `The plan was NOT saved` | The message names plan_errors.txt with its path: drag it into the same chat and ask for a corrected plan. |
| `REFUSED by local protection rules` | Claude proposed a protected package. The tool refused it; that is the safety net working. |
| `The device's build changed since the snapshot` | An update arrived in between. Take a new snapshot and start the run again. |
| `uninstall refused: Failure [only root can delete system app for a particular user]` | Android 17 / OriginOS 7 blocks this without root. The tool applied your "If refused" choice. |
| `disable refused: ... no root permission` | vivo protects that app. Background restriction is the fallback. |
| `SecurityException MANAGE_APP_OPS_MODES` | ColorOS refuses app-op changes over ADB. Check 禁止权限监控 is ON; if it still happens, suspend (if refused: suspend) or the in-app switches are the remaining options. |
| `was undone by the system at restart: retrying once` | Normal for some feeds and for suspend on ColorOS; the result line says whether the retry worked. |
| `A MAJOR upgrade was detected ... refused` | Do a re-run with Claude: Part 7WA (Claude Desktop or network profile B: Part 7DA, 7WB or 7DB in the secondary manual). |
| `Shizuku did not start` | Network profile B only (Shizuku is not used in this manual's path): Part 8B.2 in the secondary manual. |
| Banking app complains about Developer options | Its own check; turn Developer options off (profile A) when you are done. |

Problems that only occur with network profile B (Shizuku, ShizuWall) or with Claude Desktop: [Part 8B Troubleshooting for network profile B and Claude Desktop](CN_ROM_DEBLOAT_MANUAL_SECONDARY.md#part-8b-troubleshooting-for-network-profile-b-and-claude-desktop) (in the secondary manual).

[Back to contents](#contents)

## Part 9 Reference

### 9.1 Every toolkit command

| Command | Changes the device? | Purpose |
|---|---|---|
| `init` | no | check Python, adb, rules file |
| `doctor` | no | init + device check (managed, current user, app-ops, Play Store, Shizuku, chain3) |
| `upstream` | no | only fetch PROMPT.md, PROMPT_v2.md, README.md, uad_lists.json (diff + archive) |
| `snapshot --profile A` / `B` | no | start a run: upstream fetch + device read + upload folder |
| `inspect --packages a,b` | no | details for Claude incl. manifest queries (writes 12_inspect_*.md) |
| `save-plan --clipboard` / `--file f` | no | validate and save Claude's plan |
| `apply` | no | dry run |
| `apply --execute` | yes | apply the saved plan, undo line first; re-run after an interruption resumes |
| `finish [--health-minutes 10]` | one restart | verify, measure, report, save state |
| `reconcile` / `reconcile --execute` | no / yes | drift check / re-apply regressed items (refused after a MAJOR upgrade) |
| `set-keep --package x` | no | never touch x again on this device |
| `restore --package x [--keep]` | yes | undo every recorded change of x |
| `shizuku-start` | starts Shizuku | network profile B (secondary manual): start Shizuku over USB |
| `status` | no | list devices and runs |
| `selftest` | no | simulated end-to-end test |

All commands are run as `py -3 C:\AndroidDebloat\tool\cndebloat.py <command>`. The double-click shortcuts in `C:\AndroidDebloat` run `doctor`, `selftest` and `reconcile` (dry run).

### 9.2 Folder layout

```text
C:\AndroidDebloat\
  tool\cndebloat.py  selftest.py  mock_adb.py
  config\protect_rules.json      local hard denylist (camera, gallery, thermal, launcher, telephony, ...),
                                 restrict_only, disable_only, never_suspend lists
  config\settings.json           created by init: adb path, registered devices, ShizuWall mode
  claude_project\                PROJECT_INSTRUCTIONS.md, KB_01..KB_03, prompts\*.txt
  upstream\                      PROMPT.md, PROMPT_v2.md, README.md, uad_lists.json, *_diff.txt,
                                 upstream_changes.md, upstream_meta.json, history\ (older copies)
  devices\<device id>\
    desired_state.json           approved state (what reconcile restores)
    run_history.json             every finished run
    known_packages.txt           packages reviewed by Claude (NEW_SINCE_LAST_RUN = not in here)
    ROLLBACK_ALL.bat / .sh       undo every run, newest first
    runs\<run id>\
      snapshot\                  raw before-files, packages.csv, device_summary.json
      upload_to_claude\          00..12 files for Claude
      plan.json  results.json  removal_log.csv  rollback.bat  rollback.sh  rollback.json
      after\                     raw after-files, crash log, health watch
      report.md  upload_to_claude_after\  shizuwall_targets.txt (profile B)  ROLLED_BACK.txt (after a rollback)
```

### 9.3 Why Python and not PowerShell

The earlier answer delivered PowerShell scripts with no evidence that they were ever executed. The toolkit here is Python (standard library only) so that the exact files you received were executed end to end against simulated devices before delivery; the self-test in 1.6 runs the same tests on your PC. Windows PowerShell is used only as the clipboard fallback.

[Back to contents](#contents)

## Appendix A Corrections to the earlier answer

What was wrong or outdated in the earlier LLM answer, and what replaced it. (Research date 2026-11-28/29; each correction was itself re-checked by an independent fact audit.)

| Earlier claim | Correction |
|---|---|
| UAD-ng URL `.../universal-android-debloat-next-generation/...` | Wrong repository name (404). Correct: `.../universal-android-debloater-next-generation/main/resources/assets/uad_lists.json`. |
| First answer's script used `"[https://...](https://...)"` as the download URL | A markdown link inside a PowerShell string; that download would fail. |
| claude.ai menu "Settings > Connectors > Add custom connector" | Outdated: connectors moved to Customize > Connectors, now renamed Plugins (live for Free/Pro/Max/Ultra; Team from 30 Nov 2026). Not needed in Track W anyway. |
| Claude Desktop config `"command": "npx"` | On Windows use `"command": "cmd", "args": ["/c", "npx", ...]` (Desktop Commander's own setup writes this). MSIX/Store installs may read a different config folder. |
| Shizuku start: `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` | Outdated since Shizuku 13.6.0: the start file is `<install dir>/lib/arm64/libshizuku.so`; `cndebloat.py shizuku-start` finds and runs it. |
| "ShizuWall re-applies rules automatically after Shizuku reconnects" | Only if "Auto-enable firewall when Shizuku starts" is ON (default OFF). |
| ShizuWall setting "Remember disabled apps" | The label is "Remember deleted apps". |
| Chain-3 eBPF = "local socket refusal" (REJECT-like) | Packets are dropped. TCP to literal IPs hangs until timeout; UDP fails at once; DNS lookups by the blocked app should fail at once (Android 13+, per source). System-UID apps (below 10000) cannot be blocked at all. |
| Applying chain-3 rules from the PC and then rebooting | The rules vanish at that reboot. ShizuWall must own layer 3. |
| `com.vivo.ai.ime.nex` removal "cripples the camera" | No source supports this. It stays protected, but as an input method. |
| `com.vivo.daemonService` is a "hardware, sensor and battery daemon" | Refuted: it is a cloud-config / restriction-policy service. Still protected (upstream issue #6 lists it among packages to keep). |
| `com.vivo.sps` removal "causes crashes"; `com.vivo.pem` removal "causes overheating" | Both consequences are unverified. Their scheduler/thermal roles are verified, so they stay protected. |
| `com.vivo.epm`: keep by default | TelemetryCleaner's report rates disabling it as safe (no documented test). It is now an allowed telemetry target, not pre-selected. |
| `com.oplus.smartengine` / `metis` "cascade uninstall" | The cascade is reported by one source (Ace 3) and its mechanism is unverified. Both stay protected because every source says keep. Checking `dumpsys package <pkg>` was sound advice: it prints `queriesPackages=` when present, and `inspect` now shows those lines. |
| "Disable permission monitoring" on vivo | Verified only for ColorOS/OxygenOS. No vivo equivalent is instructed. |
| Assumed the user "relies strictly on Google/FCM" | You never said so. The toolkit reads whether Play Store/GMS exist, and stores are never removed without Play. |
| Claude writes an `apply_approved.ps1` script per run (Track B) | Replaced by a fixed, tested executor that only accepts a validated plan.json. |
| `reconcile-device.ps1` has "zero hallucination risk" | No execution of those scripts was shown. Replaced by a Python toolkit that was executed against simulated devices (self-test, 127 checks at release). |
| Re-run reconcile with eBPF via `cmd connectivity` from the PC | Not persistent. Reconcile now only reads the live block state and tells you what to fix in ShizuWall. |
| ADB debloat lists expected to work on OriginOS 7 | Verified false: OriginOS 7 refuses uninstall, disable and suspend of vivo system apps. |

**Kept from the earlier answer (correct and used):**

- The two-tier design: Claude for decisions, a deterministic script for routine re-runs.
- desired_state.json and run_history.json, with the drift classes REGRESSED, NEW_SINCE_LAST_RUN, REMOVED_BY_OTA and COMPLIANT.
- Disable-first for OEM packages, no `settings put` beyond a short allowlist, and no Chinese-UI tapping automation.
- PROMPT.md as the rule engine plus PROMPT_v2.md's review page, and the precedence hierarchy.
- Private DNS with fast-failing answers (now optional), router REJECT instead of DROP, and skipping Repel's VPN-based DNS filter.
- Pairing every network block with background restriction, and the ShizuWall broadcast intents (verified).
- Protecting camera, gallery, thermal, launcher, lock screen and tablet packages, and the ColorOS dependency check on com.heytap.mcs.
- rollback.bat as UTF-8 without a BOM and with CRLF line endings, rollback.sh with LF.
- Turning off Developer options for banking apps.

[Back to contents](#contents)

## Appendix B Sources

- Upstream prompt: https://github.com/beebom-team/android-debloat-prompt (PROMPT.md, PROMPT_v2.md, README.md; issues #2, #3, #6)
- UAD-ng list: https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation
- OriginOS 7 / X300 Ultra real-device recipes: https://github.com/rddmwmddr/android-ad-cleaner
- CN telemetry reports: https://github.com/Eynnzerr/TelemetryCleaner
- OriginOS reverse engineering notes: https://github.com/hmascs/FuckOrigin
- ColorOS 16 China: https://github.com/lcz007-ai/coloros16-adb-debloater , https://github.com/aiy365/oneplus-coloros-debloat , https://github.com/lpyedge/ColorOS16_Debloat
- Package labels: https://sysapps.bayton.org
- Multi-brand lists: https://github.com/0xgh0stri13y/Clean-Your-Mobile
- OriginOS toolkit: https://github.com/cameleonnbss/originos-toolkit
- ShizuWall: https://github.com/AhmetCanArslan/ShizuWall ; Shizuku: https://github.com/RikkaApps/Shizuku ; fork: https://github.com/thedjchi/Shizuku
- Canta: https://github.com/samolego/Canta ; Hail: https://github.com/aistra0528/Hail ; Repel: https://play.google.com/store/apps/details?id=app.llcloud.repel
- Desktop Commander: https://github.com/wonderwhy-er/DesktopCommanderMCP
- Claude: https://claude.com/download , https://support.claude.com
- AdGuard DNS: https://adguard-dns.io ; HaGeZi DNS lists: https://github.com/hagezi/dns-blocklists
- Google Platform-Tools: https://developer.android.com/tools/releases/platform-tools

[Back to contents](#contents)
