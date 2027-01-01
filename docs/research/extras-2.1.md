# Extras and games for 2.1.0

Research of 2027-01-01 for the tasks N11 and N23 to N38 in [tracker.md](../tracker.md). It holds what was found, where it was found, and what is still a guess. Nothing in it was tried on a device of the owner unless a line says so.

The base is a full reading of SolCube 6.2.6, `dev.suite`, from the source that the owner supplied: all code with the drawing code and the setup screens, the manifest, the resources, the changelog and the privacy text. The keys of all nine translations were compared by a script, and the Chinese and the long Japanese texts were read. Only facts were taken, see decision 4. "SolCube does" means that its code does it. It does not mean that it works.

Changes that stay when Molt is stopped, and support for OriginOS in general, are in [persistence.md](persistence.md) (N40 to N45).

## Limits that Android adds

These four come first, because they decide how the rest is built.

| Change | What it means for Molt | Source |
| --- | --- | --- |
| A maintainer of ADB asked in 2026 whether the ADB service should accept connections only over Wi-Fi or USB. Connections of the device to itself (127.0.0.1) would end. No decision was reported | Molt for Android reaches ADB this way. Molt on a PC would go on. N38 watches it | [Android Authority](https://www.androidauthority.com/google-android-on-device-adb-changes-discussion-3691371/), issue 526109803 of Google |
| Newer builds of Android 17 ask for `MANAGE_DEBUGGING` before an app may write `adb_enabled`, `adb_wifi_enabled` or `development_settings_enabled`. An app cannot get this right. The shell has it | `Shell.allowWifiDebugging` can fail after an update. It works while the helper runs, and fails when Molt needs it to start the helper | [SU_IMD, pull request 29](https://github.com/soul-99/SU_IMD/pull/29), manifest of the shell in AOSP |
| Android 17 ignores changes of volume, ringer and sound focus from an app that is not visible and has no foreground service. There is no error | The service of the extras is a foreground service, so the basic rule is met. Apps for API 37 need more. Read the value after each change | [Background audio hardening](https://developer.android.com/about/versions/17/changes/bg-audio) |
| ColorOS 17 takes the accessibility right away from other apps after 1 to 2 minutes. The Advanced Protection of Android 17 does the same for apps that are no accessibility tools | No extra of Molt may need an accessibility service | [GKD, issue 1564](https://github.com/gkd-kit/gkd/issues/1564) |

One change helps: ADB over Wi-Fi 2.0 in Android 17 turns Wi-Fi debugging on again when the device joins a network that the user has allowed ([Android Developers Blog, 2026-09-09](https://android-developers.googleblog.com/2026/09/wireless-debugging-adb-wifi-2.html)).

## Circle to Search

### N23: start Google's voice service again

`Extras.assistant()` ends as soon as the setting `voice_interaction_service` names the Google app. If the setting is right and the service does not run, nothing starts it.

AOSP (`VoiceInteractionManagerService`, branch `main`) explains how to start it:

- `showSessionFromSession` returns false when no service is active. That is the answer "no service" of the helper, so the fault can be recognized without reading a log.
- A change of the setting starts the service only when none is active or when the name is a different one. Writing the same value again is therefore not enough.
- Clearing the setting and writing it again ends the old service and starts a new one. A force stop of the Google app does the same.

The app can do this without the helper, because it may write this setting after the setup. So the work is part of N40, see [persistence.md](persistence.md). AssistGuard repairs the same fault this way and waits 240 ms between the two writes.

Plan: after "no service" with the right setting, clear the setting, write it, and wait as today. If that fails, take the role of the assistant away and give it back, which is the way of SolCube. SolCube also ends the stopped state of the Google app first and reads `dumpsys voiceinteraction` for the active service and for `mTemporarilyDisabled: true`. Keep the old value from before the first change, so that turning the extra off still restores it. Try each step at most once per opening, because a loop would restart the Google app again and again.

On a ROM whose resources name a package for the contextual search, Android opens it without the voice service. Molt's call already takes that way. The shell may not open it directly (`ACCESS_CONTEXTUAL_SEARCH` is missing), so there is no shorter way for the other ROMs.

Test: emulator with Android 12 (Google app installed). Clear the setting, write it while the Google app is turned off, turn the app on, then hold two fingers.

ColorOS empties the setting at each restart. Two projects describe the same: [MiCTS, pull request 192](https://github.com/parallelcc/MiCTS/pull/192) and [AssistGuard](https://github.com/tianshuqunbai-jpg/AssistGuard/releases/tag/v1.0.1). AssistGuard gets the right `WRITE_SECURE_SETTINGS` once and watches the setting from the app, without the shell.

### N24: hold the navigation bar

The tweak `circle-to-search` says "when you hold the navigation bar". Molt has no such trigger, so the text is wrong today. It also names only vivo, although the extra runs on every brand. Both change with this task, or before it if the task is moved.

SolCube reads the touch screen like Molt does. Its values, as a start:

| Value | SolCube |
| --- | --- |
| Area | the lowest 3.5 % of the height, the middle 60 % of the width, in the present rotation |
| Time | 350 ms, from 200 to 800 ms in steps of 50 ms |
| Movement | less than the distance at which the launcher starts its own gesture |
| OriginOS 6 | open only after the finger left and 350 ms passed, at most 3 s. Opened earlier, the launcher closes the app in front ([SolCube, issue 2](https://github.com/HerrKaizer/SolCube/issues/2)) |
| OriginOS 7 | open after the finger left and the launcher has ended its task |
| Two fingers | 400 ms, the second finger within 300 ms. Molt uses 550 and 350 ms |

`Touch` ends with "every gesture needs two or three fingers". This gesture needs a rule of its own for one finger in that area. With three navigation buttons the area belongs to the home button, so the trigger is offered only with gesture navigation (secure `navigation_mode` = 2).

### N11: hold the power key

Molt reads the power key and cannot keep the system from seeing the press. SolCube takes the key for itself with `EVIOCGRAB` (0x40044590) through `Os.ioctlInt` and sends short presses back with `injectInputEvent`. AOSP allows this: `shell.te` gives the shell `open`, `read` and `ioctl` on input devices and forbids writing, and the manifest of the shell has `INJECT_EVENTS`. ROMs can differ.

What the code has to handle, from the faults in SolCube's changelog:

- The power key often shares its device with a volume key (MediaTek, `mtk-pmic-keys`). All other keys have to be sent on.
- With the screen off, every press goes through at once.
- A volume key that is held or comes within 250 ms means a combination such as a screenshot.
- The kernel frees the key when the process ends. The helper also has to end when Molt is uninstalled, which it does.
- The hold of 10 seconds that restarts a device by force happens in hardware. Check it on a device before the release.

Risk: a fault here makes the power key useless until the helper ends. So the helper frees the key by itself when the app does not answer for 10 seconds, and this trigger is never on after the start until the app has confirmed it.

## Games on vivo

### N28: frame interpolation per game

Molt writes `gamecube_frame_interpolation_for_sr` once for all games, for example `1:1:1:60:120`. The sources use other values, and nobody documents the format:

| Source | Key | Value | Reported on |
| --- | --- | --- | --- |
| [AndroPlus, 2025](https://gist.github.com/AndroPlus-org/8621dad2feda14b5ecc205a6a71318f4) | system `gamecube_frame_interpolation` | `1:3:PID:45:90` | vivo X100 (45 to 90), iQOO 12 (48 to 144) |
| the same, with super resolution | system `gamecube_frame_interpolation_for_sr` | `1:3:PID:48:144` | iQOO 12 |
| [origin-tweaks](https://github.com/Teemo4621/origin-tweaks) | system `gamecube_frame_interpolation_for_sr` and nine more | `1:1::48:144` | iQOO 15, OriginOS 6 |
| [FrameX, issue 102](https://github.com/MaheshSharan/FrameX-Android/issues/102) | the same key | `1:1:1:72:144` | iQOO 15, OriginOS 6 |
| SolCube 6.2.6 | system `gamecube_frame_interpolation` and global `gpu_memc_frame_rate` | `1:3:PID:60:120` and `PKG_0_PID_1_30_60_120` | not stated in the code |

Off is `0:-1:0:0:0` in both system keys. SolCube also writes `quiesce_0_0_0_-1_-1_-1` into the global key.

What follows from them:

- The process of the game has to be in the value. It changes at each start of the game, so one value for all games cannot do the same.
- vivo resets the value while the game runs. SolCube looks every 0.5 s and the other key every 5 s.
- The setting `current_game_package` (secure) names the game in front.
- The phone needs a display chip and its library. The list of [OriginOS-MEMC](https://github.com/kabukabu-a11y/OriginOS-MEMC) has the vivo X300 Ultra, X200 Pro, iQOO 15 Ultra, Neo12 and two tablets as working, and the X300, X300 Pro, X200, the X500 series and the S series as not working. Its page says that the game center can show the function as active while it is not.
- The owner has an X300 Ultra, so this can be tested.
- Ratios are whole multiples: 45 to 90 and 60 to 120. Other projects also report 30 to 60, 48 to 144 and 72 to 144.
- The extra pictures are made by the display chip after Android has drawn. Molt's frame rate field shows the rate of the game, and that is lower with the function than without it. So the field cannot prove that it works. A camera with slow motion can.
- AndroPlus turns the screen off and on after writing, so that the value counts. OriginOS-MEMC warns that a fixed refresh rate can stop the function. Molt's own refresh rate per app must therefore rest for a game in this list.
- Only one tool may write the keys. Two at once disturb each other (FrameX, issue 102), so the page says to turn the function off in SolCube first.
- More pictures mean more heat and a longer way from touch to picture. SolCube pauses at 45.0 °C of the battery and goes on at 42.0 °C.
- A recording or a stream of the screen does not contain the extra pictures.

N42 moves decisions from the app into the helper. The list of games belongs to that part, so that the function goes on when the app is closed.

Plan: a list of games in Extras, each with its ratio. The helper already reports the app in front every 0.7 s. It writes the values with the process, looks at them while the game runs, pauses for heat, and writes the old values when the game ends or the extra is turned off. The tweak then says that it covers all games with one value, or it goes, which the test decides.

Test on the X300 Ultra, with the steps in the order of their information:

1. Without Molt: open a game, turn the function on in the game center of vivo if the game has it, and read the three keys. This shows the real format of OriginOS 7.
2. Close the game and read them again.
3. In a game without the function, write the value of SolCube, turn the screen off and on, film the screen with slow motion, and compare it with the value off.
4. Repeat step 3 with the value of Molt's tweak.
5. Write the values from step 2 again.

| Read | Command |
| --- | --- |
| first key | `adb shell settings get system gamecube_frame_interpolation` |
| second key | `adb shell settings get system gamecube_frame_interpolation_for_sr` |
| third key | `adb shell settings get global gpu_memc_frame_rate` |
| game in front | `adb shell settings get secure current_game_package` |

Super resolution: SolCube keeps system `vivo_sr_status` = 2 and global `vsr_value_from_gamecube` = 1 and looks every 5 s. Molt writes both once. The same watch can keep them.

OPPO and OnePlus: the only way found is [a module that needs root](https://github.com/Baithiah/oplus_frameinsert_extension), so Molt offers nothing there.

## Other tasks for vivo

All of them need the X300 Ultra.

| Task | What is known | Open question |
| --- | --- | --- |
| N29, double press of the power key | OriginOS sends the intent `vivo.intent.action.NFC_BUS_SWINGSPLASH` when system `com_vivo_wallet_nfc_support_double_click` is 1. An app that answers it, with the marks `com.vivo.wallet.nfc.SupportDoubleClick` and `com.vivo.wallet.support.typeswing` in its manifest, can be chosen with **Always**. At least three more projects use the same intent, such as [OriginOSWalletBridge](https://github.com/Khang1z2t/OriginOSWalletBridge). It works without the helper, after Molt was stopped, and with the developer options off | Does a force stop of Molt take the choice away |
| N30, power mode and NFC | On OriginOS 7 SolCube calls functions of system apps with `cmd app_function execute-app-function`: battery mode 1, 2 or 6 in `com.iqoo.powersaving`, and NFC in `com.android.settings`. AOSP gives the shell `EXECUTE_APP_FUNCTIONS`, and [Google documents the command](https://developer.android.com/agents/skills/device-ai/appfunctions/references/adb-interaction-testing). `list-app-functions --package NAME` shows what a ROM offers. The API is experimental. The game center of vivo sets its own power mode about 3.5 s after a game starts (SolCube), so a rule for a game has to wait for that | Which functions the X300 Ultra, the X100s Pro and ColorOS 17 offer. Reading the list changes nothing |
| N31, notifications over the fingerprint icon | system `vivo_finger_type` = 1, after a restart. The old value is 2 or 3 | No second source was found. Does the fingerprint still work |
| N36, NFC only for chosen apps | On while the app is in front, off 0.4 s after it, off after 3 minutes of lock, untouched if NFC was on before. OriginOS turns NFC on again at about 2 in the morning | Payments at a locked screen |

## Tasks for all ROMs

### N25: volume in steps of 1 %

vivo has 150 steps for media, and the keys jump over 10 of them. Most ROMs have 15 to 30 steps, so 1 % exists only where the device has enough steps. Read the number with `cmd audio get-max-volume 3`, which Molt does already, and offer the steps that exist. Needed: a slider in Extras, and free values in the rule in place of 0, 25, 50, 75 and 100 %. SolCube keeps the knob from jumping over the gap between 0 and 100 %, and follows the keys while it is open.

### N26: rules with more than one action

| Part | SolCube | Molt today | Plan |
| --- | --- | --- | --- |
| Triggers | more than 50 | 7 | add Bluetooth device, headphones, screen on and off, restart, airplane mode, a named Wi-Fi, a game |
| Conditions | 18, all or any, days, time window, once a day | none | days, time window, charging, locked, named Wi-Fi, all or any |
| Actions | about 45, several in a row with a wait | 13, one per rule | several in order, wait, brightness, timeout, rotation, NFC after N30 |
| Going back | each value, also when the rule is deleted | done | keep it with several actions |
| Check | reads each value back, repeats once, then reports | no check in `Extras` | use the way of `tweaks.py`: `settings put`, read, then `content insert` |
| Loops | a chain of at most 4 rules, and a rule does not react to its own change | a rule cannot start a rule | the second part is needed |
| List | a sentence, the last run, **Run now** | a sentence | last run, its result, **Run now** |
| Examples | 7, all turned off when added | none | bedtime, work, low battery, headphones, game |

A profile for one app is the trigger "app" with several actions and going back, so it needs no second system. Free shell commands stay out. They could change what Molt protects, and nothing could undo them.

Settings are written in many ways, and reports about OriginOS disagree. [devices.md](../devices.md) shows that `settings put` and `content insert` both work on the vivo X100s Pro with OriginOS 7. [A report for OriginOS 6](https://github.com/DIYgod/pinky/issues/94) says that `settings put secure` is dropped without an error. Only reading the value back settles it.

### N27: a pairing that does not end, and a shorter setup

- Android forgets a computer that was not connected for 7 days. Global `adb_allowed_connection_time` = 0 turns this off (`AdbDebuggingManager` in AOSP, and the switch "Disable adb authorization timeout" in Developer options). For a phone that connects to itself this is fine. For a PC it lowers the protection, so it stays a choice and the text says so.
- Android has a page for the Wi-Fi debugging tile. An intent opens it directly: `android.service.quicksettings.action.QS_TILE_PREFERENCES` with the tile of the Settings app. On vivo the class of the tile has another name.
- SolCube waits for each step and goes on by itself, without a button "Done". Molt can do the same where the state can be read.
- The code of the pairing has to be typed into the notification, because leaving the page makes a new code. A small drawing shows it. Molt uses the notification already.
- The background power setting of vivo has no command. SolCube opens `com.iqoo.powersaving/.BackgroundHighUsageActivity` once, and only when it exists.

### N32: display size that takes itself back

After a change, ask "Keep this size?" and go back after 10 seconds without an answer. The timer runs in the helper or on the PC, because Android draws the app again when the size changes. The same question helps with every tweak that can make the screen hard to read: text size, font weight, refresh rate. OriginOS 7 is reported to forget the size at a restart. Writing it again is N44.

### N33: more in the field over other apps

Battery temperature, load of processor and graphics, size, opacity, a place for each direction of the screen, and hiding in portrait. Molt reads the temperature every 4 seconds and has the frame rate from Android itself, which costs less than the way of SolCube. Warning colors of SolCube: battery from 42 °C and 44 °C, processor from 85 °C. Stop reading while the screen is off.

### N34: own gestures and a test area

- An area in Extras that shows what Molt recognized, how sure it is, and what it would do. Live gestures pause meanwhile.
- Recording of an own shape with three drawings, a warning when it looks like another one, and no straight lines.
- Apps in which gestures rest, with games as the start.
- One finger is possible for closed shapes only, because scrolling never closes a line.
- The method of SolCube is published: the point cloud recognizer $P by Vatavu, Anthony and Wobbrock, 2012. Molt compares lines in its own way and can keep that. The test area shows whether it is good enough.

### N35: tiles and vibration

- Tiles for the field, frame interpolation and each rule that the user picks. From Android 13 on an app can ask to add its tile (`StatusBarManager.requestAddTileService`).
- A short vibration when a gesture was recognized. Android drops the vibration of an app in the background except for a few kinds (`VibrationSettings`, `BACKGROUND_PROCESS_USAGE_ALLOWLIST`). "Hardware feedback" is in that list and fits a key or a gesture. SolCube says that vivo replaces a pulse shorter than about 60 ms with one of its own, so start with 60 ms.

### N37: a report for the extras

One page with true states: helper, gestures, last gesture, last rule with its result, the active voice service, and the last 40 events. A button copies it. The export of Molt gets the same part, without names of networks and devices. Today a user can see only that an extra does not work.

## Left out

| Part of SolCube | Reason |
| --- | --- |
| Hidden screen that looks like a switched off or starting phone | It deceives the person who looks at it |
| Overlays through an accessibility service | See "Limits that Android adds" |
| Closing all apps | Android manages its memory itself, and it costs battery when the apps start again |
| Free shell commands in a rule | Nothing could protect the device or undo them |
| Screen on a PC | scrcpy does it |
| Taking over the sound of all apps | Molt does it per app with an app-op that Android keeps without Molt |
| Animated glass behind the whole page | Its own changelog says that it kept the graphics chip at about 45 %. Molt's glass stands still |

## Order of the work

| Stage | Tasks | Where it is tested |
| --- | --- | --- |
| 1 | N40 with N23, N37, N42, then N26 with its check of each value | emulators, then the OnePlus Pad Pro |
| 2 | N24, N25, N27, N32 | emulators, OnePlus Pad Pro |
| 3 | N28 to N31, N36 | vivo X300 Ultra, together with N10 |
| 4 | N11, N33, N34, N35 | emulators cannot press a real power key, so N11 needs a phone |

Stage 1 comes first because the other stages need the report and the check to find faults on devices that are not at hand.

## Pages that could not be read

The fetch service reached its limit for GitHub, and one page failed. Read them before the task starts: [Eta, issue 433](https://github.com/Mangi-11/Eta/issues/433) (a setting `assistant_auto_config` of ColorOS, N23), [AssistGuard 1.2.0](https://github.com/tianshuqunbai-jpg/AssistGuard/releases/tag/v1.2.0) (a stuck voice service on ColorOS, N23), [OriginOSWalletBridge](https://github.com/Khang1z2t/OriginOSWalletBridge) (N29), [OriginOS-MEMC, issue 3](https://github.com/kabukabu-a11y/OriginOS-MEMC/issues/3) (N28), and [an explanation why `settings put` fails on vivo](https://www.bybk.cc/en/5924.html) (N26).
