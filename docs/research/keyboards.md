# Can Molt turn off the preinstalled Chinese keyboards?

Yes, when a tested replacement exists. Android does not demand a system keyboard on the lock screen. It demands a keyboard whose service has `directBootAware=true`. Gboard, SwiftKey and SwiftKey Beta have it. The secure keyboards are a separate matter, and vivo's should stay.

Basis: Android 17 source, older vendor sources, dumps and user reports, collected on 2026-12-30 before the device tests. The tests showed later which keyboards start before the first unlock: Gboard and SwiftKey Beta on the OnePlus Pad Pro, and vivo Keyboard Pro, Baidu and Gboard on the vivo X100s Pro ([devices.md](../devices.md)). Turning a preinstalled keyboard off was not tried on a device.

## 1. How Android picks the keyboard before the first unlock

- Android builds a list of all keyboards. While the user is locked, it drops every keyboard without `directBootAware` ([RawInputMethodMap](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android17-release/services/core/java/com/android/server/inputmethod/RawInputMethodMap.java)). The filter does not ask whether the app is a system app.
- When the selected keyboard was dropped, `getMostApplicableDefaultIME` picks another enabled one. It prefers system keyboards ([InputMethodInfoUtils](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android17-release/services/core/java/com/android/server/inputmethod/InputMethodInfoUtils.java)).
- When no enabled keyboard is left, Android enables suitable system keyboards again ([InputMethodManagerService](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android17-release/services/core/java/com/android/server/inputmethod/InputMethodManagerService.java)). It cannot see a package turned off with `pm disable-user`. Then no keyboard appears.
- Choices made before the unlock are temporary. The saved choice returns afterwards ([SecureSettingsWrapper](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android17-release/services/core/java/com/android/server/inputmethod/SecureSettingsWrapper.java)).
- Force-stopping the selected keyboard makes Android choose another. Molt must never stop, restrict or silence the replacement.
- `encryptionAware` is the old name. Android 17 prints only `directBootAware`.

A Fairphone 3 owner had this lockout. Gboard was disabled, other keyboards did not start before the unlock, and a USB keyboard opened the phone ([thread](https://forum.fairphone.com/t/after-rebooting-keyboard-doesnt-load-so-i-cant-enter-password/54458)).

## 2. The replacements

| Keyboard | Direct boot | Evidence |
| --- | --- | --- |
| Gboard | yes | [Dump from Android 17 (API 37)](https://github.com/SloopWorks/DroidBridge/blob/a7e9bd2dcff1723eae8b9dc8f4b0e55b00fff9c0/verification/hidden-ime/qa/final-api37-on/panel-on-1-input-method.txt) |
| SwiftKey | yes | [Manifest of 8.10.20.3](https://github.com/Windows81/SwiftKey-Decompilation/blob/95a5e8136b6b428e00976cc51ff4a254caaf249f/resources/AndroidManifest.xml), an old version |
| SwiftKey Beta | yes | Device test on the OnePlus Pad Pro, 2026-12-30 |

I found no official statement from Google or Microsoft. The value belongs to the app, so a downloaded Gboard keeps it. The dump shows a preinstalled Gboard. The difference for a downloaded one is that Android prefers system keyboards when it has to choose.

The flag is not enough. In 2025 SwiftKey lost its Enter key on the Galaxy S25 lock screen, fixed in 9.10.56.18 ([SamMobile](https://www.sammobile.com/2025/04/09/microsoft-rolls-out-fix-for-the-swiftkey-galaxy-s25-lock-screen-bug/)). In 2019 a Gboard update crashed and locked people out ([PhoneArena](https://www.phonearena.com/news/gbord-crash-locks-out-android-users_id121181)). Two working keyboards are safer than one.

[UAD-ng](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation/blob/main/resources/assets/uad_lists.json) also reports that Infinix phones show no keyboard after a restart without the preinstalled one, even with another installed. Vendors can break the standard rule.

## 3. Lock types and secure keyboards

PIN and pattern do not need a keyboard app on standard Android. A text password does ([password view](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android17-release/packages/SystemUI/src/com/android/keyguard/KeyguardPasswordViewController.java)).

- **Xiaomi:** The MIUI 12 lock screen draws its own letter keyboard ([layout](https://github.com/mooseIre/arsc_compare/blob/3df667d4e4d4924e11cbcfd9df29346a3c259e32/MiuiSystemUI/umi/layout/keyguard_password_view.xml)). HyperOS is not confirmed.
- **ColorOS 17 and OriginOS 7:** I found no proof of what their lock screens use for text passwords.

Secure keyboards take over password fields inside apps:

- **Xiaomi, `com.miui.securityinputmethod`:** When it is missing, the chosen keyboard stays ([source](https://github.com/chrmhoffmann/miui-services/blob/fba6b27f43ee39c1a5d5a62d1dcfb45246eddb27/sources/com/android/server/inputmethod/SecurityInputMethodSwitcher.java)). Setting: `secure enable_miui_security_ime`.
- **OPPO and OnePlus, `com.oplus.securitykeyboard`:** The Android 10 source checks whether it exists and otherwise uses the normal keyboard ([source](https://github.com/dstmath/OppoFramework/blob/ebe39acabf5eae49f5f991c5ce677d62b683f1b6/A92s_10_0_0/src/main/java/com/android/server/inputmethod/ColorInputMethodManagerService.java)). Setting there: `secure security_window`. ColorOS 17 may differ.
- **vivo, `com.vivo.secime.service`:** Do not turn it off. The source, from an older version, notes once that it exists and does not clear that note until a restart ([source](https://github.com/imwangwang/vivo-service/blob/14edba76f19c60a2091b8207ee4f33576a08b27d/com/android/server/inputmethod/VivoInputMethodManagerServiceImpl.java)). Password fields could then have no keyboard. A user also lost PIN entry in payment apps ([issue 6](https://github.com/beebom-team/android-debloat-prompt/issues/6)). The setting `secure vivo_secure_input_method` set to `0` turns the switching off in that source and is the gentler way.

I found no tests for Chinese banking apps without the system's secure keyboard.

## 4. Preinstalled keyboards

`keyboards.json` holds 23 packages. In short:

- **Ordinary keyboards** from Sogou, Baidu, iFlytek and vivo can go when a replacement passed the test in section 6.
- **`com.vivo.ai.ime.nex`** is the stock keyboard on an OriginOS 7 device ([report](https://github.com/Hermeneuticus-of-things/dted/blob/467f4dbfbf7433698ef1441a31927997676b8b6a/android/docs/ANDROID_USABILITY_COMPARISON.md)).
- **Xiaomi:** One user removed Baidu and Sogou over ADB after installing Gboard. Another froze the built-in one and had no keyboard after a restart ([V2EX](https://www.v2ex.com/t/793511)).
- **The owner's tablet** already has `com.sohu.inputmethod.sogouoem` removed, SwiftKey Beta selected and Gboard enabled. It had been running for 4.8 days at the snapshot. The lock type is not recorded.

## 5. Read-only checks

| Question | Command | Read |
| --- | --- | --- |
| Selected keyboard | `settings get secure default_input_method` | component name |
| Enabled keyboards | `ime list -s` | one name per line |
| All keyboards with details | `ime list -a` | `directBootAware=true` in the `Service:` part |
| Second source | `cmd package query-services --user 0 -a android.view.InputMethod` | same field |
| Lock type | `dumpsys lock_settings` | `CredentialType:` NONE, PATTERN, PIN or PASSWORD under `User 0` |
| No lock at all | `locksettings get-disabled` | true or false |
| Unlocked yet | `am get-started-user-state 0` | RUNNING_LOCKED or RUNNING_UNLOCKED |

Traps:

- The line is `enabled=true exported=true directBootAware=true`. Read it inside the block of the exact component.
- Do not use the app-wide flags in `dumpsys package`. In the Gboard dump, Google's speech app has the partial direct boot flag, while its own input service says `directBootAware=false`.
- Voice input services are also listed as keyboards. Accept only known replacements.
- `ime list` hides unusable keyboards while the user is locked. **After a restart and before the unlock, `ime list -s` therefore shows exactly which enabled keyboards Android offers there.** This is the best automatic proof.
- Never run `ime reset`. It returns to the system's own choice.
- Never use `locksettings verify`. It needs the user's password and counts failed attempts.

## 6. Procedure for Molt

1. Read all values. **Stop** when no replacement has `directBootAware=true`, or when the output cannot be parsed.
2. Read the lock type. With PASSWORD, every step below is required. With PIN or pattern the lock screen risk is small, yet the test still protects a later change to a password.
3. Ask the user to have a USB keyboard with adapter ready, and to keep the cable connected with USB debugging authorized. Recommend enabling both Gboard and SwiftKey.
4. `ime enable <new>`, then `ime set <new>`. Read the setting back.
5. Ask the user to lock the screen and type the password. Letters, digits, symbols and Enter must work.
6. Restart with the old keyboard still present. Before the unlock, check that the state is RUNNING_LOCKED and that `ime list -s` contains the replacement. The user then unlocks and confirms which keyboard appeared.
7. `ime disable <old>`, restart, and check again. The package is still there, so Android can bring it back.
8. Only now run `pm disable-user --user 0 <old>`. Turn off one keyboard at a time.
9. Restart a last time with the cable connected and check as in step 6. **Keep USB debugging on until this passes.**
10. Record the result with the versions of the ROM and the replacement. Repeat the check after a system update.

Leave secure keyboards out of this flow. Offer their switch in Settings.

When no keyboard appears on the lock screen:

1. **ADB:** `pm enable --user 0 <old>`, or `cmd package install-existing --user 0 <old>` when it was removed. Then `ime enable <old>` and `ime set <old>`. Restart if nothing changes.
2. **USB keyboard** through OTG. It types without a keyboard app and worked in the Fairphone case. A Bluetooth keyboard may not connect before the unlock.
3. **`adb shell input text`** can type the password, though it is then visible in the terminal. Molt should not ask for the password or store it.
4. **Factory reset** erases everything and is the last resort.

ADB can work before the first unlock. The [Android 17 USB code](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android17-release/services/usb/java/com/android/server/usb/UsbDeviceManager.java) adds it whenever USB debugging is on, without asking for an unlock. A new computer cannot be approved on a locked device. Wireless debugging should not be counted on after a restart. Once the user turns USB debugging off, only the USB keyboard remains.

## 7. Must be tested on the devices

1. `directBootAware` of the installed SwiftKey Beta and Gboard.
2. Which keyboard the ColorOS 17 and OriginOS 7 lock screens show for a text password after a restart.
3. Whether the vendor's autostart control blocks a downloaded keyboard before the unlock.
4. Whether ADB answers before the first unlock, and whether `pm enable` works there.
5. Whether a USB keyboard types on the lock screen before the unlock.
6. Password fields in apps after turning off `com.oplus.securitykeyboard`.
7. Banking and payment apps, by the owner.
