# File map

Every folder and every file of the repository, with its purpose. A file that looks unused is explained here, for example when a program loads it by a pattern or when it is used once a year.

`tests/test_files.py` compares this page with the repository. It fails when a file or folder has no row, and when a row names something that is gone. So a new file needs its row in the same commit, and a file without a purpose has no place here.

| Kind | Meaning |
| --- | --- |
| Source | Written by hand. Change it here |
| Made | Written by a tool of this repository. Change the source and run the tool that the row names |
| Copy | An unchanged copy of something else. Never edit it |

Start with [AGENTS.md](../AGENTS.md). [architecture.md](architecture.md) shows how the parts work together.

## `/`

The start of the repository.

| File | Purpose |
| --- | --- |
| `README.md` | First page on GitHub: what Molt is, how to get it, and the list of documents |
| `AGENTS.md` | Rules, reading order and checks for every contributor, human or LLM |
| `CLAUDE.md`, `GEMINI.md` | One line each that sends these programs to `AGENTS.md`. The programs look for these exact names |
| `CHANGELOG.md` | Changes that a user can notice, per version. The release text comes from it |
| `LICENSE` | GPL-3.0. The installer shows it, and every package contains it |
| `THIRD_PARTY_NOTICES.md` | Material of others with source and license. It ships with every package |
| `pyproject.toml` | Python package `molt-android`: dependencies, the commands `molt` and `molt-window`, and the settings of ruff and pytest |
| `molt-cli.py` | Starts the command line from a repository copy without an installation |
| `molt.spec` | PyInstaller builds the program folder with `Molt.exe` and `molt-cli.exe`, and the same folder on Linux |
| `.gitignore` | Keeps workspaces of real devices, certificates and build results out of the repository |
| `.gitattributes` | Line endings per file type. The archive and the upstream copies stay byte-exact |

## `.github/`

| File | Purpose |
| --- | --- |
| `copilot-instructions.md` | One line that sends GitHub Copilot to `AGENTS.md`. Copilot looks for this exact path |

## `.github/workflows/`

What the build server does. [testing.md](testing.md) lists when each workflow runs.

| File | Purpose |
| --- | --- |
| `tests.yml` | **Tests**: ruff, unit tests and self-test on Windows, Ubuntu and Fedora, and the signing scripts, for `dev` and `main` |
| `build.yml` | **Windows app**: program folder, unsigned installer, device test, Fedora package on two releases, folder for other Linux distributions, and a click-through of each |
| `android.yml` | **Android app**: unit tests, debug and release APK. By hand also the emulators with Android 12 and 16 |
| `data.yml` | **Refresh data**: builds the helper with Google's SDK and reads certificates and store pages. By hand, before a release |

## `android/`

The Android app. Only the build server builds it, because Google's SDK needs an accepted license.

| File | Purpose |
| --- | --- |
| `settings.gradle.kts` | Gradle: name of the project and the places for libraries |
| `build.gradle.kts` | Gradle: versions of the Android, Compose and Chaquopy plugins |
| `gradle.properties` | Gradle: memory and AndroidX |
| `.gitignore` | Build results and keystores of this folder |

## `android/app/`

| File | Purpose |
| --- | --- |
| `build.gradle.kts` | The app: Android versions, libraries, and which files of `src/molt` go into it as Python |
| `proguard.pro` | Classes that the release build must not rename, because Python and `app_process` call them by name |

## `android/app/src/main/`

| File | Purpose |
| --- | --- |
| `AndroidManifest.xml` | Permissions, the one screen, the services, the tile, and the provider for the exchange with a PC |

## `android/app/src/main/python/`

| File | Purpose |
| --- | --- |
| `molt_phone.py` | The engine of the PC with what differs on the device: transport, no ADB download, restart that ends the app |

## `android/app/src/main/kotlin/com/vinceretutal/molt/`

| File | Purpose |
| --- | --- |
| `App.kt` | The process of the app. It holds the engine, the state and the extras |
| `MainActivity.kt` | The one screen. It stays alive when the device turns or folds |
| `Store.kt` | State of all pages, and the calls to the engine |
| `Adb.kt` | Client for the ADB service of the own device over the encrypted connection |
| `Der.kt` | The self-signed certificate for that connection |
| `Shell.kt` | Key of Molt, search for the port of Wireless debugging, commands |
| `PairingService.kt` | The notification that takes the six digits |
| `SyncProvider.kt` | Gives a connected PC what the app learned, and takes what the PC learned |
| `Installer.kt` | Installs an APK with Android's own installer when ADB is not connected |
| `Extras.kt` | Rules, refresh rate per app, frame rate, play together, tile, and the start after a restart |
| `Helper.kt` | The part of the extras that runs as the shell user |
| `Touch.kt` | Recognizes a hold, a swipe and a drawn shape in the raw events of the touch screen |

## `android/app/src/main/kotlin/com/vinceretutal/molt/ui/`

The pages, drawn with Compose. [window.md](window.md) has the rules for the look.

| File | Purpose |
| --- | --- |
| `Window.kt` | Navigation, the four window forms, the pages Device and Log, and what floats over the pages |
| `Pages.kt` | Setup, Apps, Review, Repair, Undo and Tweaks, and their sheets |
| `GetPage.kt` | **Get apps**, and the sheet of the device test |
| `ExtrasPage.kt` | **Extras** |
| `HelpPage.kt` | **Help** with the manual and the tools, and **About** |
| `HomePage.kt` | **Home** with the arrows to the menu, and the introduction |
| `Kit.kt` | Buttons, switches, texts and rows |
| `Look.kt` | Colors for light and dark, mixed with the color of the device |
| `Glass.kt` | The light on a control that follows the finger |
| `Pane.kt` | A floating pane of glass |

## `android/app/src/main/res/drawable-nodpi/`

| File | Purpose |
| --- | --- |
| `icon_front.png` | Made by `tools/make_android_icons.py`: the phone logo of the launcher icon |

## `android/app/src/main/res/drawable/`

| File | Purpose |
| --- | --- |
| `icon_circle.xml` | Icon of the tile **Circle to Search** in the quick settings |
| `icon_line.xml` | One-color logo for notifications, the tile and themed icons |

## `android/app/src/main/res/font/`

| File | Purpose |
| --- | --- |
| `flex.ttf`, `code.ttf` | Copies of `GoogleSansFlex.ttf` and `GoogleSansCode.ttf` from `src/molt/gui/fonts`. Android allows only small letters in these names |

## `android/app/src/main/res/mipmap-anydpi/`

| File | Purpose |
| --- | --- |
| `molt.xml` | The launcher icon: background, logo and one-color form |

## `android/app/src/main/res/values/`

| File | Purpose |
| --- | --- |
| `icon.xml` | Background color of the launcher icon |
| `look.xml` | Theme and background color of the window until the first page is drawn, light |

## `android/app/src/main/res/values-night/`

| File | Purpose |
| --- | --- |
| `look.xml` | The same for the dark theme |

## `android/app/src/main/res/xml/`

| File | Purpose |
| --- | --- |
| `no_backup.xml` | Excludes all data of Molt from cloud backup and device transfer, because the ADB key belongs to one device |

## `android/app/src/test/kotlin/com/vinceretutal/molt/`

Unit tests that run on the build server before the APK is built.

| File | Purpose |
| --- | --- |
| `AdbTest.kt` | The ADB client against a small ADB service that answers at once |
| `ClockTest.kt` | Times and days of the rules |
| `CircleTest.kt` | The reason that the user reads when Circle to Search does not open |
| `TouchTest.kt` | Holds, swipes and shapes with one to three fingers |

## `archive/`

The prototype that Molt grew out of. Nothing builds or runs from here. It stays as proof of where the rules came from.

| File | Purpose |
| --- | --- |
| `README.md` | Explains the folder |
| `cndebloat-1.0.1.sha256` | Checksum of each archived file. A test compares them |

## `archive/cndebloat-1.0.1/`

Copy, byte for byte.

| File | Purpose |
| --- | --- |
| `README_FIRST.txt` | Overview of the prototype |
| `CN_ROM_DEBLOAT_MANUAL.md`, `CN_ROM_DEBLOAT_MANUAL.pdf` | Main manual |
| `CN_ROM_DEBLOAT_MANUAL_SECONDARY.md`, `CN_ROM_DEBLOAT_MANUAL_SECONDARY.pdf` | Second manual: network profile B, the desktop program, and the change between profiles |
| `Doctor.bat`, `SelfTest.bat`, `Reconcile_Check.bat` | Shortcuts for three commands |

## `archive/cndebloat-1.0.1/claude_project/`

| File | Purpose |
| --- | --- |
| `PROJECT_INSTRUCTIONS.md` | Instructions of the assistant that planned each run |
| `KB_01_CN_ROM_PACKAGES_AND_SAFETY.md` | Origin of `KNOWLEDGE_PACKAGES.md` |
| `KB_02_NETWORK_AND_TOOLS_POLICY.md` | Origin of `KNOWLEDGE_NETWORK.md` |
| `KB_03_WORKFLOW_PLAN_AND_STATE.md` | Origin of `WORKFLOW.md` |

## `archive/cndebloat-1.0.1/claude_project/prompts/`

Texts that the user pasted into a chat. W stands for the browser, and D for a desktop program that ran the commands itself.

| File | Purpose |
| --- | --- |
| `D1_FIRST_RUN_PROFILE_A.txt`, `D1_FIRST_RUN_PROFILE_B.txt`, `W1_FIRST_RUN_PROFILE_A.txt`, `W1_FIRST_RUN_PROFILE_B.txt` | First run, without and with the network layer |
| `D2_RERUN_PROFILE_A.txt`, `D2_RERUN_PROFILE_B.txt`, `W2_RERUN_PROFILE_A.txt`, `W2_RERUN_PROFILE_B.txt` | Later runs |
| `D3_AFTER_THE_RUN.txt`, `W3_AFTER_THE_RUN.txt` | Questions after a run |

## `archive/cndebloat-1.0.1/config/`

| File | Purpose |
| --- | --- |
| `protect_rules.json` | Protection rules of the prototype |

## `archive/cndebloat-1.0.1/tool/`

| File | Purpose |
| --- | --- |
| `cndebloat.py` | The program |
| `mock_adb.py` | Its simulated device |
| `selftest.py` | Its test |

## `assets/brand/`

| File | Purpose |
| --- | --- |
| `icon-preview.png` | Made by `tools/make_icons.py`: every icon size on light and dark, to check by eye |

## `assets/brand/source/`

The four logos of the owner. Every other icon is made from them, see [icons.md](icons.md).

| File | Purpose |
| --- | --- |
| `Molt_square_simple.png`, `Molt_square_detailed.png` | Square logo for small and large sizes |
| `Molt_simple.png`, `Molt_detailed.png` | Phone-shaped logo for small and large sizes |

## `assets/icons/`

Made by `tools/make_icons.py`.

| File | Purpose |
| --- | --- |
| `Molt.ico` | Icon of `Molt.exe`, the installer and the shortcuts, with 14 sizes |
| `Molt-phone.ico` | Icon of `Molt-device-test.exe`, with the same sizes |

## `assets/icons/png/`

Made by `tools/make_icons.py`: the square and the phone-shaped logo as single PNG files in 16 sizes each. Three of them are read by something in the repository. The owner keeps the others for viewing one size and for use outside of Molt, because an `.ico` file does not open everywhere. No program loads them.

| File | Purpose |
| --- | --- |
| `square-256.png` | Picture at the top of the README |
| `square-1024.png` | Source of the small pictures of the installer |
| `phone-1024.png` | Source of the launcher icon for Android |
| `square-16.png`, `square-20.png`, `square-24.png`, `square-30.png`, `square-32.png`, `square-36.png`, `square-40.png`, `square-48.png` | Square logo, simple version. The same pictures as in `Molt.ico` |
| `square-60.png`, `square-64.png`, `square-72.png`, `square-80.png`, `square-96.png` | Square logo, detailed version. The same pictures as in `Molt.ico` |
| `square-512.png` | Square logo for places that need a larger picture than `Molt.ico` holds |
| `phone-16.png`, `phone-20.png`, `phone-24.png`, `phone-30.png`, `phone-32.png`, `phone-36.png`, `phone-40.png`, `phone-48.png` | Phone-shaped logo, simple version. The same pictures as in `Molt-phone.ico` |
| `phone-60.png`, `phone-64.png`, `phone-72.png`, `phone-80.png`, `phone-96.png`, `phone-256.png` | Phone-shaped logo, detailed version. The same pictures as in `Molt-phone.ico` |
| `phone-512.png` | Phone-shaped logo for places that need a larger picture than `Molt-phone.ico` holds |

## `assets/installer/`

Made by `tools/make_installer_images.py`. Inno Setup takes the size that fits the scaling of the screen, from 100 to 275%.

| File | Purpose |
| --- | --- |
| `wizard-202x386.png`, `wizard-269x515.png`, `wizard-336x643.png`, `wizard-403x772.png`, `wizard-430x824.png`, `wizard-498x953.png`, `wizard-534x1022.png` | Picture at the side of the first and the last page |
| `wizard-small-58.png`, `wizard-small-77.png`, `wizard-small-97.png`, `wizard-small-116.png`, `wizard-small-124.png`, `wizard-small-143.png`, `wizard-small-159.png` | Picture in the corner of the other pages |

## `design/mockup/`

The mockup that the owner approved on 2026-12-30. The app replaced it. It stays as the reference for the approved look, and [window.md](window.md) says that the app counts where they differ.

| File | Purpose |
| --- | --- |
| `markup.html`, `style.css`, `logic.js` | The three parts of the page |
| `assets.json` | Which picture belongs to which id in the page |
| `build.py` | Joins the parts into one page |
| `Main.dc.html` | Made by `build.py`: the joined page |
| `preview.py` | Makes a picture of the mockup at any size |

## `docs/`

| File | Purpose |
| --- | --- |
| `files.md` | This page |
| `guide.md` | The manual for users. Both apps show it |
| `guide.pdf` | Made by `tools/make_manual.py`: the manual to print |
| `command-line.md` | The same steps as commands |
| `managed-device.md` | What to do when an app owns the device |
| `tracker.md` | Requirements, open work, history |
| `continue.md` | Start for a person or an LLM that takes over, and what the owner wants |
| `decisions.md` | What is settled, with the reason |
| `fixes.md` | Faults that happened, and the code that prevents them |
| `architecture.md` | Modules, a run, files on the disk |
| `window.md` | Pages, look, glass and window forms |
| `features.md` | Features that came from other projects, and their state |
| `devices.md` | What real devices answered |
| `device-test.md` | The device test: three ways to run it, and its file |
| `device-pictures.md` | Origin and rules of the device pictures |
| `improving-the-catalog.md` | Research for unknown apps, and work with an export |
| `testing.md` | All checks with their time |
| `releasing.md` | Build, sign, try and publish |
| `signing.md` | Certificate and Inno Setup, once per PC |
| `icons.md` | Logos, sizes and contrast |
| `claude-project.md` | Optional: texts for a Claude Project |

## `docs/research/`

| File | Purpose |
| --- | --- |
| `brief.md` | The instructions behind the research of the tablet's system apps. `tools/merge_research.py` expects answers in this form |
| `extras-2.1.md` | What is known for the extras and the games of version 2.1.0, with sources, plans and test steps (N11, N23 to N38) |
| `keyboards.md` | Why and when a preinstalled keyboard can be turned off. Base of `keyboards.json` |
| `persistence.md` | Whether the changes of Molt survive without Molt, and what Molt can do more on vivo. Research for 2.1.0 |

## `helper/`

A small program that Molt copies to the device. It reads names and icons and offers two more ways to uninstall. The jar of it is in `src/molt/data/helper`.

| File | Purpose |
| --- | --- |
| `build.py` | Builds and tests the jar. The workflow **Refresh data** runs it |
| `LICENSE-android-17-uninstall` | License of the project behind `Remover.java`. The jar contains it |

## `helper/src/molt/helper/`

| File | Purpose |
| --- | --- |
| `Main.java` | Commands of the helper |
| `Apps.java` | Reads the package service for user 0 |
| `Look.java` | Name and icon of an app |
| `Remover.java` | Uninstalls and restores one system app |
| `Env.java` | Gives the process what Android normally sets up for an app |
| `Hidden.java` | Calls methods that the SDK does not show |
| `Json.java` | One JSON object as one line of ASCII |

## `helper/stubs/android/content/pm/`

| File | Purpose |
| --- | --- |
| `IPackageDeleteObserver2.java` | Stand-in for a hidden class of Android, only for the compiler. It is not part of the jar |

## `helper/test/molt/helper/`

| File | Purpose |
| --- | --- |
| `HelperTest.java` | Tests of the parts that need no Android |

## `installer/`

| File | Purpose |
| --- | --- |
| `molt.iss` | Inno Setup builds `Molt-<version>-win-x64-setup.exe`: files, shortcuts, trust of the certificate, removal |

## `packaging/`

| File | Purpose |
| --- | --- |
| `window.py` | Start of `Molt.exe` |
| `command.py` | Start of `molt-cli.exe` |
| `device_test.py` | Start of `Molt-device-test.exe` |
| `device_test.spec` | PyInstaller builds `Molt-device-test.exe`, one file without an installation |

## `packaging/fedora/`

| File | Purpose |
| --- | --- |
| `build.sh` | Builds the package on a PC with Fedora |
| `molt-android.spec` | Description of the package for `rpmbuild` |
| `molt.desktop` | Entry in the list of applications |

## `packaging/linux/`

| File | Purpose |
| --- | --- |
| `install.sh` | Adds the unpacked folder to the menu of the user, and removes it again |
| `molt.desktop` | Entry in the menu. `install.sh` writes the path into it |

## `reference/upstream/android-debloat-prompt/`

The prompt that the planner started from. Copy, except for `MERGE_NOTES.md`.

| File | Purpose |
| --- | --- |
| `PROMPT.md` | Upstream text of 2026-12-18. `tests/test_repository.py` checks that the packages of its keep lists are protected |
| `PROMPT_v2.md` | The version that upstream deleted, recovered from its history |
| `LICENSE` | MIT license of the project |
| `MERGE_NOTES.md` | Source: commits, what came from which file, what was changed and why |

## `src/molt/`

The program. It uses only the standard library of Python, apart from the window.

| File | Purpose |
| --- | --- |
| `__init__.py` | The version of Molt, in this one place |
| `__main__.py` | `python -m molt` |
| `core.py` | Commands, parsers, plan check, changes with undo and read-back, restart, reports, drift |
| `planner.py` | Suggestions, levels, refusals per ROM, unknown apps, review page |
| `engine.py` | What the windows call: one worker thread, numbered requests, progress events |
| `link.py` | Cable and Wi-Fi, pairing, and the log with its masking |
| `adbtools.py` | Finds, downloads and checks Google's Platform-Tools |
| `owners.py` | Which app manages the device |
| `present.py` | What is changed already, and phone or tablet |
| `tweaks.py` | Settings with read-back and undo |
| `keyboards.py` | When a preinstalled keyboard can go |
| `official.py` | Download, signature check and installation of apps from GitHub and F-Droid |
| `onphone.py` | Copies the helper to the device and calls it |
| `probe.py` | The device test |
| `knowledge.py` | Everything that Molt learned: version stamp, export and import |
| `sync.py` | Exchange between a PC and the Android app |
| `helptext.py` | Reads the manual for the page **Help** |
| `mock_adb.py` | Simulated devices for tests and the demo |
| `selftest.py` | Whole runs with simulated devices, `molt-cli.py selftest` |

## `src/molt/data/`

Data that ships with Molt. The program only reads it.

| File | Purpose |
| --- | --- |
| `catalog.json` | The library: apps with their purpose, action, risk, level, evidence and source |
| `protect_rules.json` | Protection rules: names, patterns and exceptions with reasons |
| `roms.json` | What real ROMs refused in a device test |
| `keyboards.json` | Known keyboards and whether they start before the first unlock |
| `tweaks.json` | Settings that ADB can change |
| `official.json` | Apps by other developers: release page and certificate |
| `replacements.json` | Free apps in place of preinstalled ones: F-Droid name and certificate |
| `setup.json` | Setup steps per brand, with English and Chinese menu names, and which devices work |
| `device_pictures.json` | Which picture and which colors belong to a model code |
| `uad_lists.json` | Copy of the UAD-ng list, for use without a network |
| `guide.md` | Copy of `docs/guide.md`, written by `tools/make_manual.py` |

## `src/molt/data/assistant/`

Optional. A snapshot puts these files into its folder `review_bundle`, for a user who wants an LLM to look at the plan. Molt itself takes only the template of the review page from `PLANNER_PROMPT.md`.

| File | Purpose |
| --- | --- |
| `PLANNER_PROMPT.md` | Instructions for the LLM, and the template of the review page |
| `KNOWLEDGE_PACKAGES.md` | What is known about packages and ROMs, with sources |
| `KNOWLEDGE_NETWORK.md` | Private DNS and blocking per app |
| `WORKFLOW.md` | Form of `plan.json`, state files and drift |

## `src/molt/data/brand/`

Made by `tools/make_icons.py`. The program has no folder `assets`, so it brings these pictures.

| File | Purpose |
| --- | --- |
| `phone-detailed.png` | Logo in the window, on the review page and in the installer picture |
| `square-simple.png` | Logo in messages, and the tab icon of the review page |

## `src/molt/data/brand/app/`

Made by `tools/make_icons.py`. The window loads the whole folder as its icon. The Fedora package installs most sizes into the icon theme, and `install.sh` takes 256.

| File | Purpose |
| --- | --- |
| `molt-16.png`, `molt-20.png`, `molt-24.png`, `molt-32.png`, `molt-40.png`, `molt-48.png`, `molt-64.png`, `molt-96.png`, `molt-256.png`, `molt-512.png` | The square logo in ten sizes |

## `src/molt/data/helper/`

Made by `helper/build.py` on the build server.

| File | Purpose |
| --- | --- |
| `molt-helper.jar` | The helper for the device |
| `helper.json` | Version and checksum of the jar, and the checksum of its source. Molt compares the jar before each use |

## `src/molt/data/pictures/`

Pictures of the makers, see [device-pictures.md](device-pictures.md). `device_pictures.json` names each of them.

| File | Purpose |
| --- | --- |
| `oneplus-pad-pro-green.webp`, `oneplus-pad-pro-grey.webp` | OnePlus Pad Pro |
| `vivo-x300-ultra-black.webp`, `vivo-x300-ultra-green.webp`, `vivo-x300-ultra-white.webp` | vivo X300 Ultra |
| `vivo-x100s-pro-black.webp`, `vivo-x100s-pro-titanium.webp`, `vivo-x100s-pro-white.webp` | vivo X100s Pro |
| `xiaomi-13-green.webp` | Xiaomi 13 |
| `xiaomi-14-black.webp` | Xiaomi 14 |
| `redmi-k70-pro-black.webp` | Redmi K70 Pro |
| `fallback-phone.webp`, `fallback-tablet.webp` | Own drawings for every other device, from the SVG files in `tools/device_pictures` |

## `src/molt/gui/`

The window for Windows and Linux.

| File | Purpose |
| --- | --- |
| `__init__.py` | Marks the folder as a Python package |
| `app.py` | Starts the window, its fonts and its icon |
| `bridge.py` | Link between QML and the engine |
| `demo.py` | A simulated tablet, for `--demo` and the tests of the window |
| `windowtest.py` | `--ui-test` and `--layout-check` |
| `winfx.py` | Windows 11: title bar color, progress and flash in the taskbar, settings for animations, battery saver and text size |
| `winshell.py` | Windows: identity and icon in the taskbar |
| `linuxfx.py` | GNOME and KDE: animations, text size, progress in the dock, notifications |

## `src/molt/gui/fonts/`

| File | Purpose |
| --- | --- |
| `GoogleSansFlex.ttf` | Typeface of the window |
| `GoogleSansCode.ttf` | Typeface of the log |
| `OFL-GoogleSansFlex.txt`, `OFL-GoogleSansCode.txt` | Their licenses. The license asks that they lie beside the fonts |

## `src/molt/gui/qml/`

| File | Purpose |
| --- | --- |
| `Main.qml` | The window: background, navigation, one page at a time, log, and what floats |

## `src/molt/gui/qml/pages/`

| File | Purpose |
| --- | --- |
| `DevicePage.qml` | **Device** |
| `SetupPage.qml` | **Setup** |
| `AppsPage.qml` | **Apps** |
| `ReviewPage.qml` | **Review**, with progress and result |
| `RepairPage.qml` | **Repair** |
| `UndoPage.qml` | **Undo** |
| `TweaksPage.qml` | **Tweaks** |
| `GetPage.qml` | **Get apps** |
| `HelpPage.qml` | **Help** with the manual and the tools |
| `HomePage.qml` | **Home** with the arrows to the menu |

## `src/molt/gui/qml/parts/`

Parts of the window. A page uses a part by its file name without `.qml`, so a search for the full name finds nothing.

| File | Purpose |
| --- | --- |
| `qmldir` | Names the four parts that exist once: Theme, Motion, Icons and Store |
| `Store.qml` | State of the window, and the requests to the engine |
| `Theme.qml` | Colors and sizes |
| `Motion.qml` | Times and springs |
| `Icons.qml` | Line drawings as paths |
| `Glyph.qml` | Shows one drawing of `Icons.qml` |
| `T.qml` | A text |
| `P.qml` | A paragraph with one sentence per line |
| `Btn.qml` | A button |
| `Press.qml` | A surface that can be pressed |
| `Sw.qml` | A switch |
| `Seg.qml` | A choice of a few words |
| `Pick.qml` | A choice from a longer list |
| `Field.qml` | A text field |
| `Track.qml` | A bar that shows a share |
| `Roll.qml` | A number with rolling digits |
| `Dot.qml` | The dot of the connection |
| `Spin.qml` | The arc that turns while something is read |
| `Ring.qml` | The focus ring for the keyboard |
| `Tip.qml` | The text beside the pointer |
| `Bar1.qml` | The scroll bar |
| `Scroll.qml` | A page that scrolls |
| `Fold.qml` | Content that opens and closes |
| `Panel.qml` | The sheet under a group of rows |
| `Facts.qml` | Names and values below each other |
| `Glass.qml` | The light on a control |
| `GlassPane.qml` | A floating pane of glass |
| `Float.qml` | A small sheet that floats |
| `Sheets.qml` | Sheets in the middle: About, questions, warnings |
| `Toast.qml` | A short message at the lower edge |
| `Intro.qml` | The introduction of the first start, with the installation of ADB |
| `Opening.qml` | The splash screen with the checks of the start |
| `Sidebar.qml` | The left side with the device, the pages and the theme |
| `Nav.qml` | The list of pages |
| `Side.qml` | The panel on the right with the drawn screen and the main button |
| `DevicePic.qml` | The picture of the device |
| `Conn.qml` | The menu of the connection |
| `Words.qml` | The connection in words |
| `Wifi1.qml` | Pairing over Wi-Fi |
| `LogBar.qml` | The log |
| `AppRow.qml` | One app of the list |
| `AppIcon.qml` | The icon of an app, which can peel |
| `Arrow.qml` | The arrow from a line of **Home** to the menu |
| `Ask.qml` | Question and answer about unknown apps |
| `Boards.qml` | The way to another keyboard |
| `Tweak.qml` | One setting |
| `Done1.qml` | The result of a run |
| `Blocks.qml` | A chapter of the manual |

## `src/molt/gui/qml/shaders/`

Light effects. The `.frag` files are the source. `tools/build_shaders.py` makes the `.qsb` files, which Qt loads.

| File | Purpose |
| --- | --- |
| `glass.frag`, `glass.frag.qsb` | Light on a control |
| `pane.frag`, `pane.frag.qsb` | Floating pane that bends what lies below |
| `lens.frag`, `lens.frag.qsb` | The drop between two choices |
| `ripple.frag`, `ripple.frag.qsb` | The ring that a press sends through the window |
| `peel.frag`, `peel.frag.qsb` | An icon that peels off |

## `tests/`

Unit tests. pytest finds them by their names. [testing.md](testing.md) has the commands.

| File | Purpose |
| --- | --- |
| `test_adbtools.py` | Index of Google, download, checksum |
| `test_engine.py` | The engine with the requests of the window |
| `test_files.py` | This page against the files of the repository |
| `test_help.py` | Copies of the manual, adb in every terminal, the Android app from the PC |
| `test_keyboards.py` | When a keyboard may be turned off |
| `test_knowledge.py` | Content, labels and privacy of the export |
| `test_link_and_state.py` | Connections, log, changes that are in place |
| `test_linux.py` | Desktop settings on Linux |
| `test_official.py` | Release pages, downloads and certificates |
| `test_onphone.py` | The helper: copy, answers, icons, removal |
| `test_owners.py` | Device owners and work profiles |
| `test_phone.py` | The Python part of the Android app |
| `test_probe.py` | The device test, with and without a restart |
| `test_real_tablet.py` | Suggestions for the system apps of a real tablet |
| `test_reconnect.py` | A connection that drops during a run |
| `test_replacements.py` | Which free app replaces which preinstalled one |
| `test_repository.py` | Archive, names, rules, data files, logos and links in the documents |
| `test_roms.py` | Refusals per ROM, and what follows |
| `test_sync.py` | Import, exchange, and locks that the user lifts |
| `test_tweaks.py` | Settings with undo |
| `test_unknown_apps.py` | Questions about unknown apps, and their answers |

## `tests/fixtures/`

| File | Purpose |
| --- | --- |
| `opd2404_coloros17_packages.csv` | The system apps of the OnePlus Pad Pro. Apps of its owner are left out |
| `opd2404_coloros17_props.txt` | Its build properties, without serial number |

## `tools/`

Programs for the work on Molt. Users do not need them.

| File | Purpose |
| --- | --- |
| `make_manual.py` | After a change of `docs/guide.md`: writes the copy in the program and the PDF |
| `make_icons.py` | After a change of a logo: writes all icons and logos |
| `make_android_icons.py` | After `make_icons.py`: writes the launcher icon |
| `make_installer_images.py` | After `make_icons.py`: writes the pictures of the installer |
| `build_shaders.py` | After a change of a `.frag` file: writes the `.qsb` files |
| `make_version_file.py` | During the build: version data that Windows shows for the programs |
| `stamp_build.py` | During the build: writes the commit into the program |
| `android_test.py` | Emulator test: pairing, a run, undo, tweaks, extras, release build |
| `read_export.py` | Compares an export of a user with this source code |
| `merge_research.py` | Puts researched packages into the catalog |
| `merge_apps.py` | Puts names and categories of Google Play into the catalog |
| `look_up_apps.py` | Reads Google Play pages. Runs in **Refresh data** |
| `third_party_apps.txt` | The packages that `look_up_apps.py` asks for |
| `refresh_sources.py` | Reads the certificates of apps by others. Runs in **Refresh data** |

## `tools/android_pictures/`

Compiles the Android app and draws its pages without an emulator and without Google's SDK.

| File | Purpose |
| --- | --- |
| `run.sh` | The start. It loads the compiler and the libraries |
| `maven.py` | Loads libraries with their dependencies |
| `data.py` | Writes the answers of the engine for a demo tablet |
| `Shots.kt` | Draws each page into a PNG file |
| `Layout.kt` | `run.sh --check`: measures each page, sheet and state in many windows and text sizes |
| `list.txt` | Which pages, sizes and themes are drawn |

## `tools/android_pictures/stub/`

Stand-ins for classes that only the real build has. The compiler needs them.

| File | Purpose |
| --- | --- |
| `Stub.kt` | Chaquopy. It answers with the files of `data.py` |
| `P.kt` | The start of Chaquopy |
| `B.kt` | `BuildConfig` |
| `H.kt` | AndroidHiddenApiBypass |

## `tools/device_pictures/`

| File | Purpose |
| --- | --- |
| `cut.py` | Cuts a device out of a picture of its maker. Holds the measured outlines |
| `fallback-phone.svg`, `fallback-tablet.svg` | Sources of the two own drawings |

## `tools/signing/`

Scripts for the PC of the owner, see [releasing.md](releasing.md) and [signing.md](signing.md).

| File | Purpose |
| --- | --- |
| `Test-SigningSetup.ps1` | Checks that this PC can sign |
| `New-SigningCertificate.ps1` | Creates the certificate, once |
| `Sign-Release.ps1` | Signs a release and builds the installer |
| `Sign-Apk.ps1` | Signs the Android app. `Sign-Release.ps1` calls it |
| `Sign-File.ps1` | Signs one file with a timestamp. `Sign-Release.ps1` and Inno Setup call it |
| `Test-SigningScripts.ps1` | Tests these scripts on the build server with a throwaway certificate |

## Files that are not in the repository

| Path | Made by | Purpose |
| --- | --- | --- |
| build/, dist/, installer/output/ | The builds | Results. They are artifacts of the build server or belong to the release |
| src/molt/data/build.json | `tools/stamp_build.py` | The commit of a build |
| src/molt/data/android/ | `tools/signing/Sign-Release.ps1` and `packaging/fedora/build.sh` | The signed Android app inside the program |
| devices/, config/, upstream/, platform-tools/, logs/ | Molt with `--home` | A workspace. It holds data of real devices and stays on the PC |
