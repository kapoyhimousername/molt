# Testing

## For a person with a device

The steps, the expected results and what to send are in the manual, chapter **Test a version**. Both apps show it under **Help**. The source is [guide.md](guide.md).

| Platform | What to test with | What to send |
| --- | --- | --- |
| Windows 11 | The installer of the release, or `molt-installer-unsigned` from the build server | The export, the numbers of the failed points, screenshots |
| Android | `Molt-android.apk` of the release | The same. After a crash, also `adb logcat -d -b crash` |
| Fedora 44 or newer | `molt-android-....noarch.rpm` from the build server | The same. After a failed start, the output of `molt-window` in a terminal |
| Another Linux | `molt-linux` from the build server | The same |

The [device test](device-test.md) asks a ROM what it allows. It is inside Molt and also a program of its own. Use it for a ROM that [devices.md](devices.md) does not describe yet.

## The next test on real devices

Open since release 2.0.0 (N8 and N9 in the [tracker](tracker.md)). It takes about an hour with the OnePlus Pad Pro or the vivo X100s Pro. Write down the number of each step that behaves in another way.

### Molt for Android

1. On the PC, open Molt and connect the device by cable. Open **Help**, **Tools** and press **Install** beside "Install Molt on the device". The row then names the version on the device.
2. On the device, open Molt. The splash screen stays for at least 3 seconds, and the introduction follows. Press **Next** twice and **Start setup**, and finish **Setup**. The last step turns green.
3. Open **Help**, **Test a version**, and do the points 1 to 12.
4. Do the list "More points for Android" below them: a restart, and each extra once.
5. Connect the device to the PC again. Molt on the PC says "Synchronized with Molt on the tablet", or on the phone, when one side had something new.

### Wi-Fi from a PC

1. Put the PC and the device into the same Wi-Fi and unplug the cable.
2. In Molt on the PC, click the state of the connection and choose **Use Wi-Fi**. The sheet shows where the address and the six digits are on the device. Type both and press **Pair**.
3. The device appears with the same name and the same undo list as with the cable. A second, empty entry for the same device is a fault.
4. Restart the device and unlock it. Android can turn **Wireless debugging** off. Turn it on again in Developer options.
5. Press **Find the paired device**. Molt connects without a new pairing.
6. Change one app, apply it over Wi-Fi, and undo it.

### The keyboard, from a PC with the cable

Only when Gboard or SwiftKey is on the device. Follow the manual, chapter "Replace the keyboard of the ROM", up to the test on the lock screen. The Android app cannot do this test, because it cannot watch a restart of its own device. Undo the change afterwards if you want to keep the old keyboard.

### What to send

The ZIP from **Help**, **Tools**, **Export for an AI**, from the PC and from the device, the numbers of the steps that failed with one sentence each, and a screenshot of each display fault.

## For a developer or an LLM

| Check | Command | Time | Shows |
| --- | --- | --- | --- |
| Style and errors | `python -m ruff check .` | 1 s | |
| Unit tests | `python -m pytest -q` | 4 min | |
| Whole runs with simulated devices | `python molt-cli.py selftest` | 3 min | Undo files, refusals, restarts |
| The window, clicked through | `python -m molt.gui.app --ui-test ui.json` | 1 min | Every page with a simulated tablet |
| The window, layout | `python -m molt.gui.app --layout-check layout.json --quick`. Without `--quick` it measures 1616 views. `--part 0/4` to `--part 3/4` share the work between four processes. `--pictures FOLDER` saves a picture of each view | 4 min | Text that is cut, shortened, broken or covered, controls that cover each other or leave the page, and pages that end under the bar |
| The Android app, pictures | `tools/android_pictures/run.sh` | 1.5 min | Compiles the app and draws its pages for phones, foldables, tablets and small windows. Needs no Android SDK |
| The Android app, layout | `tools/android_pictures/run.sh --check`. `--quick` measures 416 of the 6864 views. `MOLT_PARTS` is the number of processes, 3 without it | 10 to 20 min, quick 1.5 min | The same faults as the layout check of the window, in windows from 320 x 480 with text sizes from 85 to 200% |
| The Android app, emulator | Actions, **Android app**, **Run workflow** | 60 min | Pairing, a run with a restart, undo, the exchange with a PC, installs with and without ADB, the device test with its restart, extras, release build |
| Windows installer, Fedora package on X11 and Wayland, Linux folder | Actions, **Windows app**, **Run workflow** | 25 min | Installation, removal, signing scripts |

On Linux without a screen, put `xvfb-run -a -s "-screen 0 5200x2000x24"` before the window commands. `PYTHONPATH=src` is needed without an installation.

`tests/test_files.py` compares [files.md](files.md) with the repository, so a new file needs its row before the tests pass.

## What the build server runs

| Workflow | Starts by itself | By hand |
| --- | --- | --- |
| **Tests** | Every push to `dev` and `main`: Windows, Ubuntu with Python 3.9 and 3.13, Fedora | yes |
| **Windows app** | Push to `main` that changes the program, the packaging or the installer | yes |
| **Android app** | Push to `main` that changes the engine or the app. Builds without the emulators | yes, with the emulators. `parts` = `short` leaves out half of the steps |
| **Refresh data** | never | before a release |

Before a release, both app workflows have to be green on the same commit. When a push started only one of them, start the other one by hand on `main`.

A commit message with `[skip ci]` starts nothing. Use it for commits that change only documents.

Two results of the emulators were no fault of Molt: a run stopped because Android showed "System UI isn't responding", and a run with Android 16 found an app off that Molt had not changed (N18). Repeat such a run once before you look for a fault.

Minutes of the build server are limited while the repository is private. Run the local checks first, and start an emulator run after a change of the connection, the engine on the phone, the synchronization or the extras.
