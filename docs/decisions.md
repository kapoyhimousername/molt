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
