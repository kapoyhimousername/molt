# KNOWLEDGE_PACKAGES: package intelligence and safety for Chinese ROMs (OriginOS 6/7, ColorOS)

Research cut-off 2026-11-28, corrected on 2026-12-31 with the device tests of this project (source key MT). Where a test and a report disagree, the test counts for its device and build. The program itself uses `roms.json` for this. Every row names its sources. Evidence levels: VERIFIED (source shows it), LIKELY (strong indirect evidence), UNVERIFIED (claim without a source), REFUTED (a source contradicts it). Source keys are at the end.

## 1. What each ROM lets ADB do (read this first)

| ROM | uninstall --user 0 of OEM system apps | disable-user | pm suspend | app-ops / standby bucket | Evidence |
|---|---|---|---|---|---|
| vivo OriginOS 7 (Android 17), X100s Pro V2324HA, build CP2A.260605.016 | REFUSED for com.vivo.magazine, others not tried | Works for 36 of 46 system apps without an icon. REFUSED (`no root permission`) for com.vivo.hiboard, com.vivo.magazine, com.vivo.hybrid, com.vivo.fuelsummary, com.vivo.iotserver, com.vivo.voicewakeup, com.android.bbkcrontab, com.bbk.iqoo.logsystem, com.debug.loggerui, com.vivo.devicereg | Works for com.vivo.space, also after a restart. REFUSED for com.vivo.magazine | Works. The system keeps the bucket of some of its apps | MT 2026-12-30: VERIFIED |
| The same ROM on X300 Ultra V2547A, build PD2547*_A_17.x (reports of others) | REFUSED: `Failure [only root can delete system app for a particular user]` | REFUSED: `Cannot disable <pkg> no root permission` | REFUSED: `Cannot suspend <pkg>, no root permission` | Not documented for this device | AC (V2547A, 2026-10-25), SZ (2026-11-04), TC user feedback (21 samples): VERIFIED for the packages they tried. The test on the X100s Pro shows that this does not hold for all system apps |
| vivo OriginOS 6 / vOS (Android 16) (evidence partly from vivo global/India vOS phones) | Many vivo apps refused (`DELETE_FAILED_USER_RESTRICTED`); others work (weather, browser, easyshare, compass, widgets) | Many work (e.g. com.vivo.magazine); some refused ("no root permission") | Refused on vOS 7 tests | Worked on all 18 refused apps in upstream tests (RUN_ANY_IN_BACKGROUND, RUN_IN_BACKGROUND, bucket) | Upstream PROMPT.md + issue #2: VERIFIED |
| ColorOS 16 China (OPPO/OnePlus) | Protected HeyTap/oplus apps refused (`DELETE_FAILED_INTERNAL_ERROR`); `/my_stock/del-app`, `/my_preload` apps uninstall | Protected packages silently refused (`new state: enabled` or `new state: default`); others work | Works, but may reset at restart | Writes refused: `uid 2000 does not have android.permission.MANAGE_APP_OPS_MODES` (shell can read only); `pm revoke` of the notification permission is not verified on ColorOS 16 China (the toolkit reads it back and reports the result) | LCZ, AC, AIY: VERIFIED |
| ColorOS 17 (Android 17), OnePlus Pad Pro OPD2404, build OPD2404_17.0.0.101(CN01) | System apps refused by `pm` (Android 17 rule). The opt-in helper works. † apps uninstall | Works for 61 of 63 system apps without an icon. REFUSED (`new state: default`) for com.oplus.pay, com.oplus.gleanerservice and com.heytap.browser. Worked for 29 of 33 on OPPO K14 | Works, also after a restart | Works when "Disable system optimization" (禁用系统优化) is on in Developer options, otherwise refused (MANAGE_APP_OPS_MODES) | MT 2026-12-30 and 2026-12-31, upstream PROMPT.md (OPPO K14), AC: VERIFIED |
| HyperOS 3 (Android 16), Xiaomi 13 global 2211133G, build OS3.0.307.0.WMCMIXM | Works for apps in /data/app. Others report that it works for most system apps | REFUSED for all 60 system apps: `Cannot disable system packages` | Works, also after a restart | Works. The restart sets RUN_ANY_IN_BACKGROUND back to allow and keeps RUN_IN_BACKGROUND | MT 2026-12-30: VERIFIED |

Consequences for planning:
- On OriginOS 7 the realistic levers are: disable, except for the packages listed above; uninstall † partner preloads; suspend, background-restrict or mute for what refuses disable; the vivo Quick App switch (`secure switch_quick_app_service` 0); the in-app switches in section 6; DNS-level blocking (the home router's DNS filtering, or the optional Private DNS) and the optional ShizuWall layer (`13_KNOWLEDGE_NETWORK.md`). Name the refused packages before the review.
- On HyperOS 3 plan `suspend` for system apps, and uninstall for apps in /data/app. Never plan `disable` for a system app.
- On ColorOS 17 the levers are: disable for nearly all system apps, suspend for the three that refuse it, and mute or background-restrict with "Disable system optimization" on.
- On ColorOS 16 China the realistic levers are: disable for non-protected packages, `pm suspend` for protected ad/promo packages (not on the never-suspend list), `pm revoke` notification mute for stores, uninstall of † apps, in-app switches.
- Disabled state can display wrongly after a restart on ColorOS (pm list shows enabled, dumpsys shows enabled=3); the toolkit checks dumpsys before retrying.
- Root-only or device-owner-only routes (KernelSU, Dhizuku) are out of scope: they need an unlocked bootloader or removing all accounts to set a device owner.

## 2. vivo OriginOS (China): ZERO-TOUCH (keep; never uninstall, disable, suspend, restrict, mute or network-block)

| Package | What it is | Why it is protected | Evidence |
|---|---|---|---|
| com.android.camera | vivo's camera app (AOSP name) | camera | FO, UAD: VERIFIED |
| com.vivo.alphacamera | camera feature gating by model and temperature (/sys/cam_thermal) | camera + thermal | BAY, FO: LIKELY (UAD calls it engineering mode: conflict, so protect) |
| com.vivo.vivo3rdalgoservice | "ImageAlgoService" (HDR / high-contrast) | camera processing | UAD, BAY: LIKELY |
| com.vivo.camera.action | camera action helper | camera | UAD (Expert): LIKELY |
| com.android.cameraextensions | AOSP camera extensions (night/bokeh for third-party camera apps) | camera processing | inference: protect on a camera flagship |
| com.vivo.gallery (+ com.vivo.collage, com.vivo.videoeditor) | gallery, editor; camera thumbnail and edit flows use it | gallery | BAY, HD: LIKELY. (The local denylist also blocks com.vivo.album / com.vivo.albums defensively; no source shows these names exist.) |
| com.android.providers.media, com.google.android.providers.media.module | media storage | gallery/camera | AOSP |
| com.vivo.pem | PowerEffectManager: writes thermal modes to /proc/pem/thml_type, heat limits, game thermal configs | thermal/power scheduler | FO, BAY, UAD (Expert). "Removal causes overheating" itself is UNVERIFIED (no first-hand report) but the thermal role is VERIFIED |
| com.vivo.devicepower | power/performance policy executor (cpufreq/kgsl) | thermal/power | BAY, FO: LIKELY |
| com.vivo.sps | "SuperProcessSystem": process/memory policy tied to thermal throttle events | scheduler | BAY, FO: LIKELY. Earlier claim "removal causes crashes" UNVERIFIED (UAD even rates it Recommended); kept for safety |
| com.vivo.abe | App Behavior Engine: persistent cloud-config hub used by the updater, Game Cube, permission manager | stability | TC, FO: VERIFIED. UAD's "Audio EQ" description is wrong |
| com.vivo.daemonService | "vivoService": cloud-config / restriction-policy daemon | stability | BAY, FO: VERIFIED identity. Earlier claim "hardware/battery daemon" REFUTED (no thermal/cpufreq strings). Kept protected: upstream issue #6 lists it among packages to keep for safety |
| com.vivo.upslide | "System navigation" (gestures, side dock, freeform) | navigation | BAY, UAD label: LIKELY. Upstream issue #6 (vivo 1820): removing it broke Control Center and the Recents button |
| com.bbk.launcher2, com.vivo.vhome | launcher | home | TC, MR: VERIFIED |
| com.android.bbk.lockscreen3, *keyguard*, *lockscreen* | lock screen | lock | MR |
| com.vivo.fingerprint*, com.vivo.face* (and anything with biometric/fingerprint/faceunlock in its name) | biometrics | unlock | HD |
| com.vivo.permissionmanager, com.vivo.appfilter, com.vivo.safecenter | permission / autostart control / security | stability | HD, MR, UAD |
| com.iqoo.secure | i Manager: cleanup, firewall, cooling UI, temperature checks | stability; ADB disable blocked on some builds | UAD (Expert), FO, v2ex: VERIFIED. Turn off its recommendations in-app instead (section 6) |
| com.vivo.aiengine | AI engine, UID 1000, location inference | stability; network-block impossible (system UID) | TC: VERIFIED |
| com.vivo.vms | OAID/VAID identifier hub, UID 1000 | TC: do not uninstall; block at DNS level (router or the optional Private DNS) | TC: LIKELY high-risk |
| com.bbk.updater, com.vivo.cota | system update / COTA | OTA | UAD, FO, MR: VERIFIED |
| com.vivo.multinlp | location services (CN + Google NLP) | location | UAD (Expert): LIKELY |
| com.vivo.secime.service | secure PIN keypad used by UPI/payment apps | payments | upstream issue #6: VERIFIED |
| com.volte.config, com.mediatek.wfo.impl, *ims*, *volte*, *iwlan* | VoLTE / Wi-Fi calling | calls | upstream issue #6: VERIFIED |
| com.vivo.ai.ime.nex | AI input method (name) | protected while it is the only tested keyboard. Molt offers it after Gboard or SwiftKey worked on the lock screen; the earlier claim "removing it cripples the camera" is UNVERIFIED (only source lists it as removable) | DW |
| com.bbk.account | vivo account stub | CN settings/security hooks | MR. (com.vivo.account is also blocked defensively; no source shows it exists.) |

Caution (not hard-blocked; propose at most `bg_restrict`/`mute`, explain the trade-off, never pre-select):
- com.vivo.pushservice (vPush): restricting it is acceptable for a user without Chinese apps, but the notifications of some vivo apps stop (CYM). Refuses uninstall/disable on OriginOS 6/vOS. System UID? Check `uid` in packages.csv before proposing network_block.
- com.vivo.appstore / com.bbk.appstore (V-Appstore): `mute` only (updates for camera/gallery may come from it). Refuses uninstall on OriginOS 6.
- com.vivo.hiboard (-1 screen), com.vivo.assistant (Jovi Home service engine), com.vivo.agent, com.vivo.ai.agent ("GPT Agent"), com.vivo.ai.aie: BlueLM/Jovi stack; no risk data. Prefer the in-app recommendation switches; Advanced at most.
- com.vivo.gamecube (Game Cube / frame interpolation, reads thermal sysfs): Expert; keep if games are played.
- com.baidu.map.location: CN network location; only after confirming Google network location works.
- com.vivo.hybrid (Quick Apps): refused on OriginOS 7; use the setting `secure switch_quick_app_service` = 0 (S item).

Commonly safe on OriginOS 6 and 7 (on OriginOS 7 the packages listed in section 1 refuse disable):
| Package | What | Suggested action | Evidence |
|---|---|---|---|
| com.vivo.magazine | lock-screen poster / magazine (A1) | disable on OriginOS 6. OriginOS 7 refuses every way: turn off *Magazine lock screen* (阅图锁屏) in its own settings, which Molt opens | upstream, TC, UAD, MT: VERIFIED |
| com.bbk.iqoo.logsystem | BBKLOG logs + app-time upload; persistent | disable on OriginOS 6 (refused on OriginOS 7, then suspend or bg_restrict); NOTE: breaks the beta/trial OTA channel | TC, UAD: VERIFIED |
| com.vivo.networkimprove | cell-tower / foreground-app sampling | disable | TC, UAD: VERIFIED |
| com.vivo.nps | experience-survey telemetry | disable | TC, UAD: VERIFIED |
| com.vivo.epm | Exception Policy Manager (crash/perf reports) | disable (earlier "keep" advice was over-cautious; TC's report rates it safe to disable; no documented disable test) | TC, UAD: LIKELY |
| com.vivo.devicereg | carrier device-management + vivo remote-control telemetry | ADB refuses (needs root/Dhizuku); DNS level only (router or the optional Private DNS) | TC issue #7: VERIFIED |
| com.mobiletools.systemhelper | China Unicom DM component | uninstall (removable without root on vivo) | TC: VERIFIED |
| com.qti.qcc, com.qualcomm.qti.devicestatisticsservice | Qualcomm telemetry | disable | TC: VERIFIED |
| com.vivo.feedback | Feedback, lives in /system/custom/app: uninstall deletes it completely (†) | uninstall or disable | upstream: VERIFIED |
| com.vivo.browser, com.vivo.website, com.vivo.game, com.vivo.space, com.vivo.easyshare, com.vivo.compass, widgets | duplicates / promos | disable (uninstall worked on vivo test phones for several) | upstream: VERIFIED for browser, easyshare, compass, weather (tested on vivo vOS / Funtouch, Android 16; not on OriginOS China) |
| Partner preloads (Douyin com.ss.android.ugc.aweme, Kuaishou, Baidu, Taobao, JD, Pinduoduo, Meituan, games, etc.) | third-party † | uninstall | upstream partner-preload rule |

Packages claimed by earlier answers that NO source shows exist (do not list them): com.vivo.imageprocess, com.vivo.vcodec, com.vivo.thermal, com.vivo.vivoaiservice, com.vivo.bluelm, com.vivo.jovi, com.vivo.voiceassistant, com.vivo.aivoice. Thermal control on vivo is the native thermal-engine plus pem/devicepower/sps.

## 3. ColorOS China (OnePlus Pad Pro OPD2404, OPPO/OnePlus): ZERO-TOUCH

| Package | Why | Evidence |
|---|---|---|
| com.oplus.camera, com.oneplus.camera(.service), com.oppo.camera, com.coloros.gallery3d, com.oneplus.gallery, com.oplus.gallery* | camera, gallery, camera thumbnail | CYM, AIY, LPY: VERIFIED |
| com.oplus.aiunit | AI runtime used by Smart Cutout / AI Editor / gallery | UAD, CYM |
| com.oplus.appplatform | bootloop/black screen after uninstall | UAD (Unsafe), LCZ: VERIFIED |
| com.oplus.exsystemservice, com.coloros.bootreg | bootloop / screenshot breakage | UAD (Unsafe): VERIFIED |
| com.oplus.securitypermission, com.coloros.safecenter, com.oplus.safecenter | overlay/PiP permission, screen lock | UAD (Unsafe), LCZ |
| com.oplus.wirelesssettings | wireless settings | UAD (Unsafe), CYM |
| com.oplus.battery, com.oplus.batterywarning | power management, thermal throttling | UAD (Expert), CYM: VERIFIED |
| com.oplus.athena, com.coloros.athena | process manager: RAM expansion, Recents "close all" | UAD, CYM: VERIFIED |
| com.oplus.deepthinker | behaviour prediction; battery curve; can bootloop on CO12+ | UAD (Expert) |
| com.oplus.sau, com.oplus.ota, com.oplus.romupdate | update stack (sau: bootloop risk) | UAD, LCZ: VERIFIED |
| com.oplus.smartengine | Shelf/card render engine; cards go blank. The "uninstall cascade" claim is single-source (AIY, Ace 3) and its mechanism is unverified, but every source says keep | AIY, LPY, UAD, CYM |
| com.oplus.metis | user-behaviour records + "app suggestions" settings page; never uninstall (AIY); turn suggestions off in-app | AIY, AC |
| com.coloros.pictorial | old lock-screen magazine; removal breaks Lock Screen settings | UAD (Unsafe; single source) |
| com.oplus.screenshot | screenshot | LCZ red line |
| com.heytap.mcs | HeyTap push; cloud, synergy, accessory, market depend on it; never suspend | UAD dependency graph, AC: VERIFIED |
| com.oplus.padconnect, com.oplus.synergy, com.heytap.synergy, com.oplus.linker, com.heytap.linker, com.oplus.cast, com.heytap.cast, com.heytap.accessory | tablet: multi-screen, PC/phone connect, screencast, accessory (likely keyboard/stylus quick pairing) | UAD, CYM |
| com.coloros.ocs.opencapabilityservice, com.oplus.ocs | open capability / Fluid Cloud | UAD vs CYM conflict: protect |
| com.heytap.htms, com.heytap.openid | OPPO account login / cloud | UAD |
| com.android.rkpdapp | remote key provisioning (Play Integrity, banking) | inference; one list disables it: do not |
| Stylus / keyboard / POGO / display-out packages | NO source names them (com.oplus.stylus, com.oplus.pencil, com.oplus.keyboard appear nowhere). Find the real names on the device (packages.csv: search pen, styl, keyb, pad, synergy, accessory, hid, dock) and treat every match as protected | UNKNOWN |
| com.android.systemui.oplus.res.overlay and every *overlay*, *rro*, *.res.* | SystemUI drawables (notification cards) | AIY |

Never uninstall (disable only): com.coloros.sceneservice (uninstall removed quick-settings tile backgrounds).
Never suspend: com.heytap.mcs, com.coloros.assistantscreen (Shelf; also kills widgets), com.heytap.quicksearchbox (search lands on "app paused"), com.nearme.instant.platform (breaks the express-delivery card; use the Quick App switch instead).

Commonly safe on ColorOS China (verify live):
| Package | What | Action | Evidence |
|---|---|---|---|
| com.heytap.pictorial | 乐划锁屏 lock-screen magazine (A1) | disable; suspend if refused | UAD, AC (suspend OK on CO17), LPY: VERIFIED |
| com.opos.ads | ad service (A2) | disable; suspend if refused | AC (suspend OK on CO17), UAD: VERIFIED |
| com.heytap.market / com.oppo.market | App Market (A4) | mute (refuses uninstall and often disable) | upstream, AC |
| com.nearme.gamecenter | Game Center (A4 games store) | uninstall if in /my_stock/del-app, else mute | upstream |
| com.heytap.browser / com.nearme.browser | browser with ads | disable if not default | upstream |
| com.heytap.store, com.oplus.member, com.oplus.tips | store, membership, tips | uninstall if † (/my_stock/del-app), else disable | upstream (OPPO K14) |
| com.oplus.statistics.rom | statistics; com.oplus.mediacontroller lists it as a dependency: dependency check decides | disable only | upstream, UAD |
| com.oplus.crashbox, com.oplus.logkit, com.oplus.onetrace, com.oplus.powermonitor, com.oplus.dmp | telemetry/logs | disable | UAD, CYM, LPY |
| com.oplus.olc | log service, UID 1000, ForbidUninstall | ADB refuses uninstall/disable; network-block impossible (system UID); DNS level only (router or the optional Private DNS) | TC: VERIFIED |
| com.oppo.ctautoregist, com.coloros.regservice | carrier DM self-registration | uninstall tested OK; one report of slower mobile data after removing regservice: Advanced | TC |
| com.heytap.speechassist (Breeno voice), com.coloros.colordirectservice, com.oplus.aimemory | assistant features | Advanced; ask first | UAD, AIY, LPY |

## 4. Upstream issue #6 lessons (vivo 1820, Funtouch OS 4.5)
"go + all Recommended" removed com.vivo.upslide, com.volte.config, com.mediatek.wfo.impl, com.vivo.secime.service and com.vivo.daemonService, breaking Control Center/Recents, VoLTE/Wi-Fi calling and the secure PIN keypad; restricting overlays broke Truecaller's caller-ID banner. All are in the local denylist; caller-ID apps are on overlay_restrict_never.

## 5. Heat and battery heuristics (apply to every background candidate)
- Low risk: standalone UI apps, partner preloads, widgets, browsers, magazines.
- Medium: telemetry uploaders, analytics, push clients. If only restricted (not disabled), `finish --health-minutes 10` samples CPU and thermal status; anything changed that stays at >= 20% CPU in 2+ samples is a retry loop.
- High (never touch): thermal/power managers, schedulers, process managers, location providers, IPC/config brokers (abe, daemonService, appplatform, smartengine, deepthinker).
- Network-blocking a running daemon (profile B) can create retry loops: always pair it with `bg_restrict` (the toolkit only blocks apps that remain runnable).

## 6. In-app switches (no ADB needed; the "Do it yourself" list)
vivo OriginOS 6/7 (AC, verified on X300 Ultra; OriginOS 7: use the Settings search box for each first-level page):
1. 设置 > 安全 > 更多安全设置 > 广告与隐私 (Settings > Security > More security settings > Ads & privacy; OriginOS 7: search 广告与隐私): turn off 个性化广告 (personalised ads), 个性化推荐 (personalised recommendations), 智能推荐服务 (smart recommendation service).
2. -1 screen (swipe right from the home screen) > gear > 更多设置 > 个性化推荐: turn off 服务推荐, 资讯推荐, 内容精选, 热点资讯 (service/news recommendations, featured content, trending news). Keep 小V建议 (flight/parcel reminders) and keep 便捷生活 > 推荐服务 (otherwise the 10 shortcut icons disappear).
3. 设置 > 系统管理与升级 > 全局搜索 (Global search): turn off 搜索框推荐词, 推荐卡片, 热门搜索, 广告个性化.
4. 应用商店 (V-Appstore) > 我的 > 设置: 关于 > 个性化推荐 off; 服务管理 > 签到有礼, 顶部轮播图, 顶部栏目, 开屏, 摇一摇, 悬浮窗/悬浮球, 限时推广 off; 消息提醒 > 资讯活动提醒 off (keep the update and install reminders). If present, also turn off the home-screen "Apps"/"Games" folder creation switches.
5. 浏览器 (Browser) > 我的 > gear (OriginOS 7: top-right 菜单 > 设置): 极简首页 on / 首页上滑展示资讯 off; 隐私权限设置 > 个性化内容, 第三方应用来源个性化推荐 (and on OriginOS 7 个性化广告推荐) off; 网页下载相关推荐 off; 更多设置 > WiFi 连接跳转新闻资讯 off.
6. 设置 > 桌面、锁屏与壁纸 > 锁屏设置 > 阅图锁屏 (lock-screen picture feed) off.
7. i 管家 (i Manager) > 设置 > 关于 > 个性化设置 > 应用个性化推荐 off; also turn off the install-time security scan recommendations if offered.
8. 天气 (Weather) > 设置 > 天气服务: 天气相关热点资讯通知 off (keep warnings).
9. Notification channels: in each app's notification page, turn off the marketing channels (运营消息 / 精彩消息 / 推荐消息). Do NOT switch off the whole app in com.vivo.systemuiplugin's app page (it also kills order/chat notifications).

ColorOS 16/17 China (AC; ColorOS 17 menus differ: use Settings search):
1. 设置 > 隐私 > 设备标识与广告 > 广告跟踪 (ad tracking, one switch per app; CO17: 隐私与安全).
2. -1 screen 速览 > avatar > 设置: 搜索框提示词 off, 推荐服务 > 轮播推荐 = 不显示, 热点资讯 off.
3. Pull-down search > 设置 (bottom of the search page): recommendation/hot-word switches off.
4. 软件商店 (App Market) > 我的 > gear: personalised recommendation, splash ads, "Security test for apps not from App Market" style recommendation pages and "Hot apps & hot games" folders off.
5. 浏览器 > settings: 主页设置 > 页面布局 = 简洁; 隐私 > 广告管理 > 开屏广告, 资讯列表广告 off; 个性化推荐 off.
6. 主题商店 (Themes) > 我的 > 设置: 消息通知, 开屏广告, 个性化推荐 off.
7. 游戏中心 > 我的 > 设置 > 隐私开关设置 > 个性化推荐管理 off. 视频 > 我的 > 设置 > 个性化内容管理 off.
8. 设置 > OPPO AI > 小布建议 > 内容资讯 > 资讯服务 off.
9. Notification channels named 内容与营销 (content & marketing) in each app; system messages 精彩推荐; cloud 专享优惠 / 权益福利.
10. Long-press home > home-screen settings: app suggestions off; remove sponsored "Apps"/"Games"/"Hot apps" tiles by long-press > Remove.

## 7. Sources
- MT: device tests of Molt on 2026-12-30 and 2026-12-31 (vivo X100s Pro, OnePlus Pad Pro, Xiaomi 13 global), `docs/devices.md` in the repository of Molt
- AC: github.com/rddmwmddr/android-ad-cleaner (docs/清单/vivo-OriginOS.md, OPPO-ColorOS.md; real-device tests incl. X300 Ultra V2547A OriginOS 7)
- TC: github.com/Eynnzerr/TelemetryCleaner (docs/reports, user-feedback.md, issue #7)
- FO: github.com/hmascs/FuckOrigin (docs: OriginOS 6 reverse engineering; not a debloater)
- BAY: sysapps.bayton.org (vivo V2550, Android 16)
- UAD: github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation resources/assets/uad_lists.json
- LCZ: github.com/lcz007-ai/coloros16-adb-debloater (Ace 5 Pro, ColorOS 16 CN)
- AIY: github.com/aiy365/oneplus-coloros-debloat (ColorOS 16; internally inconsistent in places)
- LPY: github.com/lpyedge/ColorOS16_Debloat (root module list; some risky defaults)
- CYM: github.com/0xgh0stri13y/Clean-Your-Mobile; MR: github.com/mhmd-ra/vivo-debloat; HD: github.com/hdfla/android-debloat; DW: droidwin.com/?p=39836; SZ: smartzone.de OriginOS 7 setup guide (2026-11-04)
- Upstream: github.com/beebom-team/android-debloat-prompt (PROMPT.md, PROMPT_v2.md, issues #2, #3, #6)
