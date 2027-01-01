# What real devices showed

Facts from real devices only. A fact names the device, the build and the date. The private files of a test stay outside of the repository.

## OnePlus Pad Pro, OPD2404, China version

Build `OPD2404_17.0.0.101(CN01)`, ColorOS 17, Android 17 (API 37). Device test of 2026-12-30 with Windows 11 and adb 37.0.3.

| Question | Answer |
| --- | --- |
| Managed by an app | no |
| Names and icons through the helper | all 474 apps |
| Silence, limit (app-ops) | refused with MANAGE_APP_OPS_MODES. "Disable system optimization" was off during this test. The owner turned it on afterwards, and the next test shows the difference |
| Suspend | works, also after a restart |
| `pm disable-user` | refused for `com.heytap.browser`: "new state: default" |
| `pm uninstall --user 0` of a system app | refused |
| Uninstall helper for Android 17 | works, tried with `com.android.egg`, and the app came back |
| `settings put` and `content insert` | both work |
| Tweaks | every value readable, no refusal |
| Keyboards before the first unlock | Gboard and SwiftKey Beta are both ready |
| USB after a restart | the connection ends about 20 s after the first unlock. USB debugging was off then, and came back only after the cable was unplugged and plugged in again |
| Touch screen | device `touchpanel`, 21199 x 29999. `touchpanel_pen` also reports INPUT_PROP_DIRECT, but has no multi-touch axes |
| Screen | 2120 x 3000, up to 144 Hz |

### Tests of 2026-12-30 and 2026-12-31, with "Disable system optimization" on

One ran with the test program on Windows 11 (adb 37.0.3), one inside Molt on Fedora 44 (adb 37.0.1 of the package `android-tools`). Both gave the same answers.

| Question | Answer |
| --- | --- |
| Limit (app-ops) | works |
| Suspend | works, together with a limit, and stays after a restart. A suspension of the first test was still there four hours and one restart later |
| `pm disable-user` | works for 61 of 63 system apps without an icon. Refused for `com.oplus.pay`, `com.oplus.gleanerservice` and `com.heytap.browser` with "new state: default" |
| Uninstall helper and `setSystemAppInstallState` | both work, tried with `com.android.egg` |
| App-op POST_NOTIFICATION | a change is answered with "allow" and leaves this value behind. The permission decides |
| USB after a restart | the PC saw the tablet again after 21 and 22 seconds, without unplugging the cable |

### Test of 2027-01-01, with Molt for Android and Wi-Fi

The owner tested the build of commit 00d062c: the Android app on the tablet, and Molt on Windows 11 and on Fedora 44. The tablet was connected by cable and by Wi-Fi.

| Question | Answer |
| --- | --- |
| Device test inside the Android app | all 10 steps passed. `com.android.egg` was uninstalled with the helper and with `setSystemAppInstallState`, and came back |
| Wi-Fi from a PC | works after a restart without a new pairing. The tablet kept its identity |
| New keyboard on the lock screen | works with SwiftKey Beta |
| USB after a restart | once, adb answered "error: closed" 15 s after the start. The next question worked |
| A connection that ended without a message | adb listed it for some more minutes, and each command waited for its whole time limit |
| Voice service | the Google app holds the role of the assistant, but `voice_interaction_service` is empty, and `dumpsys voiceinteraction` says "(No active implementation)". Circle to Search cannot open in this state. A report about the OnePlus Ace 5 with ColorOS 16 says that the ROM empties the value again at each restart ([MiCTS, PR 192](https://github.com/parallelcc/MiCTS/pull/192)) |
| Circle to Search with version 2.0.1 | works after Molt has written the value. It ends when Molt is stopped by force or ended by the system |

## vivo X100s Pro, V2324HA, China version

Build `CP2A.260605.016`, OriginOS 7, Android 17 (API 37), MediaTek. Device test of 2026-12-30 with Windows 11.

| Question | Answer |
| --- | --- |
| Limit (app-ops) | works. The system keeps the standby bucket of some of its apps |
| `pm disable-user` | works for 36 of 46 system apps without an icon. Refused with "no root permission" for `com.vivo.hiboard`, `com.vivo.magazine`, `com.vivo.hybrid`, `com.vivo.fuelsummary`, `com.vivo.iotserver`, `com.vivo.voicewakeup`, `com.android.BBKCrontab`, `com.bbk.iqoo.logsystem`, `com.debug.loggerui` and `com.vivo.devicereg` |
| Suspend | works for `com.vivo.space` and stays after a restart. Refused for `com.vivo.magazine` |
| Uninstall | `pm`, the helper and `setSystemAppInstallState` were only tried with `com.vivo.magazine`, which the ROM protects from all of them. The next version of the test tries more apps |
| `settings put` and `content insert` | both work and keep a new key. Reports that OriginOS 7 ignores them do not hold for this build |
| Tweaks | no refusal |
| Keyboards before the first unlock | vivo Keyboard Pro, Baidu and Gboard are ready |
| USB after a restart | back after 38 seconds, without unplugging the cable |

## Xiaomi 13, 2211133G, global version

Build `OS3.0.307.0.WMCMIXM`, HyperOS 3, Android 16 (API 36). Device test of 2026-12-30 with Windows 11.

| Question | Answer |
| --- | --- |
| `pm disable-user` | refused for all 60 system apps: "Cannot disable system packages". Works for a preinstalled app in `/data/app` |
| Suspend | works and stays after a restart |
| Uninstall | works for `com.miui.android.fashiongallery`, which lies in `/data/app`. Others report that it works for system apps on HyperOS 3 too, with exceptions that answer `Failure [-1000]` |
| Limit (app-ops) | works. The restart set RUN_ANY_IN_BACKGROUND back to "allow" and kept RUN_IN_BACKGROUND |
| Tweaks | no refusal |
| USB after a restart | back after 56 seconds. The connection was lost once more for 5 seconds after the unlock |

## vivo X300 Ultra, Xiaomi 14 and Redmi K70 Pro

Not at hand for now. What the catalog says about them comes from other projects and is marked that way.

## A device that is not complete or not at hand

Data can arrive later and in parts. Nothing has to wait for it.

- A device that was cleaned by hand before: its missing apps show up as "Already changed outside Molt". The export lists what is left. The catalog keeps its entries for the missing apps, because another device still has them.
- No device at hand: the catalog and the setup steps come from sources, marked `proven-global` or `unverified`. The first export of the device replaces that mark, see [improving-the-catalog.md](improving-the-catalog.md), "Work with an export".
- An export of an older Molt: `tools/read_export.py` compares it with the present source code and prints only what is still unknown.
