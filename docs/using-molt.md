# Using Molt

These steps describe the command line of 2.0.0.dev0. The commands are for Windows PowerShell in the folder of the repository copy. On Linux, write `python3` in place of `py -3`.

## 1. Prepare the computer once

1. Install Python 3.9 or newer from [python.org](https://www.python.org/downloads/).
2. Run `py -3 molt-cli.py adb-setup`. It shows the newest stable version and the address of Google's license.
3. Read the license. To accept it and download, run `py -3 molt-cli.py adb-setup --accept-license`. A good result ends with `Checksum OK. adb 37.0.3 works`.

## 2. Prepare the device

1. Charge it above 50% and back up photos and important data.
2. Turn Developer options on:
   - vivo: Settings > System management (系统管理) > About phone (关于手机), then tap Software version (软件版本号) 7 times. Developer options then appear under System management.
   - OPPO and OnePlus: Settings > About device (关于本机) > Version information (版本信息), then tap Version number (版本号) 7 times and type the lock-screen password. Developer options then appear under Other settings (其他设置) or System settings (系统设置).
3. Open Developer options (开发者选项) and turn USB debugging (USB 调试) on.
4. On ColorOS, also turn on "Disable permission monitoring" (禁止权限监控). ColorOS 17 calls it 禁用系统优化. App-op changes can fail without it.
5. Connect a data cable, choose File transfer, unlock the device and tap Allow.

### Wi-Fi in place of the cable

Molt can do every step over Wi-Fi on Android 11 and newer. The PC and the device must be in the same network.

1. In Developer options, turn on Wireless debugging (无线调试), open it, and tap Pair device with pairing code (使用配对码配对设备).
2. Run `py -3 molt-cli.py pair <address> <code>` with the address and the code of that window. This is needed once for each PC.
3. Run `py -3 molt-cli.py connect`. If the router blocks the search, add the address of the main page of Wireless debugging. Its port differs from the pairing port.

| Android | After the restart in `finish` |
| --- | --- |
| 11, 12 | Wireless debugging is off. Unlock the device, turn it on again, and run the same `finish` command again |
| 13 to 16 | Usually on again after the unlock, with a new port that Molt finds. Android 16 turns it off when the Wi-Fi connection is lost |
| 17 | Android turns it on again in networks that the user allowed |

This table rests on Google's documentation and on reports. No device of the owner has confirmed it yet. Whether a Chinese ROM changes this is open (task D8). The cable always works, also in the middle of a run, and Molt prefers it when both are connected.

The menu names come from reports and can differ by version. If one is missing, use the search field in Settings.

## 3. Check

Run `py -3 molt-cli.py doctor` once for every device. A good result starts its last line with `Doctor OK.` The other commands stay locked for this device until then. `doctor` writes one background setting of the shell app with the value that it already has. This shows whether the ROM accepts limits, and it changes nothing. If it names an owner app, see [managed-device.md](managed-device.md).

## 4. Run

| Step | Command | Changes the device |
| --- | --- | --- |
| Read | `snapshot --profile A` | no |
| See the suggestions | `plan`. It opens the review page. Tick the apps and press **Copy choices** | no |
| Look at the unknown apps | `unknown`. `unknown --copy` copies a research prompt, and `unknown --paste` reads the answer | no |
| Save the choice | `plan --code "<the copied text>"`, or a ready selection: `plan --level minimal` or `plan --level recommended` | no |
| Dry run | `apply` | no |
| Apply | `apply --execute` | yes |
| Restart, check and report | `finish --health-minutes 10` | restarts once |

`finish` asks for one unlock after the restart.

| Selection | Contains |
| --- | --- |
| `minimal` | Lock-screen feeds, ad services and silent app stores |
| `recommended` | The same, and leftovers that are rated safe |

Neither selects a downloaded app, because an uninstall deletes its data. `--add` and `--skip` take ids or package names. No LLM is part of these steps. [improving-the-catalog.md](improving-the-catalog.md) describes optional research.

## 5. Turn Developer options off

Turn Developer options off after each use. Some banking and payment apps, GCash among them, object to them. Turn them on again before the next use.

## After a system update

Turn Developer options on, connect the device, and run `reconcile`. It lists what the update undid and changes nothing. `reconcile --execute` repairs the approved items, then `finish` follows. After a new major version, run `snapshot` and `plan` again. The same steps work for a new device.

## What is changed already

`snapshot` reads which apps are off, limited, silent or not installed, and the values of the offered settings. The review page lists them as already done, with "changed by Molt" where that is known. They get no switch and are not planned again.

## Log

Every adb command and its answer is in `logs/adb.log` of the workspace, in the format of `adb logcat -v threadtime`. `molt-cli.py -v <command>` shows the same lines while it runs. `molt-cli.py logcat` shows the live log of the device until Ctrl+C.

The log holds no serial number, network address, pairing code, user name or e-mail address. Long lists appear only with their number of lines, because they name every installed app.

## Undo

| Scope | How |
| --- | --- |
| One app | `restore --package <name>`, with `--keep` to leave it alone from then on |
| One setting | `restore --setting <key>` |
| One run | `rollback.bat` in the folder of the run |
| Everything | `ROLLBACK_ALL.bat` in the folder of the device |

A downloaded app that was uninstalled comes back only from its app store.
