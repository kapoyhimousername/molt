# Signing

Molt uses a self-signed certificate of its publisher. A signature proves that a file came from the owner and was not changed. The build server never sees the certificate.

The installer does not exist yet. Until then, only the preparation below applies. The release steps come with the installer as `docs/releasing.md`.

## Differences to Resolvent

| Resolvent | Molt |
| --- | --- |
| One certificate per program name | One publisher certificate for both programs. A PC that trusts Resolvent also trusts Molt |
| Missing parts show up in the middle of signing | `Test-SigningSetup.ps1` checks everything first and names the step that fixes each part |
| The owner compares versions by eye | Planned for the release script: it stops when the version of the app, the installer and the repository copy differ, and it compares the checksum of the build |

## Before you start

You need a Windows 11 PC and the ZIP of this repository, unpacked to `Documents\molt`: on the repository page, choose **Code**, then **Download ZIP**.

Open **Windows PowerShell** (Start, type `PowerShell`, press Enter) and paste:

```powershell
cd "$HOME\Documents\molt\tools\signing"
powershell -NoProfile -ExecutionPolicy Bypass -File .\Test-SigningSetup.ps1
```

| Last line | Next step |
| --- | --- |
| `Ready to sign.` | Nothing to do |
| `Not ready: ...` | Each `MISSING` line names the step below. Do these steps, then paste the block again |
| `cannot find path` | The folder has another name. Look in Documents and change the first line |

## Step 1: the certificate

Choose the row that fits.

| Situation | What to do |
| --- | --- |
| This PC signed Resolvent before | Nothing. The check shows `OK` |
| Another PC signed Resolvent before | Step 1a |
| There is no certificate yet | Step 1b |

### Step 1a: copy the certificate to this PC

1. Copy `Resolvent-signing.pfx` from the USB drive or Google Drive to Downloads.
2. Paste this and type the password of the file:
   ```powershell
   Import-PfxCertificate -FilePath "$HOME\Downloads\Resolvent-signing.pfx" -CertStoreLocation Cert:\CurrentUser\My -Password (Read-Host 'Password of the .pfx' -AsSecureString)
   ```
   A good result shows a thumbprint and `CN=Vince Retutal`.
3. Delete the copy:
   ```powershell
   Remove-Item "$HOME\Downloads\Resolvent-signing.pfx"
   ```

### Step 1b: create the certificate

1. Paste this and type a new password of at least 12 characters twice:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\New-SigningCertificate.ps1
   ```
   A good result starts with `Created the signing certificate.`
2. Save the password in the password manager.
3. Copy `Documents\Publisher signing\Publisher-signing.pfx` to a USB drive and to Google Drive.

Without the `.pfx` file and its password, later versions cannot be signed with the same certificate.

## Step 2: Inno Setup

Install **Inno Setup 6** (6.5 or later, not 7) from [jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php) with the default options.

## Rules

- The `.pfx` file and its password never go into the repository, a chat, an e-mail or the build server.
- `.gitignore` blocks `.pfx`, `.p12`, `.key`, `.pem` and `.cer` files.

## What users will see

- A PC that does not trust the certificate shows a SmartScreen warning for an unknown publisher. **More info**, then **Run anyway** continues. The installer will offer to trust the certificate.
- Smart App Control blocks self-signed programs, trusted or not. Windows Security > App & browser control shows whether it is on.
- [SignPath Foundation](https://signpath.org/) signs open-source projects without a fee. Molt can apply after the repository is public with a release.

## An expired certificate

The certificate is valid for 10 years. Files signed before that stay valid, because each signature has a timestamp. For a new one, run `certmgr.msc`, delete the old certificate under Personal, and do step 1b. Each PC then has to trust the new one.
