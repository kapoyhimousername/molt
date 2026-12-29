<#
.SYNOPSIS
  Checks that this PC can sign Molt. Changes nothing. Run it before every release.

.DESCRIPTION
  Prints one line per check with OK or MISSING, and what to do about each missing part. The exit code is 0 when
  everything is ready.
#>
[CmdletBinding()]
param([string]$Subject = 'CN=Vince Retutal, L=Cebu, C=PH, E=varetutalisawesome@gmail.com')
$ErrorActionPreference = 'Stop'
$missing = 0
function Report([bool]$Ok, [string]$What, [string]$Fix) {
    if ($Ok) { Write-Host "OK       $What" }
    else { Write-Host "MISSING  $What"; Write-Host "         $Fix"; $script:missing++ }
}

$cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object { $_.Subject -eq $Subject -and $_.HasPrivateKey } |
    Sort-Object NotAfter -Descending | Select-Object -First 1
Report ($null -ne $cert) 'Signing certificate with its private key' 'docs/signing.md, step 1'
if ($cert) {
    $days = [int]($cert.NotAfter - (Get-Date)).TotalDays
    Report ($days -gt 0) "Certificate valid until $($cert.NotAfter.ToString('yyyy-MM-dd'))" 'It has expired. docs/signing.md, "An expired certificate"'
    if ($days -gt 0 -and $days -lt 180) { Write-Host "         NOTE: it expires in $days days." }
}
$iscc = @("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe", "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") |
    Where-Object { Test-Path $_ } | Select-Object -First 1
Report ([bool]$iscc) 'Inno Setup 6' 'Install version 6 with the default options: https://jrsoftware.org/isdl.php'
$net = $false
foreach ($h in 'timestamp.digicert.com', 'timestamp.sectigo.com') {
    if (-not $net) { try { $c = New-Object Net.Sockets.TcpClient; $net = $c.ConnectAsync($h, 80).Wait(5000) -and $c.Connected; $c.Close() } catch { $net = $false } }
}
Report $net 'Timestamp server reachable' 'Check the internet connection and the firewall'

Write-Host ''
if ($missing) { Write-Host "Not ready: $missing part(s) missing."; exit 1 }
Write-Host 'Ready to sign.'
exit 0
