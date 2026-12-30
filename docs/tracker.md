# Tracker

This is the list of requirements, tasks and open questions. Update it in the same commit as the work. States: `done`, `next`, `open`, `blocked`, `waiting` (for the owner).

Last update: 2026-12-30.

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
| Q8 | Features of otweak, originos-toolkit and SolCube, written new. The official apps can be installed from Molt and from Molt's Android app | done as code, 2026-12-30. `features.md` names three parts that are left out. Not tested on the real devices |
| Q9 | Developer options are off after use. Both apps say so | done, 2026-12-30, both apps say so after each run |
| Q10 | vivo, OPPO and OnePlus first, Chinese ROMs before global ones. Partial Xiaomi support | settled |
| Q11 | Android app after the PC app is stable | built, 2026-12-30. The whole app runs on emulators with Android 12 and 16: pairing, a run with a restart, undo, tweaks, extras, and the signed release build |
| Q12 | Android 17 uninstall helper as an opt-in | built, switched off at first. Needs a device test (D6) |
| Q13 | Look: based on Resolvent, denser, more colorful and more fluid | done, 2026-12-30 |
| Q14 | Signing as in Resolvent, with better instructions in the repository and the GUI | done, 2026-12-30, `releasing.md`. The owner has not signed a build yet |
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
| Q35 | Replace the preinstalled keyboard completely, only with a working replacement | done in the core, 2026-12-30 (`keyboard`). Needs a device test |
| Q36 | Fluid motion and liquid glass in the whole window, a loading screen, every window size and Snap layout, a log panel that the page makes room for | done, 2026-12-30. 353 combinations measured, also on Windows at 100 to 200% |
| Q37 | About shows "by Vince Retutal" | done, 2026-12-30 |
| Q38 | Setup with exact steps, links and checks, Wi-Fi as an optional part | done, 2026-12-30 |
| Q39 | Molt on the device itself, without a PC | built, 2026-12-30. Same tests as Q11 |
| Q40 | A light test version for the real devices before the release | built, 2026-12-30, `device-test.md`. Waiting for the owner to run it |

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
| D3 | First snapshot of the X300 Ultra, OriginOS 7 | waiting, comes with the device test |
| D4 | Tests per ROM: uninstall, disable, suspend, app-ops, standby bucket, notification permission, each with undo | the device test covers it. Waiting for the owner |
| D5 | `settings put` against `content insert` on OriginOS 7. Sources disagree | the device test covers it. Waiting for the owner |
| D6 | Android 17 uninstall helper with one harmless app | the device test covers it. Waiting for the owner |
| D7 | Does an app-op or a suspend survive a restart on each ROM | the device test covers it. Waiting for the owner |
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
| C6 | ROM range and test date per entry | after the device test |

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
| F6 | Restart of the device: Android writes changes some seconds late, and `adb reboot` lost them. Found on the emulator, fixed with `Adb.restart` | done, 2026-12-30 |
| F7 | GitHub does not start jobs any more: "recent account payments have failed or your spending limit needs to be increased". The last complete green runs are on `dev`, commit `1bc1a10` | blocked, the owner looks at **Settings**, **Billing & plans** |
| F5 | Extras of the Android app on the real devices: Circle to Search, gestures, refresh rate per app, frame rate | open |
| F1 | Tweaks and the installation of official apps, see `features.md` | done, 2026-12-30 |
| F2 | Android app | built and tested on emulators, 2026-12-30. Open: the real devices |
| F3 | Fedora package | done, 2026-12-30 |
| F4 | Repository public, first release | after the device test. The repository stays private (decision 31) |

## Questions for the owner

| Id | Question | Answer |
| --- | --- | --- |
| W1 | Rim on the small icons | answered 2026-12-30: yes. Done |
| W2 | Square logo in the taskbar | answered 2026-12-30: yes, and all four are used in the tool |
| W3 | Resolvent certificate for Molt | answered 2026-12-30: yes |
