# Architecture

## Today

```
molt-cli.py ─> molt.core ──> adb ──> device (user 0)
                 │  ├─ molt.owners     device and profile owners
                 │  ├─ molt.adbtools   ADB download and check
                 │  ├─ molt.planner    suggestions, review page and plan
                 │  ├─ molt.present    what is changed already, phone or tablet
                 │  └─ molt.link       cable and Wi-Fi, and the log
                 ├─ src/molt/data      shipped rules, prompt and knowledge (read only)
                 └─ workspace          runs, state, user rules (one folder per device)
```

| Path | Content |
| --- | --- |
| `src/molt/core.py` | Commands, parsers, plan check, apply, rollback files, finish, drift |
| `src/molt/owners.py` | Reads owner records and gives a verdict |
| `src/molt/adbtools.py` | Finds, downloads and checks Platform-Tools |
| `src/molt/planner.py` | Catalog check, suggestions, choice, plan and review page. No LLM, no network |
| `src/molt/present.py` | Compares the wanted action with the state of an app, tells phone from tablet, finds the picture entry |
| `src/molt/link.py` | Lists of adb, addresses and codes, the log and its masking |
| `src/molt/data/device_pictures.json`, `data/pictures/` | Addresses of device pictures, and two own drawings |
| `src/molt/mock_adb.py`, `selftest.py` | Simulated devices and the end-to-end test |
| `src/molt/data/protect_rules.json` | Shipped protection rules |
| `src/molt/data/catalog.json` | Researched packages, name patterns and manual steps |
| `src/molt/data/uad_lists.json` | Copy of the UAD-ng list for use without a network |
| `src/molt/data/assistant/` | Optional prompt and knowledge files for an assistant. They also hold the page template |
| `archive/cndebloat-1.0.1/` | The prototype, byte for byte, with its manuals |
| `reference/upstream/` | Unchanged copies of merged texts, with notes |

## A run

1. `snapshot` reads the device.
2. `plan` builds suggestions, shows the review page and saves the choice as `plan.json`. The plan is checked against the snapshot and the rules. `save-plan` accepts a plan from elsewhere through the same check.
3. `apply` shows the dry run. `apply --execute` changes the device: undo line, change, read-back, log.
4. `finish` restarts once, waits for the unlock, checks the results, measures and writes the report and the state.
5. `reconcile` compares the device with the state after a system update and repairs approved items only.

When an uninstall is refused, the plan's `if_refused` choice decides what follows: background restriction, disable or suspend. App stores are muted.

## Workspace

`%LOCALAPPDATA%\Molt` on Windows and `~/.local/share/molt` on Linux. `MOLT_HOME` or `--home` selects another folder.

| Path | Content |
| --- | --- |
| `config/settings.json` | ADB path and registered devices (id, model, key, setup, last kind of connection) |
| `config/catalog_user.json` | Entries from own research. Optional |
| `config/protect_user.json` | The user's own rules, with the same keys as the shipped file. Optional |
| `logs/adb.log` | Every adb command and its answer, masked. A second file holds the older part |
| `platform-tools/` | ADB from `adb-setup` |
| `upstream/uad_lists.json` | Package list of UAD-ng, with earlier copies in `history/` |
| `devices/<id>/desired_state.json` | Approved state for drift repair |
| `devices/<id>/runs/<run>/` | Snapshot, plan, results, log, rollback files and report |
| `devices/<id>/ROLLBACK_ALL.bat`, `.sh` | Undo of every run, newest first |

The rollback files work without Molt. They need only `adb`. They compare the model, so they cannot tell two devices of the same model apart. The GUI will use the device key.

Exit codes of a rollback file: 0 means every line worked, 2 means that some failed, and 1 means that nothing was undone.

## Way to the GUI

- The core gets a Python API that returns data and sends progress events. The command line and the GUI both use it.
- The GUI is PySide6 with QML, as in Resolvent. ADB runs in a worker thread without a console window (`CREATE_NO_WINDOW`).
- Texts for the user move from `core.py` to one place, so the GUI can show them with icons and links.

## Linux

The core already runs on Linux, and the build server tests it on Fedora. Platform code stays in small functions: `default_home`, `find_adb`, `workspace_lock`, `get_clipboard_text` and the folder opening. Fedora also has ADB in the package `android-tools`, which brings the USB rules. The ZIP from Google does not bring them. The GUI must not call Windows functions outside one module, as `winshell.py` and `winfx.py` do in Resolvent.

## Android app

It will use its own shell access, through wireless debugging or Shizuku, and the same catalog and state format. The state file is the exchange format between PC and phone.
