<img src="assets/icons/png/square-256.png" width="112" alt="Molt logo">

# Molt

Molt removes, disables or limits unwanted apps on Android phones and tablets over ADB. It needs no root and no unlocked bootloader. It writes an undo line before every change, reads every result back, and repairs the approved state after a system update.

It works without an LLM and without a cloud service. A built-in catalog and public ratings give the suggestions, and you choose.

Status: **2.0.0**, the first release. The device test ran on a OnePlus Pad Pro with ColorOS 17. The apps pass their tests with simulated devices and Android emulators. vivo and Xiaomi devices follow. [docs/tracker.md](docs/tracker.md) lists what is open.

## Supported devices

| Level | Devices |
| --- | --- |
| Main target | vivo, OPPO and OnePlus with Chinese ROMs (OriginOS, ColorOS) |
| Should work | the global ROMs of the same brands (Funtouch OS, OxygenOS, ColorOS global) |
| Partial | Xiaomi, Redmi and POCO |

Test devices of the project: vivo X300 Ultra (V2547A, OriginOS 7) and OnePlus Pad Pro (OPD2404, ColorOS 17).

## Differences to other debloaters

- When a ROM refuses to remove an app, Molt limits its background work, notifications or pop-ups.
- Drift repair covers those limits and the changed settings, as well as disabled and removed apps.
- After the restart, Molt reads the crash log, CPU load and temperature, so a removal that causes a crash loop is noticed.
- It names what the ROM is expected to refuse before anything changes.
- Its rules and notes cover Chinese ROMs, including the menu labels in Chinese.

## Quick start

[docs/guide.md](docs/guide.md) explains the installation and every page of the Windows app and the Android app. The same manual is inside both apps under **Help**, and [docs/guide.pdf](docs/guide.pdf) is a copy to print.

The command line needs Python 3.9 or newer in a repository copy:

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

| Document | Content |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Rules and entry point for every contributor, human or LLM |
| [docs/continue.md](docs/continue.md) | How any person or LLM goes on with the work |
| [docs/tracker.md](docs/tracker.md) | Requirements, tasks, open questions and their state |
| [docs/decisions.md](docs/decisions.md) | Decisions with their reasons |
| [docs/architecture.md](docs/architecture.md) | Modules, data flow, files, Linux and Android |
| [docs/guide.md](docs/guide.md) | The Windows app and the Android app |
| [docs/command-line.md](docs/command-line.md) | The same steps as commands |
| [docs/fixes.md](docs/fixes.md) | Faults that happened, and the code that prevents them |
| [docs/devices.md](docs/devices.md) | What real devices showed |
| [docs/testing.md](docs/testing.md) | All checks, for users and developers |
| [docs/device-test.md](docs/device-test.md) | The test program for real devices |
| [docs/releasing.md](docs/releasing.md) | Build, sign and publish |
| [docs/managed-device.md](docs/managed-device.md) | "An app is registered as the owner of this device" |
| [docs/window.md](docs/window.md) | Pages, look and behavior of the apps |
| [docs/features.md](docs/features.md) | Features to build, with their sources |
| [docs/improving-the-catalog.md](docs/improving-the-catalog.md) | Optional research for new packages and devices |
| [docs/icons.md](docs/icons.md) | The four logos, icon sizes and contrast |
| [docs/signing.md](docs/signing.md) | Certificate and signing |
| [docs/claude-project.md](docs/claude-project.md) | Setup of the Claude Project and the handoff prompt |

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) lists material from other projects.
