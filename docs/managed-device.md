# An app is registered as the owner of this device

Android lets one app register as the owner of a device or of a profile. Companies and schools use this to manage devices. Molt stops when an app owns user 0, the main user, because a managed device belongs to someone else's rules.

cndebloat 1.0.1 also stopped in cases that are harmless, and it did not name the app. Molt names it.

## What causes it

| Cause | Stops Molt |
| --- | --- |
| A management app of a company or school (Intune, Android Device Policy, Workspace ONE) | yes |
| An app that you gave device owner rights yourself, such as Dhizuku, OwnDroid or a kiosk app | yes, until you confirm it |
| An app with a work profile, such as Island or Shelter | no. Molt shows a note |
| CA certificates, VPN apps, a plain device admin such as Find My Device | no. They create no owner record |

The last line follows from Android's source: `OwnersData.dump` prints an owner only when one is registered. Android can still show "This device may be monitored" for a certificate. That message has nothing to do with this check.

## Find the app

```powershell
py -3 molt-cli.py owners
```

It changes nothing. Without Molt, this command shows the same record:

```powershell
adb shell dpm list-owners
```

ColorOS 17 on the OnePlus Pad Pro printed nothing for this command on 2026-12-30. Standard Android always prints at least `no owners`. Molt then uses `dumpsys user`, which holds "Device managed" and "Has profile owner". This command shows the same lines by hand:

```powershell
adb shell "dumpsys device_policy | grep -iE -A4 '(device|profile) owner'; dumpsys user | grep -iE 'device managed|profile owner'"
```

| Output of `dpm list-owners` | Meaning |
| --- | --- |
| `no owners` | No app owns the device |
| `User  0: admin=<package>/...,DeviceOwner` | This app owns the whole device |
| `User  0: admin=<package>/...,ProfileOwner` | This app owns the main user |
| `User 10: admin=<package>/...,ManagedProfileOwner(...)` | This app owns a work profile only |

## Solve it on your own device

Try these in order. After each one, run `owners` again.

1. **Open the named app** and look for a setting that ends its device owner, admin or work mode. Apps such as Dhizuku and OwnDroid have one. This is the clean way.
2. **Remove a work profile** that you no longer need: Settings > Accounts, or Settings > Security, then the entry for the work profile. This deletes the apps and data inside the profile.
3. **Keep the app and confirm it.** If you installed it yourself and want to keep it:
   ```powershell
   py -3 molt-cli.py owners --confirm-own-device <package>
   ```
   Molt records this for this device and this app only. It refuses known company apps.
4. **The app is a part of the ROM or cannot be found.** Do not remove it. Report the output of `owners` in an issue.

Do not try to force the owner away with `dpm remove-active-admin`. Android accepts it only for test builds of an app. A factory reset is the last way, and it deletes everything on the device.

On a device of a company or school, stop and ask its IT department.

## Prevent it

- Do not run `dpm set-device-owner` or `dpm set-profile-owner` commands from guides unless you know the app and how to undo it.
- Do not sign in to a work account that asks to manage the whole device.
- Before you uninstall an owner app, end its owner mode in the app first.

## In the app (planned)

The setup wizard runs this check by itself after the device is authorized. When it finds an owner, one card shows the app's name and icon, the table row above that applies, and these buttons:

| Button | Action |
| --- | --- |
| Open this app on the device | Starts the owner app over ADB |
| Check again | Repeats the check |
| This is my own device | Shows the package name and asks for a tick, then records the confirmation. Hidden for company apps |
| Show details | Shows the two raw answers of Android, without account names |

## Checked devices

| Device | ROM | Date | Output | Result |
| --- | --- | --- | --- | --- |
| OnePlus Pad Pro (OPD2404) | ColorOS 17.0.0.101(CN01) | 2026-12-30 | `Device Owner Type: -1`, `Has PO:` with nothing after it, no owner line in `dumpsys user` | Not managed. cndebloat 1.0.1 stopped because it matched the words "Device Owner" |

The output is a test in `tests/test_owners.py`.
