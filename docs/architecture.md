# Architecture

This page shows how the parts work together. [files.md](files.md) names every file.

## Modules

```
Molt.exe (QML) ─> molt.engine ─┐
Android app ────> molt.engine ─┤
molt-cli.py ───────────────────┴> molt.core ──> adb ──> device (user 0)
                 │  ├─ molt.owners     device and profile owners
                 │  ├─ molt.adbtools   ADB download and check
                 │  ├─ molt.planner    suggestions, review page and plan
                 │  ├─ molt.present    what is changed already, phone or tablet
                 │  └─ molt.link       cable and Wi-Fi, and the log
                 ├─ src/molt/data      shipped rules, prompt and knowledge (read only)
                 └─ workspace          runs, state, user rules (one folder per device)
```

| Path | Content |
| --- | --- |
| `src/molt/core.py` | Commands, parsers, plan check, apply, rollback files, finish, drift |
| `src/molt/owners.py` | Reads owner records and gives a verdict |
| `src/molt/adbtools.py` | Finds, downloads and checks Platform-Tools |
| `src/molt/planner.py` | Catalog check, suggestions, choice, plan and review page. No LLM, no network |
| `src/molt/present.py` | Compares the wanted action with the state of an app, tells phone from tablet, finds the picture entry |
| `src/molt/link.py` | Lists of adb, addresses and codes, the log and its masking |
| `src/molt/data/device_pictures.json`, `data/pictures/` | Pictures of known devices by model code, and two own drawings for all others |
| `src/molt/engine.py` | What the windows call: one worker thread, numbered requests, progress events |
| `src/molt/tweaks.py`, `data/tweaks.json` | Settings with read-back, undo file and sets |
| `src/molt/keyboards.py` | Which keyboards start before the first unlock, and the test |
| `src/molt/onphone.py`, `helper/` | A helper of 28 kB that runs on the device as the shell user: names, icons, two ways to uninstall |
| `src/molt/official.py`, `Installer.kt` | Download, signature check and installation of apps from GitHub and F-Droid. Without ADB the Android app uses the installer of Android |
| `src/molt/knowledge.py` | What Molt learned, with the version stamp, the export for an LLM, and the import |
| `src/molt/sync.py`, `SyncProvider.kt` | The exchange between a PC and the Android app over ADB |
| `src/molt/helptext.py`, `data/guide.md` | The manual inside the apps |
| `src/molt/probe.py` | The device test, see [device-test.md](device-test.md) |
| `src/molt/gui/` | The window: PySide6 and QML. `winfx.py` and `linuxfx.py` talk to the desktop |
| `android/` | The Android app: Kotlin, Compose and the same Python engine through Chaquopy |
| `src/molt/mock_adb.py`, `selftest.py` | Simulated devices and the end-to-end test |
| `src/molt/data/protect_rules.json` | Shipped protection rules |
| `src/molt/data/roms.json` | What ROMs refused in device tests |
| `src/molt/data/keyboards.json`, `setup.json`, `official.json`, `replacements.json` | Keyboards, setup steps per brand, apps by others with their certificates |
| `src/molt/data/catalog.json` | Researched packages, name patterns and manual steps |
| `src/molt/data/uad_lists.json` | Copy of the UAD-ng list for use without a network |
| `src/molt/data/assistant/` | Optional prompt and knowledge files for an assistant. `snapshot` copies them into `review_bundle` of the run. The prompt also holds the template of the review page |
| `archive/cndebloat-1.0.1/` | The prototype, byte for byte, with its manuals |
| `reference/upstream/` | Unchanged copies of merged texts, with notes |

## A run

1. `snapshot` reads the device.
2. `plan` builds suggestions, shows the review page and saves the choice as `plan.json`. The plan is checked against the snapshot and the rules. `save-plan` accepts a plan from elsewhere through the same check.
3. `apply` shows the dry run. `apply --execute` changes the device: undo line, change, read-back, log.
4. `finish` restarts once, waits for the unlock, checks the results, measures and writes the report and the state.
5. `reconcile` compares the device with the state after a system update and repairs approved items only.

`data/roms.json` says what a ROM refuses, and the planner leaves such an action out. When a device refuses an action anyway, the plan's `if_refused` choice decides what follows. Both apps use `strongest`: off, then suspended with a limit, then limited. App stores are muted.

## Workspace

`%LOCALAPPDATA%\Molt` on Windows and `~/.local/share/molt` on Linux. `MOLT_HOME` or `--home` selects another folder.

| Path | Content |
| --- | --- |
| `config/settings.json` | ADB path and registered devices (id, model, key, setup, last kind of connection) |
| `config/catalog_user.json` | Entries from own research. Optional |
| `config/protect_user.json` | The user's own rules, with the same keys as the shipped file. Optional |
| `config/answers/` | Each question about unknown apps with the imported answer |
| `logs/adb.log` | Every adb command and its answer, masked. A second file holds the older part |
| `platform-tools/` | ADB from `adb-setup` |
| `upstream/uad_lists.json` | Package list of UAD-ng, with earlier copies in `history/` |
| `devices/<id>/desired_state.json` | Approved state for drift repair |
| `devices/<id>/device_data.json` | Facts and settings of the last check, without private values |
| `devices/<id>/runs/<run>/` | Snapshot, plan, results, log, rollback files and report |
| `devices/<id>/ROLLBACK_ALL.bat`, `.sh` | Undo of every run, newest first |

The rollback files work without Molt. They need only `adb`. They compare the model, so they cannot tell two devices of the same model apart. The apps use the key of the device.

Exit codes of a rollback file: 0 means every line worked, 2 means that some failed, and 1 means that nothing was undone.

## Engine

`Engine.call(name, number, **data)` runs `do_<name>` in a worker thread and answers with the event `reply`. `core.EVENT` sends `phase`, `plan`, `start` and `item` while a command runs. A window never calls `adb` itself.

`core.TRANSPORT` replaces the program `adb`. The Android app sets it to an object that talks to the ADB service of its own device.

## Linux

The core, the window and the RPM are built and tested on Fedora by the build server. One package without native code works on Fedora 44 and 45, because the program lies in `/usr/share/molt` and in no folder of one Python version. Other distributions get a folder with its own Python and Qt. Fedora has ADB in the package `android-tools`, and systemd brings the USB rule since Fedora 42. Windows functions are only in `gui/winshell.py` and `gui/winfx.py`, and those for GNOME and KDE in `gui/linuxfx.py`.

## Android app

| File | Content |
| --- | --- |
| `Adb.kt` | The client for the ADB service, over the encrypted connection of Wireless debugging. libadb-android does the pairing only, because its client lost fast answers |
| `Shell.kt` | Key of Molt, search for the port, commands |
| `PairingService.kt` | The notification that takes the six digits |
| `molt_phone.py` | The engine of the PC with what differs: no ADB to install, and a restart that ends the app |
| `Store.kt` | State of the pages |
| `Extras.kt` | Rules, refresh rate per app, frame rate, tile and start after a restart |
| `Helper.kt`, `Touch.kt` | The part of the extras that runs as the shell user. It listens on 127.0.0.1, and both sides prove that they know a key that was handed over by ADB |

The app is built only on the build server, because the Android SDK needs the acceptance of Google's license. `tools/android_pictures/run.sh` compiles the code and draws the pages without that SDK. `tools/android_test.py` runs the whole app on emulators with Android 12 and 16: pairing, a run with a restart, undo, tweaks and extras.
