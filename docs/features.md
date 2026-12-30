# Features to build

"Refused by the ROM" is a normal case here. Every feature needs a probe, a journal entry and an undo.

## From BloatGuard (GPL-3.0-or-later)

Read at commit `9426375` of 2026-12-22.

| Idea | Plan for Molt | State |
| --- | --- | --- |
| A partial scan locks the changes | A failed or empty app list stops the run | done |
| Read-back after every command | Existed already. Extended to undo | done |
| Unsafe packages stay blocked in imports too | Rules run on every plan, whatever its source | done |
| State file that can be exported, compared and applied after an OTA | Export and import of `desired_state.json`, with a comparison before use. Useful to set up a second device for family | open |
| Confirmation with full list, counts and a tick before bulk removal | Plan screen | open, G5 |
| Disabled and uninstalled apps shown separately, with recovery | Undo screen | open, G5 |
| Suggestions of free replacement apps | Catalog field `replacement`, opened in the store on the device | open, C1 |
| Confidence badges | The evidence label becomes a badge: proven on a Chinese ROM, proven elsewhere, unverified | open, C1 |
| Real app icons on the PC | Read the icon from the APK over ADB, with a cache. No helper app needed | open, G5 |
| Offline copy of the package list | The last good copy is used. A copy ships with the installer | half done |
| Multi-user support | Molt stays on user 0. A second user is only shown | settled |
| Themes | Light and dark first. More later | open |

## What sets Molt apart, and how to make it stronger

| Feature | Next step |
| --- | --- |
| Catalog for Chinese ROMs | Add the ROM build and date to each entry as proof |
| Limits when removal is refused | Test per ROM which limit survives a restart (D7), then choose the strongest one that lasts |
| Drift repair of limits and settings | Offer a check by itself when a device with a new build is connected |
| Health check after the restart | Name the package that caused a crash loop and offer its undo directly |
| Setup steps with Chinese labels | Pictures per brand and ROM version |

## From originos-toolkit (MIT)

Code and catalog can be used with a notice. Its catalog has 42 tweaks. 39 are generic Android and 3 are for vivo.

- probe, journal and write engine for settings, with undo
- refresh rate per app and FPS display
- tweak groups: display, performance, battery, privacy, input, system
- profiles that set several tweaks at once

## From otweak and SolCube (written new)

These work on vivo. The Pad Pro gets the generic parts only. Test each key on OriginOS 7 first, because `settings put` is reported to do nothing there.

| Feature | Project | Needs |
| --- | --- | --- |
| Frame interpolation and super resolution for games | both | settings keys |
| Circle to Search | SolCube | a running helper on the phone |
| Lock-screen clock styles and always-on display | otweak | settings keys |
| Blur, launcher widget blur, seconds in the clock, rotation button | otweak | settings keys |
| Compilation of apps | otweak | one ADB command. Molt offers Android's own job, because a full compile costs storage |
| Gestures, power key, routines, overlays | SolCube | an app with an accessibility service, so phase 6 |

## Official apps

Molt installs SolCube, otweak and originos-toolkit from their own release pages. For each app:

1. Read the newest release from the project's page.
2. Show the name, version, size, source and what the app may do.
3. Download, compare the certificate of the APK with the known one, and stop on a difference.
4. Install with `adb install` after the user confirms. Nothing is stored in Molt's repository or installer.

otweak 1.2 has a release page. Its developer signs it with a debug key, so its signature can change. Molt then refuses the update and names the reason.

## Android 17 uninstall helper (opt-in)

Android 17 refuses the uninstall of system apps in the `pm` command. The MIT project [android-17-uninstall](https://github.com/CHerSun/android-17-uninstall) calls the package service directly as the shell user. It needs a device test (D6), its own warning and the same undo line. Google can close this way at any time.
