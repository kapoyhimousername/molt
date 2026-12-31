<img src="assets/icons/png/square-256.png" width="112" alt="Molt logo">

# Molt

Molt manages the preinstalled apps of Android phones and tablets. It removes, disables or limits unwanted software from Windows, Linux or the device itself, verifies each change, keeps an undo record, and reapplies approved changes after system updates.

It works without root and with a locked bootloader. A built-in library of 1569 apps and public ratings give the suggestions, and you choose what changes. Molt needs no account, no cloud service and no LLM.

Version **2.0.1** adds the start screens and corrects the faults of the tests on real devices. [CHANGELOG.md](CHANGELOG.md) lists the changes, and [docs/tracker.md](docs/tracker.md) lists what is open.

## What it does

- **Apps.** Four levels select apps for you, or you decide for each app: silence, limit, suspend, turn off or uninstall. Each app says what it does and what stops without it.
- **Review and undo.** A page lists every change before it is made. Molt writes the undo line first, makes the change and reads it back. One app, one run or everything can be undone, also without Molt.
- **Checks.** After the restart, Molt reads the crash log, the CPU load and the temperature, so that a change that causes trouble is noticed.
- **Repair.** After a system update, Molt compares the device with the approved state and repairs what the update brought back, including limits and settings.
- **Known limits of the ROM.** Molt shows what a ROM refuses before you select it, and uses the strongest change that the ROM accepts.
- **Tweaks and apps.** 47 settings with undo, and free replacements from F-Droid and GitHub with a check of their signature.
- **Extras on the device.** The Android app adds Circle to Search, gestures, rules, and a refresh rate per app.

## Installation

The files are on the page [Releases](https://github.com/kapoyhimousername/molt/releases).

| System | File | Installation |
| --- | --- | --- |
| Windows 11 | `Molt-<version>-win-x64-setup.exe` | Double-click |
| Android 11 or newer | `Molt-android.apk` | Open it on the device, or press **Install** in Molt on a PC under **Help**, **Tools** |
| Fedora 44 or newer | `molt-android-<version>-1.noarch.rpm` | `sudo dnf install ./molt-android-*.rpm` |
| Another Linux | `Molt-<version>-linux-x86_64.tar.gz` | Unpack it and run `./install.sh` in the folder `Molt` |

Molt opens the page **Setup**, which shows each step for the brand of your device and loads ADB from Google. The manual is inside every app under **Help**. [docs/guide.md](docs/guide.md) is the same text, and [docs/guide.pdf](docs/guide.pdf) is a copy to print.

## Supported devices

Molt works with every Android device that ADB sees. A PC with Molt needs a device with Android 8 or newer, and the Android app needs Android 11 or newer. Connect one device at a time. The levels say how much Molt knows about a brand, and the second table lists the devices of the tests.

| Level | Devices |
| --- | --- |
| Main target | vivo, iQOO, OPPO and OnePlus with OriginOS and ColorOS |
| Should work | the same brands with Funtouch OS, OxygenOS and the global ColorOS |
| Partial | Xiaomi, Redmi and POCO with HyperOS |
| Basic | other brands: name patterns, public ratings and the protection rules |

| Tested on a real device | ROM | Date |
| --- | --- | --- |
| OnePlus Pad Pro (OPD2404), with Molt for Android, and from Windows 11 and Fedora 44 | ColorOS 17, Android 17 | 2026-12-30 to 2027-01-01 |
| vivo X100s Pro (V2324HA) | OriginOS 7, Android 17 | 2026-12-30 |
| Xiaomi 13 global (2211133G) | HyperOS 3, Android 16 | 2026-12-30 |

[docs/devices.md](docs/devices.md) has the results. The Android app also passed its tests on emulators with Android 12 and 16.

## Command line

The command line does the same as the apps. In a copy of the repository it needs Python 3.9 or newer. On Linux, write `python3` in place of `py -3`.

```powershell
py -3 molt-cli.py adb-setup             # finds Google's newest stable ADB
py -3 molt-cli.py doctor                # checks ADB, the connection and the device
py -3 molt-cli.py snapshot              # reads the device, changes nothing
py -3 molt-cli.py plan                  # opens the review page with the suggestions
py -3 molt-cli.py plan --code "..."     # saves your choice
py -3 molt-cli.py apply                 # dry run
py -3 molt-cli.py apply --execute       # changes the device
py -3 molt-cli.py finish                # one restart, checks and report
```

[docs/command-line.md](docs/command-line.md) describes all commands.

## Documents

For users:

| Document | Content |
| --- | --- |
| [docs/guide.md](docs/guide.md) | Installation and every page of the apps on Windows, Linux and Android |
| [docs/command-line.md](docs/command-line.md) | The same steps as commands |
| [docs/managed-device.md](docs/managed-device.md) | "An app is registered as the owner of this device" |
| [CHANGELOG.md](CHANGELOG.md) | What changed in each version |

For contributors, human or LLM:

| Document | Content |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Entry point: rules, reading order and checks |
| [docs/files.md](docs/files.md) | Every folder and file with its purpose |
| [docs/continue.md](docs/continue.md) | How to take over the work, and what the owner wants |
| [docs/tracker.md](docs/tracker.md) | Requirements, open work and history |
| [docs/decisions.md](docs/decisions.md) | Decisions with their reasons |
| [docs/fixes.md](docs/fixes.md) | Faults that happened, and the code that prevents them |
| [docs/architecture.md](docs/architecture.md) | Modules, a run, and files on the disk |
| [docs/window.md](docs/window.md) | Pages, look and behavior of the apps |
| [docs/features.md](docs/features.md) | Features that came from other projects, and their state |
| [docs/devices.md](docs/devices.md) | What real devices answered |
| [docs/device-test.md](docs/device-test.md) | The test that shows what a ROM allows |
| [docs/device-pictures.md](docs/device-pictures.md) | Origin and rules of the device pictures |
| [docs/improving-the-catalog.md](docs/improving-the-catalog.md) | Optional research for new packages and devices |
| [docs/research/brief.md](docs/research/brief.md), [docs/research/keyboards.md](docs/research/keyboards.md) | Research behind the library and the keyboards |
| [docs/testing.md](docs/testing.md) | All checks, for users and developers |
| [docs/releasing.md](docs/releasing.md), [docs/signing.md](docs/signing.md) | Build, sign and publish |
| [docs/icons.md](docs/icons.md) | The four logos, icon sizes and contrast |
| [docs/claude-project.md](docs/claude-project.md) | Optional: texts for a Claude Project |

## License

Molt by Vince Retutal is licensed under GPL-3.0-or-later, see [LICENSE](LICENSE). [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists material from other projects. The device pictures belong to the makers of the devices.
