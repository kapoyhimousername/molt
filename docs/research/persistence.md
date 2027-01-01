# Which changes of Molt last without Molt

The owner asked on 2027-01-01: can all changes keep working after a restart, after Molt is stopped or killed, and with Developer options and Wireless debugging off? Molt uses no root. The second question was what Molt can do in addition on vivo and OriginOS.

Basis: the source of Android 17 (`android17-release`), read on 2027-01-01, the results in [devices.md](../devices.md), and the source of three other projects. Nothing in this document was tried on a device for this research. "Reported" marks a claim of another project.

## Answer

| Part of Molt | Molt stopped or killed | Restart | Debugging off |
| --- | --- | --- | --- |
| Apps: turned off, suspended, uninstalled, silenced, limited | stays | stays. HyperOS 3 lifts one limit | stays |
| Play together | stays. It is an app-op | should stay like the other limits, not tested | stays |
| Most tweaks | stay | stay, except those that a ROM resets | stay |
| 6 tweaks that belong to Developer options | stay | stay | Android resets them when the switch is turned off |
| Circle to Search from a tile, an icon or a gesture of the ROM | possible in 2.1.0 | possible in 2.1.0 | possible in 2.1.0 |
| Circle to Search with two fingers, other gestures | needs the helper | needs the helper | not possible with the present design |
| Refresh rate per app, frame rate field | needs the helper | needs the helper | not possible with the present design |
| Rules | partly, see below | partly | partly |

The system keeps what Molt wrote once. Only a function that reacts to something needs a running program.

## Circle to Search without the helper

Version 2.0.1 opens the search through the helper. The helper is not needed for that step.

- `showSessionFromSession` in `VoiceInteractionManagerService` checks no permission. It returns false when no voice service runs. The SELinux policy lists the service as `app_api_service`, so a normal app can reach it.
- [MiCTS](https://github.com/parallelcc/MiCTS/blob/main/README_en.md) does this from a normal app on Android 9 to 16. [AssistGuard](https://github.com/tianshuqunbai-jpg/AssistGuard) (MIT) does it on ColorOS 16 and 17, without root and without a helper. Both are reported.
- ColorOS 17 empties `voice_interaction_service` at each restart. The app can write this setting itself, because Molt has `WRITE_SECURE_SETTINGS` from the setup. Android keeps this permission after a restart and with Developer options off.
- Giving the role of the assistant needs `MANAGE_ROLE_HOLDERS`, which ADB cannot grant to an app. Molt gives the role once while it is connected, or the user picks Google in the settings.
- AssistGuard reports a second fault on ColorOS 17: the setting is right, but the service is not connected. It empties the setting, waits 240 ms and writes it again. This is the repair that the owner asked for, and it needs no helper.

Every way to open the search has to check and repair these settings first. Then nothing has to run between two uses.

| Way to open it | After a force stop | State |
| --- | --- | --- |
| Icon on the home screen | Opening an app ends the stopped state ([Android 15](https://developer.android.com/about/versions/15/behavior-changes-all)) | new |
| Tile in the quick settings | To be tested. The tile exists, but it uses the helper | change `CircleTile` |
| Double tap on the back of a vivo | To be tested. `com.vivo.SmartKey` has the page `com.vivo.SmartKey.backtap.ui.MainActivity`, reported by [gemini-origin-os](https://github.com/Gena97/gemini-origin-os) (MIT) | new, no helper |
| Two fingers on the screen | Needs the helper | stays as an extra |

Google can still refuse a model ("Omni invocation failed"). No setting changes that.

## Limits that stay

1. **A force stop ends the whole app.** Since Android 15 only the user can end the stopped state, and Android cancels its alarms and pending intents. It also removes its accessibility service from the settings. After a kill by the system, Android starts the service of the extras again, unless the ROM blocks it.
2. **The helper belongs to ADB.** `setsid` separates it from the command that started it, so it does not depend on the process of the app. It stays in the process group of `adbd`. When USB and Wireless debugging are both off, `AdbService` stops `adbd`, and `init` kills that whole group. This follows from the source and was not measured. A restart ends the helper in any case.
3. **Android 17 makes the start of ADB by an app harder.** A newer build is [reported](https://github.com/soul-99/SU_IMD/pull/29) to refuse `adb_enabled`, `adb_wifi_enabled` and `development_settings_enabled` to apps with `WRITE_SECURE_SETTINGS`. `Shell.allowWifiDebugging` would then fail. The check is not in the public source of `android17-release` or `android17-qpr2-release`.
4. **An accessibility service is no way out.** ColorOS 17 is [reported](https://github.com/gkd-kit/gkd/issues/1564) to turn off those of installed apps, and banking apps can object to them.

Turning debugging off is a decision of the user, and the programs of ADB end with it. Molt says so beside each extra and does not turn debugging on again behind the back of the user.

## Extras while debugging stays on

The helper reports a gesture to the app, and the app decides what follows. So a gesture has no effect when the app is gone, although the helper can still run.

- The helper gets the list of gestures, rules and refresh rates, and acts by itself.
- The old values go to a file that the helper can read, so that an undo works without the app.
- The helper still ends when Molt is uninstalled.
- After a restart, the app connects again when Wireless debugging is on. Android removes a pairing that was not used for 7 days (`adb_allowed_connection_time`, 604800000 ms). A switch can set it to 0. It counts for every paired computer and needs an undo.

## Tweaks that the app can write without ADB

With `WRITE_SECURE_SETTINGS`, the app can write every key in `secure` and `global`. In `system`, Android allows an app only the public keys.

| Tweaks | Who can write them again |
| --- | --- |
| All tweaks in `secure` and `global`, display size, font size, screen timeout, clock format, vibration, sounds on touch | the app, also with debugging off |
| Highest refresh rate, frame interpolation, blur effects, battery percentage (two entries), sound on lock, show taps | ADB only |
| Super resolution | one key by the app, one by ADB only |
| Dark mode | the app, unless the ROM locks it |
| Navigation | ADB only (`CHANGE_OVERLAY_PACKAGES`) |

These tweaks go back to the default of Android when the user turns Developer options off. The code is in `onDeveloperOptionsSwitchDisabled` of each setting.

| Tweak | Can the app write it again |
| --- | --- |
| Animation speed | yes |
| No mobile data standby on Wi-Fi | yes |
| Stay awake | yes |
| Split screen for all apps | yes |
| Show taps | no |
| No window blur | yes. The reset is stated in `tweaks.json`. Its code was not found in this research |

The app can compare its journal with the device at the start, after a restart, and when Developer options are turned off. It writes back only what the user chose, reads it back, and lists what only ADB can repair. After a force stop this waits until the user opens Molt.

## Rules without the helper

Sound, volume and dark mode have functions that an app may use. "Do not disturb" has one after the user allows it. Mobile data, the battery saver and the refresh rate need the helper. Wi-Fi, Bluetooth, and opening an app from the background need a closer look. The trigger "an app is open" can use the usage access of Android. Gestures need the helper.

## vivo and OriginOS

### What is known

| Topic | Fact | Evidence |
| --- | --- | --- |
| Apps | 36 of 46 system apps without an icon can be turned off | device test, X100s Pro |
| Settings | `settings put` and `content insert` both work | device test, X100s Pro |
| Background | vivo stops or freezes apps unless the user allows high power use in the background and auto-start | reported by SolCube and by a [user with OriginOS 1](https://www.moeworld.top/2025/10/15/vivo%E6%89%8B%E6%9C%BA-originos-oem%E5%AE%9A%E5%88%B6%E5%AE%89%E5%8D%93%E7%B3%BB%E7%BB%9F-%E5%BA%94%E7%94%A8%E4%BF%9D%E6%B4%BB/comment-page-1/?replytocom=1730). SolCube found no command for the first switch |
| Display size | OriginOS 7 sets it back at each restart | reported by SolCube |
| Quick apps | `switch_quick_app_service` = 0 stops them on the X300 Ultra, although the app refuses every other way | [reported with a test](https://github.com/rddmwmddr/android-ad-cleaner/blob/HEAD/docs/%E6%B8%85%E5%8D%95/vivo-OriginOS.md) |
| Notifications | the switch of a channel in the settings of vivo does not show in `dumpsys notification` | same source |
| Power key | the long press belongs to the assistant of vivo. gemini-origin-os takes it over with an accessibility service | reported |

### What Molt does not know

All 9 tweaks that are only for vivo and need no extra come from other projects. The device test showed that no setting was refused. It did not show that the phone looks or behaves differently. "All of them working" therefore starts with a test on a vivo phone.

### Ideas

1. A page for vivo in Setup with the two background switches. Molt opens the page, and the user presses the switch.
2. Display size again after each restart, written by the app.
3. Circle to Search with the double tap on the back.
4. Advertising switches of vivo apps that have no settings key: Molt opens the exact page and names the switch. The list of android-ad-cleaner names pages for OriginOS 6 and 7. Its license has to be read before text is taken.

## Plan

| Id | Work | Needs |
| --- | --- | --- |
| N40 | Circle to Search opens from the app itself, with the repair of both faults. Tile and icon need no helper | OnePlus Pad Pro, vivo |
| N41 | The app writes tweaks again that a restart or Developer options reset | emulator, then both devices |
| N42 | The helper acts by itself on gestures, rules and refresh rates | emulator |
| N43 | Each extra says what it needs: nothing, the running app, or debugging | none |
| N44 | vivo: background switches in Setup, back tap, display size after a restart | vivo |
| N45 | Test of every vivo tweak with a visible result | vivo |

N40 comes first. It answers the fault that the owner saw, and a small test can show early whether ColorOS 17 and OriginOS 7 accept it.

## Test on a device

The test belongs to the first build of 2.1.0. It runs on the OnePlus Pad Pro and on a vivo phone.

| Step | Question |
| --- | --- |
| Turn off both kinds of debugging and Developer options, then press the tile | Does the search open |
| Force stop Molt, then use the tile, the icon and the back tap | Which of them still work |
| Restart without opening Molt, then press the tile | Is the voice service repaired |
| Turn off debugging while an extra runs, then `ps -A` after turning it on again | Did the helper end |
| Set each vivo tweak, look at the phone, restart, look again | Does it work, and does it stay |
