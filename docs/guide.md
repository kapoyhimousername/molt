# Using Molt

This manual covers the Windows app and the Android app. [command-line.md](command-line.md) describes the same steps as commands.

## Which app to use

| | Windows app | Android app |
| --- | --- | --- |
| Runs on | A PC with Windows 11, or Fedora | The device itself, Android 11 or newer |
| Connection | Cable or Wi-Fi | Wireless debugging. The device needs a Wi-Fi network, no PC |
| Apps, tweaks, repair, undo | yes | yes |
| Replace the keyboard, with a test on the lock screen | yes | shows the keyboards. The test needs the PC, because the app cannot watch a restart of its own device |
| Extras: Circle to Search, gestures, rules, refresh rate per app, frame rate | no | yes |

Both apps read what is on the device, so changes of one app show up in the other. The list of undo lines is separate: undo a change with the app that made it.

## Windows app

### Install

1. Open the repository on GitHub and choose **Releases**. Before the first release, choose **Actions**, then **Windows app**, then the newest run with a green tick, and scroll down to **Artifacts**.
2. Click `Molt-...-setup.exe` under the release, or `molt-installer-unsigned` under Artifacts. The browser saves it in Downloads. Unpack the ZIP of the Artifacts: right-click it, choose **Extract all**, then **Extract**.
3. Double-click the installer and press **Install**. A build from Artifacts is not signed. If Windows shows "Windows protected your PC", click **More info**, then **Run anyway**.
4. Molt opens. The loading screen checks the program files, ADB and the device, and opens the page **Setup** when something is missing.

### Set up a device

Each device needs this once. The page **Setup** shows the steps for the brand of the device, with the English and the Chinese name of each menu. Every step says how to see that it worked. The other pages stay locked until the last step is green.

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

### Remove bloat

1. Open **Device** and press **Check for bloat**. Molt reads all apps and changes nothing.
2. Choose **Low**, **Medium** or **High**, or use the switch of each app. A press on a row shows what the app does, what stops without it, and other actions. The names are Silence, Limit, Suspend, Turn off and Uninstall.
3. Press **Review**. The page lists each change and what the ROM is expected to refuse.
4. Press **Apply**. Molt writes the undo line of each change to the PC first, makes the change and reads it back.
5. The device restarts once. Unlock it when Molt asks. Molt checks every change, the crash log and the battery values, and shows the result.
6. Try the points under **Try these once**. If something does not work, press **Something broke** and undo the app.
7. Turn **Developer options** (开发者选项) off on the device. Some banking apps do not open while they are on.

| Level | Contains |
| --- | --- |
| Low | Lock-screen feeds, ad services and silent app stores |
| Medium | The same, and telemetry, test tools and leftovers |
| High | The same, and features that most people do not miss |

No level selects an app that you installed, an app with a warning sign, or an app that Molt does not know.

### Apps that Molt does not know

They are at the end of the list and stay on. **Copy question** copies a short research prompt for an AI with web search. **Paste answer** reads the reply. The answer can describe an app or lock it. It cannot select an app or pass the protection.

### Replace the keyboard of the ROM

1. Install Gboard or SwiftKey on the device and open it once.
2. Open the row of the old keyboard and press **Replace the keyboard**.
3. Press **Use** beside the new keyboard.
4. Press the button that starts the test. The device restarts. Leave it locked until Molt says so, then type your password with the new keyboard. Check letters, digits and symbols.
5. The switch of the old keyboard is free now.

A test is needed because a lock screen with a password can only be opened with a keyboard that starts before the first unlock.

### Tweaks

Each switch shows the value of the device. The green arrow brings back the value from before the first change. **Several at once** sets a few tweaks together. A tweak with a warning asks before it changes anything. Tweaks that the ROM does not have are not shown.

**Apps by other developers** installs SolCube, otweak and OriginOS Toolkit from the pages of their developers. Molt compares the signature with the known one. For an app whose signature is not known yet, it shows the fingerprint and asks once.

### After a system update

Open **Repair**. It lists the apps that the update brought back, and the apps that are new. **Repair** makes the approved changes again.

### Undo

**Undo** lists every run with its changes. An app that you installed yourself and removed with Molt comes back only from its store.

If Molt itself does not start, open `%LOCALAPPDATA%\Molt\devices`, then the folder of the device, and double-click `ROLLBACK_ALL.bat`.

### Use the same state on another device

Open **About Molt** and press **Save the approved state of this device**. Connect the other device and press **Use a saved state on this device**. Molt shows a review of what fits before it changes anything.

## Android app

### Install

1. On the device, open the page of the release, or on a PC open **Actions**, then **Android app**, then the newest run with a green tick, and download `molt-android`.
2. Copy `Molt-android.apk` to the device and open it with the file manager. From Actions, take `Molt-test.apk` in the folder `signed-by-the-build-server`. Allow the installation from this source when Android asks.
3. A build from Actions is signed with a key of the build server, and that key changes. Remove such a build before you install another one.

### Set up

1. Open Molt. It shows the page **Setup**.
2. Do the steps 1 and 2. Tick **Always allow on this network** (始终允许通过此网络进行调试), so that the device does not ask after each restart.
3. In step 3, press **Start pairing**. Android shows six digits on the page Wireless debugging. Pull down the notifications, tap **Type the code** on the notification of Molt, and enter them. The page of Android has to stay open until then.
4. Press **Check the device** in the last step.

The pairing is needed once. After that, Molt turns Wireless debugging on by itself when you open it in a known network.

### Changes

The pages work like those of the Windows app. The restart ends the app, so open Molt again afterwards. It continues with the check by itself.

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

## Sign and release

[signing.md](signing.md) and [releasing.md](releasing.md) are for the publisher.
