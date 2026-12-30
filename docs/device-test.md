# Device test

It shows what a ROM allows. Use it for a ROM that [devices.md](devices.md) does not describe yet, or after a large system update. To test a version of Molt, follow the manual, chapter "Test a version".

There are three ways, and all of them write the same file:

| Way | When |
| --- | --- |
| Molt, **Help**, **Tools**, **Test** | Molt is installed. Works on Windows, Linux and Android |
| `Molt-device-test.exe` | A PC with Windows and without Molt. One file, no installation |
| `molt test` | In a terminal |

The code is `src/molt/probe.py`. `packaging/device_test.py` and `device_test.spec` make the program of it.

## Get the program

1. Open <https://github.com/kapoyhimousername/molt/actions/workflows/build.yml?query=branch%3Amain>.
2. Click the newest run with a green tick.
3. Scroll down to **Artifacts** and click `molt-device-test`. The browser saves `molt-device-test.zip` in Downloads.
4. Right-click the ZIP, choose **Extract all**, then **Extract**.

On Fedora, install Molt (manual, "Install on Fedora") and use **Help**, **Tools**, **Test**. The `.exe` runs only on Windows.

## Run it

1. Close Molt if it is open.
2. Turn on **Disable system optimization** (禁用系统优化) or **Disable permission monitoring** (禁止权限监控) in the Developer options of the device, if they are there. Without it, ColorOS refuses to silence and to limit apps.
3. Double-click `Molt-device-test.exe`. Windows can show "Windows protected your PC", because this build is not signed. Click **More info**, then **Run anyway**.
4. The program asks for ADB if this PC has none, and it shows each setup step for your brand.
5. Connect the device with the cable and unlock it.
6. Answer the questions with `y` or `n` and press Enter.

| Part | What happens | Time |
| --- | --- | --- |
| 1 | Reads the ROM, all apps with their names, all settings, the keyboards, and whether the ROM accepts limits. Nothing changes | 3 minutes |
| 2 | Silences, limits, suspends, turns off and uninstalls one harmless app, and undoes each change at once. Tries two more ways to uninstall. Turns each system app without an icon that Molt would suggest off and on again. Writes tweaks with the value that they already have | 5 minutes |
| 3 | Changes up to four harmless apps, restarts the device once, looks what stayed, and undoes everything | 5 minutes |

In part 3, leave the device locked until the program says "Unlock the device now". It checks first which keyboards run before the unlock. If the program asks for the cable, unplug it, wait 3 seconds, and plug it in again.

## The result

`Molt device test ... .zip` on the Desktop is an export for one device and one test. The table in its `START_HERE.md` explains each file. `devices/<id>/tests/<time>.json` holds the test:

| Field | Content |
| --- | --- |
| `steps` | Each step with its time, and the reason when it failed |
| `actions` | Each kind of change: state before, after the change and after the undo |
| `ways` | The helper that asks the package service, and the switch for apps of a mobile operator |
| `refusals` | For each app that was turned off and on: whether the ROM allowed it |
| `settings_ways`, `tweaks` | Whether the ROM keeps new keys, and what it refuses |
| `restart` | Which changes survived, which keyboards run before the unlock, and the USB state before and after |
| `gaps` | How long the PC did not see the device, and what brought it back |
| `leftovers` | What an interrupted test had left, and its undo |
| `last_undo` | Only when a step ended between a change and its undo: the undo at the end of the test |

The serial number, accounts, phone numbers, network names and addresses are left out or replaced. The file names all installed apps, so it shows which apps you use.

Any Molt can import the file: **Help**, **Tools**, **Import**. The import also reads files of the first test program (schema `molt-device-test/1`).

## If something goes wrong

- The cable came off or the program stopped: start it again. It undoes the changes that are still open before it does anything else.
- An app is missing afterwards: open `%LOCALAPPDATA%\Molt\devices` (`~/.local/share/molt/devices` on Linux), then the folder of the device, then `device_test`, `run`, and double-click `rollback.bat`.
