<#
.SYNOPSIS
  Signs a Molt build and builds the signed installer. Run on your own PC.

.DESCRIPTION
  0. Compares the version of the build with the version of this copy of the repository, and stops on a difference.
  1. Signs the Android app with Sign-Apk.ps1 and puts it into the build folder.
     Signs Molt.exe and molt-cli.exe in the build folder (the "molt-app-folder" download from a CI run, unzipped).
  2. Builds the installer with Inno Setup, with the publisher certificate inside it so the installer can offer
     to trust it. Inno Setup signs the installer and its uninstaller through Sign-File.ps1.
  3. Checks every signature and prints where the signed installer is.

  Needs Inno Setup 6 (free, https://jrsoftware.org/isdl.php) and the signing certificate in your store
  (made by New-SigningCertificate.ps1, or imported from your .pfx backup).

.PARAMETER BuildDir
  The folder that holds Molt.exe, molt-cli.exe and the _internal folder. The default is Downloads\molt-app-folder.

.PARAMETER Apk
  app-release-unsigned.apk. The default is the one in Downloads\molt-android. The signed copy goes to OutDir and into the installer, so that
  Molt for Windows can install Molt for Android.

.PARAMETER WithoutApk
  Makes an installer without the Android app.

.PARAMETER Thumbprint
  Which certificate to use. Leave it out to use the Molt certificate in your store.

.PARAMETER OutDir
  Where the signed installer goes. The default is installer\output\signed in the repository folder.
#>
[CmdletBinding()]
param(
    [string]$BuildDir = "$HOME\Downloads\molt-app-folder",
    [string]$Apk,
    [switch]$WithoutApk,
    [string]$Thumbprint,
    [string]$Iscc,
    [string]$OutDir
)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = Resolve-Path (Join-Path $here '..\..')
$Subject = 'CN=Vince Retutal, L=Cebu, C=PH, E=varetutalisawesome@gmail.com'

if (-not (Test-Path $BuildDir)) { throw "The folder $BuildDir is missing. Download molt-app-folder from the run Windows app and unpack it in Downloads (docs/releasing.md, step 2)." }
$BuildDir = (Resolve-Path $BuildDir).Path
$programs = 'Molt.exe', 'molt-cli.exe' | ForEach-Object { Join-Path $BuildDir $_ }
foreach ($p in $programs) { if (-not (Test-Path $p)) { throw "$(Split-Path $p -Leaf) is not in $BuildDir." } }
$here_version = [regex]::Match((Get-Content (Join-Path $repo 'src\molt\__init__.py') -Raw), '__version__ = "([^"]+)"').Groups[1].Value
$built_version = (Get-Item $programs[0]).VersionInfo.ProductVersion
if ($here_version -ne $built_version) { throw "The build is version $built_version, this copy of the repository is version $here_version. Download both from the same commit." }

if (-not $Thumbprint) {
    $cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object { $_.Subject -eq $Subject -and $_.NotAfter -gt (Get-Date) -and $_.HasPrivateKey } |
        Sort-Object NotAfter -Descending | Select-Object -First 1
    if (-not $cert) { throw 'The Molt signing certificate is not in your store. docs/signing.md, step 1, puts it there.' }
    $Thumbprint = $cert.Thumbprint
}
if (-not $Iscc) {
    $Iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe", "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") |
        Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $Iscc) { throw 'Inno Setup 6 is not installed (Inno Setup 7 is not used). Get version 6 from https://jrsoftware.org/isdl.php.' }
}

if (-not $OutDir) { $OutDir = Join-Path $repo 'installer\output\signed' }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

if (-not $WithoutApk) {
    if (-not $Apk) { $Apk = Get-ChildItem "$HOME\Downloads\molt-android" -Recurse -Filter app-release-unsigned.apk -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName }
    if (-not $Apk) { throw "app-release-unsigned.apk is missing. Download molt-android from the run Android app and unpack it in Downloads (docs/releasing.md, step 2), or add -WithoutApk." }
    $signedApk = Join-Path $OutDir 'Molt-android.apk'
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $here 'Sign-Apk.ps1') -Apk $Apk -Out $signedApk -Thumbprint $Thumbprint
    if ($LASTEXITCODE -ne 0) { throw 'Signing the Android app failed.' }
    $inside = Join-Path $BuildDir '_internal\molt\data\android'
    New-Item -ItemType Directory -Force -Path $inside | Out-Null
    Copy-Item $signedApk $inside -Force
}
$signOne = Join-Path $here 'Sign-File.ps1'
foreach ($p in $programs) {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $signOne -Path $p -Thumbprint $Thumbprint
    if ($LASTEXITCODE -ne 0) { throw "Signing $(Split-Path $p -Leaf) failed." }
}

$cer = Join-Path $env:TEMP 'Publisher.cer'
Export-Certificate -Cert (Get-Item "Cert:\CurrentUser\My\$Thumbprint") -FilePath $cer -Type CERT | Out-Null

$signTool = "moltsign=powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$signOne`" -Thumbprint $Thumbprint -Path " + '$f'
$file_version = (Get-Item $programs[0]).VersionInfo.FileVersion
& $Iscc "/DAppVersion=$built_version" "/DFileVersion=$file_version" "/DSourceDir=$BuildDir" "/DPublisherCert=$cer" '/DSigned' "/S$signTool" "/O$OutDir" (Join-Path $repo 'installer\molt.iss')
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed with exit code $LASTEXITCODE." }

$setup = Get-ChildItem (Join-Path $OutDir 'Molt-*-setup.exe') | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$bad = @()
foreach ($f in $programs + $setup.FullName) {
    $s = Get-AuthenticodeSignature -FilePath $f
    if (-not $s.SignerCertificate -or $s.SignerCertificate.Thumbprint -ne $Thumbprint -or -not $s.TimeStamperCertificate) { $bad += $f }
    else { Write-Host ("OK   {0}  (Windows status: {1})" -f (Split-Path $f -Leaf), $s.Status) }
}
if ($bad) { throw "Not signed correctly: $($bad -join ', ')" }
Write-Host ''
if (-not $WithoutApk) { Write-Host "Signed app:       $signedApk" }
Write-Host "Signed installer: $($setup.FullName)"
Write-Host "SHA-256: $((Get-FileHash $setup.FullName -Algorithm SHA256).Hash.ToLower())"
Write-Host 'A status of UnknownError only means this PC does not trust the certificate yet. Installing with "Trust the publisher" ticked fixes that.'
