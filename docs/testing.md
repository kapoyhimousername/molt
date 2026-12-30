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

## For a developer or an LLM

| Check | Command | Time | Shows |
| --- | --- | --- | --- |
| Style and errors | `python -m ruff check .` | 1 s | |
| Unit tests | `python -m pytest -q` | 4 min | |
| Whole runs with simulated devices | `python molt-cli.py selftest` | 3 min | Undo files, refusals, restarts |
| The window, clicked through | `python -m molt.gui.app --ui-test ui.json` | 1 min | Every page with a simulated tablet |
| The window, layout | `python -m molt.gui.app --layout-check layout.json --quick`. Without `--quick` it measures 828 combinations | 1 min | Cut or covered text at sizes of 16:9, 16:10, 3:2, 5:4, 21:9, 32:9 and portrait screens |
| The Android app, pictures | `tools/android_pictures/run.sh` | 1.5 min | Compiles the app and draws its pages for phones, foldables, tablets and small windows. Needs no Android SDK |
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

Minutes of the build server are limited while the repository is private. Run the local checks first, and start an emulator run after a change of the connection, the engine on the phone, the synchronization or the extras.
