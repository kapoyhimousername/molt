# Command line

[guide.md](guide.md) describes the apps. This page describes the same steps as commands. The installed program `molt-cli.exe` takes the same commands as `molt-cli.py`. The commands are for Windows PowerShell in the folder of the repository copy. On Linux, write `python3` in place of `py -3`.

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
4. On ColorOS, silencing and limiting apps need one more switch at the bottom of Developer options. Turning apps off works without it.
   - ColorOS 15 and older: **Disable permission monitoring** (禁止权限监控).
   - ColorOS 16 and 17: **Disable system optimization** (禁用系统优化). Confirm with **Turn on anyway**. The Chinese menus hide this switch. If the device is set to Chinese, change its language to English, turn the switch on, and change the language back. The switch stays on.
   - Turn it off again when Molt is done. The changes stay. While it is on, some pages of Settings show the plain look of Android.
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
| Take over an export or a device test of another installation | `import FILE` | no |
| Try what the ROM allows | `test`. `--out FOLDER` names the folder, and `--yes` starts every part without a question | yes, and undoes it |
| Write the export for an LLM | `share`. `--out FILE` names the file, and `--without-own-apps` leaves out the apps that you installed | no |
| Look at the unknown apps | `unknown`. `unknown --copy` copies a research prompt, and `unknown --paste` reads the answer | no |
| Save the choice | `plan --code "<the copied text>"`, or a ready selection: `plan --level minimal` or `plan --level recommended` | no |
| Dry run | `apply` | no |
| Apply | `apply --execute` | yes |
| Restart, check and report | `finish --health-minutes 10` | restarts once |

`finish` asks for one unlock after the restart.

| Selection | Contains |
| --- | --- |
| `minimal` | Lock-screen feeds, ad services and silent app stores |
| `recommended` | The same, and telemetry, test tools and leftovers that others turned off without trouble |
| `thorough` | The same, and features that most people do not miss, such as Kids Space or the compass |

Neither selects a downloaded app, because an uninstall deletes its data. `--add` and `--skip` take ids or package names. No LLM is part of these steps. [improving-the-catalog.md](improving-the-catalog.md) describes optional research.

### Another action for one app

`plan --action com.example.app=mute` chooses another action: `mute`, `limit`, `off` or `uninstall`. Several pairs are separated by commas. `plan --if-refused` says what follows when the ROM refuses an action. The default `strongest` takes the strongest change that the ROM accepts. The review lists what is possible for each app. An app with a warning is never part of a ready selection.

### Replace the preinstalled keyboard

1. Install Gboard or SwiftKey on the device and open it once.
2. Run `keyboard`. It lists the keyboards and says whether they start before the first unlock.
3. Run `keyboard --use com.google.android.inputmethod.latin` for Gboard, or `com.touchtype.swiftkey` for SwiftKey.
4. Run `keyboard --test` with the cable connected. The device restarts once. Leave it locked until Molt says so, then unlock it and check that letters, digits and symbols work.
5. The preinstalled keyboard can now be selected in `plan`. Before a system update, or with another keyboard, the test is needed again.

If no keyboard appears on the lock screen, connect a USB keyboard with an adapter, or run `restore --package <old keyboard>` over the cable. The research is in [research/keyboards.md](research/keyboards.md).

### Other commands

| Command | Use |
| --- | --- |
| `status` | Lists the devices and their runs |
| `inspect --packages a,b` | Detailed facts about packages: identity, state, what depends on them |
| `set-keep --package <name>` | Molt never changes this app on this device again |
| `restore` | See "Undo" below |
| `owners` | Names the app that manages the device, see [managed-device.md](managed-device.md) |
| `catalog` | Shows the library. `catalog --add-file FILE` adds researched packages |
| `save-plan --file plan.json` | Checks and saves a plan that was written elsewhere, for example by an LLM from the folder `review_bundle` |
| `upstream` | Loads the newest package list of UAD-ng |
| `init` | Checks Python, ADB and the workspace without a device |
| `shizuku-start` | Starts Shizuku over the cable. Only for network profile B |
| `selftest` | Whole runs with simulated devices |

`--home FOLDER` before a command selects another workspace, and `-v` shows every adb command.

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
