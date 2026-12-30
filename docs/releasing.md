# Releasing

The build server makes the program folder and the Android app for every change on `main`. Signing happens on your PC, because the certificate never leaves it. The whole page takes about 30 minutes the first time and 10 minutes later.

## Step 1: prepare the PC (once)

Do [signing.md](signing.md). It ends when `Test-SigningSetup.ps1` prints `Ready to sign.`

## Step 2: download the five files

All of them have to come from the same commit of `main`.

1. In the browser, open <https://github.com/kapoyhimousername/molt/actions/workflows/build.yml?query=branch%3Amain>.
2. Click the newest run with a green tick. Scroll down to **Artifacts** and click `molt-app-folder`. Click `molt-fedora` and `molt-linux` too. They are the versions for Linux.
3. Open <https://github.com/kapoyhimousername/molt/actions/workflows/android.yml?query=branch%3Amain>, click the newest run with a green tick, scroll down to **Artifacts** and click `molt-android`.
4. Open <https://github.com/kapoyhimousername/molt/tree/main>, click the green button **Code**, then **Download ZIP**. The file is called `molt-main.zip`.

## Step 3: unpack

In File Explorer, open **Downloads**. For each ZIP, right-click it, choose **Extract all**, keep the folder that Windows suggests, and click **Extract**.

| ZIP | Folder afterwards | Look inside |
| --- | --- | --- |
| `molt-app-folder.zip` | `Downloads\molt-app-folder` | `Molt.exe` and `_internal` |
| `molt-android.zip` | `Downloads\molt-android` | the folders `debug`, `release` and `signed-by-the-build-server` |
| `molt-fedora.zip` | `Downloads\molt-fedora` | one `.rpm` file |
| `molt-linux.zip` | `Downloads\molt-linux` | one `.tar.gz` file |
| `molt-main.zip` | `Downloads\molt-main` | one more folder `molt-main`. Move that inner folder to **Documents** and rename it to `molt`. Replace an older one |

`Documents\molt` then holds `README.md`, `docs` and `tools`.

## Step 4: sign

1. Press the Windows key, type `PowerShell` and press Enter. **Windows PowerShell** opens.
2. Copy both lines, right-click into the window to paste them, and press Enter.

```powershell
cd "$HOME\Documents\molt"
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\signing\Sign-Release.ps1
```

The script signs the Android app, puts it into the program folder, signs the two programs and builds the signed installer. It takes about two minutes. If Windows asks for the password or the permission to use the key, allow it.

A good result looks like this:

```text
OK   Molt-android.apk is signed by Vince Retutal
...
OK   Molt.exe  (Windows status: ...)
OK   molt-cli.exe  (Windows status: ...)
OK   Molt-2.0.0-setup.exe  (Windows status: ...)

Signed app:       ...\Documents\molt\installer\output\signed\Molt-android.apk
Signed installer: ...\Documents\molt\installer\output\signed\Molt-2.0.0-setup.exe
SHA-256: ...
```

| Message | What to do |
| --- | --- |
| `The folder ... is missing` | Step 3. The folder has another name, or `molt-app-folder` lies inside a second folder of the same name |
| `app-release-unsigned.apk is missing` | Step 3, second row |
| `The build is version ..., this copy of the repository is version ...` | Step 2 again, all files from the same commit |
| `The Molt signing certificate is not in your store` | [signing.md](signing.md), step 1 |
| `Inno Setup 6 is not installed` | [signing.md](signing.md), step 2 |
| `Could not sign ... with a timestamp` | Check the internet connection and run the two lines again |

Android accepts an update only from the same certificate. Keep the backup of the `.pfx` file: without it, users have to remove the app before they can install the next version.

## Step 5: try it

1. In File Explorer, open `Documents\molt\installer\output\signed`.
2. Double-click `Molt-2.0.0-setup.exe`. Leave **Trust the publisher certificate on this PC** ticked. Press **Next**, **Install** and **Finish**.
3. Molt opens. Connect the device, open **Help**, **Tools** and press **Install** beside "Install Molt on the device".
4. Do the points of the manual, chapter **Test a version**. It says what to look for and what to send.

## Step 6: publish

1. Open <https://github.com/kapoyhimousername/molt/releases/new>.
2. Click **Choose a tag**, type `v2.0.0` and click **Create new tag: v2.0.0 on publish**. Under **Target**, choose `main`.
3. Title: `Molt 2.0.0`. Text: the first paragraph of `README.md`, the table with the files from its section "Installation", the section `2.0.0` of `CHANGELOG.md`, and the line with the SHA-256.
4. Drag these files into the field **Attach binaries**: `Molt-2.0.0-setup.exe` and `Molt-android.apk` from the folder `signed`, `molt-main.zip` from Downloads, the `.rpm` file from `molt-fedora.zip`, and the `.tar.gz` file from `molt-linux.zip`.
5. Press **Publish release**. While the repository is private, only people with access see the page. Give the files to family and friends another way, for example Google Drive, together with `molt-main.zip`.

The GPL asks for the source code of each version that someone receives. The ZIP of the same commit fulfills that, also while the repository is private.

## Description of the repository

It stands on the right side of the repository page. To change it, open <https://github.com/kapoyhimousername/molt>, click the gear beside **About**, paste the text into **Description** and press **Save changes**.

```text
Molt manages the preinstalled apps of Android phones and tablets. It removes, disables or limits unwanted software from Windows, Linux or the device itself, verifies each change, keeps an undo record, and reapplies approved changes after system updates. Works without root. Tested on OriginOS, ColorOS and HyperOS.
```

Topics that fit: `android`, `adb`, `originos`, `coloros`, `hyperos`, `pyside6`, `jetpack-compose`.

## Linux

The package for Fedora and the folder for other distributions are built before the Android app is signed, so they do not contain it. Molt for Linux takes `Molt-android.apk` from the folder Downloads. To build a package with the signed app inside, copy `Molt-android.apk` to `dist/` of the repository on a Fedora PC and run `packaging/fedora/build.sh`. The first lines of that file name the packages it needs.

## Refresh the data

Apps of others change their versions and sometimes their certificate. Do this before each release:

1. Open <https://github.com/kapoyhimousername/molt/actions/workflows/data.yml>, click **Run workflow**, then the green button.
2. Download the artifacts. `sources` holds `sources.json` with the certificates and file rules, `apps` holds names and categories from Google Play, and `helper` holds the helper for the device.
3. Compare `sources.json` with `src/molt/data/replacements.json` and `official.json`, and take over what changed. `python tools/merge_apps.py apps.json` adds new common apps. The two files of `helper` go to `src/molt/data/helper` when its source changed.

## Before the next version

Set the version in `src/molt/__init__.py`, add a section to `CHANGELOG.md`, run the checks of [testing.md](testing.md), and push `dev` to `main`: `git push origin dev:main`. The build starts by itself. A push starts only the workflows whose files changed. Start the other one by hand on `main`, so that both have a run of the newest commit.
