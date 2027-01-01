# Releasing

The build server makes the program folder and the Android app for every change on `main`. Signing happens on your PC, because the certificate never leaves it. The whole page takes about 30 minutes the first time and 10 minutes later.

## Step 1: prepare the PC (once)

Do [signing.md](signing.md). It ends when `Test-SigningSetup.ps1` prints `Ready to sign.`

## Step 2: download the five files

All of them have to come from the same commit of `main`. GitHub deletes the build files 3 days after the build. If they are gone, open the two pages below, press **Run workflow** with the branch `main`, press the green button, and wait for the green tick of both runs.

1. In the browser, open <https://github.com/kapoyhimousername/molt/actions/workflows/build.yml?query=branch%3Amain>.
2. Click the newest run with a green tick. Scroll down to **Artifacts** and click `molt-app-folder`. Click `molt-fedora` and `molt-linux` too. They are the versions for Linux.
3. Open <https://github.com/kapoyhimousername/molt/actions/workflows/android.yml?query=branch%3Amain>, click the newest run with a green tick, scroll down to **Artifacts** and click `molt-android`.
4. Open <https://github.com/kapoyhimousername/molt/tree/main>, click the green button **Code**, then **Download ZIP**. The file is called `molt-main.zip`.

## Step 3: unpack

In File Explorer, open **Downloads**. Delete ZIP files and folders of an earlier build first, because Windows calls the new ones `molt-app-folder (1)` and the script then takes the old build. Unpack all five ZIP files. For each one, right-click it, choose **Extract all**, keep the folder that Windows suggests, and click **Extract**.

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
OK   Molt-2.0.1-win-x64-setup.exe  (Windows status: ...)

Signed app:       ...\Documents\molt\installer\output\signed\Molt-android.apk
Signed installer: ...\Documents\molt\installer\output\signed\Molt-2.0.1-win-x64-setup.exe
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
2. Double-click `Molt-2.0.1-win-x64-setup.exe`. Leave **Trust the publisher certificate on this PC** ticked. Press **Next**, **Install** and **Finish**.
3. Molt opens. Connect the device, open **Help**, **Tools** and press **Install** beside "Install Molt on the device".
4. Do the points of the manual, chapter **Test a version**. It says what to look for and what to send.

## Step 6: publish

Do not push to `main` between the build and this step, so that the tag, the programs and the source are the same commit. This shows the commit of the source and of the Windows build:

```powershell
$b = [IO.File]::ReadAllBytes("$HOME\Downloads\molt-main.zip"); [Text.Encoding]::ASCII.GetString($b[-40..-1])
Get-Content "$HOME\Downloads\molt-app-folder\_internal\molt\data\build.json" -Raw
```

1. Open <https://github.com/kapoyhimousername/molt/releases/new>.
2. Click **Choose a tag**, type `v2.0.1` and click **Create new tag: v2.0.1 on publish**. Under **Target**, choose `main`.
3. Title: `Molt 2.0.1`. Text: the first paragraph of `README.md`, the table with the files from its section "Installation", the section `2.0.1` of `CHANGELOG.md`, and the line with the SHA-256.
4. Drag these five files into the field **Attach binaries** and wait until each upload has finished:

   | File | Folder |
   | --- | --- |
   | `Molt-2.0.1-win-x64-setup.exe` | `Documents\molt\installer\output\signed` |
   | `Molt-android.apk` | the same folder. The files in `Downloads\molt-android` do not have the signature of the owner |
   | `molt-android-2.0.1-1.noarch.rpm` | `Downloads\molt-fedora` |
   | `Molt-2.0.1-linux-x86_64.tar.gz` | `Downloads\molt-linux` |
   | `molt-main.zip` | `Downloads`, the ZIP file itself |

5. Press **Publish release**. For someone who cannot open the page, put the files on Google Drive, together with `molt-main.zip`.

The GPL asks for the source code of each version that someone receives. The ZIP of the same commit fulfills that.

## Step 7: check the release

1. The page shows the tag `v2.0.1`, the label **Latest** and five files besides the two "Source code" files of GitHub.
2. The checksum that GitHub shows beside each file equals the one in the text.
3. Correct texts after the release on `dev` and push them to `main`. The tag keeps the state of the release.
4. Delete the build files that are no longer needed, see "Storage of the build server" below.

## Published releases

| Version | Date | Tag and commit | Builds |
| --- | --- | --- | --- |
| 2.0.1 | 2027-01-01 | `v2.0.1`, `e2fb73dc6dfc1326fb917450b431bfcb2e31ca3b` | Actions runs 53025982865 (Windows, Linux) and 53025982856 (Android), and 53025972196 for the emulators. GitHub deletes their files on 2027-01-03 |
| 2.0.0 | 2026-12-31 | `v2.0.0`, `b3498560ab400b8c8427cc4a305e1ac7d44e868a` | Actions runs 52884045779 (Windows, Linux) and 52884048312 (Android). Their files are deleted |

SHA-256 of 2.0.1. Checked on 2027-01-01: the signed app has the content of the build, its certificate is the one below, the signature and the timestamp of the installer are valid, and the packages for Linux equal the build.

| File | Checksum |
| --- | --- |
| `Molt-2.0.1-win-x64-setup.exe` | 0a80c7eddc7ba7c6938c0a225a35170468306f5fff0729ede310c8dee3d504ba |
| `Molt-android.apk` | 941f8b3cdf0fdcc3e6eab19828f4162e71658bfd4ebf52f42edf6570510049b0 |
| `molt-android-2.0.1-1.noarch.rpm` | 0e52d5e44e9a4cd2e6ce764bb863f83cfac2757c8cd4f12b2bd09746cafd38d0 |
| `Molt-2.0.1-linux-x86_64.tar.gz` | 3b52e0863a90df78fd14c5f4f5b377a71a547c5a3f913d7d145211e003eae817 |
| `molt-main.zip` | 032029e24e0808d46806611c1665d07089a2f5c950521d1cea5742576acfa78c |

SHA-256 of 2.0.0:

| File | Checksum |
| --- | --- |
| `Molt-2.0.0-win-x64-setup.exe` | e35196c95275fc65a0c3495affc4fe0d6786118ad7d4fc09a8d3f43d8ed6f39e |
| `Molt-android.apk` | 15d4eb737058227a7a2e1238d23811cf67a296e8f3af458c7385dac66fea3419 |
| `molt-android-2.0.0-1.noarch.rpm` | a979cca9466cbe86ff01e2db55e68c12640b85f6f08dc5e7f6ad8d4acdcac1be |
| `Molt-2.0.0-linux-x86_64.tar.gz` | 7ef93a5f8bebe4c4a69815a79b1751939c66e39f5874a3986f032da58242c852 |
| `molt-main.zip` | 9a2b3f2f06a13fb7edf6b59c1cde32202360f3889cc236ff4c427390da608daa |

The certificate of the Android app has the SHA-256 `a099895852d629e0f79198d35c58cadffd9b4b79a4d4da184e665ec1fd643c95`. Every later version needs the same one.

## Storage of the build server

One build of all programs stores about 390 MB. In a private repository, GitHub Free includes 500 MB of storage and 2,000 minutes per month, and GitHub Pro 1 GB and 3,000 minutes ([source](https://docs.github.com/en/billing/reference/product-usage-included)). All stored files delete themselves after 3 days (`retention-days` in `.github/workflows`). After a release its files are on the release page, so the stored ones can go at once: open <https://github.com/kapoyhimousername/molt/actions>, click a run, and press the bin beside each file under **Artifacts**.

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

A test build has the same number as the release that follows. On Fedora, install the release over it with `sudo dnf reinstall ./molt-android-*.rpm`. On Android, undo all changes in the test app and uninstall it first, because its signature differs. On Windows, install the release over it.
