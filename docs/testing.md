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

## Short test of Circle to Search and the synchronization

Passed with version 2.0.1 on the OnePlus Pad Pro, 2027-01-01 (N20 in the [tracker](tracker.md)). Repeat it after a change of the extras or the synchronization. It needs the signed app of [releasing.md](releasing.md), step 5, and the PC, and takes about 10 minutes.

1. On the tablet, open Molt, then **Tweaks**, **Extras**. Turn on **Circle to Search** and wait 5 seconds.
2. Hold two fingers still on the screen for about a second, inside Molt. The search of Google opens over the page. Close it with the back gesture.
3. Do the same on the home screen and in another app, for example the browser.
4. Restart the tablet, unlock it, open Molt once and repeat point 3.
5. If it does not open, a message appears in every app, and the page **Extras** shows the same reason under the switch. "Google has not turned on Circle to Search for this model" means that Molt cannot change it. Take a screenshot of any other message.
6. Turn **Circle to Search** off if you do not want it. Molt writes the old assistant back.
7. Keep Molt open on the PC while the tablet is connected over Wi-Fi, then connect the cable. Within a minute Molt says "Synchronized with Molt on the tablet", or "Molt on the tablet has the same data" when nothing was new. **Help**, **Tools** shows the time.

## Full test on real devices

Done for version 2.0.1 on 2027-01-01 with the OnePlus Pad Pro (N8, N9 and N19 in the [tracker](tracker.md)). Repeat it for a version that changes the connection, the setup or the pages, and on each new device.

### Before you start

You need the Windows PC, the OnePlus Pad Pro or the vivo X100s Pro, a USB cable and Wi-Fi. Write down the number of each step that behaves in another way, for example "C4".

### Part A: Get the test build and install it

1. On the PC, open **Downloads** in File Explorer. Delete the ZIP files and folders named `molt-installer-unsigned` and `molt-android` of earlier builds.
2. In the browser, sign in to GitHub. Open each page below, click the newest run with a green tick, scroll down to **Artifacts** and click the file. If the file is older than 3 days, GitHub has deleted it. Press **Run workflow** then, choose the branch `dev`, press the green button and wait for the green tick.
   - Windows: `molt-installer-unsigned` on the page [Windows app](https://github.com/kapoyhimousername/molt/actions/workflows/build.yml)
   - Android: `molt-android` on the page [Android app](https://github.com/kapoyhimousername/molt/actions/workflows/android.yml)
3. In **Downloads**, right-click each ZIP file, choose **Extract all** and click **Extract**.
4. Close Molt. Open the folder `Downloads\molt-installer-unsigned` and double-click `Molt-2.0.1-win-x64-setup.exe`. If Windows shows "Windows protected your PC", click **More info**, then **Run anyway**. At the end, untick **Start Molt** and click **Finish**. Your devices and undo lines stay.
5. If an older Molt is on the device, open it, press **Undo**, then **Undo all**, and uninstall the app. The test build has another signature, and Android refuses it as an update.
6. Connect the device by cable and choose **File transfer** (传输文件) on the device. In File Explorer, copy `Molt-test.apk` from `Downloads\molt-android\signed-by-the-build-server` into the folder **Download** of the device.
7. On the device, open the file manager and tap `Molt-test.apk`. Allow the installation. If the ROM calls the app unknown, choose **Install anyway** (继续安装).

Do not use **Install** beside "Install Molt on the device" in this test. It can install the app of 2.0.0, which may still be in the program folder. That button is tested with the signed release.

### Part B: The first start on Windows, with an empty data folder

Your PC knows Molt already, so the introduction would not open by itself. These lines start Molt with a second, empty data folder and leave your own data alone.

1. Close Molt. Press the Windows key, type `PowerShell` and press Enter. Paste these lines and press Enter:

```powershell
$env:MOLT_HOME = "$env:LOCALAPPDATA\Molt-test"
$env:Path = ($env:Path -split ';' | Where-Object { $_ -notmatch 'platform-tools' }) -join ';'
$exe = "$env:LOCALAPPDATA\Programs\Molt\Molt.exe", "$env:ProgramFiles\Molt\Molt.exe" | Where-Object { Test-Path $_ } | Select-Object -First 1
& $exe
```

2. Check the splash screen: it stays for at least 3 seconds, and the window behind it is blurred.
3. Check the introduction: it lies on top of **Home** and says "Step 1 of 3". Press **Next**.
4. Step 2 says "Install ADB". Read Google's license, then press **Accept and install**. Molt shows the version of ADB, and no terminal opens. If the step says "ADB is ready", another ADB is on the PC. Write that down and go on.
5. Press **Next**, then **Start setup**. The page **Setup** opens. "Devices that work" is readable and hides no button.
6. Close Molt and the PowerShell window. Open Molt from the Start menu. The splash screen comes again, the introduction does not, and your own devices are back.

### Part C: Windows: Home, display and Apps

1. **Home** names the device and shows one button for the next step. The arrows point at the right entries of the menu. A press on a line opens that page.
2. Open every entry of the menu once. No text is cut or covered, and every button can be reached.
3. Make the window as small as possible, then press Win+Left for a half and Win+Left, Win+Up for a quarter. Open **Home**, **Setup**, **Apps** and **Help** each time.
4. If you have a second screen with another scaling, move the window there. The text stays sharp.
5. In the Windows settings, open **Accessibility**, **Text size**, set about 150 percent and press **Apply**, with Molt open. Repeat step 2, then set the old value again.
6. Press **Dark theme** or **Light theme** at the lower left. All text is easy to read in both.
7. Connect the device by cable, open **Device** and press **Check for bloat**. **Apps** starts with the heading of the first group. Type something into the search and clear it. The heading is visible again.
8. Turn on the switch of one app from **Ads and promotions** or **Lock-screen feeds**. Press **Review**, then **Apply**. The device restarts. Unlock it when Molt asks. The result lists the app as changed.
9. Try the camera, a call (on the phone), Wi-Fi and the keyboard. Then open **Undo** and press **Undo** beside the app. It is back and opens.

### Part D: Molt for Android (N9)

1. Unplug the cable, connect the device to Wi-Fi and open Molt. The splash screen stays for at least 3 seconds, and the introduction opens on top of **Home**. Step 2 says "ADB is already here".
2. Press **Next** twice, then **Start setup**. The page **Setup** shows the steps above "Devices that work", and **Start pairing** can be reached.
3. Turn on **Developer options** and **Wireless debugging** as the page says. Tick **Always allow on this network** (始终允许通过此网络进行调试).
4. Press **Start pairing**. Android shows six digits. Leave that window open, pull down the notifications, tap **Type the code** and enter them. Go back to Molt.
5. Press **Check the device**. The last step turns green, and the other pages open.
6. Find **About**: in the menu on the tablet, on **Home** or under **Help** on the phone. It shows version 2.0.1.
7. Press **Check for bloat**, open three rows and compare names and icons. Change one app as in C8, with **Review** and **Apply**. After the restart, connect to Wi-Fi and open Molt. It connects by itself within a minute and shows the result.
8. Undo that change under **Undo**.
9. In **Tweaks**, change one switch, then press the green arrow. The device changes, and changes back.
10. In **Tweaks**, **Extras**, turn on each extra once, use it, and turn it off.
11. In **Get apps**, press **Install** beside Fossify Calculator. The app is installed, and no browser opens.
12. In **Help**, **Tools**, run **Test this device**. It ends with "Every part worked" or names the parts that failed.
13. Turn the device, use split screen, and set the largest font size and display size in the Android settings. Open every page. Then set the old sizes again.
14. Switch between light and dark under **About**.
15. Open Molt on the PC, then connect the cable. Within a minute it says "Synchronized with Molt on the tablet" (or "phone"), or "Molt on the tablet has the same data" when nothing was new. A cable that joins a Wi-Fi connection shows the message again. **Help**, **Tools** shows the time of the last exchange.

### Part E: Wi-Fi from a PC (N8)

1. Put the PC and the device into the same Wi-Fi, and unplug the cable.
2. In Molt on the PC, click the state of the connection at the top left and choose **Use Wi-Fi**. On the device, open **Wireless debugging** and tap **Pair device with pairing code** (使用配对码配对设备). Type the address and the six digits into Molt and press **Pair**.
3. The device appears with the same name and the same undo list as with the cable. A second, empty entry for it is a fault.
4. Restart the device and unlock it. If Android turned **Wireless debugging** off, turn it on again.
5. Open **Use Wi-Fi** again and press **Find the paired device**. Molt connects without a new pairing.
6. Change one app over Wi-Fi with **Review** and **Apply**, then undo it.

### Part F: Optional: the keyboard, by cable (part of N9)

1. Install Gboard or SwiftKey on the device and open it once.
2. In Molt on the PC, open the row of the old keyboard in **Apps** and press **Replace the keyboard**. Press **Use** beside the new one.
3. Press the button that starts the test. The device restarts. Leave it locked until Molt says so, then type your password with the new keyboard. Try letters, digits and symbols.
4. Undo the change under **Undo** if you want to keep the old keyboard.

### Part G: Optional: Fedora on the ThinkBook

1. Download `molt-fedora` on the page of the Windows build in part A and unpack it into **Downloads**. Right-click an empty place in the folder with the `.rpm` file and choose **Open in Terminal**.
2. Run `sudo dnf install ./molt-android-2.0.1-1.noarch.rpm`, type your password and answer `y`.
3. Start **Molt** from the list of applications, and repeat C1 to C3 and C6.
4. Set the display to 125 or 150 percent. The text stays sharp.

### Part H: What to send

1. On the PC and on the device: **Help**, **Tools**, **Export for an AI**. That gives two ZIP files.
2. The numbers of the steps that failed, with one sentence each: what you did and what happened.
3. A screenshot of each display fault. Windows: Win+Shift+S. Android: Power and Volume down. Fedora: the Print key.
4. If Molt did not start on the PC: the file `adb.log` from `%LOCALAPPDATA%\Molt\logs`.

Turn **Developer options** off on the device when you are done, because some banking apps do not open while they are on. Leave the test app on the device until the release is ready. The release has another signature, so the test app has to be removed then, after **Undo all**.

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

Minutes of the build server can be limited (N14 in the tracker). Run the local checks first, and start an emulator run after a change of the connection, the engine on the phone, the synchronization or the extras.
