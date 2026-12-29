# Changelog

## Unreleased (2.0.0.dev0)

### Added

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

### Fixed

- The defects of cndebloat 1.0.1 that `docs/tracker.md` lists.

## 1.0.1 (cndebloat)

The prototype in `archive/cndebloat-1.0.1`.
