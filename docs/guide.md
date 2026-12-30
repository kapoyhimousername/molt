# Using Molt

This manual is part of both apps. Open it there with **Help**. The file `docs/guide.md` in the repository is the source, and `docs/guide.pdf` is a copy to print. [command-line.md](command-line.md) describes the same steps as commands.

## Both apps

### Which app to use

| | Molt for Windows and Fedora | Molt for Android |
| --- | --- | --- |
| Runs on | A PC with Windows 11, or with Fedora Workstation 44 or newer | The device itself, Android 11 or newer |
| Connection | Cable or Wi-Fi | Wireless debugging. The device needs a Wi-Fi network, no PC |
| Apps, tweaks, repair, undo | yes | yes |
| Replace the keyboard, with a test on the lock screen | yes | shows the keyboards. The test needs the PC, because the app cannot watch a restart of its own device |
| Extras: Circle to Search, gestures, rules, refresh rate per app, frame rate | no | yes |

The Android app is a normal APK. You can install it without a PC, or let Molt on the PC install it: **Help**, **Tools**, **Install Molt on the device**.

Both apps read what is on the device, so changes of one app show up in the other. The list of undo lines is separate: undo a change with the app that made it.

### Remove bloat

1. Open **Device** and press **Check for bloat**. Molt reads all apps and changes nothing.
2. Choose **Low**, **Medium** or **High**, or use the switch of each app. A press on a row shows what the app does, what stops without it, and other actions.
3. Press **Review**. The page lists each change and what the ROM is expected to refuse.
4. Press **Apply**. Molt saves the undo line of each change first, makes the change and reads it back.
5. The device restarts once. Unlock it when Molt asks. Molt checks every change, the crash log and the battery values, and shows the result.
6. Try the points under **Try these once**. If something does not work, press **Something broke** and undo the app.
7. Turn **Developer options** (开发者选项) off on the device. Some banking apps do not open while they are on. Leave them on if you use the Extras of the Android app.

| Level | Contains |
| --- | --- |
| Low | Lock-screen feeds, ad services and silent app stores |
| Medium | The same, and telemetry, test tools and leftovers |
| High | The same, and features that most people do not miss |

No level selects an app that you installed, an app with a warning sign, or an app that Molt does not know.

### What each action does

| Action | On the device | Undo |
| --- | --- | --- |
| Silence | Blocks the notifications of the app. It opens normally | Allows them again |
| Limit | Stops the work of the app in the background. It opens normally | Removes the limit |
| Suspend | The app stays but cannot be opened. Its icon is grey | Opens it again |
| Turn off | The app is off and hidden. Its data stays | Turns it on |
| Uninstall | Removes the app and its data for you. The install file stays on the system partition | Brings a system app back without its data |

When a ROM refuses an action, Molt uses the next weaker one and says so in the result.

### Apps that Molt does not know

They are at the end of the list and stay on. **Copy question** copies a short research prompt for an AI with web search. **Paste answer** reads the reply. The answer can describe an app or lock it. It cannot select an app, and it cannot unlock a protected one.

Protection rules change only with a new version of Molt. Send an export to the developer for that, see **Export for an AI**.

### Tweaks

Each switch shows the value of the device. The green arrow brings back the value from before the first change. **Several at once** sets a few tweaks together. A tweak with a warning asks before it changes anything. Tweaks that the ROM does not have are not shown.

**Apps by other developers** installs SolCube, otweak and OriginOS Toolkit from the pages of their developers. Molt compares the signature with the known one. For an app whose signature is not known yet, it shows the fingerprint and asks once.

### After a system update

Open **Repair**. It lists the apps that the update brought back, and the apps that are new. **Repair** makes the approved changes again.

### Undo a change

**Undo** lists every run with its changes. An app that you installed yourself and removed with Molt comes back only from its store.

### Use the same state on another device

1. Open **Help**, then **Tools**, and press **Save the approved state**.
2. Connect the other device, or open Molt on it, and finish its setup.
3. Press **Use a saved state** and choose the file. Molt shows a review of what fits before it changes anything.

### Export for an AI

The export is one ZIP file. An AI or a developer uses it to improve Molt: to describe unknown apps, to correct protection rules and to add new ROM versions.

1. Open **Help**, then **Tools**.
2. Choose whether the export names the apps that you installed yourself. They are private, and the research does not need them.
3. Press **Export for an AI** and choose where to save the file.
4. Give the ZIP to the AI together with the repository, and write: "Read START_HERE.md in this ZIP and follow it."

| Part | Content |
| --- | --- |
| `START_HERE.md` | What the file is, and what the AI should do with it |
| `export.json` | The version of Molt, its commit, and a hash of each data file, so that the AI can see what the source code knows already |
| `devices` | For each device: facts of the ROM, all apps, unknown apps, protected apps with the reason, settings, and every run with its result |
| `answers` | Each question about unknown apps with the answer that you pasted |
| `library.json` | The entries that this copy of Molt has in addition to the shipped ones |
| `adb.log` | The newest commands and answers |

Serial numbers, accounts, phone numbers, network names and free texts of the settings are left out. Look into the ZIP before you send it.

### When something goes wrong

| What you see | What to do |
| --- | --- |
| "Not connected" with a cable | Unlock the device. Swipe down, tap the USB notification and choose **File transfer** (传输文件). Try another cable or port |
| "Waiting for the device" during a run | Some ROMs cut the USB connection after a restart. Leave the device unlocked. Molt continues by itself for two and a half minutes. After that, plug the cable in again |
| The device asks "Allow USB debugging?" again | Tick **Always allow from this computer** (始终允许) and tap **Allow** (允许) |
| "The device refuses limits" | Turn on **Disable system optimization** (禁用系统优化) or **Disable permission monitoring** (禁止权限监控) in the Developer options, then open **Setup** and press **Test it now** or **Check the device** |
| The Android app does not connect | It needs a Wi-Fi network. Open **Setup** and press **Connect**. If that fails, turn **Wireless debugging** off and on |
| An app stopped working after a run | **Undo**, then the app that you removed last |
| Molt for Windows does not start | Open `%LOCALAPPDATA%\Molt\devices`, then the folder of the device, and double-click `ROLLBACK_ALL.bat` to undo without Molt. `%LOCALAPPDATA%\Molt\logs\adb.log` holds the last commands |
| Molt for Fedora does not start | Run `molt-window` in a terminal and read the last lines. `~/.local/share/molt` holds the same folders |

## Windows and Fedora

### Install on Windows

1. Double-click `Molt-...-setup.exe` and press **Install**.
2. If Windows shows "Windows protected your PC", click **More info**, then **Run anyway**. Molt has its own certificate, and Windows does not know it. The installer offers to trust it.
3. Molt opens. The loading screen checks the program files, ADB and the device, and opens **Setup** when something is missing.

For an update, install the new version over the old one. Your devices, undo lines and settings stay.

### Install on Fedora

1. Double-click `molt-android-....noarch.rpm`. GNOME Software opens. Press **Install** and type your password. In a terminal, `sudo dnf install ./molt-android-*.rpm` does the same.
2. Open **Molt** from the list of applications.
3. Fedora 42 and newer gives the user on the screen access to the USB port of adb. If the device stays "Not connected", unplug the cable and plug it in again after the login.

### Set up a device

Each device needs this once. **Setup** shows the steps for the brand of the device, with the English and the Chinese name of each menu. Every step says how to see that it worked. The other pages stay locked until the last step is green.

| Step | What Molt does | What you do |
| --- | --- | --- |
| Install ADB on this PC | Downloads the newest version from Google and compares its checksum | Read Google's license and press **Accept and install** |
| Open the hidden Developer options | Shows the path for your brand | Tap the version number seven times |
| Turn on USB debugging | Shows the path | Turn the switch on |
| Let the device accept limits (ColorOS) | Tests it in the last step | Turn on **Disable system optimization** (禁用系统优化) |
| Connect the cable | Sees the device by itself | Plug it in and choose **File transfer** (传输文件) |
| Allow this PC | Sees the answer by itself | Tap **Allow** (允许) |
| Check the device | Reads the model, looks for an app that manages the device, and tests limits | Press **Check the device** |
| Optional: use Wi-Fi in place of the cable | Pairs and finds the port by itself | Type the address and the six digits |

If the last step names an app that manages the device, see [managed-device.md](managed-device.md).

### Use adb in other programs

Molt uses its own copy of adb and does not need this. To type `adb` in a terminal, open **Help**, then **Tools**, and turn on **adb in every terminal**. Then open a new terminal and type `adb version`. The switch adds the folder of adb to the PATH of your user account on Windows, and a link in `~/.local/bin` on Fedora. Turning it off removes only that.

### Replace the keyboard of the ROM

1. Install Gboard or SwiftKey on the device and open it once.
2. Open the row of the old keyboard in **Apps** and press **Replace the keyboard**.
3. Press **Use** beside the new keyboard.
4. Press the button that starts the test. The device restarts. Leave it locked until Molt says so, then type your password with the new keyboard. Check letters, digits and symbols.
5. The switch of the old keyboard is free now.

A test is needed because a lock screen with a password can only be opened with a keyboard that starts before the first unlock.

### Install Molt on the device

1. Connect the device and finish its setup.
2. Open **Help**, then **Tools**, and press **Install Molt on the device**. A signed release contains the Android app. A test build asks for the file `Molt-android.apk`.
3. If the device asks whether to allow the installation, tap **Allow** (允许) or **Install** (安装).
4. Open Molt on the device and follow its page **Setup**.

### Keys

| Key | Action |
| --- | --- |
| F1 | Opens **Help** at the part for the page |
| F5 | Reads the device again |
| Ctrl+F | Searches in **Apps** |
| Ctrl+L | Opens and closes the log |
| Escape | Closes a sheet, or goes back from the review |

## Android app

### Install on the device

1. Copy `Molt-android.apk` to the device and open it with the file manager.
2. Allow the installation from this source when Android asks. Some ROMs scan the app first. Choose **Install anyway** (继续安装) when it is called unknown.

A build from the build server is signed with another key. Remove such a build before you install a release.

### Set up the Android app

1. Open Molt. It shows the page **Setup**.
2. Do the steps 1 and 2. Tick **Always allow on this network** (始终允许通过此网络进行调试), so that the device does not ask after each restart.
3. In step 3, press **Start pairing**. Android shows six digits on the page Wireless debugging. Pull down the notifications, tap **Type the code** on the notification of Molt, and enter them. The page of Android has to stay open until then.
4. Press **Check the device** in the last step.

The pairing is needed once. After that, Molt turns Wireless debugging on by itself when you open it in a known network.

### Changes and the restart

The pages work like those on the PC. The restart ends the app, so open Molt again afterwards. It continues with the check by itself.

### Extras

Open **Tweaks**, then **Extras**. Every extra is off at first. They run in the background, so Developer options and Wireless debugging stay on while one is used. After a restart of the device they need a Wi-Fi network once.

| Extra | What it does |
| --- | --- |
| Circle to Search | Opens when two fingers rest on the screen, or with a tile in the quick settings. The Google app becomes the assistant |
| Frame rate and temperature | A small field over every app. The frame rate needs Android 13 |
| Refresh rate per app | Sets 60 to 165 Hz while the app is open |
| Rules and gestures | When something happens, do something, for example "From 22:30 to 07:00, silent, then back" |
| Play together | The chosen apps do not pause the sound of others |

Turning an extra off writes the old values back.

## Test a version

### What to test

Do this once with each new version, on a device that you can use for half an hour. Write down the number of each point that behaves in another way.

| No. | Do this | Expected |
| --- | --- | --- |
| 1 | Start Molt | It opens within ten seconds and names the device |
| 2 | **Setup**, **Check the device** | The last step turns green. A refused step says why |
| 3 | **Check for bloat**, open three rows | Names and icons are correct, and no text is cut |
| 4 | Turn on the switch of one app from **Lock-screen feeds** or **Ads**, then **Review**, **Apply** | The result lists the app as changed after the restart |
| 5 | Unlock the device, use the camera, Wi-Fi, a call and the keyboard | Everything works |
| 6 | **Undo**, press **Undo** beside the app | The app is back and opens |
| 7 | **Tweaks**, change one switch, then press the green arrow | The device changes, and changes back |
| 8 | Turn the device, use split screen, and change the size of the window on the PC | Nothing is stretched, cut or on top of other text |
| 9 | Dark and light theme | All text is easy to read |
| 10 | **Help**, **Tools**, **Export for an AI** | A ZIP file is saved |

### More points for Windows

- Uninstall Molt in the Windows settings and install it again. The undo lines are still there.
- Move the window to a second screen with another scaling. The text stays sharp.
- Pull the cable while the list of apps is read. Molt says "Not connected", and works again after you plug it in.

### More points for Android

- Restart the device and open Molt. It connects by itself within a minute.
- Turn on each extra once, use it, and turn it off.
- On a foldable, open and close the device while Molt shows the list of apps. The selection stays.

### More points for Fedora

- Start Molt from the list of applications, and from a terminal with `molt-window`.
- Connect once with a cable and once with Wi-Fi.
- Turn on **adb in every terminal**, open a new terminal and type `adb version`.

### What to send

1. The export: **Help**, **Tools**, **Export for an AI**.
2. The numbers of the points that failed, with one sentence each: what you did, what you expected, what happened.
3. A screenshot of each display fault. Windows: Win+Shift+S. Fedora: the Print key. Android: Power and Volume down.
4. If Molt did not start at all: `adb.log` from `%LOCALAPPDATA%\Molt\logs` on Windows or `~/.local/share/molt/logs` on Fedora. For the Android app, connect the device to the PC and save the output of `adb logcat -d -b crash`.

Send these to the developer, or give them to an AI together with the repository.
