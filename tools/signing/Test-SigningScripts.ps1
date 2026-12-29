<#
.SYNOPSIS
  Tests the signing scripts on the build server with a throwaway certificate. Not for a release.
#>
$ErrorActionPreference = 'Stop'
if (-not $env:GITHUB_ACTIONS) { throw 'This script is for the build server only. It creates and deletes a certificate.' }
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$tmp = Join-Path $env:RUNNER_TEMP 'molt-signing-test'
$ps = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File')
& powershell.exe @ps (Join-Path $here 'New-SigningCertificate.ps1') -OutDir $tmp -TestPassword 'throwaway-test-password'
if ($LASTEXITCODE -ne 0) { throw 'New-SigningCertificate.ps1 failed.' }
$cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Sort-Object NotBefore -Descending | Select-Object -First 1
try {
    foreach ($f in 'Publisher-signing.pfx', 'Publisher.cer') { if (-not (Test-Path (Join-Path $tmp $f))) { throw "$f was not written." } }
    $exe = Join-Path $tmp 'sample.exe'
    # A program of our own. System files carry a catalog signature of Microsoft, which hides an added one.
    Add-Type -TypeDefinition 'public static class Sample { public static void Main() { } }' -OutputAssembly $exe -OutputType ConsoleApplication
    & powershell.exe @ps (Join-Path $here 'Sign-File.ps1') -Path $exe -Thumbprint $cert.Thumbprint
    if ($LASTEXITCODE -ne 0) { throw 'Sign-File.ps1 failed.' }
    $sig = Get-AuthenticodeSignature $exe
    if ($sig.SignerCertificate.Thumbprint -ne $cert.Thumbprint -or -not $sig.TimeStamperCertificate) { throw 'The sample is not signed correctly.' }
    $out = & powershell.exe @ps (Join-Path $here 'Test-SigningSetup.ps1')
    $out | ForEach-Object { Write-Host $_ }
    if (-not ($out -match '^OK\s+Signing certificate')) { throw 'Test-SigningSetup.ps1 does not find the certificate.' }
}
finally { Remove-Item "Cert:\CurrentUser\My\$($cert.Thumbprint)" -ErrorAction SilentlyContinue }
Write-Host 'The signing scripts work.'
exit 0
