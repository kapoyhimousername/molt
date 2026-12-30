# Releasing

The build server makes the program folder and an unsigned installer for every change. Signing happens on your PC, because the certificate never leaves it.

## Before you start

1. Do the steps in [signing.md](signing.md) once. `Test-SigningSetup.ps1` has to end with `Ready to sign.`
2. Set the version in `src/molt/__init__.py`, without `.dev0`, and move the entries of `CHANGELOG.md` under that version. Commit and push to `main`.

## Step 1: download the build

1. Open the repository on GitHub, choose **Actions**, then **Windows app** in the list on the left.
2. Open the newest run of the branch `main`. It needs a green tick.
3. Scroll down to **Artifacts** and click `molt-app-folder`. The browser saves `molt-app-folder.zip` in Downloads.
4. Download the repository from the same commit: open its page, choose **Code**, then **Download ZIP**.
5. Unpack both. This guide uses `Documents\molt` for the repository and `Downloads\molt-app-folder` for the build. `Molt.exe` lies directly in the second folder.

## Step 2: sign

Open **Windows PowerShell** and paste:

```powershell
cd "$HOME\Documents\molt"
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\signing\Sign-Release.ps1 -BuildDir "$HOME\Downloads\molt-app-folder"
```

A good result ends with three lines that start with `OK`, the path of the signed installer and its SHA-256.

| Message | What to do |
| --- | --- |
| `The build is version ..., this copy of the repository is version ...` | Download both again from the same commit |
| `The Molt signing certificate is not in your store` | [signing.md](signing.md), step 1 |
| `Inno Setup 6 is not installed` | [signing.md](signing.md), step 2 |
| `Could not sign ... with a timestamp` | Check the internet connection and run the command again |

### Sign the Android app

1. On the page of the commit, open the run **Android app** and download `molt-android` under **Artifacts**. Unpack it in Downloads.
2. In the same PowerShell window, paste:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\signing\Sign-Apk.ps1 -Apk "$HOME\Downloads\molt-android\release\app-release-unsigned.apk" -Out "$HOME\Documents\molt\installer\output\signed\Molt-android.apk"
```

A good result starts with `OK   Molt-android.apk is signed by Vince Retutal`. The script needs no Android tools. Android accepts an update only from the same certificate, so the backup of the `.pfx` file matters: without it, users have to remove the app before they can install the next version.

## Step 3: try the installer

1. Double-click `Documents\molt\installer\output\signed\Molt-...-setup.exe`.
2. Leave **Trust the publisher certificate on this PC** ticked, press **Next**, **Install** and **Finish**.
3. Molt opens. The loading screen shows three lines with a tick or a sign.
4. Right-click the installer, choose **Properties**, then **Digital Signatures**. The list shows Vince Retutal.

## Step 4: publish

1. On the repository page, choose **Releases**, then **Draft a new release**.
2. Type the version with a `v` as the new tag, for example `v2.0.0`.
3. Add the installer, `Molt-android.apk`, the ZIP of the repository from step 1, and the line with the SHA-256.
4. Press **Publish release**.

The GPL asks for the source code of each version that someone receives. The ZIP of the same commit fulfills that, also while the repository is private.
