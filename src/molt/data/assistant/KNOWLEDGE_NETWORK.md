# KNOWLEDGE_NETWORK: network blocking, REJECT vs DROP, Shizuku / ShizuWall / Canta / Hail / Repel

Research cut-off 2026-11-28, section 6 corrected on 2026-12-31. Sources at the end. In a review bundle this file is `13_KNOWLEDGE_NETWORK.md`. It is needed for the optional Private DNS item and for network profile B only.

## 1. Goal and what is possible
Goal: block domains with REJECT semantics (fast failure, no retry storms), no root, no VPN slot, no always-running third-party app, persistent across reboots.
No single mechanism on an unrooted phone meets all five. The design uses layers:

| Layer | Mechanism | Scope | Failure behaviour | Survives reboot without an app running? | Profile |
|---|---|---|---|---|---|
| 1 | `pm uninstall --user 0` / `pm disable-user` / `pm suspend` (toolkit) | whole app | the app cannot run: no packets at all | uninstall/disable: yes. suspend: may reset on ColorOS (toolkit re-checks) | A and B |
| 1b | `bg_restrict` (RUN_ANY_IN_BACKGROUND / RUN_IN_BACKGROUND ignore + standby bucket restricted) and `mute` | whole app, background only | fewer wake-ups, so fewer connection attempts | app-ops and bucket are stored by Android and survive reboot (LIKELY; OEM resets undocumented; reconcile detects them). Opening the app can lift the bucket | A and B |
| 2 | Android Private DNS (DoT) to a filtering resolver | every app that uses the system resolver, Wi-Fi and mobile data | AdGuard DNS answers blocked names with 0.0.0.0 / :: by default (fast fail); a private AdGuard DNS server can be set to answer NXDOMAIN or REFUSED ("Respond to blocked domains"); NextDNS always answers 0.0.0.0 / :: | yes (system setting) | optional (A and B) |
| 2b | Home router DNS + firewall REJECT (tcp-reset / icmp-port-unreachable) | only on that Wi-Fi | true REJECT | yes (router) | optional |
| 3 | ShizuWall (Shizuku mode) -> Android firewall chain OEM_DENY_3 | per app UID | see section 3: DROP for TCP to literal IPs, fast failure for DNS | NO: Android clears it at every restart; ShizuWall re-applies it only when Shizuku is running again and its auto-enable setting is on | B only |

Facts that matter:
- Disabled, uninstalled or suspended apps need no firewall. Never put them in ShizuWall (the toolkit already excludes them; it keeps suspended apps in because suspension can reset).
- Private DNS does NOT cover apps that resolve names themselves: hard-coded DNS servers, in-app DNS-over-HTTPS, and HTTPDNS (Alibaba/Tencent HTTPDNS by IP, common in Chinese apps and OEM services). Those need Layer 1 or Layer 3.
- Without root there is no iptables on the phone, so a true per-domain REJECT on the device is impossible without the VPN slot.
- DROP vs REJECT on a router: silent DROP of outbound traffic makes clients retransmit until timeout (radio and CPU stay awake); REJECT fails at once. OpenWrt fw4 "reject" sends a TCP reset for TCP and ICMP port-unreachable for other protocols.

## 2. Private DNS settings (OPTIONAL, both profiles)
- Private DNS is optional: always present it as optional, never as a required step. It is general domain blocking (ads, trackers, telemetry on the provider's lists), not tied to the packages the toolkit changes (uninstalled or disabled apps cannot connect anyway).
- A provider hostname sends every lookup to that provider on every network. At home this bypasses router-level DNS filtering (for example AdGuard Home on OpenWrt). If the user filters DNS on the router, recommend 自动 (Automatic), which uses each network's own DNS. If the provider is unreachable, Android resolves nothing.
- Simple: hostname `dns.adguard-dns.com` (AdGuard DNS default filter; blocked names answer 0.0.0.0).
- Custom lists (recommended for CN telemetry): a free AdGuard DNS private server (adguard-dns.io) with the blocklists "HaGeZi's Multi PRO" and "HaGeZi's Native Tracker" (AdGuard offers HaGeZi's native trackers as ONE combined list that includes vivo and OPPO/realme), and "Respond to blocked domains" = NXDOMAIN. Alternative: NextDNS with "HaGeZi - Multi PRO" (NextDNS always answers 0.0.0.0, which also fails fast; its "Native Tracking Protection" has no vivo or OPPO entry). Neither service accepts a custom list URL, so HaGeZi's separate native.vivo / native.oppo-realme files can only be used on your own router (AdGuard Home / Pi-hole).
- Every DNS lookup then goes to that provider; mention this privacy trade-off. Test after setting it: web pages load, Play Store / app updates work, and the vivo/OnePlus system update check still works (if an update check breaks, allow its domain in the provider's allowlist).

## 3. Layer 3: ShizuWall facts (network profile B)
- App: ShizuWall by AhmetCanArslan, package `com.arslan.shizuwall`, latest v4.7.2 (2026-11-21), GPLv3, minSdk 30 (Android 11). Download only from github.com/AhmetCanArslan/ShizuWall/releases (the README also names F-Droid and Google Play).
- Backends: Shizuku (forks supported), built-in Wireless debugging helper, root, and (new in 4.7.2) a VPN mode. The user excludes VPN mode (it takes the VPN slot) and root. Use Shizuku mode.
- How it blocks: `cmd connectivity set-chain3-enabled true` and `set-package-networking-enabled false <pkg>` (FIREWALL_CHAIN_OEM_DENY_3). Present in AOSP from Android 15 (Connectivity is a Mainline module: check with `adb shell cmd connectivity help`; `doctor` does this).
- What a blocked app sees: the eBPF program drops its packets. UDP sends fail at once (EPERM). A TCP connect to a literal IP keeps resending SYN until timeout (DROP-like). DNS lookups by the blocked app should fail at once with EAI_FAIL on Android 13+ (the resolver checks the same block bits; LIKELY from AOSP source, not tested on these devices), so name-based connections fail fast. Earlier answers that called this a "local socket refusal / REJECT" were inaccurate.
- What it cannot block: any app whose UID is below 10000 (android.uid.system 1000, phone 1001, etc.) and any app sharing such a UID: netd lets system UIDs pass before checking chains, and the shell command refuses with "Can't set package firewall rule for system app". Apps sharing a normal app UID (>= 10000) are blocked together. packages.csv has `uid`, `shared_user` and `chain3_blockable`; only propose `network_block` where chain3_blockable = yes.
- Reboot: Android clears chain-3 rules at every restart. In Shizuku mode ShizuWall re-applies them only if Settings > "Auto-enable firewall when Shizuku starts" is ON (default OFF); otherwise it only posts a notification. Shizuku itself must start again after each reboot: on Android 13+ Shizuku v13.6.0 can start itself on a trusted Wi-Fi (wireless debugging), after a one-time pairing, if the ROM allows its autostart. Between boot and Shizuku start there is a gap with no Layer-3 blocking. Layers 1 and 1b (and Layer 2 / the router, if used) cover that gap.
- Useful settings (exact labels, v4.7.2): "Show system apps" (on, to see OEM daemons), "Hide apps with a shared system UID" (on; "Android does not allow per-app rules for these apps"), "Remember deleted apps" (key remember_disabled_apps, default on; keeps the block state of removed/disabled apps). An earlier answer called it "Remember disabled apps": the UI label is "Remember deleted apps".
- ADB broadcasts (README v4.7.2; need an active backend): `am broadcast -a shizuwall.CONTROL -n com.arslan.shizuwall/.receivers.FirewallControlReceiver --ez state true --es apps "pkg1,pkg2"` (state true = block, false = unblock; without `apps` it toggles the whole firewall; prefix `150:` for clone/work-profile users; whitelist mode inverts meaning) and `am broadcast -a shizuwall.PROFILE -n com.arslan.shizuwall/.receivers.ProfileControlReceiver --es profile "<name>" [--ez force_enable true]`. The toolkit's default is `shizuwall.mode = manual` (it writes shizuwall_targets.txt and the user ticks those apps); `broadcast` mode exists in config/settings.json for advanced use.
- Read-only check: `cmd connectivity get-package-networking-enabled <pkg>` (false = blocked) and `get-chain3-enabled` (chain:enabled). `reconcile` reports them for profile B.

## 4. Shizuku facts
- Package `moe.shizuku.privileged.api`, latest official v13.6.0 (2025-05-25). Release notes: Android 16 QPR1 support; new start command; auto start without root on Android 13+ on a trusted WLAN. Official Android 17 support is not stated; Canta's README says Android 16 "might need" the thedjchi fork (github.com/thedjchi/Shizuku). If the official build fails to start on OriginOS 7 / Android 17, uninstall it and install the fork's latest release instead (install only one of the two).
- Start from the PC: the command is install-specific: `adb shell /data/app/~~<random>/moe.shizuku.privileged.api-<random>/lib/arm64/libshizuku.so` (shown in the Shizuku app under "Start by connecting to a computer" > View command). The toolkit's `shizuku-start` finds and runs it.
- Start on boot without root (Android 13+): pair once via "Start via Wireless debugging" and then start it once that way (the boot start re-uses the last start mode), turn on "Start on boot", and stay on the Wi-Fi network you allowed. Note: Shizuku's boot start turns wireless debugging on by itself. The old `adb shell sh /storage/emulated/0/Android/data/moe.shizuku.privileged.api/start.sh` command is OUTDATED (v13.6.0 no longer writes start.sh).
- OEM background killing: allow Shizuku high background power usage / autostart and lock it in Recents (padlock), per OriginOS guides.

## 5. Tool verdicts (no-root, persistent, no always-running app)
| Tool | What it is | Verdict for this setup |
|---|---|---|
| ADB from the PC (this toolkit) | uninstall/disable/suspend/app-ops with rollback files | Primary. Persistent without any app on the phone (except suspend on ColorOS) |
| Canta (samolego/Canta v4.1.0) | on-device uninstaller via Shizuku using the UAD-ng list | Not needed (the PC does the same, with checks and undo files). Same ROM refusals apply; "some oplus apps don't allow uninstallations" |
| Hail (aistra0528/Hail v1.11.0) | freezer via Shizuku/Dhizuku/root (disable, suspend; hide needs root/owner) | Not needed. Freezes persist without Hail running unless its optional auto-freeze service is enabled. "An app frozen by Hail must be unfrozen by the same mode" |
| ShizuWall | per-app network block | Optional Layer 3 (profile B) only |
| Repel (app.llcloud.repel v1.3.2, closed source) | DNS filter = local VPN (takes the VPN slot); app firewall via its own wireless-debugging helper (Android 13+); one-tap Private DNS | Skip the DNS filter (VPN). Its Private DNS mode equals Layer 2. Its firewall internals are undocumented; not used |
| cameleonnbss/originos-toolkit | OriginOS 5-focused tweak/debloat app + CLI with journaled revert; 4 vivo debloat entries; OriginOS 6 only "expected to work"; no CN build mention | Adopt the ideas (journal before write, disable-first). Its settings keys are the base of the tweaks in Molt, with new texts, read-back and undo. Its Shizuku advice about "Disable permission monitoring" is contradictory |
| Dhizuku / device owner | owner-level privileges without root | Out of scope: setting a device owner needs all accounts removed first; uninstall of com.oplus.olc via Dhizuku was shown on ColorOS only |

## 6. Developer-option facts
- ColorOS / OxygenOS up to 15: "Disable permission monitoring" (禁止权限监控) ON is needed for ADB permission/app-op changes. On ColorOS 16 and 17 the switch is called "Disable system optimization" (禁用系统优化). VERIFIED on the OnePlus Pad Pro with ColorOS 17, 2026-12-30.
- vivo: no switch is needed. App-op changes worked on the X100s Pro with OriginOS 7, 2026-12-30. (originos-toolkit mentions toggling "Disable permission monitoring" only for wireless pairing problems, inconsistently.)
- Banking/payment apps often refuse to run while Developer options is on: that is their own check, not damage.

## 7. Sources
R2 research file (2026-11-28): github.com/AhmetCanArslan/ShizuWall (README, BootReceiver.kt, strings.xml, changelogs/56.txt); github.com/RikkaApps/Shizuku (releases, Starter.kt, BootCompleteReceiver); AOSP packages/modules/Connectivity (ConnectivityService ShellCmd; bpf_progs/netd.c is_system_uid / bpf_owner_match); github.com/samolego/Canta; github.com/aistra0528/Hail; play.google.com app.llcloud.repel and llcloud.app/repel; github.com/cameleonnbss/originos-toolkit; AdGuard DNS docs; HaGeZi dns-blocklists; OpenWrt fw4 docs; Android Private DNS docs.
