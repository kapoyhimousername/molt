# Decisions

Newest last. A decision changes only with new evidence, as a new entry that names the old one.

| No. | Date | Decision | Reason |
| --- | --- | --- | --- |
| 1 | 2026-12-30 | The name is Molt | Chosen by the owner. Shedding a skin fits, because phone makers call their ROMs skins |
| 2 | 2026-12-30 | License GPL-3.0-or-later. The repository is private until the first release | It allows code from UAD-ng and BloatGuard. Changed copies stay open |
| 3 | 2026-12-30 | vivo, OPPO and OnePlus first, Chinese ROMs before global ones. Xiaomi partly | The owner's devices, friends and family |
| 4 | 2026-12-30 | SolCube and otweak features are written new. The official apps can be installed | SolCube forbids copies. otweak has no license file |
| 5 | 2026-12-30 | The Android app follows the stable PC app | One engine is proven first |
| 6 | 2026-12-30 | `pm uninstall --user 0` stays for downloaded apps and for ROMs that accept it. System apps on Android 17 are disabled or limited | Android 17 refuses it for system apps in the `pm` command |
| 7 | 2026-12-30 | The planner prompt ships with Molt and is not downloaded | Upstream deleted a file and broke version 1.0.1. Unreviewed text also made runs unpredictable |
| 8 | 2026-12-30 | Program and user data are separate folders. User data is in `%LOCALAPPDATA%\Molt`, or `~/.local/share/molt` on Linux | An update cannot overwrite runs, undo files or rules |
| 9 | 2026-12-30 | A device is recognized by a hash of its serial number | Two devices of one model need separate states. The serial number is not stored |
| 10 | 2026-12-30 | Only an owner of user 0 stops Molt. The owner of the device can confirm an owner app that he installed. Known company apps cannot be confirmed | Work profile apps do not affect user 0. Company devices stay untouched |
| 11 | 2026-12-30 | ADB is downloaded from Google's index with its checksum, after the license was accepted. Preview versions are skipped | Google's terms do not allow bundling |
| 12 | 2026-12-30 | No migration from cndebloat | No device was changed with it |
| 13 | 2026-12-30 | Developer options are on only while Molt works. Features that need them permanently are off by default and say so | Banking apps such as GCash object to them |
| 14 | 2026-12-30 | No automated taps on the screen | Labels differ per ROM and language |
| 15 | 2026-12-30 | Molt plans by itself. The catalog, name patterns and UAD-ng give suggestions, and the user chooses. An LLM is optional and can only add catalog entries | Requirement of the owner. Results are the same on every run |
| 16 | 2026-12-30 | A downloaded app is never selected in advance | An uninstall deletes its data, and Android does not show who installed it |
| 17 | 2026-12-30 | One icon with a grey rim for both themes | The grey reaches 3:1 on dark and light. Two icon sets would need theme code. See `icons.md` |
| 18 | 2026-12-30 | Molt is signed with the Resolvent certificate | It names the publisher. PCs that trust Resolvent trust Molt |
| 19 | 2026-12-30 | An unknown app can be limited or turned off by the user. It is never suggested, never uninstalled, and only one unknown system app is turned off per run. Apps with a system identity, apps that always run, overlays and modules stay locked | Requirement of the owner. The devices are locked, so a device that does not start would need a factory reset. One change per run also shows the cause of a fault |
| 20 | 2026-12-30 | The answer of an LLM can describe an app, offer it, or lock it. It cannot select one, name a package that was not asked, or pass the protection rules | An LLM can be wrong, and a web page can feed it wrong text |
| 21 | 2026-12-30 | The research prompt leaves out apps that the user installed | The list of someone's apps is private. The user knows these apps |
| 22 | 2026-12-30 | Device pictures of the makers are not in the repository. Molt loads the picture of the connected model from the maker and keeps it on the PC. A drawing of the right shape is the fallback | The makers own the pictures, and the repository becomes public under GPL-3.0 |
| 23 | 2026-12-30 | Names of controls are bold, colored like the control, and a press on the name shows the control | Style guides of Microsoft and Google set control names in bold. The color links text and control |
| 24 | 2026-12-30 | A device needs a finished setup before Molt reads it for a plan or changes it. Undoing is never locked | Requirement of the owner. A locked undo would leave a user without help |
| 25 | 2026-12-30 | Wi-Fi is a full second way. The same device over cable and Wi-Fi counts once, and the cable is preferred. A device that hides its serial number is not accepted over Wi-Fi | The name of a wireless connection changes at every start, so it cannot stand for a device |
| 26 | 2026-12-30 | The log has the format of `adb logcat -v threadtime` and is masked before it is written | Lines can be searched on the web. Rule 8 stays true |
| 27 | 2026-12-30 | Switches show the state that was read from the device. A change that is in place is not planned again. A limit counts as "off" only when the device had refused to turn the app off | Requirement of the owner. New research can still suggest more for an app that the user had only limited |
| 28 | 2026-12-30 | Typeface Google Sans Flex, one family. The window takes its tint from the connected device | The owner found the first mockup recognizable as made by an LLM. Inter, monospaced labels and outlined cards were part of that look. The font has the SIL Open Font License, so Molt may ship it |
| 29 | 2026-12-30 | Three tiers replace the single protection list. Core apps stay locked. Careful apps are offered with a warning and never selected. Free apps can be part of a level. Name patterns count only for packages that the catalog does not describe, and never for apps that the user installed | The owner found the protection too strict. 185 of 474 apps on his tablet were locked, some only because of a word in the name. The tiers rest on the research of all 327 system apps |
| 30 | 2026-12-30 | A preinstalled keyboard can go after a replacement passed a test on the lock screen. This changes no rule for secure keyboards of vivo and Huawei | Without a keyboard that starts before the first unlock, a text password cannot be typed. See `research/keyboards.md` |
| 31 | 2026-12-30 | The repository stays private, also at release, and holds the device pictures. This replaces decisions 2 and 22 in these two points. Each release carries its source code | Decision of the owner. The GPL asks for the source for everyone who gets the program, not for a public repository |
| 32 | 2026-12-30 | The list of apps that a user installed never enters the repository. The fixture of the tablet holds system apps only | The list is private |
| 33 | 2026-12-30 | The Android app uses its own ADB client. libadb-android stays for the pairing | The client of the library waits without a limit when an answer arrives early, and reports a refused command when a command ends fast. Both happened on the emulators |
| 34 | 2026-12-30 | The extras of the Android app stay off until the user turns one on, and keep Wireless debugging on only then. Replaces nothing, follows decision 13 | They need a program that runs as the shell user |
| 35 | 2026-12-30 | The Android app is built on the build server only | The Android SDK needs the acceptance of a license, which is up to the owner |
| 36 | 2026-12-30 | A free replacement is shown for a preinstalled app that has one, and the page of F-Droid opens on the device. Molt does not install it | The choice of an app store is up to the user |
| 37 | 2026-12-30 | Glass lies only on what floats: bars, headers over a list, pills, messages, menus and sheets. Rows and text stay solid. A pane never lies on another one. "Solid" in About turns it off | Apple gives the same rule for its own material, and tests of others found text on glass hard to read. See window.md |
| 38 | 2026-12-30 | The manual has one source, `docs/guide.md`. Both apps show it, and the PDF is printed from it | Three copies would soon say three things. A test compares them |
| 39 | 2026-12-30 | The export leaves out the names of apps that the user installed, until the user turns them on. Values of settings are written only when they are numbers or one short word | They are private, and the research does not need them |
| 40 | 2026-12-30 | An imported answer never unlocks a protected app. Only a new version of Molt changes a rule, and the export carries the proof for it | An answer can be wrong, and a wrong unlock can stop a device from starting |
| 41 | 2026-12-30 | The pages of the Android app are drawn with Robolectric and AOSP classes, `tools/android_pictures` | It shows layout and glass in 90 seconds, costs no build minutes and needs no license of the Android SDK. Emulators stay for ADB, restarts and extras |
| 42 | 2026-12-30 | The first release goes out after the test on the OnePlus Pad Pro. vivo and Xiaomi follow | Only this device is at hand |
| 43 | 2026-12-30 | A build of `main` runs the Windows and the Android workflow once. Emulators run on request only | Minutes of the build server are limited |
| 44 | 2026-12-30 | The first release waits for the tests of the vivo X100s Pro, the OnePlus Pad Pro and, if possible, the Xiaomi 14. It contains what they show. Replaces 42 | Wish of the owner. The vivo device is at hand sooner than expected |
| 45 | 2026-12-30 | A lock needs a reason of its own: the device cannot start, unlock, show its screen, make calls or answer ADB without the app. Everything else is offered with a warning. The second research loosened 99 of 145 locks | The owner found the protection still too strict. He wants to decide himself |
| 46 | 2026-12-30 | The user can lift a lock that is only a guess, one app at a time. Then only **Limit** and **Turn off** are offered, with a warning. A checked lock stays. Narrows 19 and 40: an answer of an LLM still unlocks nothing | A guess must not stop the user, and only actions with an undo keep the risk small |
| 47 | 2026-12-30 | The parts for calls are not locked on a tablet without a mobile network | They have nothing to do there |
| 48 | 2026-12-30 | The export includes the apps that the user installed, and the switch stays. Entries about such apps may go into the catalog when they describe the app for everybody. Replaces 39 in the default and 32 for entries. The list of one person stays out of the repository | The owner wants a complete library |
| 49 | 2026-12-30 | An entry needs a source that was opened. Names and categories of common apps come from Google Play through the build server (`tools/look_up_apps.py`). Nothing is written from memory with a link that nobody read | A source that was not read is no source |
| 50 | 2026-12-30 | Device test, export and synchronization write one form. Every installation can import it, and keeps the data of each origin apart | One format to maintain, and no data is lost between Windows, Linux and Android |
| 51 | 2026-12-30 | The Android app gives its data to a PC only through a content provider with the permission DUMP. The PC starts the exchange | The ADB shell has this permission, and normal apps cannot get it. No server and no account is needed |
| 52 | 2026-12-30 | Molt downloads and installs apps of others by itself, from GitHub and F-Droid, and pins their certificates. Replaces 36 | The owner does not want a browser. The certificate shows that the file comes from the developer |
| 53 | 2026-12-30 | Windows, Android and Linux are equal parts of the first release. Fedora gets a package, other distributions a folder with `install.sh`. Replaces the second place of Fedora | Wish of the owner |
