# Features from other projects

"Refused by the ROM" is a normal case here. Every feature needs a probe, a journal entry and an undo.

## From BloatGuard (GPL-3.0-or-later)

Read at commit `9426375` of 2026-12-22.

| Idea | Plan for Molt | State |
| --- | --- | --- |
| A partial scan locks the changes | A failed or empty app list stops the run | done |
| Read-back after every command | Existed already. Extended to undo | done |
| Unsafe packages stay blocked in imports too | Rules run on every plan, whatever its source | done |
| State file that can be exported, compared and applied after an OTA | Export and import of `desired_state.json`, with a review before use. Useful to set up a second device for family | done, Help, Tools |
| Confirmation with full list and counts before bulk removal | Page Review | done |
| Disabled and uninstalled apps shown separately, with recovery | "Already changed" in Apps, and the page Undo | done |
| Suggestions of free replacement apps | `data/replacements.json`, 13 kinds of apps. The page of F-Droid opens on the device | done |
| Confidence badges | The evidence label becomes a badge: proven on a Chinese ROM, proven elsewhere, unverified | done, line "Evidence" in the details |
| Real app icons on the PC | A helper of 28 kB draws them on the device, with a cache on the PC | done |
| Offline copy of the package list | The last good copy is used. A copy ships with the installer | done |
| Multi-user support | Molt stays on user 0. A second user is only shown | settled |
| Themes | Light and dark. The window takes its tint from the device | done |

## What sets Molt apart

| Feature | State |
| --- | --- |
| Catalog for Chinese ROMs | 1569 entries and 85 core apps. `data/roms.json` holds what device tests measured |
| Limits when removal is refused | done, decision 55. The device test shows which limit survives a restart, and Molt uses the strongest change that the ROM accepts |
| Drift repair of limits and settings | done. The page Device names an update, and Repair compares |
| Health check after the restart | The report names packages with crashes, and "Something broke" opens Undo |
| Setup steps with Chinese labels | done for five groups of brands |

## From originos-toolkit (MIT)

Code and catalog can be used with a notice. `data/tweaks.json` has 47 tweaks.

- probe, journal and write engine for settings, with undo
- refresh rate per app and frame rate: extras of the Android app. The rate per app works on emulators with Android 12 and 16
- tweak groups: display, performance, battery, privacy, input, system
- profiles that set several tweaks at once

## From otweak and SolCube (written new)

| Feature | Project | Where in Molt | State |
| --- | --- | --- | --- |
| Frame interpolation and super resolution for games | both | Tweaks, vivo only. One value for all games | done, not tested on a device. Per game: N28 |
| Circle to Search | SolCube | Extras: two fingers, a tile, or any rule | done. Works on the OnePlus Pad Pro with ColorOS 17 since 2.0.1, while Molt runs (2027-01-01). Holding the navigation bar: N24 |
| Lock screen clock: colors and shapes | otweak | Tweaks, vivo only | done, not tested on a device |
| Always-on display, blur, launcher blur, seconds in the clock, rotation button | otweak | Tweaks | done, not tested on a device |
| Compilation of apps | otweak | Android's own job after a run | done |
| Gestures, double press of the power key, routines | SolCube | Extras: rules and gestures | done. A gesture with three fingers works on emulators. Several actions and conditions: N26. Own gestures: N34 |
| Frame rate and temperature over other apps | SolCube | Extras | done. More values: N33 |
| Two apps that play sound at once | SolCube | Extras: play together | done, not tested on a device |
| Another action for a long press of the power key | SolCube | Planned for 2.1.0. Until then SolCube can be installed from Molt | open, N11 |
| Volume in steps of 1% | SolCube | Planned for 2.1.0. A rule sets the volume in steps of 25% today | open, N25 |
| Double press through vivo Wallet, power mode and NFC on OriginOS, notifications over the fingerprint icon | SolCube | Planned for 2.1.0, vivo only | open, N29 to N31 and N36 |
| Display size with a question, tiles, vibration, report | SolCube | Planned for 2.1.0 | open, N32, N35 and N37 |
| Changes and extras that last without Molt | wish of the owner | Research: [research/persistence.md](research/persistence.md). Tracker N40 to N45 | planned for 2.1.0 |
| Screen of the phone on a PC | SolCube, beta | Left out. The free program scrcpy does it | settled |

## Official apps

Molt installs SolCube, otweak and originos-toolkit from their own release pages. For each app:

1. Read the newest release from the project's page. Shizuku and 31 free apps from F-Droid work the same way.
2. Show the name, version, size, source and what the app may do.
3. Download, compare the certificate of the APK with the known one, and stop on a difference.
4. Install with `adb install` after the user confirms. Nothing is stored in Molt's repository or installer.

otweak 1.2 has a release page. Its developer signs it with a debug key, so its signature can change. Molt then refuses the update and names the reason.

## Android 17 uninstall helper (opt-in)

Android 17 refuses the uninstall of system apps in the `pm` command. The MIT project [android-17-uninstall](https://github.com/CHerSun/android-17-uninstall) calls the package service directly as the shell user. Molt has it in its helper, switched off at first, with a warning and the same undo line. It refuses packages of the system core. It works on a OnePlus Pad Pro with ColorOS 17 (2026-12-30). Google can close this way at any time.
