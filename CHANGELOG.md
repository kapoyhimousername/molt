# Changelog

## 2.0.1

Published on 2027-01-01. The Android app, Wi-Fi from a PC, Windows 11 and Fedora 44 were tested with a OnePlus Pad Pro with ColorOS 17. The faults of that test are corrected below. Circle to Search depends on Google too, which turns it on per model.

### Added

- A splash screen for at least 3 seconds at each start of Molt for Windows, Linux and Android. It shows the checks of the start over the blurred window.
- An introduction at the first start: what Molt does, ADB, and the connection of the device. On a PC without ADB it shows the license and installs ADB inside, after one press.
- **Home**, the page that opens at every start: the next step with one button, and arrows with a short text for each entry of the menu.
- **About** in the Android app: in the menu of a tablet, and beside **Manual** and **Tools** on a phone. Before, only a small text at the end of the page **Device** led to it.
- **Setup** says which devices work: every brand, from Android 8 with Molt on a PC and from Android 11 with the Android app. The manual has the section "Which devices work".

### Changed

- All pages, sheets and messages of the three versions fit every window size, scaling and text size: texts wrap, rows grow, and buttons move below their text when there is no room beside it.
- In a very small window, Molt for Windows and Linux uses the largest text size that fits.
- The Android app shows the steps of **Setup** above the list of devices that work.

### Fixed

- **Apps** on Windows and Linux opened with its first rows under the header.
- **Circle to Search** on ColorOS, which leaves the voice service of the Google app turned off. Molt turns it on, also after a restart. When it does not open, the message names the cause, in every app and on the page **Extras**.
- A cable that joins a Wi-Fi connection counts as a new connection: Molt says so and synchronizes. After each new connection it says whether something was new.
- The synchronization asks again when the app gives no answer, runs after a change of apps too, and sends to an app that has no data yet. **Help**, **Tools** shows the last time.
- On devices with Android 12 and older, the apps for calls, messages and the web are locked while they do that job, also when the library does not know them.
- The Android app sees a gesture also when a finger lands on the column or the row of the finger before it.
- The keyboard test goes on when the tablet ends the USB connection once after the restart.
- A connection that adb lists but that gives no answer ends after 25 seconds with what to do, in place of up to 2 minutes. The other connection of the same device is used.
- The log and the export no longer hold the name of the account on the PC.

## 2.0.0

Published on 2026-12-31. The first release. The device test ran on a OnePlus Pad Pro with ColorOS 17, a vivo X100s Pro with OriginOS 7 and a Xiaomi 13 (global) with HyperOS 3, on Windows 11 and Fedora 44. The Android app is tested with emulators of Android 12 and 16.

### Added

- **Get apps**: 31 free apps from F-Droid, SolCube, otweak, OriginOS Toolkit and Shizuku. Molt downloads them itself, compares the certificate and installs them over ADB. The Android app also installs them without a connection, with one question of Android.
- **Test this device** in all apps, with the same result as the program `Molt-device-test.exe`. New parts: which system apps the ROM protects, two more ways to uninstall, and the USB state around the restart.
- **Import** takes over an export or a device test from Windows, Linux or Android.
- A PC and the Android app exchange what they learned when the device is connected. The switch is under Help, Tools.
- Molt knows what ColorOS 17, OriginOS 7 and HyperOS 3 refuse. It does not offer such an action, says why, and uses the strongest one that works. The result page names each app that was changed in another way.
- For the lock-screen poster of vivo and the page left of the home screen, which OriginOS 7 protects, Molt opens the switch of vivo on the phone.
- The picture of the Xiaomi 13 appears for its global and its Chinese version.
- The files for an assistant in `review_bundle` hold the results of the device tests, and the notes about Private DNS and blocking per app.
- The library grew from 340 to 1569 entries: vivo, iQOO, MediaTek, Xiaomi, Qualcomm, Google, OPPO and OnePlus apps, and 227 common apps with their names from Google Play. No system app of the three tested devices is unknown.
- Setup says where ADB comes from, and explains its installation on Linux.
- 99 of 145 locks became warnings after a second research. A lock that is only a guess can be lifted for one app with **Allow**.
- When the PC does not see the device after a restart, Molt starts the adb server again and then says what to do with the cable.
- A folder for Linux distributions without a package. Molt follows light and dark, animations and text size of GNOME and KDE, and shows progress in docks that support it.
- Help inside both apps: the whole manual with a search, opened at the chapter for the page, and tools. On the PC, controls show a short explanation under the pointer.
- **Export for an AI**: one ZIP file with what Molt learned about the devices, unknown apps, refusals and imported answers. Each part names the version of Molt, and private data is left out. `share` does the same on the command line.
- Molt for Windows and Linux can install Molt for Android. The Windows installer of a release contains the app.
- **adb in every terminal** adds adb to the PATH of the user account.
- Panes of glass in both apps: the bar, the header over the list, messages, menus and sheets show and bend the content below them. The Android app can use solid colors in place of them.
- The Android app has layouts for phones, foldables, tablets, split screen and free windows. In a wide window the details of an app stand beside the list. The page stays when the device turns or folds.
- The Android app can save and use an approved state, choose light or dark colors, and show the log of Android.

- The window (`Molt.exe`): device page, setup, apps, review, repair, undo, tweaks and log, as approved in the mockup. A loading screen shows what is checked. The window fits every Snap layout, scaling and text size.
- Names and icons come from the device itself through a small helper program that Molt starts over ADB and removes on request.
- SolCube, otweak and OriginOS Toolkit can be installed from Molt. The download comes from the page of the developer, and Molt compares its signature.
- A switch for Android 17 lets Molt uninstall system apps through the package service. It is off at first. It works on a OnePlus Pad Pro with ColorOS 17.
- An installer for Windows 11, a build for every change, and a script that signs a release.
- The approved state of a device can be saved to a file and used on another device.
- The Android app does the same without a PC, over Wireless debugging. The six digits of the pairing are typed into a notification.
- Extras in the Android app: Circle to Search, gestures and rules, refresh rate per app, frame rate and temperature, and apps that play sound together.
- A device test for the real devices: one program that reads, tries and undoes, and packs one result file.
- Three sets of tweaks, and colors and shapes for the lock screen clock of vivo.
- A package for Fedora.
- 47 settings of Android, OriginOS, HyperOS and One UI can be changed and undone one by one. Molt reads each value back.
- `src/molt/data/setup.json` holds the exact setup steps for each brand, with the English and the Chinese name of every menu.
- `plan` suggests changes with a built-in catalog, shows a review page and saves the choice. No LLM and no network is needed.
- `unknown` lists unknown apps, copies a short research prompt and reads the answer. `plan --limit` and `plan --turn-off` act on them within fixed locks.
- The catalog describes all 327 system apps of a OnePlus Pad Pro with ColorOS 17: name, purpose, what stops without it, and a tier.
- Every app can get another action: silence, limit, turn off or uninstall (`plan --action`). Apps that the user installed can be changed too.
- `keyboard` tests a replacement on the lock screen, so that the preinstalled keyboard can be turned off.
- A fourth level, `thorough`.
- `pair` and `connect` make every step work over Wi-Fi. After the restart Molt finds the new port of the same device.
- `snapshot` reads what is off, limited or silent already, by Molt or by someone else. The review lists it, and it is not planned again.
- `doctor` finishes the setup of a device and tests whether the ROM accepts limits. `snapshot`, `apply` and `reconcile` wait for it.
- `logs/adb.log` holds every adb command and its answer in the format of logcat. `-v` shows it live, and `logcat` shows the log of the device.
- Molt tells phones from tablets and names HyperOS and MIUI.
- `catalog --add-file` adds researched packages.
- The report lists the checks to do by hand.
- `owners` names the app that manages a device and says whether Molt can work there.
- `adb-setup` finds, downloads and checks Google's newest stable Platform-Tools.
- `restore --setting` undoes one setting.
- The dry run shows what the ROM is expected to refuse.
- `config/protect_user.json` holds the user's own protection rules.
- Each device has its own state, also when two devices have the same model.

### Changed

- The levels are called None, Low, Medium and High everywhere.
- Reading a device takes a few long commands in place of several hundred short ones.
- The program is called Molt. The command is `molt`, or `molt-cli.py` in a repository copy.
- User data is in `%LOCALAPPDATA%\Molt`, or `~/.local/share/molt` on Linux.
- The planner prompt ships with Molt. It merges two versions of an upstream prompt.
- The rollback files count failed lines and return an error code.
- The same device over cable and Wi-Fi counts once. The cable is preferred.
- The review page has a new look: light and dark theme, emphasized control names, sliding switches, and a section for unknown apps.

### Fixed

- When a device disconnects during a run, Molt waits for it and goes on. ColorOS 17 disconnects once after the unlock that follows a restart.
- After a refused change, Molt goes on with the strongest one that the ROM accepts: suspended with a limit, then limited.
- The restart at the end of a run was a hard one. Android writes some seconds later which apps are off, so the last changes of a run could be lost. Molt waits now and asks Android for a normal restart.
- 34 apps were locked without a reason, and name patterns locked apps that the user had installed.
- `com.oplus.appdetail` was part of the level "recommended". On ColorOS 17 app installation is reported to break without it. It is locked now.
- The switch for limits on ColorOS 16 and 17 has its current name.
- The name of a device no longer repeats the brand.
- Standby buckets that ColorOS lifts at a restart are set again.
- Packages that the newest upstream prompt keeps for safety are protected. Three lock-screen feeds are no longer blocked.
- The defects of cndebloat 1.0.1 that `docs/tracker.md` lists.

## 1.0.1 (cndebloat)

The prototype in `archive/cndebloat-1.0.1`.
