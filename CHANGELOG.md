# Changelog

## Unreleased (2.0.0.dev0)

### Added

- `plan` suggests changes with a built-in catalog, shows a review page and saves the choice. No LLM and no network is needed.
- `unknown` lists unknown apps, copies a short research prompt and reads the answer. `plan --limit` and `plan --turn-off` act on them within fixed locks.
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

- The program is called Molt. The command is `molt`, or `molt-cli.py` in a repository copy.
- User data is in `%LOCALAPPDATA%\Molt`, or `~/.local/share/molt` on Linux.
- The planner prompt ships with Molt. It merges two versions of an upstream prompt.
- The rollback files count failed lines and return an error code.
- The same device over cable and Wi-Fi counts once. The cable is preferred.
- The review page has a new look: light and dark theme, emphasized control names, sliding switches, and a section for unknown apps.

### Fixed

- The name of a device no longer repeats the brand.
- Standby buckets that ColorOS lifts at a restart are set again.
- Packages that the newest upstream prompt keeps for safety are protected. Three lock-screen feeds are no longer blocked.
- The defects of cndebloat 1.0.1 that `docs/tracker.md` lists.

## 1.0.1 (cndebloat)

The prototype in `archive/cndebloat-1.0.1`.
