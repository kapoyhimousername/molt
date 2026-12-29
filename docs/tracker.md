# Tracker

This is the list of requirements, tasks and open questions. Update it in the same commit as the work. States: `done`, `next`, `open`, `blocked`, `waiting` (for the owner).

Last update: 2026-12-30.

## Requirements of the owner

| Id | Requirement | State |
| --- | --- | --- |
| Q1 | Own repository, documented so that any LLM or person can continue | done, 2026-12-30 |
| Q2 | Everything can be done in a GUI. Background processes stay hidden | open, phase 4 |
| Q3 | Windows 11 first. Linux, especially Fedora, is prepared | CI runs the core on Fedora. GUI open |
| Q4 | No LLM at run time | open, phase 3. A plan still has to be written outside Molt |
| Q5 | Reuse Resolvent and glass-guide where they fit | icons, signing and layout reused |
| Q6 | Setup and guide inside the GUI, including ADB, Developer options and the managed-device case | planned in `gui-plan.md` |
| Q7 | Claude Project with short instructions and a handoff prompt | text ready in `claude-project.md`. The owner creates the Project |
| Q8 | Features of otweak, originos-toolkit and SolCube, written new. The official apps can be installed from Molt and from Molt's Android app | open, phases 5 and 6. All features wanted |
| Q9 | Developer options are off after use. Both apps say so | text in `using-molt.md`. GUI open |
| Q10 | vivo, OPPO and OnePlus first, Chinese ROMs before global ones. Partial Xiaomi support | settled |
| Q11 | Android app after the PC app is stable | phase 6 |
| Q12 | Android 17 uninstall helper as an opt-in | open, needs a device test |
| Q13 | Look: based on Resolvent, denser, more colorful and more fluid | planned in `gui-plan.md` |
| Q14 | Signing as in Resolvent, with better instructions in the repository and the GUI | scripts and `signing.md` done. Release script comes with the installer |
| Q15 | Molt downloads, sets up, checks and tests ADB. ADB is not bundled | done in the core (`adb-setup`). GUI open |
| Q16 | Useful features of BloatGuard are recreated | list in `features.md`. Scan check done |
| Q17 | For the owner, friends and family. Never sold | settled |
| Q18 | Start from scratch: no migration from cndebloat | settled |
| Q19 | The name is Molt everywhere | done, checked by a test |
| Q20 | ADB versions and other facts are current | 37.0.3 is Google's newest stable release on 2026-12-30 |

## Phase 1: repository and core fixes

| Id | Task | State |
| --- | --- | --- |
| T1 | Import cndebloat 1.0.1 unchanged | done, tag `cndebloat-1.0.1` |
| T2 | Rename and move to a package layout | done |
| T3 | Merge PROMPT.md and the deleted PROMPT_v2.md | done, `reference/upstream/android-debloat-prompt/MERGE_NOTES.md` |
| T4 | Icons from the four logos | done, see W1 |
| T5 | Defects of 1.0.1 | done, table below |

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
| D1 | OnePlus Pad Pro, ColorOS 17 (`OPD2404_17.0.0.101(CN01)`): find the registered owner with `owners` | waiting |
| D2 | First snapshot of the tablet | blocked by D1 |
| D3 | First snapshot of the X300 Ultra, OriginOS 7 | waiting |
| D4 | Tests per ROM: uninstall, disable, suspend, app-ops, standby bucket, notification permission, each with undo | open |
| D5 | `settings put` against `content insert` on OriginOS 7. Sources disagree | open |
| D6 | Android 17 uninstall helper with one harmless app | open |
| D7 | Does an app-op or a suspend survive a restart on each ROM | open |

## Phase 3: catalog in place of an LLM

| Id | Task | State |
| --- | --- | --- |
| C1 | Catalog format: package, ROM range, action, risk, text in plain words, source, evidence | next |
| C2 | Import of the UAD-ng entries for vivo, OPPO, OnePlus and Xiaomi | open |
| C3 | Entries from the knowledge file, with the Chinese app names and menu labels | open |
| C4 | Rules that build a plan with the levels Minimal and Recommended. Unknown packages are kept | open |
| C5 | Export of unknown packages, so the catalog can grow in the repository | open |

## Phase 4: Windows app

| Id | Task | State |
| --- | --- | --- |
| G1 | Mockup for approval by the owner | open, after C1 |
| G2 | Python API below the command line, with progress events | open |
| G3 | App shell from Resolvent: theme, title bar, taskbar id, resources | open |
| G4 | Setup wizard: ADB, cable, Developer options, authorization, owner check | open |
| G5 | Apps, plan, run, report, undo and drift screens | open |
| G6 | Installer, signing and release documents | open |
| G7 | Reference manuals rewritten for Molt. The old ones stay in `archive/` | open |

## Phases 5 and 6

| Id | Task | State |
| --- | --- | --- |
| F1 | Tweaks and the installation of official apps, see `features.md` | open |
| F2 | Android app | open |
| F3 | Fedora package | open |
| F4 | Repository public, first release | open |

## Questions for the owner

| Id | Question | Default until answered |
| --- | --- | --- |
| W1 | The dark logo body disappears on a dark taskbar. A light rim on the 16 to 48 px icons would keep its shape. Add it? | No change to the artwork |
| W2 | The taskbar icon uses the square simple logo. The phone-shaped one is 9 px wide in a 16 px icon. Keep the square one? | Square |
| W3 | Use the Resolvent certificate for Molt too? | Yes |
