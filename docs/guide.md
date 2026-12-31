# Using Molt

This manual is part of both apps. Open it there with **Help**. The file `docs/guide.md` in the repository is the source, and `docs/guide.pdf` is a copy to print. [command-line.md](command-line.md) describes the same steps as commands.

## Both apps

### Which app to use

| | Molt for Windows and Linux | Molt for Android |
| --- | --- | --- |
| Runs on | A PC with Windows 11, with Fedora Workstation 44 or newer, or with another current Linux | The device itself, Android 11 or newer |
| Connection | Cable or Wi-Fi | Wireless debugging. The device needs a Wi-Fi network, no PC |
| Apps, tweaks, repair, undo | yes | yes |
| Replace the keyboard, with a test on the lock screen | yes | shows the keyboards. The test needs the PC, because the app cannot watch a restart of its own device |
| Extras: Circle to Search, gestures, rules, refresh rate per app, frame rate | no | yes |

The Android app is a normal APK. You can install it without a PC, or let Molt on the PC install it: **Help**, **Tools**, **Install Molt on the device**.

Both apps read what is on the device, so changes of one app show up in the other. The list of undo lines is separate: undo a change with the app that made it.

When a device with Molt for Android is connected to a PC with Molt, by cable or over Wi-Fi, both sides exchange what they learned: descriptions of apps, device data, tests and answers of an AI. Nothing leaves the two devices. After each new connection, the PC says whether something was new. The app can answer only after the first unlock that follows a restart, so the PC asks again up to three times. The switch and the time of the last exchange are under **Help**, **Tools**.

### The first start

Molt opens with a splash screen for at least 3 seconds. It shows the checks of the start: the program files, ADB on a PC, and the device.

At the first start, an introduction with three steps opens on top of **Home**: what Molt does, ADB, and the connection of the device. On a PC without ADB, read the license of Google and press **Accept and install**. Molt then downloads ADB, checks it and sets it up. On Android there is nothing to install, because Android contains ADB. The introduction does not open by itself again. **Show the introduction** on **Home** of the PC and **Introduction** on Android bring it back.

**Home** opens at every start. It names the next useful step with one button. The arrows show what each entry of the menu does, and a press on a line opens that page. In a small window the same lines are a list. Entries with a lock, or in a pale color, open after **Setup**.

**About** shows the version and the choice of colors. On a PC it is at the lower left. On Android it is in the menu of a tablet, and on a phone beside **Manual** and **Tools** under **Help**, and on **Home**.

### Which devices work

Molt works with every Android phone or tablet that ADB sees. Molt on a PC needs a device with Android 8 or newer. The Android app needs Android 11 or newer. Connect one device at a time to the PC.

Molt does not change a device that a company or school manages.

The device tests ran on a OnePlus Pad Pro with ColorOS 17, a vivo X100s Pro with OriginOS 7 and a Xiaomi 13 global with HyperOS 3. Other devices work too. If their ROM refuses a change, Molt uses the strongest one that the ROM accepts.

| Level | Devices |
| --- | --- |
| Main target | vivo, iQOO, OPPO and OnePlus with OriginOS and ColorOS |
| Should work | the same brands with Funtouch OS, OxygenOS and the global ColorOS |
| Partial | Xiaomi, Redmi and POCO with HyperOS |
| Basic | other brands: name patterns, public ratings and the protection rules |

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
| Suspend | The app stays but cannot be opened, and it sends no notifications. Its icon is grey. Molt also stops its background work | Opens it again |
| Turn off | The app is off and hidden. Its data stays | Turns it on |
| Uninstall | Removes the app and its data for you. The install file stays on the system partition | Brings a system app back without its data |

ROMs refuse some actions. Molt does not offer an action that a test on this ROM showed to be refused, and the line **On this ROM** says why. If the device refuses an action anyway, Molt uses the strongest one that it accepts, and the result page lists it under **Done in another way**.

| ROM | What the device tests showed |
| --- | --- |
| ColorOS 17 | Turn off works for most system apps. Three refuse it and can only be suspended: the OPPO browser, `com.oplus.pay` and `com.oplus.gleanerservice`. Uninstalling needs the switch for Android 17 |
| OriginOS 7 | Turn off works for most system apps. vivo protects some, such as the lock-screen poster `com.vivo.magazine`. For this one, open its row and press **Open the switch**. It opens the switch of vivo on the phone |
| HyperOS 3 | The ROM refuses to turn system apps off. Molt suspends or uninstalls them. A limit is lifted in part at each restart |

### Apps that Molt does not know

They are at the end of the list and stay on. **Copy question** copies a short research prompt for an AI with web search. **Paste answer** reads the reply. The answer can describe an app or lock it. It cannot select an app, and it cannot unlock a protected one.

### Protected apps

At the end of the list are the apps that Molt does not change. There are two kinds.

| Kind | Meaning | What you can do |
| --- | --- | --- |
| Checked | Someone looked at this app. The device cannot start, unlock, show its screen, make calls or answer ADB without it | Nothing. It stays locked |
| Guessed | A rule or the name of the app looks like a part of the system. Nobody checked it on your device | Press **Allow** beside it |

After **Allow**, the app moves to the unknown apps with a warning. Molt offers only **Limit** and **Turn off** for it, and turns off one unknown system app in each run. Restart after the change, and test calls, camera and lock screen. If the device does not start afterwards and does not answer ADB, only a factory reset helps, and that deletes your data.

### Tweaks

Each switch shows the value of the device. The green arrow brings back the value from before the first change. **Several at once** sets a few tweaks together. A tweak with a warning asks before it changes anything. Tweaks that the ROM does not have are not shown.

### Get apps

The page lists apps that fit your device, and free apps without ads that replace preinstalled ones, for example a gallery, a browser or a keyboard.

1. Press **Install**. Molt loads the app from GitHub or F-Droid by itself, compares its signature with the known one, and installs it. No browser opens.
2. If the device asks whether to allow the installation, tap **Allow** (允许) or **Install** (安装).
3. **Update** loads the newest version over the old one. Your data in the app stays.

A preinstalled app that has a free replacement shows it in its row under **Apps**.

Origin Tweaks and OriginOS Toolkit need Shizuku. Install it on the same page and press **Start**. Shizuku ends with every restart of the device, so press **Start** again afterwards.

The page also works in the Android app without Wireless debugging. Android then asks you before each new app.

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
2. **Include the apps that I installed** is on, because they complete the library of Molt. Turn it off before you give the file to a stranger. The list shows which apps you use.
3. Press **Export for an AI** and choose where to save the file.
4. Give the ZIP to the AI together with the repository, and write: "Read START_HERE.md in this ZIP and follow it."

| Part | Content |
| --- | --- |
| `START_HERE.md` | What the file is, and what the AI should do with it |
| `export.json` | The version of Molt, its commit, and a hash of each data file, so that the AI can see what the source code knows already |
| `devices` | For each device: facts of the ROM, all apps, unknown apps, protected apps with the reason, settings, every run with its result, the approved state and the device tests |
| `imported` | The same parts from other PCs and devices whose files you imported |
| `answers` | Each question about unknown apps with the answer that you pasted |
| `library.json` | The entries that this copy of Molt has in addition to the shipped ones |
| `adb.log` | The newest commands and answers |

Serial numbers, accounts, phone numbers, network names and free texts of the settings are left out. Look into the ZIP before you send it.

### Import data

1. Open **Help**, then **Tools**, and press the button beside **Import**.
2. Choose an export or the file of a device test. It can come from Windows, Linux or Android.

Molt keeps the data of each PC and device apart, and newer data replaces older data of the same one. Descriptions of unknown apps go into your library when you have none for them. An import changes no device and selects no app.

### Test this device

The test shows what the ROM of a device allows. Use it for a device or a ROM version that Molt does not know well.

1. Connect the device and finish its **Setup**. Keep the screen on and charge the battery to at least 30%.
2. Open **Help**, then **Tools**, and press **Test**, then **Start the test**.
3. When Molt asks, unlock the device. In the Android app, press **Restart now**, unlock the device afterwards and open Molt again.
4. If the PC does not see the device after the restart, Molt says so after about two minutes. Unplug the cable, wait 3 seconds, plug it in again, and choose **File transfer** (传输文件). Look whether **USB debugging** (USB 调试) is still on in the Developer options.
5. Press **Save the result**. The file is called `Molt device test ... .zip`. The result is also part of the next export.

The test silences, limits, suspends, turns off and uninstalls one harmless app, and turns each system app without an icon off and on that Molt would suggest. It undoes every change right away. When the test is cut off, start it again. It first undoes what is still open.

### When something goes wrong

| What you see | What to do |
| --- | --- |
| "Not connected" with a cable | Unlock the device. Swipe down, tap the USB notification and choose **File transfer** (传输文件). Try another cable or port |
| "Waiting for the device" during a run | Some ROMs cut the USB connection after a restart. Leave the device unlocked. Molt continues by itself for five minutes. If it says so, unplug the cable, wait 3 seconds, and plug it in again |
| After a restart the PC does not see the device, and USB debugging is off | ColorOS can turn it off until the cable is plugged in again. Unplug the cable, plug it in, and choose **File transfer** (传输文件). If the Developer options list **Default USB configuration** (默认 USB 配置), choose **File transfer** there |
| The device asks "Allow USB debugging?" again | Tick **Always allow from this computer** (始终允许) and tap **Allow** (允许) |
| "The device refuses limits" | Turn on **Disable system optimization** (禁用系统优化) or **Disable permission monitoring** (禁止权限监控) in the Developer options, then open **Setup** and press **Test it now** or **Check the device** |
| The Android app does not connect | It needs a Wi-Fi network. Open **Setup** and press **Connect**. If that fails, turn **Wireless debugging** off and on |
| An app stopped working after a run | **Undo**, then the app that you removed last |
| Molt for Windows does not start | Open `%LOCALAPPDATA%\Molt\devices`, then the folder of the device, and double-click `ROLLBACK_ALL.bat` to undo without Molt. `%LOCALAPPDATA%\Molt\logs\adb.log` holds the last commands |
| Molt for Linux does not start | Run `molt-window` in a terminal and read the last lines. `~/.local/share/molt` holds the same folders |

## Windows and Linux

### Install on Windows

1. Double-click `Molt-...-setup.exe` and press **Install**.
2. If Windows shows "Windows protected your PC", click **More info**, then **Run anyway**. Molt has its own certificate, and Windows does not know it. The installer offers to trust it.
3. Molt opens. The splash screen checks the program files, ADB and the device. At the first start, the introduction opens and leads to **Setup**.

For an update, install the new version over the old one. Your devices, undo lines and settings stay.

### Install on Fedora

The same package works on Fedora 44 and newer.

1. Open a terminal in the folder with the file: right-click an empty place in the folder and choose **Open in Terminal**.
2. Run `sudo dnf install ./molt-android-*.rpm`, type your password, and answer `y`. Fedora says that it skipped the OpenPGP check, because the package has no signature. Use the terminal, because Fedora 45 can refuse such a package on a double-click.
3. Open **Molt** from the list of applications.
4. Fedora 42 and newer gives the user on the screen access to the USB port of adb. If the device stays "Not connected", unplug the cable and plug it in again after the login.

### Install on another Linux

1. Unpack `Molt-...-linux-x86_64.tar.gz` where the program should stay, for example in your home folder.
2. Open a terminal in the folder `Molt` and run `./install.sh`. It adds Molt to the menu of your user, without root.
3. If Molt does not see the device on the cable, the USB rules for adb are missing. On Ubuntu and Debian, run `sudo apt install android-sdk-platform-tools-common`, then plug the cable in again.

`./install.sh --remove` takes Molt out of the menu. Your data in `~/.local/share/molt` stays.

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
2. Open **Help**, then **Tools**, and press **Install Molt on the device**. A signed release for Windows contains the Android app. On Linux, Molt takes `Molt-android.apk` from your folder Downloads. Without the file, it asks for it.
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
| Circle to Search | Opens when two fingers rest on the screen, or with a tile in the quick settings. The Google app becomes the assistant and its voice service. Google has not turned it on for every model. When it does not open, Molt says why |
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
| 1 | Start Molt | The splash screen stays for at least 3 seconds. **Home** opens within ten seconds and names the device. The first start shows the introduction on top |
| 2 | **Setup**, **Check the device** | The last step turns green. A refused step says why |
| 3 | **Check for bloat**, open three rows | Names and icons are correct, and no text is cut |
| 4 | Turn on the switch of one app from **Lock-screen feeds** or **Ads**, then **Review**, **Apply** | The result lists the app as changed after the restart |
| 5 | Unlock the device, use the camera, Wi-Fi, a call and the keyboard | Everything works |
| 6 | **Undo**, press **Undo** beside the app | The app is back and opens |
| 7 | **Tweaks**, change one switch, then press the green arrow | The device changes, and changes back |
| 8 | Turn the device, use split screen, and change the size of the window on the PC | Nothing is stretched, cut or on top of other text |
| 9 | Dark and light theme | All text is easy to read |
| 10 | **Help**, **Tools**, **Export for an AI** | A ZIP file is saved |
| 11 | **Get apps**, **Install** beside Fossify Calculator | The app is on the device, and no browser opened |
| 12 | **Help**, **Tools**, **Test** | The test ends with "Every part worked", or names the parts that failed |

### More points for Windows

- Connect a device that has Molt for Android. Molt says "Synchronized with Molt on the tablet" when one side had something new, and "Molt on the tablet has the same data" when not. A cable that joins a Wi-Fi connection shows the message again.
- Uninstall Molt in the Windows settings and install it again. The undo lines are still there.
- Move the window to a second screen with another scaling. The text stays sharp.
- Pull the cable while the list of apps is read. Molt says "Not connected", and works again after you plug it in.

### More points for Android

- Restart the device and open Molt. It connects by itself within a minute.
- Turn on each extra once, use it, and turn it off.
- On a foldable, open and close the device while Molt shows the list of apps. The selection stays.

### More points for Linux

- Start Molt from the list of applications, and from a terminal with `molt-window`.
- Connect once with a cable and once with Wi-Fi.
- Turn on **adb in every terminal**, open a new terminal and type `adb version`.
- Switch GNOME between light and dark, and turn off **Animation effects** in the accessibility settings. Molt follows both.
- Set the display to 125 or 150 percent. The text stays sharp.

### What to send

1. The export: **Help**, **Tools**, **Export for an AI**.
2. The numbers of the points that failed, with one sentence each: what you did, what you expected, what happened.
3. A screenshot of each display fault. Windows: Win+Shift+S. Fedora: the Print key. Android: Power and Volume down.
4. If Molt did not start at all: `adb.log` from `%LOCALAPPDATA%\Molt\logs` on Windows or `~/.local/share/molt/logs` on Linux. For the Android app, connect the device to the PC and save the output of `adb logcat -d -b crash`.

Send these to the developer, or give them to an AI together with the repository.
