# CN-ROM Android Debloat & Drift Audit: Secondary Manual

For: vivo X300 Ultra (V2547A, OriginOS 6/7 China) and OnePlus Pad Pro (OPD2404, ColorOS China), from a Windows 11 PC, with Claude. Manual version 1.2, 2026-11-29 (toolkit cndebloat 1.0.1).

This secondary manual holds every path that is not the primary one: **network profile B** (Shizuku + ShizuWall), **Claude Desktop with Desktop Commander (Track D)**, and **switching a device between profiles**. The primary path (claude.ai in the browser with network profile A) is in the main manual `CN_ROM_DEBLOAT_MANUAL.md`. Part numbers mean the same in both manuals.

How to use this manual: follow [0.3 Which parts you follow (all paths)](#03-which-parts-you-follow-all-paths) and do those parts from top to bottom. Every step contains everything it needs. Copy commands and prompts from this .md file (or from the files it names), not from the PDF.

These parts are shared by every path and stay in the main manual (the links marked 'in the main manual' open the main manual):

- [Part 1 Windows setup](CN_ROM_DEBLOAT_MANUAL.md#part-1-windows-setup) (in the main manual) (once per PC, for every path).
- [Part 2A Android setup vivo X300 Ultra network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2a-android-setup-vivo-x300-ultra-network-profile-a) (in the main manual) and [Part 2C Android setup OnePlus Pad Pro network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2c-android-setup-oneplus-pad-pro-network-profile-a) (in the main manual) (network profile A devices, also with Claude Desktop).
- [Part 3W Claude setup for claude.ai in the browser](CN_ROM_DEBLOAT_MANUAL.md#part-3w-claude-setup-for-claudeai-in-the-browser) (in the main manual) (claude.ai in the browser, also for network profile B).
- [Part 5 Before every re-run checklist](CN_ROM_DEBLOAT_MANUAL.md#part-5-before-every-re-run-checklist) (in the main manual), [Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) and [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (in the main manual) (network profile A re-runs; Claude Desktop users use [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) of this manual instead of 7WA).
- [Part 8 Undo emergencies and troubleshooting](CN_ROM_DEBLOAT_MANUAL.md#part-8-undo-emergencies-and-troubleshooting) (in the main manual) (all undo steps and common messages).
- [Part 9 Reference](CN_ROM_DEBLOAT_MANUAL.md#part-9-reference) (in the main manual), [Appendix A Corrections to the earlier answer](CN_ROM_DEBLOAT_MANUAL.md#appendix-a-corrections-to-the-earlier-answer) (in the main manual) and [Appendix B Sources](CN_ROM_DEBLOAT_MANUAL.md#appendix-b-sources) (in the main manual).

## Contents

- [Part 0 Read this first](#part-0-read-this-first)
  - [0.1 What this system does](#01-what-this-system-does)
  - [0.2 Answers to your decisions (complete)](#02-answers-to-your-decisions-complete)
  - [0.3 Which parts you follow (all paths)](#03-which-parts-you-follow-all-paths)
- [Part 2B Android setup vivo X300 Ultra network profile B](#part-2b-android-setup-vivo-x300-ultra-network-profile-b)
  - [2B.1 Charge and back up](#2b1-charge-and-back-up)
  - [2B.2 Keyboard](#2b2-keyboard)
  - [2B.3 Turn on Developer options and USB debugging](#2b3-turn-on-developer-options-and-usb-debugging)
  - [2B.4 Connect to the PC and authorize it](#2b4-connect-to-the-pc-and-authorize-it)
  - [2B.5 Optional: set Private DNS](#2b5-optional-set-private-dns)
  - [2B.6 Install and set up Shizuku](#2b6-install-and-set-up-shizuku)
  - [2B.7 Install and set up ShizuWall](#2b7-install-and-set-up-shizuwall)
  - [2B.8 Check the device from the PC](#2b8-check-the-device-from-the-pc)
- [Part 2D Android setup OnePlus Pad Pro network profile B](#part-2d-android-setup-oneplus-pad-pro-network-profile-b)
  - [2D.1 Charge and back up](#2d1-charge-and-back-up)
  - [2D.2 Keyboard](#2d2-keyboard)
  - [2D.3 Turn on Developer options and USB debugging](#2d3-turn-on-developer-options-and-usb-debugging)
  - [2D.4 Connect to the PC and authorize it](#2d4-connect-to-the-pc-and-authorize-it)
  - [2D.5 Optional: set Private DNS](#2d5-optional-set-private-dns)
  - [2D.6 Install and set up Shizuku](#2d6-install-and-set-up-shizuku)
  - [2D.7 Install and set up ShizuWall](#2d7-install-and-set-up-shizuwall)
  - [2D.8 Check the device from the PC](#2d8-check-the-device-from-the-pc)
- [Part 3D Claude setup for Claude Desktop with Desktop Commander](#part-3d-claude-setup-for-claude-desktop-with-desktop-commander)
  - [3D.1 Install Node.js](#3d1-install-nodejs)
  - [3D.2 Install Claude Desktop](#3d2-install-claude-desktop)
  - [3D.3 Add Desktop Commander](#3d3-add-desktop-commander)
  - [3D.4 Create the project in Claude Desktop](#3d4-create-the-project-in-claude-desktop)
  - [3D.5 Set the project instructions and knowledge files](#3d5-set-the-project-instructions-and-knowledge-files)
  - [3D.6 How you approve tool calls](#3d6-how-you-approve-tool-calls)
- [Part 4WB First run with claude.ai in the browser and network profile B](#part-4wb-first-run-with-claudeai-in-the-browser-and-network-profile-b)
  - [4WB.1 Before you start](#4wb1-before-you-start)
  - [4WB.2 Connect and check](#4wb2-connect-and-check)
  - [4WB.3 Take the read-only snapshot](#4wb3-take-the-read-only-snapshot)
  - [4WB.4 Upload the bundle and send the first-run prompt](#4wb4-upload-the-bundle-and-send-the-first-run-prompt)
  - [4WB.5 Answer Claude's inspection requests](#4wb5-answer-claudes-inspection-requests)
  - [4WB.6 Review and approve](#4wb6-review-and-approve)
  - [4WB.7 Save the plan and do the dry run](#4wb7-save-the-plan-and-do-the-dry-run)
  - [4WB.8 Apply the changes](#4wb8-apply-the-changes)
  - [4WB.9 Restart once, verify and measure](#4wb9-restart-once-verify-and-measure)
  - [4WB.10 Block the remaining daemons in ShizuWall](#4wb10-block-the-remaining-daemons-in-shizuwall)
  - [4WB.11 Check the device](#4wb11-check-the-device)
  - [4WB.12 Get Claude's report](#4wb12-get-claudes-report)
  - [4WB.13 Turn off the remaining ads by hand](#4wb13-turn-off-the-remaining-ads-by-hand)
  - [4WB.14 Finish](#4wb14-finish)
- [Part 4DA First run with Claude Desktop with Desktop Commander and network profile A](#part-4da-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-a)
  - [4DA.1 Before you start](#4da1-before-you-start)
  - [4DA.2 Connect and check](#4da2-connect-and-check)
  - [4DA.3 Start the session in Claude Desktop](#4da3-start-the-session-in-claude-desktop)
  - [4DA.4 Review and approve](#4da4-review-and-approve)
  - [4DA.5 Save the plan and do the dry run](#4da5-save-the-plan-and-do-the-dry-run)
  - [4DA.6 Apply the changes](#4da6-apply-the-changes)
  - [4DA.7 Restart once, verify and measure](#4da7-restart-once-verify-and-measure)
  - [4DA.8 Check the device](#4da8-check-the-device)
  - [4DA.9 Get Claude's report](#4da9-get-claudes-report)
  - [4DA.10 Turn off the remaining ads by hand](#4da10-turn-off-the-remaining-ads-by-hand)
  - [4DA.11 Finish](#4da11-finish)
- [Part 4DB First run with Claude Desktop with Desktop Commander and network profile B](#part-4db-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-b)
  - [4DB.1 Before you start](#4db1-before-you-start)
  - [4DB.2 Connect and check](#4db2-connect-and-check)
  - [4DB.3 Start the session in Claude Desktop](#4db3-start-the-session-in-claude-desktop)
  - [4DB.4 Review and approve](#4db4-review-and-approve)
  - [4DB.5 Save the plan and do the dry run](#4db5-save-the-plan-and-do-the-dry-run)
  - [4DB.6 Apply the changes](#4db6-apply-the-changes)
  - [4DB.7 Restart once, verify and measure](#4db7-restart-once-verify-and-measure)
  - [4DB.8 Block the remaining daemons in ShizuWall](#4db8-block-the-remaining-daemons-in-shizuwall)
  - [4DB.9 Check the device](#4db9-check-the-device)
  - [4DB.10 Get Claude's report](#4db10-get-claudes-report)
  - [4DB.11 Turn off the remaining ads by hand](#4db11-turn-off-the-remaining-ads-by-hand)
  - [4DB.12 Finish](#4db12-finish)
- [Part 5B Before every re-run checklist for network profile B](#part-5b-before-every-re-run-checklist-for-network-profile-b)
- [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b)
  - [6B.1 Before you start](#6b1-before-you-start)
  - [6B.2 Connect](#6b2-connect)
  - [6B.3 Drift check (changes nothing)](#6b3-drift-check-changes-nothing)
  - [6B.4 Re-apply and restart once](#6b4-re-apply-and-restart-once)
  - [6B.5 Check the device](#6b5-check-the-device)
  - [6B.6 Finish](#6b6-finish)
- [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a)
  - [SA.1 Turn the ShizuWall firewall off](#sa1-turn-the-shizuwall-firewall-off)
  - [SA.2 Optional: uninstall ShizuWall and Shizuku](#sa2-optional-uninstall-shizuwall-and-shizuku)
  - [SA.3 Re-run with Claude and network profile A](#sa3-re-run-with-claude-and-network-profile-a)
- [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b)
  - [7WB.0 Only when switching the network profile](#7wb0-only-when-switching-the-network-profile)
  - [7WB.1 Before you start](#7wb1-before-you-start)
  - [7WB.2 Connect and check](#7wb2-connect-and-check)
  - [7WB.3 Take the read-only snapshot](#7wb3-take-the-read-only-snapshot)
  - [7WB.4 Upload the bundle and send the re-run prompt](#7wb4-upload-the-bundle-and-send-the-re-run-prompt)
  - [7WB.5 Answer Claude's inspection requests](#7wb5-answer-claudes-inspection-requests)
  - [7WB.6 Review and approve](#7wb6-review-and-approve)
  - [7WB.7 Save the plan and do the dry run](#7wb7-save-the-plan-and-do-the-dry-run)
  - [7WB.8 Apply the changes](#7wb8-apply-the-changes)
  - [7WB.9 Restart once, verify and measure](#7wb9-restart-once-verify-and-measure)
  - [7WB.10 Block the remaining daemons in ShizuWall](#7wb10-block-the-remaining-daemons-in-shizuwall)
  - [7WB.11 Check the device](#7wb11-check-the-device)
  - [7WB.12 Get Claude's report](#7wb12-get-claudes-report)
  - [7WB.13 Turn off the remaining ads by hand](#7wb13-turn-off-the-remaining-ads-by-hand)
  - [7WB.14 Finish](#7wb14-finish)
- [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a)
  - [7DA.0 Only when switching the network profile](#7da0-only-when-switching-the-network-profile)
  - [7DA.1 Before you start](#7da1-before-you-start)
  - [7DA.2 Connect and check](#7da2-connect-and-check)
  - [7DA.3 Start the session in Claude Desktop](#7da3-start-the-session-in-claude-desktop)
  - [7DA.4 Review and approve](#7da4-review-and-approve)
  - [7DA.5 Save the plan and do the dry run](#7da5-save-the-plan-and-do-the-dry-run)
  - [7DA.6 Apply the changes](#7da6-apply-the-changes)
  - [7DA.7 Restart once, verify and measure](#7da7-restart-once-verify-and-measure)
  - [7DA.8 Check the device](#7da8-check-the-device)
  - [7DA.9 Get Claude's report](#7da9-get-claudes-report)
  - [7DA.10 Turn off the remaining ads by hand](#7da10-turn-off-the-remaining-ads-by-hand)
  - [7DA.11 Finish](#7da11-finish)
- [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b)
  - [7DB.0 Only when switching the network profile](#7db0-only-when-switching-the-network-profile)
  - [7DB.1 Before you start](#7db1-before-you-start)
  - [7DB.2 Connect and check](#7db2-connect-and-check)
  - [7DB.3 Start the session in Claude Desktop](#7db3-start-the-session-in-claude-desktop)
  - [7DB.4 Review and approve](#7db4-review-and-approve)
  - [7DB.5 Save the plan and do the dry run](#7db5-save-the-plan-and-do-the-dry-run)
  - [7DB.6 Apply the changes](#7db6-apply-the-changes)
  - [7DB.7 Restart once, verify and measure](#7db7-restart-once-verify-and-measure)
  - [7DB.8 Block the remaining daemons in ShizuWall](#7db8-block-the-remaining-daemons-in-shizuwall)
  - [7DB.9 Check the device](#7db9-check-the-device)
  - [7DB.10 Get Claude's report](#7db10-get-claudes-report)
  - [7DB.11 Turn off the remaining ads by hand](#7db11-turn-off-the-remaining-ads-by-hand)
  - [7DB.12 Finish](#7db12-finish)
- [Part 8B Troubleshooting for network profile B and Claude Desktop](#part-8b-troubleshooting-for-network-profile-b-and-claude-desktop)
  - [8B.1 Network profile B messages](#8b1-network-profile-b-messages)
  - [8B.2 Shizuku did not start](#8b2-shizuku-did-not-start)
  - [8B.3 Claude Desktop: Desktop Commander tools are missing](#8b3-claude-desktop-desktop-commander-tools-are-missing)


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
- **chain3**: Android's built-in per-app network firewall, used by ShizuWall.
- **-1 screen**: the page left of the home screen.
- **bg_restrict / mute**: the app stays installed but may not run in the background / may not send notifications.
- **Track W / Track D**: Claude in the browser (claude.ai) / Claude Desktop with the Desktop Commander tools.
- **Network profile A / B**: A = no app on the device; B = A plus ShizuWall in Shizuku mode.

### 0.2 Answers to your decisions (complete)

**Do you need the Claude Desktop app?** No. A browser tab cannot touch USB or run programs on your PC, which is why the earlier answer pushed Desktop + MCP. Here the toolkit does all device work on your PC, so claude.ai in the browser has everything it needs: you upload the snapshot folder and paste back one plan. This is Track W.

**Why does MCP exist then?** MCP (Model Context Protocol) is how Claude Desktop gets tools on your PC. A local MCP server such as Desktop Commander lets Claude run the toolkit commands and read the files itself, so you skip the upload and copy steps. That is Track D. It is optional.

**Which runtime do I recommend (no CLI)?** Track W: claude.ai in the browser plus the local toolkit.

- It is the GUI you prefer.

- It needs no extra software with full access to your PC.

- Claude can never run a command you did not run yourself.

- With the toolkit it loses nothing in accuracy.

Choose Track D only if you want Claude to run the commands for you; you still approve every change.

Two other GUI options exist and are not covered step by step:

- Claude Desktop's **Code** tab is Claude Code with a graphical window. It needs a paid plan and gives Claude a general shell.

- claude.ai with a **remote** Desktop Commander connector (`https://mcp.desktopcommander.app/mcp`) lets the browser run commands on your PC. The commands and their outputs pass through Desktop Commander's hosted relay, which stores them briefly.

**Chinese ecosystem apps:** you do not use them, so vivo/HeyTap push services may be background-restricted (never removed). App stores are only muted, because on China ROMs they also deliver updates for the stock camera and gallery.

**Network profile A or B (ShizuWall)?** Both are written out completely: profile A with the browser in the main manual; profile B in this secondary manual; for profile A with Claude Desktop, Part 1, the device setup (2A / 2C) and Part 6A are in the main manual and Parts 4DA / 7DA are here.

Profile A uses no app on the device. Apps are removed, disabled, suspended or background-restricted; optionally, domains are blocked with Private DNS. It survives every reboot with nothing running.

Profile B adds ShizuWall in Shizuku mode. It cuts network access for daemons that the ROM refuses to remove but that are still running. Its limits (research, 2026-11):

- Android clears these blocks at every restart. ShizuWall re-applies them only after Shizuku starts again (automatically on your allowed Wi-Fi if set up) and only if its auto-enable setting is ON.

- System-UID daemons (UID below 10000, many vivo/OPPO services) cannot be blocked at all.

- A blocked app's TCP connections to hard-coded IP addresses are silently dropped, not rejected.

- Developer options (Wireless debugging) must stay on, which some banking apps dislike.

Recommendation: start with profile A. To add profile B later, follow [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) (browser) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b) (Desktop); their first step does the Shizuku and ShizuWall setup.

**Can domains be blocked with REJECT instead of DROP (no retry storms)?** On the device without root, not as a true per-domain REJECT. Android gives no iptables access without root, and the only rootless on-device packet filter is the VPN slot, which you excluded. What this system offers instead fails just as fast for normal apps:

- Private DNS (optional) answers blocked names with NXDOMAIN or 0.0.0.0, so the name lookup fails at once and the app never opens a connection.

- Profile B's ShizuWall block makes the blocked app's UDP fail at once, and its DNS lookups should fail at once too (per Android's source). Its TCP connections to hard-coded IP addresses are dropped until they time out.

- On your home router (optional, only on that Wi-Fi), a firewall rule with action **reject** (OpenWrt `reject` sends a TCP reset or ICMP port-unreachable) gives true REJECT. Never use drop there.

**And for packages you remove or disable?** An uninstalled or disabled app cannot run, so it makes no network attempts at all, and nothing needs blocking. Suspended and background-restricted apps can still run when opened. Their domains can be covered by the optional Private DNS or by your router, and in profile B also by ShizuWall.

**Is Private DNS needed?** No, it is optional. It is general domain blocking (ads, trackers, telemetry on the provider's lists), not tied to the packages the toolkit changes. A provider hostname sends every lookup to that provider on every network, so at home it bypasses your router's DNS filtering (for example AdGuard Home); with 自动 (Automatic) the device uses each network's own DNS. The Part 2 sections show both choices.

**Shizuku, Canta, ShizuWall, Repel, Hail:**

- Shizuku: used only in profile B, to give ShizuWall its permissions.

- ShizuWall: profile B's per-app network block.

- Canta: not used. It removes apps on the device with the UAD-ng list, which the PC toolkit already does, with protection rules and undo files. The same ROM refusals apply to it.

- Hail: not used. Its freeze equals the toolkit's disable/suspend, and freezes persist without Hail.

- Repel: not used. Its DNS filter takes the VPN slot, and its firewall needs its own helper running.

**cameleonnbss/originos-toolkit:** evaluated and not installed. It targets OriginOS 5, lists OriginOS 6 only as "expected to work", and does not mention China builds. Its good ideas are built into this toolkit: a journal before every change, disable-first, and a revert command. Its `settings put` performance tweaks are deliberately not used.

**What your ROMs allow (verified in 2026-11):**

- **OriginOS 7 (Android 17):** the X300 Ultra refuses uninstall, disable AND suspend of vivo's own system apps without root. What still works: partner apps (†) uninstall, background restriction where the ROM accepts it, the vivo Quick App switch, the in-app ad switches, the optional Private DNS, and profile B for blockable daemons.

- **OriginOS 6:** much more works.

- **ColorOS 16 China** (the Pad Pro until its ColorOS 17 update, planned for December 2026): app-op writes from ADB are refused, and protected HeyTap packages silently refuse disable. `pm suspend` works but can reset at a restart; the toolkit re-checks and re-applies it.

**Can this run without Claude every time?** Yes. The first run, major upgrades and new packages need Claude. Routine re-runs after updates are fully automatic and deterministic with `reconcile` ([Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) / [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b)).

### 0.3 Which parts you follow (all paths)

One-time setup, in this order:

1. [Part 1 Windows setup](CN_ROM_DEBLOAT_MANUAL.md#part-1-windows-setup) (in the main manual) (once per PC).

2. For EACH device, the ONE Part 2 section for that device and its network profile: [Part 2A Android setup vivo X300 Ultra network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2a-android-setup-vivo-x300-ultra-network-profile-a) (in the main manual), [Part 2B Android setup vivo X300 Ultra network profile B](#part-2b-android-setup-vivo-x300-ultra-network-profile-b), [Part 2C Android setup OnePlus Pad Pro network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2c-android-setup-oneplus-pad-pro-network-profile-a) (in the main manual) or [Part 2D Android setup OnePlus Pad Pro network profile B](#part-2d-android-setup-oneplus-pad-pro-network-profile-b). The two devices may use different profiles.

3. The ONE Part 3 section for your Claude track: [Part 3W Claude setup for claude.ai in the browser](CN_ROM_DEBLOAT_MANUAL.md#part-3w-claude-setup-for-claudeai-in-the-browser) (in the main manual) or [Part 3D Claude setup for Claude Desktop with Desktop Commander](#part-3d-claude-setup-for-claude-desktop-with-desktop-commander).

Then the run parts. Each run part covers one device, so with two devices you do it once per device, one device connected at a time. Each device keeps its own state under `C:\AndroidDebloat\devices\<device id>\`.

| Your choice | First run | After a normal update (no Claude) | After a major upgrade, new packages or a profile switch |
|---|---|---|---|
| Browser (Track W), profile A | [Part 4WA](CN_ROM_DEBLOAT_MANUAL.md#part-4wa-first-run-with-claudeai-in-the-browser-and-network-profile-a) (in the main manual) | [Part 6A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) | [Part 7WA](CN_ROM_DEBLOAT_MANUAL.md#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (in the main manual) |
| Browser (Track W), profile B | [Part 4WB](#part-4wb-first-run-with-claudeai-in-the-browser-and-network-profile-b) | [Part 6B](#part-6b-re-run-without-claude-network-profile-b) | [Part 7WB](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) |
| Desktop (Track D), profile A | [Part 4DA](#part-4da-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-a) | [Part 6A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) | [Part 7DA](#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) |
| Desktop (Track D), profile B | [Part 4DB](#part-4db-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-b) | [Part 6B](#part-6b-re-run-without-claude-network-profile-b) | [Part 7DB](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b) |

Switching profiles: from A to B, the first step of [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b) does the Shizuku and ShizuWall setup. From B back to A: [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a).

Every re-run part starts with its own "Before you start" checklist (the same as [Part 5 Before every re-run checklist](CN_ROM_DEBLOAT_MANUAL.md#part-5-before-every-re-run-checklist) (in the main manual) or [Part 5B Before every re-run checklist for network profile B](#part-5b-before-every-re-run-checklist-for-network-profile-b), written out again). Problems at any time: [Part 8 Undo emergencies and troubleshooting](CN_ROM_DEBLOAT_MANUAL.md#part-8-undo-emergencies-and-troubleshooting) (in the main manual) and [Part 8B Troubleshooting for network profile B and Claude Desktop](#part-8b-troubleshooting-for-network-profile-b-and-claude-desktop).

[Back to contents](#contents)

## Part 2B Android setup vivo X300 Ultra network profile B

Do this once on the vivo X300 Ultra (China model V2547A, OriginOS 6 or OriginOS 7) for network profile B. Every step is complete here.

### 2B.1 Charge and back up

Charge above 50%. Back up photos and important data (cloud backup or copy to the PC).

### 2B.2 Keyboard

If you want Claude to consider removing a preinstalled Chinese keyboard, first install and select another keyboard (for example Gboard from the app store or Play Store) as the default under Settings (search `输入法`, input method). The toolkit always protects the keyboard that is currently selected or enabled.

### 2B.3 Turn on Developer options and USB debugging

1. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
2. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
3. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
4. Make sure the main switch at the top of Developer options is ON.
5. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
6. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

### 2B.4 Connect to the PC and authorize it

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

### 2B.5 Optional: set Private DNS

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

### 2B.6 Install and set up Shizuku

1. On the PC, open https://github.com/RikkaApps/Shizuku/releases in a browser and download the APK of the newest release (v13.6.0 or newer; the file name looks like `shizuku-v13.6.0.r1086.2650830c-release.apk`) into your Downloads folder. Use only this official page.
2. Install it from the Terminal: type `adb install "$env:USERPROFILE\Downloads\shizuku` and press the **Tab** key; PowerShell completes the file name. Then press Enter. It must print `Success`. (If your Downloads folder is in OneDrive, type `adb install ` with a space and drag the APK file from File Explorer into the Terminal window, then press Enter.)
3. On the device open the **Shizuku** app once.
4. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. It finds Shizuku's install-specific start file (`.../lib/arm64/libshizuku.so`, the same command the Shizuku app shows under "Start by connecting to a computer" > View command) and runs it. It must end with `Shizuku is running`. (The old command `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` from older guides does not work with Shizuku 13.6.)
5. Make Shizuku start by itself after a reboot (Android 13+, on the Wi-Fi network you allowed): in the Shizuku app tap **Start via Wireless debugging** > **Pairing** and follow its steps: in Developer options open **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)** and type the 6-digit code into the Shizuku notification. Then, in the Shizuku app, tap **Start** under "Start via Wireless debugging" once (the boot start re-uses the last start mode). Then open Shizuku's settings and turn ON **Start on boot** (the label may mention root; since v13.6.0 it also works without root on Android 13+ on that Wi-Fi). Note: at each boot Shizuku turns wireless debugging on by itself.
6. Battery protection so the ROM does not kill Shizuku: Settings, search `后台耗电管理` (background power consumption management), open it, find Shizuku and turn on **后台高耗电 (high background power usage)** for it. Then open the recent-apps screen, pull down (or long-press) the Shizuku card and tap the lock / padlock icon so OriginOS does not kill it.
7. If Shizuku does not start on Android 17 (OriginOS 7 / ColorOS 17): uninstall it (`adb uninstall moe.shizuku.privileged.api`), download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases, install it the same way (Tab completes the name), and repeat items 3 to 6 of this list. Install only one of the two.

### 2B.7 Install and set up ShizuWall

1. On the PC open https://github.com/AhmetCanArslan/ShizuWall/releases and download the APK of the newest release (v4.7.2 or newer). Use only this official page (its README also lists F-Droid and Google Play).
2. Install it: type `adb install "$env:USERPROFILE\Downloads\ShizuWall` and press **Tab** to complete the file name (if the file name starts differently, type the first letters of it), then Enter. It must print `Success`.
3. Open ShizuWall. When it asks for the working mode, choose **Shizuku**. Do NOT choose VPN mode (it takes the VPN slot) and not Root. Grant the Shizuku permission when asked.
4. Open ShizuWall's settings and set: **Show system apps** = ON; **Hide apps with a shared system UID** = ON (Android cannot block those apps individually); **Remember deleted apps** = ON (default); **Auto-enable firewall when Shizuku starts** = ON (without it ShizuWall does NOT re-apply your blocks after a reboot; it only shows a notification). Use the normal (blacklist) mode, not whitelist mode.
5. Leave the firewall switch OFF and tick no apps yet. A run decides which apps to block; you tick them after that run.

### 2B.8 Check the device from the PC

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK` and shows the device id (`vivo_v2547a`). For profile B it must also show `chain3    : available` (Android's built-in per-app network firewall) and `Shizuku   : running`. If chain3 is NOT available, this build cannot do profile B: use profile A instead ([Part 2A Android setup vivo X300 Ultra network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2a-android-setup-vivo-x300-ultra-network-profile-a) (in the main manual), then [Part 4WA First run with claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-4wa-first-run-with-claudeai-in-the-browser-and-network-profile-a) (in the main manual) or [Part 4DA First run with Claude Desktop with Desktop Commander and network profile A](#part-4da-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-a)).

[Back to contents](#contents)

## Part 2D Android setup OnePlus Pad Pro network profile B

Do this once on the OnePlus Pad Pro (China model OPD2404, ColorOS China) for network profile B. Every step is complete here.

### 2D.1 Charge and back up

Charge above 50%. Back up photos and important data (cloud backup or copy to the PC).

### 2D.2 Keyboard

If you want Claude to consider removing a preinstalled Chinese keyboard, first install and select another keyboard (for example Gboard from the app store or Play Store) as the default under Settings (search `输入法`, input method). The toolkit always protects the keyboard that is currently selected or enabled.

### 2D.3 Turn on Developer options and USB debugging

1. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
2. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
3. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
4. Make sure the main switch at the top of Developer options is ON.
5. Turn ON **USB 调试 (USB debugging)** and confirm.
6. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

### 2D.4 Connect to the PC and authorize it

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

### 2D.5 Optional: set Private DNS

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

### 2D.6 Install and set up Shizuku

1. On the PC, open https://github.com/RikkaApps/Shizuku/releases in a browser and download the APK of the newest release (v13.6.0 or newer; the file name looks like `shizuku-v13.6.0.r1086.2650830c-release.apk`) into your Downloads folder. Use only this official page.
2. Install it from the Terminal: type `adb install "$env:USERPROFILE\Downloads\shizuku` and press the **Tab** key; PowerShell completes the file name. Then press Enter. It must print `Success`. (If your Downloads folder is in OneDrive, type `adb install ` with a space and drag the APK file from File Explorer into the Terminal window, then press Enter.)
3. On the device open the **Shizuku** app once.
4. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. It finds Shizuku's install-specific start file (`.../lib/arm64/libshizuku.so`, the same command the Shizuku app shows under "Start by connecting to a computer" > View command) and runs it. It must end with `Shizuku is running`. (The old command `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` from older guides does not work with Shizuku 13.6.)
5. Make Shizuku start by itself after a reboot (Android 13+, on the Wi-Fi network you allowed): in the Shizuku app tap **Start via Wireless debugging** > **Pairing** and follow its steps: in Developer options open **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)** and type the 6-digit code into the Shizuku notification. Then, in the Shizuku app, tap **Start** under "Start via Wireless debugging" once (the boot start re-uses the last start mode). Then open Shizuku's settings and turn ON **Start on boot** (the label may mention root; since v13.6.0 it also works without root on Android 13+ on that Wi-Fi). Note: at each boot Shizuku turns wireless debugging on by itself.
6. Battery protection so the ROM does not kill Shizuku: Settings, search `自启动` (auto-launch) and allow Shizuku there; then search `耗电` (battery usage), open Shizuku's battery settings and allow background activity. Then lock Shizuku in the recent-apps screen (long-press its card > lock).
7. If Shizuku does not start on Android 17 (OriginOS 7 / ColorOS 17): uninstall it (`adb uninstall moe.shizuku.privileged.api`), download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases, install it the same way (Tab completes the name), and repeat items 3 to 6 of this list. Install only one of the two.

### 2D.7 Install and set up ShizuWall

1. On the PC open https://github.com/AhmetCanArslan/ShizuWall/releases and download the APK of the newest release (v4.7.2 or newer). Use only this official page (its README also lists F-Droid and Google Play).
2. Install it: type `adb install "$env:USERPROFILE\Downloads\ShizuWall` and press **Tab** to complete the file name (if the file name starts differently, type the first letters of it), then Enter. It must print `Success`.
3. Open ShizuWall. When it asks for the working mode, choose **Shizuku**. Do NOT choose VPN mode (it takes the VPN slot) and not Root. Grant the Shizuku permission when asked.
4. Open ShizuWall's settings and set: **Show system apps** = ON; **Hide apps with a shared system UID** = ON (Android cannot block those apps individually); **Remember deleted apps** = ON (default); **Auto-enable firewall when Shizuku starts** = ON (without it ShizuWall does NOT re-apply your blocks after a reboot; it only shows a notification). Use the normal (blacklist) mode, not whitelist mode.
5. Leave the firewall switch OFF and tick no apps yet. A run decides which apps to block; you tick them after that run.

### 2D.8 Check the device from the PC

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK` and shows the device id (`oneplus_opd2404`). For profile B it must also show `chain3    : available` (Android's built-in per-app network firewall) and `Shizuku   : running`. If chain3 is NOT available, this build cannot do profile B: use profile A instead ([Part 2C Android setup OnePlus Pad Pro network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2c-android-setup-oneplus-pad-pro-network-profile-a) (in the main manual), then [Part 4WA First run with claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-4wa-first-run-with-claudeai-in-the-browser-and-network-profile-a) (in the main manual) or [Part 4DA First run with Claude Desktop with Desktop Commander and network profile A](#part-4da-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-a)).

[Back to contents](#contents)

## Part 3D Claude setup for Claude Desktop with Desktop Commander

Do this once. Desktop Commander is a local MCP server: it gives Claude Desktop tools to run commands and read/write files on this PC. It runs with your user's full permissions, so the session prompts in this manual restrict it to the toolkit, and you approve each tool call.

### 3D.1 Install Node.js

Open Windows Terminal: press the Windows key, type `Terminal`, press Enter. A window titled "Windows PowerShell" (or "PowerShell") opens. Every command in this manual is typed (or pasted with right-click / Ctrl+V) into this window and run with Enter. You can keep using a window you already have open unless a step says to close and reopen it. If a command that starts with `adb` says it is not recognized, type `C:\platform-tools\adb.exe` instead of `adb` (for example `C:\platform-tools\adb.exe devices -l`).

```powershell
winget install --id OpenJS.NodeJS.LTS -e --source winget
```

Close and reopen the Terminal, then run `node --version`. It must print v22.12.0 or newer (Desktop Commander requires Node.js 22.12+). If it is older, run `winget upgrade --id OpenJS.NodeJS.LTS -e`.

### 3D.2 Install Claude Desktop

1. Open https://claude.com/download and download Claude for Windows (the normal installer, ClaudeSetup.exe). Prefer it over the Microsoft Store / MSIX package: MSIX installs were reported to read the MCP configuration from a different folder than the one the app's Edit Config button opens, so servers silently do not load.
2. Run the installer, open Claude Desktop and sign in with the same account you use on claude.ai.

### 3D.3 Add Desktop Commander

1. In Claude Desktop open **Settings** (click your name > Settings) > **Developer** > **Edit Config**. A folder opens with `claude_desktop_config.json`; open that file with Notepad.
2. Replace its whole content with the text below (if the file already contains other servers inside "mcpServers", add only the "desktop-commander" entry next to them). On Windows the command must be `cmd` with `/c npx`, which is what Desktop Commander's own Windows setup writes. Save the file.

```json
{
  "mcpServers": {
    "desktop-commander": {
      "command": "cmd",
      "args": ["/c", "npx", "-y", "@wonderwhy-er/desktop-commander@latest"]
    }
  }
}
```

3. Fully quit Claude Desktop: right-click the Claude icon in the Windows system tray (bottom right, near the clock; click the ^ arrow if hidden) > **Quit**. Closing the window is not enough.
4. Start Claude Desktop again. Open a new chat and click the tools / connectors button under the message box: `desktop-commander` must be listed with its tools (for example start_process, read_file, write_file).
5. If it is not listed: open `%APPDATA%\Claude\logs` (paste that into the File Explorer address bar) and read `mcp-server-desktop-commander.log` and `mcp.log`. If you installed Claude from the Store / MSIX, also put the same JSON file into `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json` (or reinstall with ClaudeSetup.exe), then quit from the tray and start again.
6. Turn off Desktop Commander's usage telemetry: in a new chat type `Use the Desktop Commander tool set_config_value to set telemetryEnabled to false, then show me the config.` and allow that one tool call.

### 3D.4 Create the project in Claude Desktop

Click **Projects**. If **CN-ROM Safe Debloat & Drift Auditor** already appears (you created it on claude.ai in Part 3W of the main manual), open it and check that its instructions and three knowledge files are there; if they are, skip 3D.5. Otherwise click **+ New project** and name it `CN-ROM Safe Debloat & Drift Auditor`.

### 3D.5 Set the project instructions and knowledge files

Click **Set project instructions**, paste the entire text below and save. It is the file `C:\AndroidDebloat\claude_project\PROJECT_INSTRUCTIONS.md`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.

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

Then, in the project's **Files** / **Project knowledge**, click **+** > **Upload from device** and add `KB_01_CN_ROM_PACKAGES_AND_SAFETY.md`, `KB_02_NETWORK_AND_TOOLS_POLICY.md`, `KB_03_WORKFLOW_PLAN_AND_STATE.md` from `C:\AndroidDebloat\claude_project\`. Do NOT upload PROMPT.md, PROMPT_v2.md or uad_lists.json (the toolkit fetches them fresh each run).

The first message of every chat (the priming message) is one of the prompt files in `C:\AndroidDebloat\claude_project\prompts\`: D1 for a first run, D2 for a re-run with Claude, D3 after a run. Each run part shows the right one in full.

### 3D.6 How you approve tool calls

Claude Desktop shows a permission box for every tool call. Choose **Allow once** for each `cndebloat.py` command and file access under `C:\AndroidDebloat`. Do not choose "Always allow" for start_process (so you see every command). Deny anything else (for example direct `adb shell pm ...` commands) and tell Claude to follow the session rules. Long commands (`apply --execute`, `finish`) may return before they end: Claude must follow them with read_process_output and never start them twice.

[Back to contents](#contents)

## Part 4WB First run with claude.ai in the browser and network profile B

Use this part for the first run on a device, after [Part 1 Windows setup](CN_ROM_DEBLOAT_MANUAL.md#part-1-windows-setup) (in the main manual), the Part 2 section for this device and profile B ([Part 2B Android setup vivo X300 Ultra network profile B](#part-2b-android-setup-vivo-x300-ultra-network-profile-b) or [Part 2D Android setup OnePlus Pad Pro network profile B](#part-2d-android-setup-oneplus-pad-pro-network-profile-b)), and [Part 3W Claude setup for claude.ai in the browser](CN_ROM_DEBLOAT_MANUAL.md#part-3w-claude-setup-for-claudeai-in-the-browser) (in the main manual). Every step is complete here. If you have two devices, do the whole part once for each device (one device connected at a time).

### 4WB.1 Before you start

Charge the device above 50% and back up your photos and important data (cloud backup or copy them to the PC). A factory reset is the last-resort fix and erases data.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

### 4WB.2 Connect and check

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

Network profile B: make sure Shizuku is running (the device on the Wi-Fi network you allowed for wireless debugging). Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start
```

It must end with `Shizuku is running` (or `Shizuku is already running`). If it says Shizuku did not start (this can happen on Android 17, OriginOS 7 / ColorOS 17), switch to the community fork of Shizuku:

1. Uninstall the official Shizuku: `adb uninstall moe.shizuku.privileged.api` (ShizuWall stays installed with its settings).
2. On the PC open https://github.com/thedjchi/Shizuku/releases and download the APK of the newest release into Downloads.
3. Install it: type `adb install "$env:USERPROFILE\Downloads\` followed by the first letters of the file name, press **Tab** to complete it, then Enter. It must print `Success`.
4. Open the Shizuku app once on the device, then run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` again. It must end with `Shizuku is running`.
5. Redo the boot start: Shizuku app > **Start via Wireless debugging** > **Pairing**; on the device Developer options > **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)**; type the 6-digit code into the Shizuku notification. Tap **Start** under "Start via Wireless debugging" once, then turn ON **Start on boot** in Shizuku's settings.
6. Battery protection again. vivo: Settings search `后台耗电管理`, allow **后台高耗电** for Shizuku, and lock its card in recent apps. OnePlus: Settings search `自启动` and allow Shizuku, search `耗电` and allow background activity for it, and lock its card in recent apps.
7. Open ShizuWall and grant it the Shizuku permission again if it asks; check that the firewall switch is ON and "Auto-enable firewall when Shizuku starts" is ON.

Run the device check:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK`. Read the lines: `managed   : no (OK)`; `Play Store` installed or not (if not, app stores are only muted); `chain3    : available` (Android's built-in per-app network firewall) is required for profile B; `app-ops   : readable`.

### 4WB.3 Take the read-only snapshot

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py snapshot --profile B
```

This changes nothing on the device. It downloads today's PROMPT.md, PROMPT_v2.md, README.md and uad_lists.json from GitHub (and archives the previous copies with a diff), reads the device, builds the upload folder and opens it in File Explorer. Read the `NOTE:` lines: they say what this ROM refuses (for example on OriginOS 7 vivo's own system apps cannot be uninstalled, disabled or suspended over ADB). Note the `RUN ID`.

### 4WB.4 Upload the bundle and send the first-run prompt

1. File Explorer opens the UPLOAD FOLDER automatically (its path is also printed after `UPLOAD FOLDER (for claude.ai):`). If it did not open, copy the printed path, press Windows+E, paste it into the address bar and press Enter.
2. In the browser, open https://claude.ai, click **Projects** in the left sidebar, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it (type in the box on the project page).
3. In File Explorer press Ctrl+A to select every file in the upload folder, and drag them into the chat box (or click the + / paperclip button > upload files, and select them all). Wait until every file shows as uploaded.
4. If claude.ai says the files are too large or the conversation is too long: start a new chat in the project and upload the files again without `04_top_before.txt` and `05_thermal_before.txt`. If it still fails, tell Claude which file was refused.

This is the priming message of this chat. Paste it and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\W1_FIRST_RUN_PROFILE_B.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: FIRST RUN | TRACK W (claude.ai in the browser; you have NO shell access)
Network profile B (with ShizuWall in Shizuku mode): everything in profile A (Private DNS is optional; I may skip it), plus network_block: true for daemons that remain runnable AND have chain3_blockable = yes in 02_packages.csv. Never for system/shared UIDs. Every network_block item must also be bg_restrict or mute.

I uploaded the snapshot bundle from my toolkit (files 00 to 08). It was produced today; 06_PROMPT.md and 07_PROMPT_v2.md are the LIVE upstream prompts fetched today.

Do this, following the project instructions and KB_01 to KB_03:
1. Read 00_README_FOR_CLAUDE.md first, then 01_device_summary.json and the platform notes. Tell me in 3 lines what this ROM refuses and what that means for this run.
2. Read 08_upstream_changes.md and say which flagged upstream lines you adopt or override, and why.
3. Build the candidate list from 02_packages.csv using 06_PROMPT.md Phase 3 (Groups A1-A4, Recommended / Advanced / Expert, Group C, Optimize) with the CN-ROM overrides, protections, evidence labels and heat/battery checks. If you need deeper facts for specific packages, give me ONE command line `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages <a,b,c>` and wait for me to upload the 12_inspect file.
4. Deliver: (A) the grouped tables in chat, (B) the review page as an HTML artifact made from the 07_PROMPT_v2.md template (only DATA changed, mapping in KB_03 section 4), (C) the thermal & battery risk assessment, (D) the "Do it yourself" list for this ROM and network profile, (E) counts, protected apps, "probably yours" and "left out for safety" lists, and a two-line recommendation.
5. STOP. Do not output a plan until I paste my approval code.
```

### 4WB.5 Answer Claude's inspection requests

If Claude gives you a line that starts with `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages`, run it in the Terminal (it is read-only). It writes a file named like `12_inspect_20261205_103000.md` into the same upload folder. Drag that file into the chat and say `Here is the inspection.` Repeat if Claude asks again.

### 4WB.6 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat. At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

### 4WB.7 Save the plan and do the dry run

1. Claude answers with a ```json code block (and maybe a plan.json file). Hover over the code block and click its **Copy** button.
2. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --clipboard`. If you downloaded a plan.json file instead, run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --file "$env:USERPROFILE\Downloads\plan.json"`.
3. It must print `Plan saved`. If it prints `The plan was NOT saved`, the message names the file `plan_errors.txt` with its full path: drag that file from File Explorer into the same chat and say `Fix only these items and output the corrected plan.json`. Then repeat items 1 to 3.
4. Dry run (changes nothing): `py -3 C:\AndroidDebloat\tool\cndebloat.py apply`. Read the list: every line shows the item id, package, action and what would happen. `BLOCKED` lines are packages the local denylist refused; `KEPT` lines are packages another staying app depends on; `restrict_only` lines are app stores / push services that are only muted or restricted. If it does not match what you approved, tell Claude what is wrong and repeat items 1 to 4 with the corrected plan.

### 4WB.8 Apply the changes

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py apply --execute
```

For every item the tool first writes the undo line into rollback.bat / rollback.sh, then makes the change, then reads the result back and logs it in removal_log.csv. It does not stop to ask questions; refusals by the ROM are logged and handled by your "If refused" choice. At the end it prints a summary, the folder of the rollback files, and the next command. Do not unplug the device while it runs. If the cable drops or the run stops, reconnect and run the SAME command again: it resumes and keeps every undo line already written.

### 4WB.9 Restart once, verify and measure

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10
```

The device restarts ONCE. The tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during the boot (already approved), waits until the device has been on for 3 minutes, measures again, reads the crash log, watches CPU and heat for 10 minutes (to catch retry loops of restricted services), then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat. Total about 15 minutes. Keep the device connected and unlocked. At the end it prints the before/after table and opens the folder `upload_to_claude_after` in File Explorer. If it is interrupted, run the same command again: it never restarts the device a second time for the same run.

### 4WB.10 Block the remaining daemons in ShizuWall

1. Open the run folder and open **shizuwall_targets.txt**. It lists the apps that can still run and that Android's per-app firewall can block (system-UID apps are excluded; uninstalled or disabled apps need no block). If the file does not exist, no app needs a network block: skip the rest of this list.
2. Make sure Shizuku is running: open the Shizuku app; if it is stopped, keep USB connected and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (it must end with `Shizuku is running`).
3. Open ShizuWall, find each listed app (search by name or package name) and tick it. Then turn the firewall switch ON.
4. Verify from the PC: `py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile`. In the section "Network profile B: ShizuWall blocks right now" every app must show `blocked`.
5. Restart the device once (`adb reboot`), let it join the Wi-Fi network you allowed for wireless debugging, wait 2 minutes, and run the same `reconcile` again. If an app shows `NOT blocked`, Shizuku did not start by itself: run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (ShizuWall re-applies when Shizuku starts if its auto-enable setting is ON), and check Shizuku's battery / auto-launch settings again.
6. During the next hour of normal use, check that notifications arrive, the app store can update an app, the camera saves a photo and the gallery opens it, and the device does not get unusually warm. If something stops working, untick in ShizuWall the app most likely responsible and tell Claude.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 4WB.11 Check the device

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

### 4WB.12 Get Claude's report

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

### 4WB.13 Turn off the remaining ads by hand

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

### 4WB.14 Finish

Network profile B needs **Wireless debugging** so that Shizuku can restart after every reboot, so Developer options must stay ON. You can turn OFF **USB 调试 (USB debugging)** while you do not use the PC (Shizuku may switch debugging on again at boot). If a banking app refuses to run because Developer options is on, choose: turn Developer options off while you use that app (ShizuWall blocks stop until Shizuku runs again: turn it back on and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`, or let Shizuku start on your Wi-Fi), or switch the device to network profile A with [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a).

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b).

[Back to contents](#contents)

## Part 4DA First run with Claude Desktop with Desktop Commander and network profile A

Use this part for the first run on a device, after [Part 1 Windows setup](CN_ROM_DEBLOAT_MANUAL.md#part-1-windows-setup) (in the main manual), the Part 2 section for this device and profile A ([Part 2A Android setup vivo X300 Ultra network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2a-android-setup-vivo-x300-ultra-network-profile-a) (in the main manual) or [Part 2C Android setup OnePlus Pad Pro network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2c-android-setup-oneplus-pad-pro-network-profile-a) (in the main manual)), and [Part 3D Claude setup for Claude Desktop with Desktop Commander](#part-3d-claude-setup-for-claude-desktop-with-desktop-commander). Every step is complete here. If you have two devices, do the whole part once for each device (one device connected at a time).

### 4DA.1 Before you start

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

### 4DA.2 Connect and check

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

### 4DA.3 Start the session in Claude Desktop

1. Open Claude Desktop, click **Projects**, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it.
2. Check that the Desktop Commander tools are on for this chat: click the tools / connectors button (slider or hammer icon) under the message box; `desktop-commander` must be listed and enabled.

Paste this prompt and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D1_FIRST_RUN_PROFILE_A.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: FIRST RUN | TRACK D (Claude Desktop with the Desktop Commander tools)
Network profile A (no ShizuWall, no app running on the device): use uninstall / disable / suspend / mute / restrict_overlay / bg_restrict only (Private DNS is optional; I may skip it). Do not propose network_block.
Workspace: C:\AndroidDebloat. My device is connected by USB and unlocked.

Rules for this session: run ONLY `py -3 C:\AndroidDebloat\tool\cndebloat.py ...` commands and read/write files under C:\AndroidDebloat. Never run adb change commands yourself. apply --execute and finish run long (finish about 15 minutes): if your tool call returns early, follow the running process with read_process_output and never start the same command twice. Ask me before every command that changes the device (apply --execute, finish, restore).

Do this, following the project instructions and KB_01 to KB_03:
1. Run `py -3 C:\AndroidDebloat\tool\cndebloat.py doctor` and show me the result.
2. Run `py -3 C:\AndroidDebloat\tool\cndebloat.py snapshot --profile A`. Note the RUN ID and the UPLOAD FOLDER it prints.
3. Read every file in that upload folder, starting with 00_README_FOR_CLAUDE.md. Tell me in 3 lines what this ROM refuses. Report which flagged upstream lines (08_upstream_changes.md) you adopt or override.
4. Build the candidate list from 02_packages.csv using 06_PROMPT.md Phase 3 with the CN-ROM overrides. For deeper facts run `cndebloat.py inspect --packages <a,b,c>` yourself (read-only).
5. Deliver: grouped tables in chat; the review page made from the 07_PROMPT_v2.md template (only DATA changed, KB_03 section 4), saved as review_interactive.html in the run folder and also shown as an artifact if you can; review.md in the run folder; the thermal & battery assessment; the "Do it yourself" list; counts and lists; a two-line recommendation.
6. STOP until I paste my approval code. Then write plan.json into the run folder, run `cndebloat.py save-plan --file <run folder>\plan.json`, then the dry run `cndebloat.py apply`, show me its output and wait for my "execute".
```

Claude Desktop asks before each tool use. Choose **Allow once** for each `cndebloat.py` command (doctor, snapshot, inspect, save-plan, apply) and for file reads/writes under `C:\AndroidDebloat`. Do not choose "Always allow" for commands, so you keep seeing each one. Deny anything else (for example a direct `adb shell pm ...` command) and tell Claude to follow the session rules.

### 4DA.4 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat (or double-click review_interactive.html in the run folder, which Claude saved there). At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 4DA.5 Save the plan and do the dry run

Claude writes plan.json into the run folder, runs `save-plan --file ...` and the dry run `apply`, and shows you the dry-run list. Every line shows the item id, package, action and what would happen; `BLOCKED` = refused by the local denylist, `KEPT` = another staying app depends on it, `restrict_only` = only muted or restricted. If it matches what you approved, reply `execute`. If not, tell Claude what to change.

### 4DA.6 Apply the changes

After your `execute`, Claude asks to run `cndebloat.py apply --execute`. Allow it once. For every item the tool writes the undo line first, then changes, then reads back and logs. Do not unplug the device. If the cable drops, reconnect and let Claude run the same command again: it resumes and keeps every undo line already written.

### 4DA.7 Restart once, verify and measure

Claude asks to run `cndebloat.py finish --health-minutes 10`. Allow it once. The device restarts ONCE; the tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during boot, waits 3 minutes after boot, measures, reads the crash log, watches CPU/heat for 10 minutes, then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat (about 15 minutes). Keep the device connected and unlocked.

Important: Claude's tool call may come back before `finish` ends; that is normal. If Claude asks to run `finish` (or `apply --execute`) a SECOND time for the same run, click **Deny** and tell it: `The command is still running. Follow it with read_process_output until it prints the before/after table. Do not start it again.` (Even if it were started twice, the toolkit would not restart the device a second time.) If you prefer, deny the call, run `py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10` yourself in the Terminal, then tell Claude `finish is done`.

### 4DA.8 Check the device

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

### 4DA.9 Get Claude's report

Paste this prompt into the same chat, fill in your check results, and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D3_AFTER_THE_RUN.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: AFTER THE RUN | TRACK D
finish has completed. My device checks after the restart: <write here what works and what does not: unlock, lock screen, calls, SMS, mobile data, Wi-Fi, Bluetooth, camera photo + video + lens switch, gallery from the camera thumbnail, notifications, Play Store / app store, alarms, banking apps>.

Read report.md, results.json, removal_log.csv and upload_to_claude_after\logcat_crash_after.txt in the run folder yourself. Then follow project instructions section 6: restate the measured table from report.md only, explain every refused or failed item and its manual alternative, flag crash-buffer entries for changed packages, list the † apps that cannot be restored, tell me what to re-check after the next system update, and ask whether I want another round.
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

### 4DA.10 Turn off the remaining ads by hand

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

### 4DA.11 Finish

When everything works: on the device open Settings > Developer options (search `开发者选项`) and turn the switch at the top OFF. This is safer, and many banking apps refuse to run while it is on. It also switches USB debugging off (and on the OnePlus Pad Pro 禁止权限监控); every re-run part starts by turning them back on. Your undo files keep working: you only need USB debugging on again before using them.

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (in the main manual) or [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a).

[Back to contents](#contents)

## Part 4DB First run with Claude Desktop with Desktop Commander and network profile B

Use this part for the first run on a device, after [Part 1 Windows setup](CN_ROM_DEBLOAT_MANUAL.md#part-1-windows-setup) (in the main manual), the Part 2 section for this device and profile B ([Part 2B Android setup vivo X300 Ultra network profile B](#part-2b-android-setup-vivo-x300-ultra-network-profile-b) or [Part 2D Android setup OnePlus Pad Pro network profile B](#part-2d-android-setup-oneplus-pad-pro-network-profile-b)), and [Part 3D Claude setup for Claude Desktop with Desktop Commander](#part-3d-claude-setup-for-claude-desktop-with-desktop-commander). Every step is complete here. If you have two devices, do the whole part once for each device (one device connected at a time).

### 4DB.1 Before you start

Charge the device above 50% and back up your photos and important data (cloud backup or copy them to the PC). A factory reset is the last-resort fix and erases data.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

### 4DB.2 Connect and check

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

Network profile B: make sure Shizuku is running (the device on the Wi-Fi network you allowed for wireless debugging). Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start
```

It must end with `Shizuku is running` (or `Shizuku is already running`). If it says Shizuku did not start (this can happen on Android 17, OriginOS 7 / ColorOS 17), switch to the community fork of Shizuku:

1. Uninstall the official Shizuku: `adb uninstall moe.shizuku.privileged.api` (ShizuWall stays installed with its settings).
2. On the PC open https://github.com/thedjchi/Shizuku/releases and download the APK of the newest release into Downloads.
3. Install it: type `adb install "$env:USERPROFILE\Downloads\` followed by the first letters of the file name, press **Tab** to complete it, then Enter. It must print `Success`.
4. Open the Shizuku app once on the device, then run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` again. It must end with `Shizuku is running`.
5. Redo the boot start: Shizuku app > **Start via Wireless debugging** > **Pairing**; on the device Developer options > **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)**; type the 6-digit code into the Shizuku notification. Tap **Start** under "Start via Wireless debugging" once, then turn ON **Start on boot** in Shizuku's settings.
6. Battery protection again. vivo: Settings search `后台耗电管理`, allow **后台高耗电** for Shizuku, and lock its card in recent apps. OnePlus: Settings search `自启动` and allow Shizuku, search `耗电` and allow background activity for it, and lock its card in recent apps.
7. Open ShizuWall and grant it the Shizuku permission again if it asks; check that the firewall switch is ON and "Auto-enable firewall when Shizuku starts" is ON.

Run the device check:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK`. Read the lines: `managed   : no (OK)`; `Play Store` installed or not (if not, app stores are only muted); `chain3    : available` (Android's built-in per-app network firewall) is required for profile B; `app-ops   : readable`.

### 4DB.3 Start the session in Claude Desktop

1. Open Claude Desktop, click **Projects**, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it.
2. Check that the Desktop Commander tools are on for this chat: click the tools / connectors button (slider or hammer icon) under the message box; `desktop-commander` must be listed and enabled.

Paste this prompt and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D1_FIRST_RUN_PROFILE_B.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: FIRST RUN | TRACK D (Claude Desktop with the Desktop Commander tools)
Network profile B (with ShizuWall in Shizuku mode): everything in profile A (Private DNS is optional; I may skip it), plus network_block: true for daemons that remain runnable AND have chain3_blockable = yes in 02_packages.csv. Never for system/shared UIDs. Every network_block item must also be bg_restrict or mute.
Workspace: C:\AndroidDebloat. My device is connected by USB and unlocked.

Rules for this session: run ONLY `py -3 C:\AndroidDebloat\tool\cndebloat.py ...` commands and read/write files under C:\AndroidDebloat. Never run adb change commands yourself. apply --execute and finish run long (finish about 15 minutes): if your tool call returns early, follow the running process with read_process_output and never start the same command twice. Ask me before every command that changes the device (apply --execute, finish, restore).

Do this, following the project instructions and KB_01 to KB_03:
1. Run `py -3 C:\AndroidDebloat\tool\cndebloat.py doctor` and show me the result.
2. Run `py -3 C:\AndroidDebloat\tool\cndebloat.py snapshot --profile B`. Note the RUN ID and the UPLOAD FOLDER it prints.
3. Read every file in that upload folder, starting with 00_README_FOR_CLAUDE.md. Tell me in 3 lines what this ROM refuses. Report which flagged upstream lines (08_upstream_changes.md) you adopt or override.
4. Build the candidate list from 02_packages.csv using 06_PROMPT.md Phase 3 with the CN-ROM overrides. For deeper facts run `cndebloat.py inspect --packages <a,b,c>` yourself (read-only).
5. Deliver: grouped tables in chat; the review page made from the 07_PROMPT_v2.md template (only DATA changed, KB_03 section 4), saved as review_interactive.html in the run folder and also shown as an artifact if you can; review.md in the run folder; the thermal & battery assessment; the "Do it yourself" list; counts and lists; a two-line recommendation.
6. STOP until I paste my approval code. Then write plan.json into the run folder, run `cndebloat.py save-plan --file <run folder>\plan.json`, then the dry run `cndebloat.py apply`, show me its output and wait for my "execute".
```

Claude Desktop asks before each tool use. Choose **Allow once** for each `cndebloat.py` command (doctor, snapshot, inspect, save-plan, apply) and for file reads/writes under `C:\AndroidDebloat`. Do not choose "Always allow" for commands, so you keep seeing each one. Deny anything else (for example a direct `adb shell pm ...` command) and tell Claude to follow the session rules.

### 4DB.4 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat (or double-click review_interactive.html in the run folder, which Claude saved there). At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 4DB.5 Save the plan and do the dry run

Claude writes plan.json into the run folder, runs `save-plan --file ...` and the dry run `apply`, and shows you the dry-run list. Every line shows the item id, package, action and what would happen; `BLOCKED` = refused by the local denylist, `KEPT` = another staying app depends on it, `restrict_only` = only muted or restricted. If it matches what you approved, reply `execute`. If not, tell Claude what to change.

### 4DB.6 Apply the changes

After your `execute`, Claude asks to run `cndebloat.py apply --execute`. Allow it once. For every item the tool writes the undo line first, then changes, then reads back and logs. Do not unplug the device. If the cable drops, reconnect and let Claude run the same command again: it resumes and keeps every undo line already written.

### 4DB.7 Restart once, verify and measure

Claude asks to run `cndebloat.py finish --health-minutes 10`. Allow it once. The device restarts ONCE; the tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during boot, waits 3 minutes after boot, measures, reads the crash log, watches CPU/heat for 10 minutes, then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat (about 15 minutes). Keep the device connected and unlocked.

Important: Claude's tool call may come back before `finish` ends; that is normal. If Claude asks to run `finish` (or `apply --execute`) a SECOND time for the same run, click **Deny** and tell it: `The command is still running. Follow it with read_process_output until it prints the before/after table. Do not start it again.` (Even if it were started twice, the toolkit would not restart the device a second time.) If you prefer, deny the call, run `py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10` yourself in the Terminal, then tell Claude `finish is done`.

### 4DB.8 Block the remaining daemons in ShizuWall

1. Open the run folder and open **shizuwall_targets.txt**. It lists the apps that can still run and that Android's per-app firewall can block (system-UID apps are excluded; uninstalled or disabled apps need no block). If the file does not exist, no app needs a network block: skip the rest of this list.
2. Make sure Shizuku is running: open the Shizuku app; if it is stopped, keep USB connected and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (it must end with `Shizuku is running`).
3. Open ShizuWall, find each listed app (search by name or package name) and tick it. Then turn the firewall switch ON.
4. Verify from the PC: `py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile`. In the section "Network profile B: ShizuWall blocks right now" every app must show `blocked`.
5. Restart the device once (`adb reboot`), let it join the Wi-Fi network you allowed for wireless debugging, wait 2 minutes, and run the same `reconcile` again. If an app shows `NOT blocked`, Shizuku did not start by itself: run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (ShizuWall re-applies when Shizuku starts if its auto-enable setting is ON), and check Shizuku's battery / auto-launch settings again.
6. During the next hour of normal use, check that notifications arrive, the app store can update an app, the camera saves a photo and the gallery opens it, and the device does not get unusually warm. If something stops working, untick in ShizuWall the app most likely responsible and tell Claude.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 4DB.9 Check the device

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

### 4DB.10 Get Claude's report

Paste this prompt into the same chat, fill in your check results, and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D3_AFTER_THE_RUN.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: AFTER THE RUN | TRACK D
finish has completed. My device checks after the restart: <write here what works and what does not: unlock, lock screen, calls, SMS, mobile data, Wi-Fi, Bluetooth, camera photo + video + lens switch, gallery from the camera thumbnail, notifications, Play Store / app store, alarms, banking apps>.

Read report.md, results.json, removal_log.csv and upload_to_claude_after\logcat_crash_after.txt in the run folder yourself. Then follow project instructions section 6: restate the measured table from report.md only, explain every refused or failed item and its manual alternative, flag crash-buffer entries for changed packages, list the † apps that cannot be restored, tell me what to re-check after the next system update, and ask whether I want another round.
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

### 4DB.11 Turn off the remaining ads by hand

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

### 4DB.12 Finish

Network profile B needs **Wireless debugging** so that Shizuku can restart after every reboot, so Developer options must stay ON. You can turn OFF **USB 调试 (USB debugging)** while you do not use the PC (Shizuku may switch debugging on again at boot). If a banking app refuses to run because Developer options is on, choose: turn Developer options off while you use that app (ShizuWall blocks stop until Shizuku runs again: turn it back on and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`, or let Shizuku start on your Wi-Fi), or switch the device to network profile A with [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a).

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b).

[Back to contents](#contents)

## Part 5B Before every re-run checklist for network profile B

A printable checklist for network profile B. Every profile B re-run part (6B, 7WB, 7DB) repeats it in its first step (7WB leaves out the Claude Desktop line), so you never need to come back here. For network profile A use [Part 5 Before every re-run checklist](CN_ROM_DEBLOAT_MANUAL.md#part-5-before-every-re-run-checklist) (in the main manual).

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. Track D: also `winget upgrade --id OpenJS.NodeJS.LTS -e`. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).
- Network profile B: Shizuku still installed; ShizuWall's "Auto-enable firewall when Shizuku starts" still ON; Wireless debugging still ON.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

[Back to contents](#contents)

## Part 6B Re-run without Claude network profile B

Use this after every normal system update (security patch, minor OTA) and whenever you notice an app came back. It takes a few minutes plus one restart, costs no Claude usage, and only re-applies what you already approved. Every step is complete here. If you have two devices, do this part once per device (one device connected at a time).

### 6B.1 Before you start

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. Track D: also `winget upgrade --id OpenJS.NodeJS.LTS -e`. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).
- Network profile B: Shizuku still installed; ShizuWall's "Auto-enable firewall when Shizuku starts" still ON; Wireless debugging still ON.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

### 6B.2 Connect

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

Network profile B: make sure Shizuku is running (connect the device to the Wi-Fi network you allowed for wireless debugging), then run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start
```

It must end with `Shizuku is running` (or `Shizuku is already running`). If it says Shizuku did not start (this can happen on Android 17, OriginOS 7 / ColorOS 17) after an upgrade, switch to the community fork of Shizuku:

1. Uninstall the official Shizuku: `adb uninstall moe.shizuku.privileged.api` (ShizuWall stays installed with its settings).
2. On the PC open https://github.com/thedjchi/Shizuku/releases and download the APK of the newest release into Downloads.
3. Install it: type `adb install "$env:USERPROFILE\Downloads\` followed by the first letters of the file name, press **Tab** to complete it, then Enter. It must print `Success`.
4. Open the Shizuku app once on the device, then run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` again. It must end with `Shizuku is running`.
5. Redo the boot start: Shizuku app > **Start via Wireless debugging** > **Pairing**; on the device Developer options > **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)**; type the 6-digit code into the Shizuku notification. Tap **Start** under "Start via Wireless debugging" once, then turn ON **Start on boot** in Shizuku's settings.
6. Battery protection again. vivo: Settings search `后台耗电管理`, allow **后台高耗电** for Shizuku, and lock its card in recent apps. OnePlus: Settings search `自启动` and allow Shizuku, search `耗电` and allow background activity for it, and lock its card in recent apps.
7. Open ShizuWall and grant it the Shizuku permission again if it asks; check that the firewall switch is ON and "Auto-enable firewall when Shizuku starts" is ON.

### 6B.3 Drift check (changes nothing)

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile
```

Read the report from the top:

1. FIRST look at the section **Network profile B: ShizuWall blocks right now**. Every app must show `blocked`. If any shows `NOT blocked` or `unknown`: make sure the device is on your allowed Wi-Fi, run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (must end with `Shizuku is running`), open ShizuWall and check that the firewall switch is ON, that those apps are ticked and that "Auto-enable firewall when Shizuku starts" is ON. Then run `reconcile` again until every app shows `blocked`. The tool never prints COMPLIANT while a block is missing.
2. `REGRESSED` lists approved changes the update undid (for example an app enabled again). They are re-applied in the next step.
3. `Settings drift` above 0: an approved setting (Wi-Fi scanning, Bluetooth scanning, vivo Quick Apps) was switched back. It is re-applied in the next step too.
4. `NEW_SINCE_LAST_RUN` lists packages the update added. They are never changed automatically. A line starting `ADVICE:` says so: finish this part, then do [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b) when you have time.
5. The line `Checked ... OS change: **MAJOR_UPGRADE**` at the top means a big upgrade (new Android or new skin version). The next step refuses to run then: do [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b) instead.
6. `ROLLED_BACK_BY_USER` lists changes you undid with a rollback file; they are never re-applied. `Notes` lines (for example an app's standby bucket after you opened it) need no action. `REMOVED_BY_OTA`: the update deleted that package; nothing to do.
7. `COMPLIANT: nothing to re-apply.` means everything is as approved: go to the last step of this part.
8. The line `DRY RUN: nothing was changed. To re-apply the n regressed item(s) above, run the same command with --execute.` is normal; that is the next step.

### 6B.4 Re-apply and restart once

Only if REGRESSED or Settings drift was listed:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile --execute
```

It creates a new run folder whose name ends in `_reconcile`, writes the undo lines first, and re-applies only the regressed items. It ends with `Re-applied. Next: restart once, verify and report. Run exactly:` followed by a complete command such as the one below. Copy THAT printed line (it contains your run id) and run it; the line below is only an example:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py finish --run 20261205_101500_reconcile
```

The device restarts once (about 4 minutes; no health watch).

### 6B.5 Check the device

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

### 6B.6 Finish

Run the drift check once more:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile
```

It must say `COMPLIANT: nothing to re-apply.` and every app in the Network profile B section must show `blocked` (if not, do the first item of the drift-check step again).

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

Network profile B needs **Wireless debugging** so that Shizuku can restart after every reboot, so Developer options must stay ON. You can turn OFF **USB 调试 (USB debugging)** while you do not use the PC (Shizuku may switch debugging on again at boot). If a banking app refuses to run because Developer options is on, choose: turn Developer options off while you use that app (ShizuWall blocks stop until Shizuku runs again: turn it back on and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`, or let Shizuku start on your Wi-Fi), or switch the device to network profile A with [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a).

Next time: for a normal update use this part again; after a major upgrade or when new packages are reported use [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b).

[Back to contents](#contents)

## Part SA Switch a device from network profile B back to profile A

Do this when a device used network profile B until now and you want network profile A (the path of the main manual).

### SA.1 Turn the ShizuWall firewall off

On the device open ShizuWall and turn the firewall switch OFF.

### SA.2 Optional: uninstall ShizuWall and Shizuku

Skip this step if you want to keep the two apps installed (if you keep them, also turn OFF **Start on boot** in Shizuku's settings and **Auto-enable firewall when Shizuku starts** in ShizuWall's settings, so that neither starts by itself). Otherwise:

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

Then uninstall both apps (each command must print `Success`):

```powershell
adb uninstall com.arslan.shizuwall
adb uninstall moe.shizuku.privileged.api
```

### SA.3 Re-run with Claude and network profile A

Do a re-run with Claude and `--profile A`: [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (in the main manual) (browser) or [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a) (Claude Desktop: skip its step 7DA.0, you already did it here). Its finish step saves profile A as the approved state; from then on use [Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) instead of [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b). Wireless debugging is no longer needed; you may turn Developer options off at the end of that part.

[Back to contents](#contents)

## Part 7WB Re-run with Claude using claude.ai in the browser and network profile B

Use this after a MAJOR system upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), when [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b) reports new packages (NEW_SINCE_LAST_RUN), when you want to switch the network profile, or whenever you want Claude to review the device again. Every step is complete here.

### 7WB.0 Only when switching the network profile

Do this step ONLY if this device used network profile A until now and you want to add profile B. Otherwise go to the next step. It installs and sets up Shizuku and ShizuWall; this re-run (with `--profile B`) then decides which daemons to block. Do the list for your device.

**If your device is the vivo X300 Ultra:**

Turn on Wireless debugging and connect:

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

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

Install and set up Shizuku:

1. On the PC, open https://github.com/RikkaApps/Shizuku/releases in a browser and download the APK of the newest release (v13.6.0 or newer; the file name looks like `shizuku-v13.6.0.r1086.2650830c-release.apk`) into your Downloads folder. Use only this official page.
2. Install it from the Terminal: type `adb install "$env:USERPROFILE\Downloads\shizuku` and press the **Tab** key; PowerShell completes the file name. Then press Enter. It must print `Success`. (If your Downloads folder is in OneDrive, type `adb install ` with a space and drag the APK file from File Explorer into the Terminal window, then press Enter.)
3. On the device open the **Shizuku** app once.
4. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. It finds Shizuku's install-specific start file (`.../lib/arm64/libshizuku.so`, the same command the Shizuku app shows under "Start by connecting to a computer" > View command) and runs it. It must end with `Shizuku is running`. (The old command `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` from older guides does not work with Shizuku 13.6.)
5. Make Shizuku start by itself after a reboot (Android 13+, on the Wi-Fi network you allowed): in the Shizuku app tap **Start via Wireless debugging** > **Pairing** and follow its steps: in Developer options open **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)** and type the 6-digit code into the Shizuku notification. Then, in the Shizuku app, tap **Start** under "Start via Wireless debugging" once (the boot start re-uses the last start mode). Then open Shizuku's settings and turn ON **Start on boot** (the label may mention root; since v13.6.0 it also works without root on Android 13+ on that Wi-Fi). Note: at each boot Shizuku turns wireless debugging on by itself.
6. Battery protection so the ROM does not kill Shizuku: Settings, search `后台耗电管理` (background power consumption management), open it, find Shizuku and turn on **后台高耗电 (high background power usage)** for it. Then open the recent-apps screen, pull down (or long-press) the Shizuku card and tap the lock / padlock icon so OriginOS does not kill it.
7. If Shizuku does not start on Android 17 (OriginOS 7 / ColorOS 17): uninstall it (`adb uninstall moe.shizuku.privileged.api`), download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases, install it the same way (Tab completes the name), and repeat items 3 to 6 of this list. Install only one of the two.

Install and set up ShizuWall:

1. On the PC open https://github.com/AhmetCanArslan/ShizuWall/releases and download the APK of the newest release (v4.7.2 or newer). Use only this official page (its README also lists F-Droid and Google Play).
2. Install it: type `adb install "$env:USERPROFILE\Downloads\ShizuWall` and press **Tab** to complete the file name (if the file name starts differently, type the first letters of it), then Enter. It must print `Success`.
3. Open ShizuWall. When it asks for the working mode, choose **Shizuku**. Do NOT choose VPN mode (it takes the VPN slot) and not Root. Grant the Shizuku permission when asked.
4. Open ShizuWall's settings and set: **Show system apps** = ON; **Hide apps with a shared system UID** = ON (Android cannot block those apps individually); **Remember deleted apps** = ON (default); **Auto-enable firewall when Shizuku starts** = ON (without it ShizuWall does NOT re-apply your blocks after a reboot; it only shows a notification). Use the normal (blacklist) mode, not whitelist mode.
5. Leave the firewall switch OFF and tick no apps yet. A run decides which apps to block; you tick them after that run.

**If your device is the OnePlus Pad Pro:**

Turn on Wireless debugging and connect:

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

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

Install and set up Shizuku:

1. On the PC, open https://github.com/RikkaApps/Shizuku/releases in a browser and download the APK of the newest release (v13.6.0 or newer; the file name looks like `shizuku-v13.6.0.r1086.2650830c-release.apk`) into your Downloads folder. Use only this official page.
2. Install it from the Terminal: type `adb install "$env:USERPROFILE\Downloads\shizuku` and press the **Tab** key; PowerShell completes the file name. Then press Enter. It must print `Success`. (If your Downloads folder is in OneDrive, type `adb install ` with a space and drag the APK file from File Explorer into the Terminal window, then press Enter.)
3. On the device open the **Shizuku** app once.
4. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. It finds Shizuku's install-specific start file (`.../lib/arm64/libshizuku.so`, the same command the Shizuku app shows under "Start by connecting to a computer" > View command) and runs it. It must end with `Shizuku is running`. (The old command `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` from older guides does not work with Shizuku 13.6.)
5. Make Shizuku start by itself after a reboot (Android 13+, on the Wi-Fi network you allowed): in the Shizuku app tap **Start via Wireless debugging** > **Pairing** and follow its steps: in Developer options open **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)** and type the 6-digit code into the Shizuku notification. Then, in the Shizuku app, tap **Start** under "Start via Wireless debugging" once (the boot start re-uses the last start mode). Then open Shizuku's settings and turn ON **Start on boot** (the label may mention root; since v13.6.0 it also works without root on Android 13+ on that Wi-Fi). Note: at each boot Shizuku turns wireless debugging on by itself.
6. Battery protection so the ROM does not kill Shizuku: Settings, search `自启动` (auto-launch) and allow Shizuku there; then search `耗电` (battery usage), open Shizuku's battery settings and allow background activity. Then lock Shizuku in the recent-apps screen (long-press its card > lock).
7. If Shizuku does not start on Android 17 (OriginOS 7 / ColorOS 17): uninstall it (`adb uninstall moe.shizuku.privileged.api`), download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases, install it the same way (Tab completes the name), and repeat items 3 to 6 of this list. Install only one of the two.

Install and set up ShizuWall:

1. On the PC open https://github.com/AhmetCanArslan/ShizuWall/releases and download the APK of the newest release (v4.7.2 or newer). Use only this official page (its README also lists F-Droid and Google Play).
2. Install it: type `adb install "$env:USERPROFILE\Downloads\ShizuWall` and press **Tab** to complete the file name (if the file name starts differently, type the first letters of it), then Enter. It must print `Success`.
3. Open ShizuWall. When it asks for the working mode, choose **Shizuku**. Do NOT choose VPN mode (it takes the VPN slot) and not Root. Grant the Shizuku permission when asked.
4. Open ShizuWall's settings and set: **Show system apps** = ON; **Hide apps with a shared system UID** = ON (Android cannot block those apps individually); **Remember deleted apps** = ON (default); **Auto-enable firewall when Shizuku starts** = ON (without it ShizuWall does NOT re-apply your blocks after a reboot; it only shows a notification). Use the normal (blacklist) mode, not whitelist mode.
5. Leave the firewall switch OFF and tick no apps yet. A run decides which apps to block; you tick them after that run.

Then run `py -3 C:\AndroidDebloat\tool\cndebloat.py doctor`: it must show `chain3    : available` (Android's built-in per-app network firewall; if NOT available, this build cannot do profile B: stay on profile A) and `Shizuku   : running`.

### 7WB.1 Before you start

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).
- Network profile B: Shizuku still installed; ShizuWall's "Auto-enable firewall when Shizuku starts" still ON; Wireless debugging still ON.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

### 7WB.2 Connect and check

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

Network profile B: make sure Shizuku is running (the device on the Wi-Fi network you allowed for wireless debugging). Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start
```

It must end with `Shizuku is running` (or `Shizuku is already running`). If it says Shizuku did not start (this can happen on Android 17, OriginOS 7 / ColorOS 17), switch to the community fork of Shizuku:

1. Uninstall the official Shizuku: `adb uninstall moe.shizuku.privileged.api` (ShizuWall stays installed with its settings).
2. On the PC open https://github.com/thedjchi/Shizuku/releases and download the APK of the newest release into Downloads.
3. Install it: type `adb install "$env:USERPROFILE\Downloads\` followed by the first letters of the file name, press **Tab** to complete it, then Enter. It must print `Success`.
4. Open the Shizuku app once on the device, then run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` again. It must end with `Shizuku is running`.
5. Redo the boot start: Shizuku app > **Start via Wireless debugging** > **Pairing**; on the device Developer options > **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)**; type the 6-digit code into the Shizuku notification. Tap **Start** under "Start via Wireless debugging" once, then turn ON **Start on boot** in Shizuku's settings.
6. Battery protection again. vivo: Settings search `后台耗电管理`, allow **后台高耗电** for Shizuku, and lock its card in recent apps. OnePlus: Settings search `自启动` and allow Shizuku, search `耗电` and allow background activity for it, and lock its card in recent apps.
7. Open ShizuWall and grant it the Shizuku permission again if it asks; check that the firewall switch is ON and "Auto-enable firewall when Shizuku starts" is ON.

Run the device check:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK`. Read the lines: `managed   : no (OK)`; `Play Store` installed or not (if not, app stores are only muted); `chain3    : available` (Android's built-in per-app network firewall) is required for profile B; `app-ops   : readable`. For a re-run it also shows `state     : desired_state.json present`.

### 7WB.3 Take the read-only snapshot

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py snapshot --profile B
```

This changes nothing on the device. It downloads today's PROMPT.md, PROMPT_v2.md, README.md and uad_lists.json from GitHub (and archives the previous copies with a diff), reads the device, builds the upload folder and opens it in File Explorer. Read the `NOTE:` lines: they say what this ROM refuses (for example on OriginOS 7 vivo's own system apps cannot be uninstalled, disabled or suspended over ADB). Note the `RUN ID`.

The upload folder now also contains 09_drift_report.md, 10_desired_state.json and 11_run_history.json.

### 7WB.4 Upload the bundle and send the re-run prompt

1. File Explorer opens the UPLOAD FOLDER automatically (its path is also printed after `UPLOAD FOLDER (for claude.ai):`). If it did not open, copy the printed path, press Windows+E, paste it into the address bar and press Enter.
2. In the browser, open https://claude.ai, click **Projects** in the left sidebar, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it (type in the box on the project page).
3. In File Explorer press Ctrl+A to select every file in the upload folder, and drag them into the chat box (or click the + / paperclip button > upload files, and select them all). Wait until every file shows as uploaded.
4. If claude.ai says the files are too large or the conversation is too long: start a new chat in the project and upload the files again without `04_top_before.txt` and `05_thermal_before.txt`. If it still fails, tell Claude which file was refused.

This is the priming message of this chat. Paste it and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\W2_RERUN_PROFILE_B.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: RE-RUN WITH CLAUDE | TRACK W (claude.ai in the browser; you have NO shell access)
Network profile B (with ShizuWall in Shizuku mode): everything in profile A (Private DNS is optional; I may skip it), plus network_block: true for daemons that remain runnable AND have chain3_blockable = yes in 02_packages.csv. Never for system/shared UIDs. Every network_block item must also be bg_restrict or mute.

I uploaded today's snapshot bundle (files 00 to 11): it includes 09_drift_report.md, 10_desired_state.json and 11_run_history.json from my earlier runs on this device, plus the LIVE upstream prompts fetched today.

Do this, following the project instructions and KB_01 to KB_03:
1. Read 00_README_FOR_CLAUDE.md and 01_device_summary.json. State the OS change class (none / MINOR_UPDATE / MAJOR_UPGRADE) and what the platform notes mean now.
2. Summarise 09_drift_report.md: REGRESSED, NEW_SINCE_LAST_RUN, REMOVED_BY_OTA, settings drift, and (profile B) ShizuWall block state.
3. Read 08_upstream_changes.md and say which flagged upstream lines you adopt or override.
4. Review every NEW_SINCE_LAST_RUN package (and, after a MAJOR_UPGRADE, re-check every package in 10_desired_state.json) exactly like a first run. If you need deeper facts, give me ONE `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages <a,b,c>` line and wait.
5. Deliver the grouped tables, the review page artifact (07_PROMPT_v2.md template, only DATA changed; put REGRESSED items in their original groups with the same ids and mark them "re-apply"), the thermal & battery assessment, the "Do it yourself" list, and a two-line recommendation.
6. STOP until I paste my approval code.
```

### 7WB.5 Answer Claude's inspection requests

If Claude gives you a line that starts with `py -3 C:\AndroidDebloat\tool\cndebloat.py inspect --packages`, run it in the Terminal (it is read-only). It writes a file named like `12_inspect_20261205_103000.md` into the same upload folder. Drag that file into the chat and say `Here is the inspection.` Repeat if Claude asks again.

### 7WB.6 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat. At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

### 7WB.7 Save the plan and do the dry run

1. Claude answers with a ```json code block (and maybe a plan.json file). Hover over the code block and click its **Copy** button.
2. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --clipboard`. If you downloaded a plan.json file instead, run `py -3 C:\AndroidDebloat\tool\cndebloat.py save-plan --file "$env:USERPROFILE\Downloads\plan.json"`.
3. It must print `Plan saved`. If it prints `The plan was NOT saved`, the message names the file `plan_errors.txt` with its full path: drag that file from File Explorer into the same chat and say `Fix only these items and output the corrected plan.json`. Then repeat items 1 to 3.
4. Dry run (changes nothing): `py -3 C:\AndroidDebloat\tool\cndebloat.py apply`. Read the list: every line shows the item id, package, action and what would happen. `BLOCKED` lines are packages the local denylist refused; `KEPT` lines are packages another staying app depends on; `restrict_only` lines are app stores / push services that are only muted or restricted. If it does not match what you approved, tell Claude what is wrong and repeat items 1 to 4 with the corrected plan.

### 7WB.8 Apply the changes

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py apply --execute
```

For every item the tool first writes the undo line into rollback.bat / rollback.sh, then makes the change, then reads the result back and logs it in removal_log.csv. It does not stop to ask questions; refusals by the ROM are logged and handled by your "If refused" choice. At the end it prints a summary, the folder of the rollback files, and the next command. Do not unplug the device while it runs. If the cable drops or the run stops, reconnect and run the SAME command again: it resumes and keeps every undo line already written.

### 7WB.9 Restart once, verify and measure

Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10
```

The device restarts ONCE. The tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during the boot (already approved), waits until the device has been on for 3 minutes, measures again, reads the crash log, watches CPU and heat for 10 minutes (to catch retry loops of restricted services), then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat. Total about 15 minutes. Keep the device connected and unlocked. At the end it prints the before/after table and opens the folder `upload_to_claude_after` in File Explorer. If it is interrupted, run the same command again: it never restarts the device a second time for the same run.

### 7WB.10 Block the remaining daemons in ShizuWall

1. Open the run folder and open **shizuwall_targets.txt**. It lists the apps that can still run and that Android's per-app firewall can block (system-UID apps are excluded; uninstalled or disabled apps need no block). If the file does not exist, no app needs a network block: skip the rest of this list.
2. Make sure Shizuku is running: open the Shizuku app; if it is stopped, keep USB connected and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (it must end with `Shizuku is running`).
3. Open ShizuWall, find each listed app (search by name or package name) and tick it. Then turn the firewall switch ON.
4. Verify from the PC: `py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile`. In the section "Network profile B: ShizuWall blocks right now" every app must show `blocked`.
5. Restart the device once (`adb reboot`), let it join the Wi-Fi network you allowed for wireless debugging, wait 2 minutes, and run the same `reconcile` again. If an app shows `NOT blocked`, Shizuku did not start by itself: run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (ShizuWall re-applies when Shizuku starts if its auto-enable setting is ON), and check Shizuku's battery / auto-launch settings again.
6. During the next hour of normal use, check that notifications arrive, the app store can update an app, the camera saves a photo and the gallery opens it, and the device does not get unusually warm. If something stops working, untick in ShizuWall the app most likely responsible and tell Claude.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 7WB.11 Check the device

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

### 7WB.12 Get Claude's report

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

### 7WB.13 Turn off the remaining ads by hand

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

### 7WB.14 Finish

Network profile B needs **Wireless debugging** so that Shizuku can restart after every reboot, so Developer options must stay ON. You can turn OFF **USB 调试 (USB debugging)** while you do not use the PC (Shizuku may switch debugging on again at boot). If a banking app refuses to run because Developer options is on, choose: turn Developer options off while you use that app (ShizuWall blocks stop until Shizuku runs again: turn it back on and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`, or let Shizuku start on your Wi-Fi), or switch the device to network profile A with [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a).

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b).

[Back to contents](#contents)

## Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A

Use this after a MAJOR system upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), when [Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) reports new packages (NEW_SINCE_LAST_RUN), when you want to switch the network profile, or whenever you want Claude to review the device again. Every step is complete here.

### 7DA.0 Only when switching the network profile

Do this step ONLY if this device used network profile B until now, you want to switch to profile A, and you have not already done [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a). Otherwise go to the next step.

1. On the device open ShizuWall and turn the firewall switch OFF.

2. Optional: uninstall ShizuWall and Shizuku. Skip this if you want to keep the two apps installed (if you keep them, also turn OFF **Start on boot** in Shizuku's settings and **Auto-enable firewall when Shizuku starts** in ShizuWall's settings, so that neither starts by itself). Otherwise:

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

Then uninstall both apps (each command must print `Success`):

```powershell
adb uninstall com.arslan.shizuwall
adb uninstall moe.shizuku.privileged.api
```

3. Do this re-run with `--profile A` (the snapshot step below already uses it). Its finish step saves profile A as the approved state; from then on use [Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual) instead of [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b).

4. Wireless debugging is no longer needed; you may turn Developer options off at the end of this part.

### 7DA.1 Before you start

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

### 7DA.2 Connect and check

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

### 7DA.3 Start the session in Claude Desktop

1. Open Claude Desktop, click **Projects**, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it.
2. Check that the Desktop Commander tools are on for this chat: click the tools / connectors button (slider or hammer icon) under the message box; `desktop-commander` must be listed and enabled.

Paste this prompt and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D2_RERUN_PROFILE_A.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: RE-RUN WITH CLAUDE | TRACK D (Claude Desktop with the Desktop Commander tools)
Network profile A (no ShizuWall, no app running on the device): use uninstall / disable / suspend / mute / restrict_overlay / bg_restrict only (Private DNS is optional; I may skip it). Do not propose network_block.
Workspace: C:\AndroidDebloat. My device is connected by USB and unlocked.

Rules for this session: run ONLY `py -3 C:\AndroidDebloat\tool\cndebloat.py ...` commands and read/write files under C:\AndroidDebloat. Never run adb change commands yourself. apply --execute and finish run long (finish about 15 minutes): if your tool call returns early, follow the running process with read_process_output and never start the same command twice. Ask me before every command that changes the device.

Do this, following the project instructions and KB_01 to KB_03:
1. Run `cndebloat.py doctor`, then `cndebloat.py snapshot --profile A`. Note the RUN ID and UPLOAD FOLDER.
2. Read every file in the upload folder (00 to 11). State the OS change class and summarise the drift report (REGRESSED, NEW_SINCE_LAST_RUN, REMOVED_BY_OTA, settings drift, profile B block state). Report which flagged upstream lines you adopt or override.
3. Review every NEW_SINCE_LAST_RUN package (after a MAJOR_UPGRADE: every package in 10_desired_state.json too) like a first run; use `cndebloat.py inspect` for facts.
4. Deliver the grouped tables, the review page (07_PROMPT_v2.md template, only DATA changed; REGRESSED items keep their ids and are marked "re-apply"), review.md, the thermal & battery assessment, the "Do it yourself" list and a two-line recommendation.
5. STOP until I paste my approval code. Then write plan.json, run save-plan --file, run the dry run, show it, and wait for my "execute".
```

Claude Desktop asks before each tool use. Choose **Allow once** for each `cndebloat.py` command (doctor, snapshot, inspect, save-plan, apply) and for file reads/writes under `C:\AndroidDebloat`. Do not choose "Always allow" for commands, so you keep seeing each one. Deny anything else (for example a direct `adb shell pm ...` command) and tell Claude to follow the session rules.

### 7DA.4 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat (or double-click review_interactive.html in the run folder, which Claude saved there). At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 7DA.5 Save the plan and do the dry run

Claude writes plan.json into the run folder, runs `save-plan --file ...` and the dry run `apply`, and shows you the dry-run list. Every line shows the item id, package, action and what would happen; `BLOCKED` = refused by the local denylist, `KEPT` = another staying app depends on it, `restrict_only` = only muted or restricted. If it matches what you approved, reply `execute`. If not, tell Claude what to change.

### 7DA.6 Apply the changes

After your `execute`, Claude asks to run `cndebloat.py apply --execute`. Allow it once. For every item the tool writes the undo line first, then changes, then reads back and logs. Do not unplug the device. If the cable drops, reconnect and let Claude run the same command again: it resumes and keeps every undo line already written.

### 7DA.7 Restart once, verify and measure

Claude asks to run `cndebloat.py finish --health-minutes 10`. Allow it once. The device restarts ONCE; the tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during boot, waits 3 minutes after boot, measures, reads the crash log, watches CPU/heat for 10 minutes, then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat (about 15 minutes). Keep the device connected and unlocked.

Important: Claude's tool call may come back before `finish` ends; that is normal. If Claude asks to run `finish` (or `apply --execute`) a SECOND time for the same run, click **Deny** and tell it: `The command is still running. Follow it with read_process_output until it prints the before/after table. Do not start it again.` (Even if it were started twice, the toolkit would not restart the device a second time.) If you prefer, deny the call, run `py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10` yourself in the Terminal, then tell Claude `finish is done`.

### 7DA.8 Check the device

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

### 7DA.9 Get Claude's report

Paste this prompt into the same chat, fill in your check results, and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D3_AFTER_THE_RUN.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: AFTER THE RUN | TRACK D
finish has completed. My device checks after the restart: <write here what works and what does not: unlock, lock screen, calls, SMS, mobile data, Wi-Fi, Bluetooth, camera photo + video + lens switch, gallery from the camera thumbnail, notifications, Play Store / app store, alarms, banking apps>.

Read report.md, results.json, removal_log.csv and upload_to_claude_after\logcat_crash_after.txt in the run folder yourself. Then follow project instructions section 6: restate the measured table from report.md only, explain every refused or failed item and its manual alternative, flag crash-buffer entries for changed packages, list the † apps that cannot be restored, tell me what to re-check after the next system update, and ask whether I want another round.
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

### 7DA.10 Turn off the remaining ads by hand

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

### 7DA.11 Finish

When everything works: on the device open Settings > Developer options (search `开发者选项`) and turn the switch at the top OFF. This is safer, and many banking apps refuse to run while it is on. It also switches USB debugging off (and on the OnePlus Pad Pro 禁止权限监控); every re-run part starts by turning them back on. Your undo files keep working: you only need USB debugging on again before using them.

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6A Re-run without Claude network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-6a-re-run-without-claude-network-profile-a) (in the main manual); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WA Re-run with Claude using claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-7wa-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-a) (in the main manual) or [Part 7DA Re-run with Claude using Claude Desktop with Desktop Commander and network profile A](#part-7da-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-a).

[Back to contents](#contents)

## Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B

Use this after a MAJOR system upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), when [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b) reports new packages (NEW_SINCE_LAST_RUN), when you want to switch the network profile, or whenever you want Claude to review the device again. Every step is complete here.

### 7DB.0 Only when switching the network profile

Do this step ONLY if this device used network profile A until now and you want to add profile B. Otherwise go to the next step. It installs and sets up Shizuku and ShizuWall; this re-run (with `--profile B`) then decides which daemons to block. Do the list for your device.

**If your device is the vivo X300 Ultra:**

Turn on Wireless debugging and connect:

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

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

Install and set up Shizuku:

1. On the PC, open https://github.com/RikkaApps/Shizuku/releases in a browser and download the APK of the newest release (v13.6.0 or newer; the file name looks like `shizuku-v13.6.0.r1086.2650830c-release.apk`) into your Downloads folder. Use only this official page.
2. Install it from the Terminal: type `adb install "$env:USERPROFILE\Downloads\shizuku` and press the **Tab** key; PowerShell completes the file name. Then press Enter. It must print `Success`. (If your Downloads folder is in OneDrive, type `adb install ` with a space and drag the APK file from File Explorer into the Terminal window, then press Enter.)
3. On the device open the **Shizuku** app once.
4. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. It finds Shizuku's install-specific start file (`.../lib/arm64/libshizuku.so`, the same command the Shizuku app shows under "Start by connecting to a computer" > View command) and runs it. It must end with `Shizuku is running`. (The old command `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` from older guides does not work with Shizuku 13.6.)
5. Make Shizuku start by itself after a reboot (Android 13+, on the Wi-Fi network you allowed): in the Shizuku app tap **Start via Wireless debugging** > **Pairing** and follow its steps: in Developer options open **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)** and type the 6-digit code into the Shizuku notification. Then, in the Shizuku app, tap **Start** under "Start via Wireless debugging" once (the boot start re-uses the last start mode). Then open Shizuku's settings and turn ON **Start on boot** (the label may mention root; since v13.6.0 it also works without root on Android 13+ on that Wi-Fi). Note: at each boot Shizuku turns wireless debugging on by itself.
6. Battery protection so the ROM does not kill Shizuku: Settings, search `后台耗电管理` (background power consumption management), open it, find Shizuku and turn on **后台高耗电 (high background power usage)** for it. Then open the recent-apps screen, pull down (or long-press) the Shizuku card and tap the lock / padlock icon so OriginOS does not kill it.
7. If Shizuku does not start on Android 17 (OriginOS 7 / ColorOS 17): uninstall it (`adb uninstall moe.shizuku.privileged.api`), download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases, install it the same way (Tab completes the name), and repeat items 3 to 6 of this list. Install only one of the two.

Install and set up ShizuWall:

1. On the PC open https://github.com/AhmetCanArslan/ShizuWall/releases and download the APK of the newest release (v4.7.2 or newer). Use only this official page (its README also lists F-Droid and Google Play).
2. Install it: type `adb install "$env:USERPROFILE\Downloads\ShizuWall` and press **Tab** to complete the file name (if the file name starts differently, type the first letters of it), then Enter. It must print `Success`.
3. Open ShizuWall. When it asks for the working mode, choose **Shizuku**. Do NOT choose VPN mode (it takes the VPN slot) and not Root. Grant the Shizuku permission when asked.
4. Open ShizuWall's settings and set: **Show system apps** = ON; **Hide apps with a shared system UID** = ON (Android cannot block those apps individually); **Remember deleted apps** = ON (default); **Auto-enable firewall when Shizuku starts** = ON (without it ShizuWall does NOT re-apply your blocks after a reboot; it only shows a notification). Use the normal (blacklist) mode, not whitelist mode.
5. Leave the firewall switch OFF and tick no apps yet. A run decides which apps to block; you tick them after that run.

**If your device is the OnePlus Pad Pro:**

Turn on Wireless debugging and connect:

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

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

Install and set up Shizuku:

1. On the PC, open https://github.com/RikkaApps/Shizuku/releases in a browser and download the APK of the newest release (v13.6.0 or newer; the file name looks like `shizuku-v13.6.0.r1086.2650830c-release.apk`) into your Downloads folder. Use only this official page.
2. Install it from the Terminal: type `adb install "$env:USERPROFILE\Downloads\shizuku` and press the **Tab** key; PowerShell completes the file name. Then press Enter. It must print `Success`. (If your Downloads folder is in OneDrive, type `adb install ` with a space and drag the APK file from File Explorer into the Terminal window, then press Enter.)
3. On the device open the **Shizuku** app once.
4. In the Terminal run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. It finds Shizuku's install-specific start file (`.../lib/arm64/libshizuku.so`, the same command the Shizuku app shows under "Start by connecting to a computer" > View command) and runs it. It must end with `Shizuku is running`. (The old command `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` from older guides does not work with Shizuku 13.6.)
5. Make Shizuku start by itself after a reboot (Android 13+, on the Wi-Fi network you allowed): in the Shizuku app tap **Start via Wireless debugging** > **Pairing** and follow its steps: in Developer options open **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)** and type the 6-digit code into the Shizuku notification. Then, in the Shizuku app, tap **Start** under "Start via Wireless debugging" once (the boot start re-uses the last start mode). Then open Shizuku's settings and turn ON **Start on boot** (the label may mention root; since v13.6.0 it also works without root on Android 13+ on that Wi-Fi). Note: at each boot Shizuku turns wireless debugging on by itself.
6. Battery protection so the ROM does not kill Shizuku: Settings, search `自启动` (auto-launch) and allow Shizuku there; then search `耗电` (battery usage), open Shizuku's battery settings and allow background activity. Then lock Shizuku in the recent-apps screen (long-press its card > lock).
7. If Shizuku does not start on Android 17 (OriginOS 7 / ColorOS 17): uninstall it (`adb uninstall moe.shizuku.privileged.api`), download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases, install it the same way (Tab completes the name), and repeat items 3 to 6 of this list. Install only one of the two.

Install and set up ShizuWall:

1. On the PC open https://github.com/AhmetCanArslan/ShizuWall/releases and download the APK of the newest release (v4.7.2 or newer). Use only this official page (its README also lists F-Droid and Google Play).
2. Install it: type `adb install "$env:USERPROFILE\Downloads\ShizuWall` and press **Tab** to complete the file name (if the file name starts differently, type the first letters of it), then Enter. It must print `Success`.
3. Open ShizuWall. When it asks for the working mode, choose **Shizuku**. Do NOT choose VPN mode (it takes the VPN slot) and not Root. Grant the Shizuku permission when asked.
4. Open ShizuWall's settings and set: **Show system apps** = ON; **Hide apps with a shared system UID** = ON (Android cannot block those apps individually); **Remember deleted apps** = ON (default); **Auto-enable firewall when Shizuku starts** = ON (without it ShizuWall does NOT re-apply your blocks after a reboot; it only shows a notification). Use the normal (blacklist) mode, not whitelist mode.
5. Leave the firewall switch OFF and tick no apps yet. A run decides which apps to block; you tick them after that run.

Then run `py -3 C:\AndroidDebloat\tool\cndebloat.py doctor`: it must show `chain3    : available` (Android's built-in per-app network firewall; if NOT available, this build cannot do profile B: stay on profile A) and `Shizuku   : running`.

### 7DB.1 Before you start

On the Windows PC:

- Keep `C:\AndroidDebloat` where it is (never rename or move it).
- Now and then update ADB and Python: `winget upgrade --id Google.PlatformTools -e` and `winget upgrade --id Python.Python.3.13 -e`, then close and reopen the Terminal. Track D: also `winget upgrade --id OpenJS.NodeJS.LTS -e`. After an update run `py -3 C:\AndroidDebloat\tool\cndebloat.py selftest` once; it must end with `0 failed`.
- If you received a newer toolkit ZIP, extract it over `C:\AndroidDebloat` (the ZIP contains no device files, so your state and undo files are kept) and run the self-test.

On the device:

- Back up anything new and charge above 50%.
- Private DNS (optional): if you set a provider hostname, check that it is still set; if you skipped it, check that it is still 自动 (Automatic) (or 关闭 (Off), if you chose that) (Settings search `私人DNS`; updates rarely change it).
- Network profile B: Shizuku still installed; ShizuWall's "Auto-enable firewall when Shizuku starts" still ON; Wireless debugging still ON.

Developer options and USB debugging must be ON. If you turned Developer options off at the end of the last run, this also switches USB debugging (and on the OnePlus Pad Pro 禁止权限监控) back on. Do the list for your device:

**If your device is the vivo X300 Ultra:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `软件版本` (software version). Open **软件版本号 (Software version number)**. If the search finds nothing, go to 设置 > 系统管理与升级 (or 系统管理) > 关于手机 (About phone) > 版本信息 (Version information).
3. Tap **软件版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says you are now in developer mode (开发者模式).
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it.
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)**. Confirm the warning with **确定 (OK)**.
7. Network profile B only: turn ON **无线调试 (Wireless debugging)** in the same screen. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network (this lets Shizuku restart itself after every reboot on that Wi-Fi).

**If your device is the OnePlus Pad Pro:**

1. Open **设置 (Settings)**, tap the search box at the top and type `开发者选项` (Developer options). If it is found, open it and continue with item 5 (items 2 to 4 are only needed when it is not found).
2. Open **设置 (Settings)**. Tap the search box at the top and type `版本号` (version number). Open **版本号 (Version number)**. If the search finds nothing, go to 设置 > 关于本机 (About device) > 版本信息 (Version).
3. Tap **版本号** 7 times quickly. Enter your lock-screen PIN if asked. A message says developer mode is on.
4. Go back to Settings, tap the search box and type `开发者选项` (Developer options). Open it (it is usually under 设置 > 系统与更新 or 其他设置).
5. Make sure the main switch at the top of Developer options is ON.
6. Turn ON **USB 调试 (USB debugging)** and confirm.
7. Scroll to the bottom of Developer options and turn ON **禁止权限监控 (Disable permission monitoring)**. This is REQUIRED on ColorOS: without it ColorOS refuses the permission and app-op changes made over ADB. Turning Developer options off switches it off again.
8. Network profile B only: turn ON **无线调试 (Wireless debugging)**. When it asks whether to allow wireless debugging on the Wi-Fi network you are on, allow it for that network.

### 7DB.2 Connect and check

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

Network profile B: make sure Shizuku is running (the device on the Wi-Fi network you allowed for wireless debugging). Run:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start
```

It must end with `Shizuku is running` (or `Shizuku is already running`). If it says Shizuku did not start (this can happen on Android 17, OriginOS 7 / ColorOS 17), switch to the community fork of Shizuku:

1. Uninstall the official Shizuku: `adb uninstall moe.shizuku.privileged.api` (ShizuWall stays installed with its settings).
2. On the PC open https://github.com/thedjchi/Shizuku/releases and download the APK of the newest release into Downloads.
3. Install it: type `adb install "$env:USERPROFILE\Downloads\` followed by the first letters of the file name, press **Tab** to complete it, then Enter. It must print `Success`.
4. Open the Shizuku app once on the device, then run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` again. It must end with `Shizuku is running`.
5. Redo the boot start: Shizuku app > **Start via Wireless debugging** > **Pairing**; on the device Developer options > **无线调试 (Wireless debugging)** > **使用配对码配对设备 (Pair device with pairing code)**; type the 6-digit code into the Shizuku notification. Tap **Start** under "Start via Wireless debugging" once, then turn ON **Start on boot** in Shizuku's settings.
6. Battery protection again. vivo: Settings search `后台耗电管理`, allow **后台高耗电** for Shizuku, and lock its card in recent apps. OnePlus: Settings search `自启动` and allow Shizuku, search `耗电` and allow background activity for it, and lock its card in recent apps.
7. Open ShizuWall and grant it the Shizuku permission again if it asks; check that the firewall switch is ON and "Auto-enable firewall when Shizuku starts" is ON.

Run the device check:

```powershell
py -3 C:\AndroidDebloat\tool\cndebloat.py doctor
```

It must end with `Doctor OK`. Read the lines: `managed   : no (OK)`; `Play Store` installed or not (if not, app stores are only muted); `chain3    : available` (Android's built-in per-app network firewall) is required for profile B; `app-ops   : readable`. For a re-run it also shows `state     : desired_state.json present`.

### 7DB.3 Start the session in Claude Desktop

1. Open Claude Desktop, click **Projects**, open **CN-ROM Safe Debloat & Drift Auditor**, and start a new chat in it.
2. Check that the Desktop Commander tools are on for this chat: click the tools / connectors button (slider or hammer icon) under the message box; `desktop-commander` must be listed and enabled.

Paste this prompt and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D2_RERUN_PROFILE_B.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: RE-RUN WITH CLAUDE | TRACK D (Claude Desktop with the Desktop Commander tools)
Network profile B (with ShizuWall in Shizuku mode): everything in profile A (Private DNS is optional; I may skip it), plus network_block: true for daemons that remain runnable AND have chain3_blockable = yes in 02_packages.csv. Never for system/shared UIDs. Every network_block item must also be bg_restrict or mute.
Workspace: C:\AndroidDebloat. My device is connected by USB and unlocked.

Rules for this session: run ONLY `py -3 C:\AndroidDebloat\tool\cndebloat.py ...` commands and read/write files under C:\AndroidDebloat. Never run adb change commands yourself. apply --execute and finish run long (finish about 15 minutes): if your tool call returns early, follow the running process with read_process_output and never start the same command twice. Ask me before every command that changes the device.

Do this, following the project instructions and KB_01 to KB_03:
1. Run `cndebloat.py doctor`, then `cndebloat.py snapshot --profile B`. Note the RUN ID and UPLOAD FOLDER.
2. Read every file in the upload folder (00 to 11). State the OS change class and summarise the drift report (REGRESSED, NEW_SINCE_LAST_RUN, REMOVED_BY_OTA, settings drift, profile B block state). Report which flagged upstream lines you adopt or override.
3. Review every NEW_SINCE_LAST_RUN package (after a MAJOR_UPGRADE: every package in 10_desired_state.json too) like a first run; use `cndebloat.py inspect` for facts.
4. Deliver the grouped tables, the review page (07_PROMPT_v2.md template, only DATA changed; REGRESSED items keep their ids and are marked "re-apply"), review.md, the thermal & battery assessment, the "Do it yourself" list and a two-line recommendation.
5. STOP until I paste my approval code. Then write plan.json, run save-plan --file, run the dry run, show it, and wait for my "execute".
```

Claude Desktop asks before each tool use. Choose **Allow once** for each `cndebloat.py` command (doctor, snapshot, inspect, save-plan, apply) and for file reads/writes under `C:\AndroidDebloat`. Do not choose "Always allow" for commands, so you keep seeing each one. Deny anything else (for example a direct `adb shell pm ...` command) and tell Claude to follow the session rules.

### 7DB.4 Review and approve

1. Read Claude's tables. Each row shows the package, the action, what you lose, the heat/battery risk and the evidence (PROVEN-CN, PROVEN-GLOBAL or UNVERIFIED). Ask about anything unclear in the same chat.
2. Open the review page: the HTML artifact on the right side of the chat (or double-click review_interactive.html in the run folder, which Claude saved there). At the top choose **Minimal**, **Recommended** or **None** as the starting selection, then tick or untick single items. Click **Details** on any item to see the package and side effects. Choose what happens if the device refuses a removal (stop it running in the background / ask me / leave it).
3. Click **Copy choices** at the bottom. If the button does not work inside the chat, select the code line at the bottom of the page with the mouse and press Ctrl+C.
4. Paste the code into the chat and send it, for example `Remove: A1-A5, R1-R12 | Restrict: C1-C3 | Settings: S2 | If refused: restrict`. You can add words, for example `and keep R7`.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 7DB.5 Save the plan and do the dry run

Claude writes plan.json into the run folder, runs `save-plan --file ...` and the dry run `apply`, and shows you the dry-run list. Every line shows the item id, package, action and what would happen; `BLOCKED` = refused by the local denylist, `KEPT` = another staying app depends on it, `restrict_only` = only muted or restricted. If it matches what you approved, reply `execute`. If not, tell Claude what to change.

### 7DB.6 Apply the changes

After your `execute`, Claude asks to run `cndebloat.py apply --execute`. Allow it once. For every item the tool writes the undo line first, then changes, then reads back and logs. Do not unplug the device. If the cable drops, reconnect and let Claude run the same command again: it resumes and keeps every undo line already written.

### 7DB.7 Restart once, verify and measure

Claude asks to run `cndebloat.py finish --health-minutes 10`. Allow it once. The device restarts ONCE; the tool waits for the new boot, re-applies once any uninstall / disable / suspend that the system undid during boot, waits 3 minutes after boot, measures, reads the crash log, watches CPU/heat for 10 minutes, then writes report.md, desired_state.json, run_history.json and ROLLBACK_ALL.bat (about 15 minutes). Keep the device connected and unlocked.

Important: Claude's tool call may come back before `finish` ends; that is normal. If Claude asks to run `finish` (or `apply --execute`) a SECOND time for the same run, click **Deny** and tell it: `The command is still running. Follow it with read_process_output until it prints the before/after table. Do not start it again.` (Even if it were started twice, the toolkit would not restart the device a second time.) If you prefer, deny the call, run `py -3 C:\AndroidDebloat\tool\cndebloat.py finish --health-minutes 10` yourself in the Terminal, then tell Claude `finish is done`.

### 7DB.8 Block the remaining daemons in ShizuWall

1. Open the run folder and open **shizuwall_targets.txt**. It lists the apps that can still run and that Android's per-app firewall can block (system-UID apps are excluded; uninstalled or disabled apps need no block). If the file does not exist, no app needs a network block: skip the rest of this list.
2. Make sure Shizuku is running: open the Shizuku app; if it is stopped, keep USB connected and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (it must end with `Shizuku is running`).
3. Open ShizuWall, find each listed app (search by name or package name) and tick it. Then turn the firewall switch ON.
4. Verify from the PC: `py -3 C:\AndroidDebloat\tool\cndebloat.py reconcile`. In the section "Network profile B: ShizuWall blocks right now" every app must show `blocked`.
5. Restart the device once (`adb reboot`), let it join the Wi-Fi network you allowed for wireless debugging, wait 2 minutes, and run the same `reconcile` again. If an app shows `NOT blocked`, Shizuku did not start by itself: run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start` (ShizuWall re-applies when Shizuku starts if its auto-enable setting is ON), and check Shizuku's battery / auto-launch settings again.
6. During the next hour of normal use, check that notifications arrive, the app store can update an app, the camera saves a photo and the gallery opens it, and the device does not get unusually warm. If something stops working, untick in ShizuWall the app most likely responsible and tell Claude.

Where the run folder is: it is the folder that contains the upload folder that File Explorer opened at the snapshot step. In that File Explorer window press **Alt + Up arrow** once (or click the folder name just before `upload_to_claude` in the address bar). Its full path is `C:\AndroidDebloat\devices\<device id>\runs\<run id>\` (for example `C:\AndroidDebloat\devices\vivo_v2547a\runs\20261205_101500\`). If you lost it, run `py -3 C:\AndroidDebloat\tool\cndebloat.py status`: the first word of each device line is the device id, and the runs listed under it are the run ids (the newest is last).

### 7DB.9 Check the device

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

### 7DB.10 Get Claude's report

Paste this prompt into the same chat, fill in your check results, and send it (it is the file `C:\AndroidDebloat\claude_project\prompts\D3_AFTER_THE_RUN.txt`; copy it from the file named here (open the file with Notepad, press Ctrl+A, then Ctrl+C) or from this .md manual, NOT from the PDF: copying from a PDF inserts line breaks and page footers into the text.):

```text
SESSION: AFTER THE RUN | TRACK D
finish has completed. My device checks after the restart: <write here what works and what does not: unlock, lock screen, calls, SMS, mobile data, Wi-Fi, Bluetooth, camera photo + video + lens switch, gallery from the camera thumbnail, notifications, Play Store / app store, alarms, banking apps>.

Read report.md, results.json, removal_log.csv and upload_to_claude_after\logcat_crash_after.txt in the run folder yourself. Then follow project instructions section 6: restate the measured table from report.md only, explain every refused or failed item and its manual alternative, flag crash-buffer entries for changed packages, list the † apps that cannot be restored, tell me what to re-check after the next system update, and ask whether I want another round.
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

### 7DB.11 Turn off the remaining ads by hand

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

### 7DB.12 Finish

Network profile B needs **Wireless debugging** so that Shizuku can restart after every reboot, so Developer options must stay ON. You can turn OFF **USB 调试 (USB debugging)** while you do not use the PC (Shizuku may switch debugging on again at boot). If a banking app refuses to run because Developer options is on, choose: turn Developer options off while you use that app (ShizuWall blocks stop until Shizuku runs again: turn it back on and run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`, or let Shizuku start on your Wi-Fi), or switch the device to network profile A with [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a).

Keep the folder `C:\AndroidDebloat`: it holds your undo files and the approved state used for re-runs.

After the next system update: for a normal update (security patch, small OTA) follow [Part 6B Re-run without Claude network profile B](#part-6b-re-run-without-claude-network-profile-b); after a major upgrade (for example OriginOS 6 to 7, ColorOS 16 to 17), or when that part reports new packages, follow [Part 7WB Re-run with Claude using claude.ai in the browser and network profile B](#part-7wb-re-run-with-claude-using-claudeai-in-the-browser-and-network-profile-b) or [Part 7DB Re-run with Claude using Claude Desktop with Desktop Commander and network profile B](#part-7db-re-run-with-claude-using-claude-desktop-with-desktop-commander-and-network-profile-b).

[Back to contents](#contents)

## Part 8B Troubleshooting for network profile B and Claude Desktop

Undo steps and all other messages: [Part 8 Undo emergencies and troubleshooting](CN_ROM_DEBLOAT_MANUAL.md#part-8-undo-emergencies-and-troubleshooting) (in the main manual). The items below only occur with network profile B or with Claude Desktop.

### 8B.1 Network profile B messages

| Message | Meaning and fix |
|---|---|
| `network profile B blocks are missing` | Start Shizuku (`shizuku-start`), open ShizuWall: firewall ON, apps ticked, auto-enable ON. |
| `chain3    : NOT available` | The device's network module lacks the per-app firewall; use profile A: for a new device [Part 2A Android setup vivo X300 Ultra network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2a-android-setup-vivo-x300-ultra-network-profile-a) (in the main manual) or [Part 2C Android setup OnePlus Pad Pro network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-2c-android-setup-oneplus-pad-pro-network-profile-a) (in the main manual), then [Part 4WA First run with claude.ai in the browser and network profile A](CN_ROM_DEBLOAT_MANUAL.md#part-4wa-first-run-with-claudeai-in-the-browser-and-network-profile-a) (in the main manual) or [Part 4DA First run with Claude Desktop with Desktop Commander and network profile A](#part-4da-first-run-with-claude-desktop-with-desktop-commander-and-network-profile-a); for a device that already used profile B, [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a). |
| Banking app complains about Developer options | Its own check. Profile B needs Developer options ON (Wireless debugging); turn it off only while you use that app, or switch to profile A with [Part SA Switch a device from network profile B back to profile A](#part-sa-switch-a-device-from-network-profile-b-back-to-profile-a). |

### 8B.2 Shizuku did not start

**`Shizuku did not start`:** uninstall Shizuku with `adb uninstall moe.shizuku.privileged.api`. Download the APK of the newest release of the community fork from https://github.com/thedjchi/Shizuku/releases into Downloads, and install it with `adb install "$env:USERPROFILE\Downloads\` followed by the file name (Tab completes it); it must print `Success`. Open the app once, then run `py -3 C:\AndroidDebloat\tool\cndebloat.py shizuku-start`. Then redo its wireless pairing: Shizuku app > Start via Wireless debugging > Pairing; Developer options > 无线调试 > 使用配对码配对设备; type the code into the Shizuku notification. Finally tap Start once and turn on Start on boot.

### 8B.3 Claude Desktop: Desktop Commander tools are missing

If `desktop-commander` is not listed under the tools / connectors button: open `%APPDATA%\Claude\logs` (paste that into the File Explorer address bar) and read `mcp-server-desktop-commander.log` and `mcp.log`. If you installed Claude from the Store / MSIX, also put the same JSON file (the content shown below) into `%LOCALAPPDATA%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json` (or reinstall with ClaudeSetup.exe), then quit from the tray and start again. The full setup is [Part 3D Claude setup for Claude Desktop with Desktop Commander](#part-3d-claude-setup-for-claude-desktop-with-desktop-commander).

```json
{
  "mcpServers": {
    "desktop-commander": {
      "command": "cmd",
      "args": ["/c", "npx", "-y", "@wonderwhy-er/desktop-commander@latest"]
    }
  }
}
```

If Claude asks to run `finish` (or `apply --execute`) a SECOND time for the same run, click **Deny** and tell it: `The command is still running. Follow it with read_process_output until it prints the before/after table. Do not start it again.`

[Back to contents](#contents)
