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

## vivo X300 Ultra, V2547A, OriginOS 7

Not at hand for now. What the catalog says about it comes from other projects and is marked that way.

## vivo X100s Pro, V2324HA

The next test, with the program of [device-test.md](device-test.md). Forums report for the X90 to X200 that `pm uninstall` is refused for some apps of vivo, and that the call `setSystemAppInstallState` of the package service works. The test tries both (`ways`).

## Xiaomi 14 and Redmi K70 Pro

The Xiaomi 14 may be tested before the first release. HyperOS has partial support.

## A device that is not complete or not at hand

Data can arrive later and in parts. Nothing has to wait for it.

- A device that was cleaned by hand before: its missing apps show up as "Already changed outside Molt". The export lists what is left. The catalog keeps its entries for the missing apps, because another device still has them.
- No device at hand: the catalog and the setup steps come from sources, marked `proven-global` or `unverified`. The first export of the device replaces that mark, see [improving-the-catalog.md](improving-the-catalog.md), "Work with an export".
- An export of an older Molt: `tools/read_export.py` compares it with the present source code and prints only what is still unknown.
