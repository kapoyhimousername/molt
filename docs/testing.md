# Testing

## For a person with a device

The steps, the expected results and what to send are in the manual, chapter **Test a version**. Both apps show it under **Help**. The source is [guide.md](guide.md).

| Platform | What to test with | What to send |
| --- | --- | --- |
| Windows 11 | The installer of the release, or `molt-installer-unsigned` from the build server | The export, the numbers of the failed points, screenshots |
| Android | `Molt-android.apk` of the release | The same. After a crash, also `adb logcat -d -b crash` |
| Fedora 44 or newer | `molt-android-....noarch.rpm` from the build server | The same. After a failed start, the output of `molt-window` in a terminal |

The older [device test](device-test.md) is a separate program for Windows. It asks a ROM what it allows. It is needed only for a ROM that [devices.md](devices.md) does not describe yet.

## For a developer or an LLM

| Check | Command | Time | Shows |
| --- | --- | --- | --- |
| Style and errors | `python -m ruff check .` | 1 s | |
| Unit tests | `python -m pytest -q` | 2 min | |
| Whole runs with simulated devices | `python molt-cli.py selftest` | 3 min | Undo files, refusals, restarts |
| The window, clicked through | `python -m molt.gui.app --ui-test ui.json` | 1 min | Every page with a simulated tablet |
| The window, layout | `python -m molt.gui.app --layout-check layout.json --quick` | 1 min | Cut or covered text at sizes of 16:9, 16:10, 3:2, 5:4, 21:9, 32:9 and portrait screens |
| The Android app, pictures | `tools/android_pictures/run.sh` | 1.5 min | Compiles the app and draws its pages for phones, foldables, tablets and small windows. Needs no Android SDK |
| The Android app, emulator | Actions, **Android app**, **Run workflow** | 45 min | Pairing, a run with a restart, undo, extras, release build |
| Windows installer, Fedora package | Actions, **Windows app**, **Run workflow** | 25 min | Installation, removal, signing scripts |

On Linux without a screen, put `xvfb-run -a -s "-screen 0 5200x2000x24"` before the window commands. `PYTHONPATH=src` is needed without an installation.

Minutes of the build server are limited. Run the local checks first, and start an emulator run only after a change of the connection, the engine on the phone or the extras.
