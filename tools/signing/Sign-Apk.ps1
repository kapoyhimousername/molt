<#
.SYNOPSIS
  Signs the Android app with the Molt certificate. Run on your own PC. It needs no Android tools.

.DESCRIPTION
  Writes an APK signature of scheme 2, which every Android version of Molt (11 and newer) checks. Then it reads the file again and compares the digest and the signature.
  Android accepts an update only with the same certificate, so sign every release with the same one and keep its .pfx backup.

.PARAMETER Apk
  app-release-unsigned.apk from the download "molt-android" of a CI run.

.PARAMETER Out
  The signed file. The default is Molt-android.apk beside the first one.

.PARAMETER Thumbprint
  Which certificate to use. Leave it out to use the Molt certificate in your store.

.PARAMETER Pfx
  Only for the test on the build server: a certificate file in place of the store.
#>
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Apk, [string]$Out, [string]$Thumbprint, [string]$Pfx, [string]$PfxPassword)
$ErrorActionPreference = 'Stop'
$Subject = 'CN=Vince Retutal, L=Cebu, C=PH, E=varetutalisawesome@gmail.com'

Add-Type -TypeDefinition @'
using System; using System.Collections.Generic; using System.IO; using System.Security.Cryptography;
public static class MoltApk {
    static byte[] U32(long n) { return new byte[] { (byte)n, (byte)(n >> 8), (byte)(n >> 16), (byte)(n >> 24) }; }
    static byte[] U64(long n) { return Join(U32(n & 0xFFFFFFFFL), U32(n >> 32)); }
    static byte[] Join(params byte[][] parts) { MemoryStream m = new MemoryStream(); foreach (byte[] p in parts) m.Write(p, 0, p.Length); return m.ToArray(); }
    static byte[] Lp(params byte[][] parts) { byte[] b = Join(parts); return Join(U32(b.Length), b); }
    static byte[] Part(byte[] a, long from, long to) { byte[] r = new byte[to - from]; Array.Copy(a, from, r, 0, to - from); return r; }
    static long Read(byte[] a, long at) { return a[at] | (long)a[at + 1] << 8 | (long)a[at + 2] << 16 | (long)a[at + 3] << 24; }
    static long End(byte[] apk) { for (long i = apk.Length - 22; i >= 0 && i > apk.Length - 65558; i--) if (Read(apk, i) == 0x06054B50) return i; throw new Exception("This file is no APK."); }
    static bool Has(byte[] apk, long directory) { return directory > 32 && System.Text.Encoding.ASCII.GetString(apk, (int)directory - 16, 16) == "APK Sig Block 42"; }

    // The digest of the three parts of the file, in pieces of 1 MB. The end record counts as if the signature were not there.
    static byte[] Digest(byte[] files, byte[] directory, byte[] end) {
        List<byte[]> all = new List<byte[]>();
        using (SHA256 sha = SHA256.Create()) {
            foreach (byte[] part in new byte[][] { files, directory, end })
                for (int at = 0; at < part.Length; at += 1048576) { int n = Math.Min(1048576, part.Length - at); all.Add(sha.ComputeHash(Join(new byte[] { 0xA5 }, U32(n), Part(part, at, at + n)))); }
            return sha.ComputeHash(Join(new byte[] { 0x5A }, U32(all.Count), Join(all.ToArray())));
        }
    }
    static byte[] Der(int tag, params byte[][] parts) {
        byte[] b = Join(parts); byte[] n = b.Length < 128 ? new byte[] { (byte)b.Length } : b.Length < 256 ? new byte[] { 0x81, (byte)b.Length } : new byte[] { 0x82, (byte)(b.Length >> 8), (byte)b.Length };
        return Join(new byte[] { (byte)tag }, n, b);
    }
    public static byte[] PublicKey(byte[] rsa) { return Der(0x30, Der(0x30, new byte[] { 6, 9, 0x2A, 0x86, 0x48, 0x86, 0xF7, 0x0D, 1, 1, 1, 5, 0 }), Der(3, new byte[] { 0 }, rsa)); }

    public static byte[] SignedData(byte[] apk, byte[] cert) {
        long end = End(apk), directory = Read(apk, end + 16);
        if (Has(apk, directory)) throw new Exception("This APK has a signature already. Use app-release-unsigned.apk.");
        byte[] digest = Digest(Part(apk, 0, directory), Part(apk, directory, end), Part(apk, end, apk.Length));
        return Join(Lp(Lp(U32(0x0103), Lp(digest))), Lp(Lp(cert)), Lp());
    }
    public static byte[] Write(byte[] apk, byte[] data, byte[] signature, byte[] publicKey) {
        long end = End(apk), directory = Read(apk, end + 16);
        byte[] signer = Join(Lp(data), Lp(Lp(U32(0x0103), Lp(signature))), Lp(publicKey));
        byte[] value = Lp(Lp(signer)), pair = Join(U64(value.Length + 4), U32(0x7109871A), value);
        long size = pair.Length + 24;
        byte[] block = Join(U64(size), pair, U64(size), System.Text.Encoding.ASCII.GetBytes("APK Sig Block 42"));
        byte[] tail = Part(apk, end, apk.Length); Array.Copy(U32(directory + block.Length), 0, tail, 16, 4);
        return Join(Part(apk, 0, directory), block, Part(apk, directory, end), tail);
    }
    // Reads a signed file the way Android does: the digest in the signature has to fit to the file.
    public static byte[][] Check(byte[] apk) {
        long end = End(apk), directory = Read(apk, end + 16);
        if (!Has(apk, directory)) throw new Exception("The signature is missing.");
        long start = directory - 8 - Read(apk, directory - 24), at = start + 8 + 12 + 8;
        long n = Read(apk, at); byte[] data = Part(apk, at + 4, at + 4 + n); at += 4 + n + 12;
        n = Read(apk, at); byte[] signature = Part(apk, at + 4, at + 4 + n);
        byte[] tail = Part(apk, end, apk.Length); Array.Copy(U32(start), 0, tail, 16, 4);
        byte[] now = Digest(Part(apk, 0, start), Part(apk, directory, end), tail);
        for (int i = 0; i < 32; i++) if (data[16 + i] != now[i]) throw new Exception("The digest does not fit to the file.");
        return new byte[][] { data, signature };
    }
}
'@

$Apk = (Resolve-Path $Apk).Path
if (-not $Out) { $Out = Join-Path (Split-Path $Apk) 'Molt-android.apk' }
$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
if ($Pfx) { $cert = New-Object System.Security.Cryptography.X509Certificates.X509Certificate2((Resolve-Path $Pfx).Path, $PfxPassword) }
else {
    $cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object { $_.HasPrivateKey -and $(if ($Thumbprint) { $_.Thumbprint -eq $Thumbprint } else { $_.Subject -eq $Subject }) } | Sort-Object NotAfter -Descending | Select-Object -First 1
    if (-not $cert) { throw 'The Molt signing certificate is not in your store. docs/signing.md, step 1, puts it there.' }
}
$private = [System.Security.Cryptography.X509Certificates.RSACertificateExtensions]::GetRSAPrivateKey($cert)
$public = [System.Security.Cryptography.X509Certificates.RSACertificateExtensions]::GetRSAPublicKey($cert)
if (-not $private) { throw 'This certificate has no RSA key.' }
$sha = [System.Security.Cryptography.HashAlgorithmName]::SHA256
$padding = [System.Security.Cryptography.RSASignaturePadding]::Pkcs1

$bytes = [System.IO.File]::ReadAllBytes($Apk)
$data = [MoltApk]::SignedData($bytes, $cert.RawData)
$signature = $private.SignData($data, $sha, $padding)
[System.IO.File]::WriteAllBytes($Out, [MoltApk]::Write($bytes, $data, $signature, [MoltApk]::PublicKey($cert.PublicKey.EncodedKeyValue.RawData)))

$again = [MoltApk]::Check([System.IO.File]::ReadAllBytes($Out))
if (-not $public.VerifyData($again[0], $again[1], $sha, $padding)) { throw 'The signature does not fit to the certificate.' }
Write-Host "OK   $(Split-Path $Out -Leaf) is signed by $($cert.GetNameInfo('SimpleName', $false))"
Write-Host "Signed app: $Out"
Write-Host "SHA-256:    $((Get-FileHash $Out -Algorithm SHA256).Hash.ToLower())"
