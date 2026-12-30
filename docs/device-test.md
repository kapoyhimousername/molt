# Device test

This program is for a ROM that nobody tested yet, see [devices.md](devices.md). To test a version of Molt, follow the manual, chapter "Test a version".

A small program for Windows 11 that shows what a ROM allows. It needs no installation and no Python. It reads the device, tries each kind of change on a few harmless apps, undoes every change, and saves one ZIP file on the Desktop.

## Get the program

1. Open the repository on GitHub and choose **Actions**.
2. Choose **Windows app** in the list on the left, then the newest run with a green tick.
3. Scroll down to **Artifacts** and click `molt-device-test`. The browser saves `molt-device-test.zip` in Downloads.
4. Right-click the ZIP, choose **Extract all**, then **Extract**.

## Run it

1. Close Molt if it is open.
2. Double-click `Molt-device-test.exe`. Windows can show "Windows protected your PC", because this build is not signed. Click **More info**, then **Run anyway**.
3. The program asks for ADB if this PC has none, and it shows each setup step for your brand.
4. Connect the device with the cable and unlock it.
5. Answer the questions with `y` or `n` and press Enter.

| Part | What happens | Time |
| --- | --- | --- |
| 1 | Reads the ROM, all installed apps, the settings, the keyboards, and whether the ROM accepts limits. Nothing changes | 2 minutes |
| 2 | Silences, limits, suspends, turns off and uninstalls one harmless app, and undoes each change at once. Only an app without data of yours is uninstalled, such as the lock screen magazine. Writes tweaks with the value that they already have | 3 minutes |
| 3 | Changes up to four harmless apps, restarts the device once, looks what stayed, and undoes everything | 5 minutes |

In part 3, leave the device locked until the program says "Unlock the device now". It checks first which keyboards run before the unlock.

## The result

`Molt device test ... .zip` on the Desktop holds these files:

| File | Content |
| --- | --- |
| `result.json` | The result of each step |
| `packages.csv` | All installed apps with name, version and state |
| `settings.json` | The keys of all settings. A value is only written when it is a number, true, false or one short word |
| `commands.json` | Answers of the ROM: displays, features, permissions of the shell, services |
| `adb.log` | Every command and its answer |

The serial number, accounts, phone numbers, network names and addresses are left out or replaced. Look into the files before you send them, because `packages.csv` shows which apps you use.

## If something goes wrong

- The cable came off or the program stopped: start the program again. It undoes the changes that are still open before it does anything else.
- An app is missing afterwards: open `%LOCALAPPDATA%\Molt\devices`, then the folder of the device, then `device_test\run`, and double-click `rollback.bat`.
