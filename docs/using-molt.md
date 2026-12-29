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

The menu names come from reports and can differ by version. If one is missing, use the search field in Settings.

## 3. Check

Run `py -3 molt-cli.py doctor`. A good result ends with `Doctor OK.` If it names an owner app, see [managed-device.md](managed-device.md).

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

## Undo

| Scope | How |
| --- | --- |
| One app | `restore --package <name>`, with `--keep` to leave it alone from then on |
| One setting | `restore --setting <key>` |
| One run | `rollback.bat` in the folder of the run |
| Everything | `ROLLBACK_ALL.bat` in the folder of the device |

A downloaded app that was uninstalled comes back only from its app store.
