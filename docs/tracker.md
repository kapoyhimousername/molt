# Tracker

This is the list of requirements, tasks and open questions. Update it in the same commit as the work. States: `done`, `next`, `open`, `blocked`, `waiting` (for the owner).

Last update: 2027-01-01.

## Where the project stands

- Version 2.0.1 was published on 2027-01-01 as tag `v2.0.1`, commit `e2fb73d`. Version 2.0.0 came on 2026-12-31. [releasing.md](releasing.md), "Published releases", has the commits and checksums.
- The owner tested Molt for Android, Wi-Fi from a PC and the start screens on the OnePlus Pad Pro on 2027-01-01 (N8, N9, N19). Two faults came out, and both are fixed. He tested the published files on Windows, Fedora and the tablet on the same day, and all worked.
- The next version is 2.1.0. The owner's wishes of 2027-01-01 for it are in "Open work".

## Open work

Everything that is not finished, in the order of the work.

| Id | Task | State | Where to start |
| --- | --- | --- | --- |
| N14 | GitHub refused to start jobs for some time on 2026-12-31: "recent account payments have failed or your spending limit needs to be increased" (run 52892792169). It starts them again since run 52896445213 | watch. A run that fails without a step has this reason. The owner then looks at <https://github.com/settings/billing> for a failed payment, then for the minutes and the storage of Actions | [releasing.md](releasing.md), "Storage of the build server" |
| N7 | Claude Project | texts done, 2026-12-31. The owner creates the Project | [claude-project.md](claude-project.md) |
| N10 | Device test on the vivo X300 Ultra, Xiaomi 14 and Redmi K70 Pro (D3) | when they are at hand | [device-test.md](device-test.md) |
| C7 | Entries for OriginOS 7 from the X300 Ultra | after N10 | [improving-the-catalog.md](improving-the-catalog.md) |
| C6 | ROM range and test date per entry of the library | open. `data/roms.json` has build and date per ROM | [improving-the-catalog.md](improving-the-catalog.md) |
| D6 | Android 17 uninstall helper on OriginOS 7 with more than one app | open. Only `com.vivo.magazine` was tried, which the ROM protects from every way | [device-test.md](device-test.md) |
| N11 | Long press of the power key | open. The way is known since 2027-01-01: Molt takes the key for itself and sends short presses on. Test: a phone, because emulators have no real power key | [research/extras-2.1.md](research/extras-2.1.md) |
| N12 | Undo on the PC what the Android app changed, and the other way round | idea. Today each app undoes its own changes | `knowledge.export`, `runs.json` |
| N40 | Circle to Search opens from the app itself and repairs the voice service, so that the tile and an icon work after a force stop, after a restart and with debugging off. Wish of the owner, 2027-01-01 | next, 2.1.0. Possible according to the source of Android 17, not tried on a device | [research/persistence.md](research/persistence.md), `CircleTile`, `assistant()` |
| N41 | The app writes tweaks again that a restart or the switch of Developer options reset | 2.1.0 | [research/persistence.md](research/persistence.md), "Tweaks that the app can write without ADB" |
| N42 | The helper acts by itself on gestures, rules and refresh rates, so that they do not depend on the running app. Debugging has to stay on | 2.1.0 | `Helper.kt`, `ExtrasService.heard` |
| N43 | Each extra says what it needs: nothing, the running app, or debugging | 2.1.0, with N40 to N42 | `ExtrasPage.kt` |
| N44 | vivo: background switches in Setup, Circle to Search with a double tap on the back, display size after a restart | 2.1.0, needs a vivo phone | [research/persistence.md](research/persistence.md), "vivo and OriginOS" |
| N45 | Every vivo tweak with a visible result. The device test only showed that the ROM accepts the values | needs a vivo phone | [research/persistence.md](research/persistence.md), "Test on a device" |
| N18 | One emulator run with Android 16 found an app still off after **Undo all** that Molt had not changed. The test names such apps now | not seen again in the runs 52949600882, 53015980610 and 53022414024. Repeat a run that shows it before you look for a fault | `tools/android_test.py` |
| N23 | Start Google's voice service again when the setting is right and the service does not run | next, together with N40, which moves the same code into the app. Test: emulators | [research/extras-2.1.md](research/extras-2.1.md) |
| N24 | Hold the navigation bar for Circle to Search or a rule. The tweak `circle-to-search` already promises it, so its text is wrong until then | open, researched on 2027-01-01. Test: OnePlus Pad Pro, then the vivo | [research/extras-2.1.md](research/extras-2.1.md) |
| N25 | Volume in steps of 1%, with a slider. The second part of N11 before | open, researched on 2027-01-01. Test: emulators | [research/extras-2.1.md](research/extras-2.1.md) |
| N26 | Rules with several actions in order, conditions, more triggers, the last run, **Run now**, examples, and a check of every value that was written | open, researched on 2027-01-01. Test: emulators | [research/extras-2.1.md](research/extras-2.1.md) |
| N27 | Pairing that does not end after 7 days as a choice, the page for the code opened directly, and a setup that goes on by itself | open, researched on 2027-01-01. Test: emulators, OnePlus Pad Pro | [research/extras-2.1.md](research/extras-2.1.md) |
| N28 | Frame interpolation per game on vivo: the process of the running game in the value, kept while it runs, and a pause for heat. The tweak `frame-interpolation` writes one value for all games | open, researched on 2027-01-01. Test: vivo X300 Ultra. Five test steps are in the document | [research/extras-2.1.md](research/extras-2.1.md) |
| N29 | Double press of the power key on vivo through the way of vivo Wallet, without the helper | open, researched on 2027-01-01. Test: vivo X300 Ultra | [research/extras-2.1.md](research/extras-2.1.md) |
| N30 | Power mode and NFC through the app functions of OriginOS 7 | open, researched on 2027-01-01. Test: vivo X300 Ultra, X100s Pro | [research/extras-2.1.md](research/extras-2.1.md) |
| N31 | Notifications over the fingerprint icon on vivo | open, researched on 2027-01-01. Test: vivo X300 Ultra | [research/extras-2.1.md](research/extras-2.1.md) |
| N32 | Display size that goes back after 10 seconds without an answer | open, researched on 2027-01-01. Test: emulators | [research/extras-2.1.md](research/extras-2.1.md) |
| N33 | Field over other apps: battery temperature, load, place per direction, size and opacity | open, researched on 2027-01-01. Test: emulators, OnePlus Pad Pro | [research/extras-2.1.md](research/extras-2.1.md) |
| N34 | Test area for gestures, own gestures, and apps in which gestures rest | open, researched on 2027-01-01. Test: OnePlus Pad Pro | [research/extras-2.1.md](research/extras-2.1.md) |
| N35 | Tiles for more functions, and a short vibration for a recognized gesture | open, researched on 2027-01-01. Test: any phone | [research/extras-2.1.md](research/extras-2.1.md) |
| N36 | NFC only while chosen apps are in front | open, researched on 2027-01-01. Test: vivo X300 Ultra | [research/extras-2.1.md](research/extras-2.1.md) |
| N37 | A page and an export with the true state of the extras and the last 40 events | open, researched on 2027-01-01. Test: emulators | [research/extras-2.1.md](research/extras-2.1.md) |
| N38 | Watch three changes of Android: ADB without a connection of the device to itself, the right `MANAGE_DEBUGGING`, and ADB over Wi-Fi 2.0 | open, researched on 2027-01-01. Test: no device. Look again before each release | [research/extras-2.1.md](research/extras-2.1.md) |

### Later releases

The owner decided the content of 2.1.0 on 2027-01-01, decision 70. The order of the tasks is a proposal, see "Order of the work" in [research/extras-2.1.md](research/extras-2.1.md).

| Version | Content |
| --- | --- |
| 2.0.1 | Published on 2027-01-01. Faults that N8, N9 and N19 showed, N16, N17 and Q81 to Q85 |
| 2.1.0 | N11, N23 to N38 (extras and games), N40 to N45 (changes that last without Molt, and vivo), N12, and what the devices of N10 teach |

[releasing.md](releasing.md), "Before the next version", has the steps. The number changes with the first change of the program.

### Finished for 2.0.1

Published on 2027-01-01.

| Id | Task | Result |
| --- | --- | --- |
| N9, F5, Q35 | Molt for Android on a real device, the extras, and a new keyboard on the lock screen | done, 2027-01-01, by the owner: OnePlus Pad Pro (OPD2404), ColorOS 17, build `OPD2404_17.0.0.101(CN01)`, test build of commit 00d062c, with Windows 11 and Fedora 44. Setup, a run with a restart, undo, tweaks, the installation of an app, the device test (all 10 steps) and the keyboard test with SwiftKey Beta worked. Circle to Search failed and is fixed, N20 in this table. [devices.md](devices.md) |
| N20 | Circle to Search on the OnePlus Pad Pro after the fix | done, 2027-01-01, by the owner with the published app of 2.0.1 (ColorOS 17): it opens, so Google has turned the function on for this model. It ends when Molt is stopped by force, closed or ended by the system in the background, because the gesture and the repair run in the helper of Molt |
| N8 | Wi-Fi from a PC on a real device | done, 2027-01-01, by the owner, same tablet and build: pairing, a restart, **Find the paired device**, a run and its undo. The tablet kept its identity |
| N19 | Splash screen, introduction, Home, About, and the display of all pages | done, 2027-01-01, by the owner, same tablet and build, Windows 11 and Fedora 44. No fault of the display was reported |
| N21 | "Synchronized with Molt on the tablet" did not appear after the cable was connected | done, 2027-01-01. Molt had synchronized over Wi-Fi 90 seconds before, and the cable was no event. Each new connection synchronizes and says so now. [fixes.md](fixes.md), "Connection and restart" |
| N22 | Search for faults that nobody had reported, in the logs and exports of the test and in the code | done, 2027-01-01: eight faults in the synchronization, the connection and the log, and three that the emulator with Android 12 showed (roles, the old assistant, a gesture), each with a row in [fixes.md](fixes.md) |
| N13 | Visibility of the repository | closed, 2026-12-31. The owner decides it alone. Nobody checks it or asks about it, decision 69 |
| N17 | The manual and the page **Setup** say which devices work: every Android device that ADB sees, from Android 8 on a PC and Android 11 in the app, one device at a time | done, 2026-12-31: `data/setup.json` (`works`), manual "Which devices work". Checked with ruff, pytest, the self-test, the click-through and the quick layout check of the window on Linux, and pictures of the Android app. Not tried on a real device |
| Q81 to Q84 | Splash screen, introduction, Home, and About in the Android app | done as code, 2026-12-31, decisions 63 to 66. Checked on Linux with ruff, pytest, the self-test, the click-through, the full layout check (937 views) and pictures of the Android app. Run on Windows, Fedora and two emulators on the build server on commit 00d062c. Tested by the owner, see N19 |
| N16 | Build files stay 3 days in place of 7 to 30, because one build has about 390 MB | done, 2026-12-31, in all three workflows that store files. The files of **Refresh data** had no value and used the default of GitHub. Builds that ran before keep their old time. The files of a published release stay |

### Finished with 2.0.0

| Id | Task | Result |
| --- | --- | --- |
| N1 | Device test on the OnePlus Pad Pro, with "Disable system optimization" on | done, 2026-12-30, [devices.md](devices.md) |
| N2 | Device test on the vivo X100s Pro | done, 2026-12-30, [devices.md](devices.md) |
| N3 | Device test on a Xiaomi device | done with a Xiaomi 13 global, 2026-12-30, [devices.md](devices.md) |
| N4 | Use the results | done, 2026-12-31: `data/roms.json`, 299 new entries, no unknown system app on the three devices |
| N5 | Molt on Fedora 44 with a real device | done by cable, 2026-12-31. Wi-Fi: N8 |
| N6 | Sign and publish 2.0.0 | done, 2026-12-31. The five files, their checksums and both signatures of the owner were checked after the release. Which commit is inside the Windows installer could not be read |
| N15 | Branch `data` | done, 2026-12-31. The owner deleted it. All of it is in `main` |

### Linux

Linux is an equal part of the first release. The build server clicks through a whole run in the installed Fedora package on X11 and Wayland, and in the unpacked folder.

| Part | State |
| --- | --- |
| Package for Fedora with window, command and icons | done |
| Folder for other distributions with `install.sh`, built on Ubuntu 22.04 | done |
| Newest adb from Google, checked, in `~/.local/share/molt/platform-tools` | done, the same code as on Windows |
| adb in every terminal | done, a link in `~/.local/bin`, tested by `tests/test_help.py` |
| USB rights | Fedora 42 and newer has the rule for adb in systemd (`70-uaccess.rules`). `install.sh` names the package for Ubuntu and Debian |
| Rollback without Molt | done, `ROLLBACK_ALL.sh` |
| Wayland: a whole run, layout at 125 and 150% | done on the build server with Weston. File dialogs and clipboard with GNOME: N5 |
| Follow light and dark, animations and text size of the desktop | done, `src/molt/gui/linuxfx.py`. A change of animations counts when the window comes to the front |
| Progress in the dock, and a notification at the end of a run | done. GNOME shows the bar only with an extension such as Dash to Dock |
| Molt.apk | Molt takes `Molt-android.apk` from Downloads. `packaging/fedora/build.sh` packs a signed one from `dist/` |
| Cable with a real device | done, 2026-12-31, OnePlus Pad Pro on Fedora 44 |
| Wi-Fi with a real device | N8 |
| Signed package | open. Needs a GPG key of the owner |

## Requirements of the owner

| Id | Requirement | State |
| --- | --- | --- |
| Q1 | Own repository, documented so that any LLM or person can continue | done, 2026-12-30 |
| Q2 | Everything can be done in a GUI. Background processes stay hidden | done, 2026-12-30. `guide.md` describes it |
| Q3 | Windows 11 first. Linux, especially Fedora, is prepared | Windows app, installer and Fedora package built and tested by the build server, 2026-12-30 |
| Q4 | No LLM is required after the setup, for old and new devices. Research with an LLM stays possible | done in the core, 2026-12-30 (`plan`, `catalog`). Tested with a simulated unknown brand and without a network |
| Q5 | Reuse Resolvent and glass-guide where they fit | icons, signing and layout reused |
| Q6 | Setup and guide inside the GUI, including ADB, Developer options and the managed-device case | done, 2026-12-30 |
| Q7 | Claude Project with short instructions and a handoff prompt | text ready in `claude-project.md`. The owner creates the Project |
| Q8 | Features of otweak, originos-toolkit and SolCube, written new. The official apps can be installed from Molt and from Molt's Android app | done as code, 2026-12-30. `features.md` names two parts that are left out, and one that another program does. Not tested on the real devices |
| Q9 | Developer options are off after use. Both apps say so | done, 2026-12-30, both apps say so after each run |
| Q10 | vivo, OPPO and OnePlus first, Chinese ROMs before global ones. Partial Xiaomi support | settled |
| Q11 | Android app after the PC app is stable | built, 2026-12-30. The whole app runs on emulators with Android 12 and 16: pairing, a run with a restart, undo, tweaks, extras, and the signed release build |
| Q12 | Android 17 uninstall helper as an opt-in | built, switched off at first. works on the OnePlus Pad Pro, 2026-12-30 |
| Q13 | Look: based on Resolvent, denser, more colorful and more fluid | done, 2026-12-30 |
| Q14 | Signing as in Resolvent, with better instructions in the repository and the GUI | done, 2026-12-30, `releasing.md`. The owner signed and published 2.0.0 on 2026-12-31 |
| Q15 | Molt downloads, sets up, checks and tests ADB. ADB is not bundled | done, 2026-12-30 |
| Q16 | Useful features of BloatGuard are recreated | done, 2026-12-30, `features.md` |
| Q17 | For the owner, friends and family. Never sold | settled |
| Q18 | Start from scratch: no migration from cndebloat | settled |
| Q19 | The name is Molt everywhere | done, checked by a test |
| Q21 | All four logos are used throughout the tool | done, 2026-12-30 |
| Q20 | ADB versions and other facts are current | 37.0.3 is Google's newest stable release on 2026-12-30 |
| Q22 | More contrast, more color, satisfying motion. Professional, fast, not childish | done, 2026-12-30 |
| Q23 | Names of controls stand out in the text | done in the mockup and the review page |
| Q24 | One choice moves everything that depends on it, smoothly | done in the mockup and the review page |
| Q25 | Real pictures of the connected device, undistorted, in both themes, Chinese versions. Own drawings for unknown phones and tablets | done, 2026-12-30. Pictures of six devices are in the repository |
| Q26 | Actions on unknown apps, with precautions and locks | done in the core, 2026-12-30 |
| Q27 | A short research prompt to copy, and an import of the answer that cannot pass the safety rules | done in the core, 2026-12-30 |
| Q28 | The look does not show that an LLM made it: typeface, layout, density and text | approved by the owner, 2026-12-30 |
| Q29 | A log that streams, in a common format that can be searched on the web | done in the core and the mockup, 2026-12-30 |
| Q30 | Switches show what is on the device, whoever changed it. What does not apply is grey | done, 2026-12-30 |
| Q31 | The device tile shows the state of the connection | done, 2026-12-30 |
| Q32 | Setup page. Nothing works before the setup of this device is finished | done in the core and the mockup, 2026-12-30 |
| Q33 | Molt works without a cable | done, 2026-12-30. The Android app was tested over Wireless debugging on an emulator |
| Q34 | Protection that lets the user do more, with the choice of silence, limit, turn off or uninstall per app | done in the core, 2026-12-30 |
| Q35 | Replace the preinstalled keyboard completely, only with a working replacement | done, 2027-01-01 (`keyboard`). Tested by the owner on the lock screen of the OnePlus Pad Pro with SwiftKey Beta |
| Q36 | Fluid motion and liquid glass in the whole window, a loading screen, every window size and Snap layout, a log panel that the page makes room for | done, 2026-12-30. 353 combinations measured, also on Windows at 100 to 200% |
| Q37 | About shows "by Vince Retutal" | done, 2026-12-30 |
| Q38 | Setup with exact steps, links and checks, Wi-Fi as an optional part | done, 2026-12-30 |
| Q39 | Molt on the device itself, without a PC | built, 2026-12-30. Same tests as Q11 |
| Q40 | A light test version for the real devices before the release | done, 2026-12-30. The owner ran it on three devices, results in [devices.md](devices.md) |
| Q41 | Liquid glass in the Android app and in the window, only where it helps: clear, frosted or solid by a rule | done, 2026-12-30, [window.md](window.md), "Glass" |
| Q42 | Every operation and its documentation are inside the apps. The files are a backup | done, 2026-12-30. Page Help with the manual and tools, tooltips on the PC |
| Q43 | Fedora works as well as Windows | replaced by Q66. List above |
| Q44 | The user is told what to test, what to look for, what to collect and what to send, per platform, also in the repository | done, 2026-12-30, manual "Test a version", [testing.md](testing.md) |
| Q45 | Limited data of a device is enough to go on, and more can arrive later | done, 2026-12-30, [devices.md](devices.md) |
| Q46 | Data A: all data of the device, settings and apps, on every use and platform | done, 2026-12-30, `knowledge.collect`. Private values are left out |
| Q47 | Data B: questions about unknown apps and the imported answers | done, 2026-12-30, `knowledge.keep_answer` |
| Q48 | Export of A and B for an LLM, that can lead to new entries and new protection rules | done, 2026-12-30, Help, Tools, and `molt share` |
| Q49 | Every part names the version of Molt and what differs from it | done, 2026-12-30, `knowledge.stamp`, `tools/read_export.py` |
| Q50 | The Android app can be installed alone and from the PC | done, 2026-12-30. The release holds the APK, and the installer contains it |
| Q51 | What a memory of an assistant knows is in the repository too, with where, when and how to continue | done, 2026-12-30, [continue.md](continue.md) |
| Q52 | The project depends on no platform and no LLM provider. A final feature is in the repository and in the memory | done, 2026-12-30, rule in `AGENTS.md` |
| Q53 | The window fits every aspect ratio, screen and size | done, 2026-12-30, layout check with 9 screens from 5:4 to 32:9 and portrait |
| Q54 | The Android app fits phones, tablets and foldables | done, 2026-12-30: four forms, drawn at 8 window sizes, emulator with 3 more |
| Q55 | All errors of the tests are fixed | done, 2026-12-30, [fixes.md](fixes.md) |
| Q56 | Comments say what the code does and why, so that nobody undoes a fix | done, 2026-12-30. Functions and files have descriptions, and fixes name their cause |
| Q57 | The device test is final, in the source code, apart from the export, with the same features | done, 2026-12-30, [device-test.md](device-test.md) |
| Q58 | Molt helps when the PC does not see the device after the restart | done, 2026-12-30, `core.Adb.replug` |
| Q59 | Apps that the user installed belong to research and library | done, 2026-12-30, decision 48 |
| Q60 | The export holds everything that was learned since a fresh installation, with all imports | done, 2026-12-30 |
| Q61 | Exports can be imported on Windows, Linux and Android | done, 2026-12-30, `tests/test_sync.py` |
| Q62 | The Android app synchronizes with the PC by itself, by cable and Wi-Fi | done, 2026-12-30, `sync.py`. Emulator test in `tools/android_test.py`. Real device: N9 |
| Q63 | Looser protection after a thorough look at the exported data | done, 2026-12-30, decisions 45 to 47. N4 goes on with the new tests |
| Q64 | Apps of other developers and free replacements are downloaded and installed inside Molt | done, 2026-12-30, **Get apps** |
| Q65 | The first release contains the results of the vivo device, the tablet and possibly the Xiaomi 14 | done, 2026-12-31, with a Xiaomi 13 in place of the Xiaomi 14 |
| Q66 | Linux works fully in the first release, especially Fedora | done, 2026-12-31. Tried by the owner on Fedora 44 |
| Q67 | The owner gets every step for signing, testing and publishing again when the release is ready | done, 2026-12-31. The rule stays for every release |
| Q68 | Claude Project after the release, only when he confirms | done, 2026-12-31, [claude-project.md](claude-project.md) |
| Q69 | The lists of all repositories that the owner named are part of the library | done, 2026-12-31. The app names in each of them were compared with the catalog. What is left are names of code and test data |
| Q70 | The device test is a part of Molt | done, 2026-12-30: **Help**, **Tools**, **Test this device** |
| Q71 | A typical user needs no manual: every step and prerequisite is on the page where it is needed | done, 2026-12-31: where ADB comes from, its installation on Linux, what each level selects, what a ROM refuses, and what was done in another way |
| Q72 | Setup says why ADB needs no installation when the PC has it | done, 2026-12-31, `Engine.adb_from` |
| Q73 | All documents are current before the release, the files for assistants among them | done, 2026-12-31. Every `.md` file outside of the archive was read. The largest corrections: README, the knowledge files for assistants (they still said that OriginOS 7 refuses everything), features, icons, device pictures, commands |
| Q74 | A description of the repository that sounds professional and is true | done, 2026-12-31. First paragraph of `README.md`. The owner pasted the text into the page on GitHub |
| Q75 | Every file and folder is named with its purpose, also those that are used rarely | done, 2026-12-31, [files.md](files.md), kept complete by `tests/test_files.py` |
| Q76 | No dead files | done, 2026-12-31. 29 icon sizes that no program loads were removed, and restored on the same day because the owner wants to keep them. [files.md](files.md) says what they are for. Now used: `KNOWLEDGE_NETWORK.md`, which two files named and no code copied, and the picture of the Xiaomi 13, which had no model code |
| Q77 | What the memory of the assistant knows and the repository did not | done, 2026-12-31, [continue.md](continue.md), "What the owner wants" |
| Q78 | The release happens after Q73 to Q77 are in the repository, on one new build | done, 2026-12-31, N6 |
| Q79 | After the release: check it, correct the name of the installer in all documents, name what can be cleaned up | done, 2026-12-31. The branch `data` and all stored build files are deleted |
| Q80 | After the release, everything that the chat and the memory of the assistant know is in the repository, and a new chat continues at the same point | done, 2026-12-31: "Where the project stands" above, [continue.md](continue.md), [claude-project.md](claude-project.md), the next test in [testing.md](testing.md) |
| Q81 | A splash screen with the window blurred behind it, for at least 3 seconds, on all platforms | done as code, 2026-12-31, decision 63. Measured by the click test of the window. Seen by the owner on Windows, Fedora and the OnePlus Pad Pro, 2027-01-01 |
| Q82 | An introduction as a large window at the first start, with the installation of ADB inside | done as code, 2026-12-31, decision 65. The click test tries a failed and a second installation with a replaced download. Android has nothing to install |
| Q83 | Home as the page of every start, with arrows to the menu, short descriptions and the next step | done as code, 2026-12-31, decision 64. Pictures of 11 window sizes on Android, layout check on the PC |
| Q84 | About in the Android app | done as code, 2026-12-31, decision 66 |
| Q85 | Every page, menu and part displays correctly on Windows, Linux and Android, in every window size, scaling and text size | done as code, 2026-12-31, decisions 67 and 68. Both layout checks measure it, see [window.md](window.md), "Small windows and large text". On Linux: 1616 views of the window and 1950 at 125, 150 and 200% scaling, and 6864 views of the Android app, without a fault. On Windows Server 2025: 3566 views at 100, 125, 150 and 200% without a fault (run 52949598176, commit 00d062c). Fedora 44 and 45 on Wayland and the emulators with Android 12 and 16 (run 52949600882) passed too. Not seen on a real device yet (N19) |

## Phase 1: repository and core fixes

| Id | Task | State |
| --- | --- | --- |
| T1 | Import cndebloat 1.0.1 unchanged | done, commit `58cfc5b` |
| T2 | Rename and move to a package layout | done |
| T3 | Merge PROMPT.md and the deleted PROMPT_v2.md | done, `reference/upstream/android-debloat-prompt/MERGE_NOTES.md` |
| T4 | Icons from the four logos, with a rim and all Windows 11 sizes | done, `icons.md` |
| T5 | Defects of 1.0.1 | done, table below |
| T6 | Second comparison with PROMPT.md 2026-12-18.2 | done, `MERGE_NOTES.md` |
| T7 | Repository on GitHub, private | done, 2026-12-30. Tags cannot be pushed from the assistant's session, so the import is found by its commit `58cfc5b` |

### Defects of cndebloat 1.0.1

Each has a check in the self-test.

| Defect | Fix |
| --- | --- |
| A fresh install stopped because upstream deleted PROMPT_v2.md | The merged prompt ships with Molt. A failed list download no longer stops a snapshot |
| An owner of a work profile, or an unrelated line, was read as a managed device. A profile owner listed only by `dpm` was missed | Records are read exactly, from two commands |
| A reconcile run brought back what a rollback had undone | The state keeps every run that holds undo lines |
| The rollback scripts reported success when every command failed | They count failures and return 0, 1 or 2 |
| Two devices of the same model shared one state | Each device has a key, a hash of its serial number |
| Undo lines stayed for changes that the ROM refused | They are dropped after a read-back |
| Removed or restored apps stayed network targets | The list is pruned |
| A disabled app still kept its dependencies | Only running apps count |
| The dry run did not show expected refusals | It shows them |
| `restore` hid errors, had no answer for downloaded apps, and could not restore a setting | Fixed, with `--setting` |
| An update that kept the display id was missed | Five build properties are compared |
| Checks ran before the first unlock after the restart | `finish` waits for the unlock |
| Two commands could run at once | The workspace is locked |
| A new version replaced the user's rules | `config/protect_user.json` is separate |
| Preloaded Chinese keyboards and com.oplus.powermonitor could not be selected. Two unsafe packages were not protected | Rules corrected |
| A failed app list looked like missing apps | The run stops |

## Phase 2: real devices

| Id | Task | State |
| --- | --- | --- |
| D1 | OnePlus Pad Pro, ColorOS 17 (`OPD2404_17.0.0.101(CN01)`): owner check | done, 2026-12-30. The tablet is not managed. The old check matched `Device Owner Type: -1`. The output is a test |
| D2 | First snapshot of the tablet, `OPD2404_17.0.0.101(CN01)` | done, 2026-12-30. `doctor` and `snapshot` work on Windows 11 with Python 3.15 and adb 37.0.3. Limits were refused, because "Disable system optimization" was off |
| D3 | First snapshot of the X300 Ultra, OriginOS 7 | open, N10 |
| D4 | Tests per ROM: uninstall, disable, suspend, app-ops, standby bucket, notification permission, each with undo | done, 2026-12-30, on ColorOS 17, OriginOS 7 and HyperOS 3, [devices.md](devices.md) |
| D5 | `settings put` against `content insert` on OriginOS 7. Sources disagree | done, 2026-12-30. Both work on the X100s Pro and on the tablet |
| D6 | Android 17 uninstall helper with one harmless app | works on the OnePlus Pad Pro, 2026-12-30. On the X100s Pro only `com.vivo.magazine` was tried, which the ROM protects from every way. The next test tries more apps |
| D7 | Does an app-op or a suspend survive a restart on each ROM | done, 2026-12-30. Suspend survives on all three. HyperOS 3 lifts one app-op, and Molt sets it again |
| D8 | Wi-Fi on the tablet and the X300 Ultra: pairing, `adb mdns services`, and what a restart does to Wireless debugging. Does `getprop ro.serialno` answer over Wi-Fi | open |

## Phase 3: catalog in place of an LLM

| Id | Task | State |
| --- | --- | --- |
| C1 | Catalog format with a check: package, action, risk, plain text, evidence, source | done |
| C2 | Suggestions from the catalog, name patterns and UAD-ng, with levels | done |
| C3 | Import of research, and a list of unknown packages for it | done. `unknown` writes a short prompt and reads the answer |
| C4 | First catalog: 92 entries from the knowledge file and PROMPT.md | done. The entries have not been tested by this project |
| C5 | Entries for ColorOS 17 from the real snapshot | done, 2026-12-30. All 327 system apps researched, 340 entries and 67 core apps. Not tested on the tablet itself |
| C7 | Entries for OriginOS 7 from the X300 Ultra, with `docs/research/brief.md` and `tools/merge_research.py` | after D3 |
| C6 | ROM range and test date per entry | open. `data/roms.json` holds build and date per ROM |

## Phase 4: Windows app

| Id | Task | State |
| --- | --- | --- |
| G1 | Mockup for approval by the owner | approved, 2026-12-30 |
| G8 | Device pictures: load from the maker, keep on the PC, drawn fallback, color choice | done, 2026-12-30 |
| G10 | Icons of the installed apps, read from the device | done, 2026-12-30 |
| G9 | Unknown apps in the window: Keep, Limit, Turn off, Copy prompt, Add answer | done, 2026-12-30 |
| G2 | Python API below the command line, with progress events | done, 2026-12-30, `engine.py` |
| G3 | App shell from Resolvent: theme, title bar, taskbar id, resources | done, 2026-12-30 |
| G4 | Setup wizard: ADB, cable, Developer options, authorization, owner check | done, 2026-12-30 |
| G5 | Apps, plan, run, report, undo and drift screens | done, 2026-12-30 |
| G6 | Installer, signing and release documents | done, 2026-12-30 |
| G7 | Reference manuals rewritten for Molt. The old ones stay in `archive/` | done, 2026-12-30, `guide.md`, `command-line.md`, `releasing.md` |

## Phases 5 and 6

| Id | Task | State |
| --- | --- | --- |
| F8 | Emulator test of 2.0.0 (Actions run 52746686220, 2026-12-30) | Android 16: all 37 steps passed, with the restart, undo, three window sizes, extras and the release build. Android 12: 25 steps passed, then the search hits for the refresh rate were behind the keyboard. Fixed afterwards in `AppList`, the rest of the extras on Android 12 passed in the run of commit `1bc1a10` |
| F6 | Restart of the device: Android writes changes some seconds late, and `adb reboot` lost them. Found on the emulator, fixed with `Adb.restart` | done, 2026-12-30 |
| F7 | GitHub does not start jobs any more: "recent account payments have failed or your spending limit needs to be increased". The last complete green runs are on `dev`, commit `1bc1a10` | solved, 2026-12-30. Expensive workflows run on `main` and by hand only. The repository was public from then until 2026-12-31, see W4. The block came back while it was private, see N14 |
| F5 | Extras of the Android app on the real devices: Circle to Search, gestures, refresh rate per app, frame rate | tested on the OnePlus Pad Pro, 2027-01-01. Circle to Search works since 2.0.1, N20 |
| F1 | Tweaks and the installation of official apps, see `features.md` | done, 2026-12-30 |
| F2 | Android app | done. Emulators 2026-12-30, OnePlus Pad Pro 2027-01-01 |
| F3 | Fedora package | done, 2026-12-30 |
| F4 | First release | done, 2026-12-31, N6 |

## Questions for the owner

| Id | Question | Answer |
| --- | --- | --- |
| W1 | Rim on the small icons | answered 2026-12-30: yes. Done |
| W2 | Square logo in the taskbar | answered 2026-12-30: yes, and all four are used in the tool |
| W3 | Resolvent certificate for Molt | answered 2026-12-30: yes |
| W4 | GitHub showed the repository as public on 2026-12-31. Decision 31 says private, because it holds pictures of the makers. Private again, or public without the pictures? | answered 2026-12-31: private. The owner changed it on the day of the release. It was public again some minutes later, N13. Private limits the minutes and the storage of the build server. Public would need the pictures removed from the files and from the history, see [device-pictures.md](device-pictures.md) |
