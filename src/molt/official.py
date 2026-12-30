"""Installs apps of other developers: from their release pages on GitHub (data/official.json) and free apps from F-Droid
(data/replacements.json). Nothing of them is stored in this repository, and no browser is needed.

The order is: latest, download, verify, a yes of the user, install. No function here installs without a call of install().

What the check of the certificate proves: Android accepts an APK only when its content is signed with the key of the
certificate inside it. Molt reads the certificates of all signature blocks, so the pair of checks ties the APK to its developer.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import struct
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "official.json")
FREE = os.path.join(os.path.dirname(DATA), "replacements.json")
MAX_APK = 200 * 1024 * 1024
MAX_ANSWER = 4 * 1024 * 1024
HOSTS = ("github.com", "api.github.com", "f-droid.org")
BLOCK_MAGIC = b"APK Sig Block 42"
SCHEMES = {0x7109871A: "v2", 0xF05368C0: "v3", 0x1B93AD61: "v3.1"}


class OfficialError(Exception):
    """An expected, user-facing error."""


def load():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def free():
    """The free apps from F-Droid, in the same form as the entries of load()."""
    with open(FREE, encoding="utf-8") as f:
        table = json.load(f)
    return [dict(a, package=a["id"], fdroid=table, brands=["any"], min_sdk=a["seen"].get("min_sdk", 0), project=table["page"] % a["id"], releases=table["page"] % a["id"]) for a in table["apps"]]


def find(name):
    """The entry of an app of either list."""
    return next((e for e in load()["apps"] + free() if e["id"] == name), None)


# ---------------------------------------------------------------- network

def _allowed(url):
    p = urllib.parse.urlsplit(url)
    host = (p.hostname or "").lower()
    return p.scheme == "https" and (host in HOSTS or host.endswith(".githubusercontent.com"))


class _Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _allowed(newurl):
            raise OfficialError("The download leads to an address that Molt does not know. Nothing was loaded.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _open(url):
    if not _allowed(url):
        raise OfficialError("The address is neither on GitHub nor on F-Droid: %s" % url)
    accept = "application/vnd.github+json" if "//api." in url else "*/*"
    request = urllib.request.Request(url, headers={"User-Agent": "molt", "Accept": accept})
    try:
        return urllib.request.build_opener(_Redirects).open(request, timeout=60)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise OfficialError("The page has no such file. Try again later.")
        if e.code in (403, 429):
            raise OfficialError("The server allows no more requests for now. Try again in an hour.")
        raise OfficialError("The server answered with error %d." % e.code)
    except (urllib.error.URLError, OSError) as e:
        raise OfficialError("Could not reach the server (%s). Check the internet connection." % e)


def _fetch(url):
    try:
        with _open(url) as r:
            data = r.read(MAX_ANSWER + 1)
    except OSError as e:
        raise OfficialError("The connection ended early (%s). Try again." % e)
    if len(data) > MAX_ANSWER:
        raise OfficialError("The answer of the server is larger than expected.")
    return data


def _latest_free(entry, abi, fetch):
    """The version that F-Droid suggests. An app with one file for each processor names them in code_ends."""
    table = entry["fdroid"]
    try:
        got = json.loads(fetch(table["api"] % entry["id"]))
        codes, code = {int(p["versionCode"]): str(p["versionName"]) for p in got["packages"]}, int(got["suggestedVersionCode"])
        name = codes[code]
    except (ValueError, KeyError, TypeError) as e:
        raise OfficialError("F-Droid gave an unexpected answer about %s (%s)." % (entry["name"], type(e).__name__))
    if entry.get("code_ends"):
        end = entry["code_ends"].get(abi)
        fits = [c for c, n in codes.items() if end and n == name and str(c).endswith(end)]
        if not fits:
            raise OfficialError("F-Droid has no version of %s for the processor of this device (%s)." % (entry["name"], abi or "unknown"))
        code = max(fits)
    return {"id": entry["id"], "name": entry["name"], "version": name, "date": "", "size": 0, "page": table["page"] % entry["id"], "apk": table["file"] % (entry["id"], code), "sha256": ""}


def latest(entry, fetch=_fetch, abi=""):
    """The newest release: id, name, version, date, size (0 when unknown), page, apk (address) and sha256 (empty when the page gives none)."""
    if entry.get("fdroid"):
        return _latest_free(entry, abi, fetch)
    try:
        got = json.loads(fetch(entry["api"]))
        assets = [a for a in got["assets"] if re.fullmatch(entry["asset"], a["name"])]
        if len(assets) != 1:
            raise OfficialError("The newest release of %s has %d matching APK files. Open the release page: %s" % (entry["name"], len(assets), entry["releases"]))
        a, tag = assets[0], str(got["tag_name"])
        release = {"id": entry["id"], "name": entry["name"], "version": re.sub(r"^[vV](?=\d)", "", tag), "date": str(got.get("published_at") or "")[:10],
                   "size": int(a["size"]), "page": str(got["html_url"]), "apk": str(a["browser_download_url"]), "sha256": ""}
        m = re.fullmatch(r"sha256:([0-9a-f]{64})", str(a.get("digest") or "").lower())
        if m:
            release["sha256"] = m.group(1)
    except (ValueError, KeyError, TypeError) as e:
        raise OfficialError("The release page of %s has an unexpected form (%s: %s)." % (entry["name"], type(e).__name__, e))
    # The addresses must belong to the project. An answer that points elsewhere is not used.
    home = entry["project"].lower() + "/releases/"
    if not release["apk"].lower().startswith(home + "download/") or not release["page"].lower().startswith(home):
        raise OfficialError("The release of %s points to an address outside the project. It was not used." % entry["name"])
    if not 0 < release["size"] <= MAX_APK:
        raise OfficialError("The APK of %s has a size of %d bytes. Molt accepts up to %d." % (entry["name"], release["size"], MAX_APK))
    return release


def download(release, folder, opener=_open, progress=None):
    """Loads the APK into the folder and returns its path. A file with a wrong size, checksum or form is deleted.
    progress(loaded, whole) is called at most ten times per second."""
    name = re.sub(r"[^A-Za-z0-9._-]", "_", "%s-%s" % (release["id"], release["version"])) + ".apk"
    path = os.path.join(folder, name)
    os.makedirs(folder, exist_ok=True)
    part, size, digest, told = path + ".part", 0, hashlib.sha256(), 0.0
    try:
        try:
            with opener(release["apk"]) as r, open(part, "wb") as f:
                whole = release["size"] or int((getattr(r, "headers", None) or {}).get("Content-Length") or 0)
                if not 0 < whole <= MAX_APK:
                    raise OfficialError("The server names no size, or a size that no app has. Nothing was loaded.")
                while True:
                    block = r.read(256 * 1024)
                    if not block:
                        break
                    size += len(block)
                    if size > whole:
                        raise OfficialError("The download is larger than the release page says. It was deleted.")
                    digest.update(block)
                    f.write(block)
                    if progress and time.monotonic() - told > 0.1:
                        told = time.monotonic()
                        progress(size, whole)
        except OSError as e:
            raise OfficialError("The download ended early (%s). Try again." % e)
        if size != whole:
            raise OfficialError("The download has %d of %d bytes. It was deleted. Try again." % (size, whole))
        if release["sha256"] and digest.hexdigest() != release["sha256"]:
            raise OfficialError("The download does not match the checksum of the release page. It was deleted.")
        if not zipfile.is_zipfile(part):
            raise OfficialError("The download is not an APK. It was deleted.")
        os.replace(part, path)
    finally:
        if os.path.exists(part):
            os.remove(part)
    return path


# ---------------------------------------------------------------- APK

def _signing_block(f):
    """The APK Signing Block, which lies directly before the central directory of the ZIP file."""
    f.seek(0, os.SEEK_END)
    length = f.tell()
    tail_size = min(length, 65535 + 22)
    f.seek(length - tail_size)
    tail = f.read(tail_size)
    at = len(tail) - 22
    while at >= 0:  # Android takes the last record whose comment ends with the file. So does this loop.
        if tail[at:at + 4] == b"PK\x05\x06" and struct.unpack_from("<H", tail, at + 20)[0] == len(tail) - at - 22:
            break
        at -= 1
    if at < 0:
        raise OfficialError("The file is not an APK.")
    directory = struct.unpack_from("<I", tail, at + 16)[0]
    if directory < 32 or directory > length:
        raise OfficialError("The APK has no signature of scheme v2 or v3.")
    f.seek(directory - 24)
    footer = f.read(24)
    size = struct.unpack_from("<Q", footer)[0]
    if footer[8:] != BLOCK_MAGIC or size < 24 or size + 8 > directory:
        raise OfficialError("The APK has no signature of scheme v2 or v3.")
    f.seek(directory - size - 8)
    block = f.read(size + 8)
    if struct.unpack_from("<Q", block)[0] != size:
        raise OfficialError("The signature block of the APK is damaged.")
    return block[8:-24]


def _part(data, at=0):
    """A value with its length in front. Returns the value and the position behind it."""
    size = struct.unpack_from("<I", data, at)[0]
    if at + 4 + size > len(data):
        raise ValueError("a length is too large")
    return data[at + 4:at + 4 + size], at + 4 + size


def _parts(data):
    at = 0
    while at < len(data):
        value, at = _part(data, at)
        yield value


def certificates(apk_path):
    """The SHA-256 of the certificate of every signer, as a list of (scheme, fingerprint)."""
    found = []
    with open(apk_path, "rb") as f:
        pairs = _signing_block(f)
    try:
        at = 0
        while at < len(pairs):
            size, number = struct.unpack_from("<QI", pairs, at)
            if size < 4 or at + 8 + size > len(pairs):
                raise ValueError("a length is too large")
            if number in SCHEMES:
                for signer in _parts(_part(pairs[at + 12:at + 8 + size])[0]):
                    signed, _ = _part(signer)
                    _digests, behind = _part(signed)
                    first = next(_parts(_part(signed, behind)[0]))  # The first certificate belongs to the signing key.
                    found.append((SCHEMES[number], hashlib.sha256(first).hexdigest()))
            at += 8 + size
    except (struct.error, ValueError, StopIteration) as e:
        raise OfficialError("The signature block of the APK is damaged (%s)." % e)
    if not found:
        raise OfficialError("The APK has no signature of scheme v2 or v3.")
    return found


def certificate(apk_path):
    """The SHA-256 of the one certificate that signs the APK. Several different signers are refused."""
    prints = {p for _scheme, p in certificates(apk_path)}
    if len(prints) != 1:
        raise OfficialError("The APK names %d different certificates. Molt does not install it." % len(prints))
    return prints.pop()


def package_name(apk_path):
    """The package name from the binary AndroidManifest.xml."""
    try:
        with zipfile.ZipFile(apk_path) as z:
            if z.getinfo("AndroidManifest.xml").file_size > 8 * 1024 * 1024:
                raise ValueError("the manifest is too large")
            return _manifest_package(z.read("AndroidManifest.xml"))
    except (zipfile.BadZipFile, KeyError, struct.error, ValueError, IndexError, NotImplementedError, OSError) as e:
        raise OfficialError("The manifest of the APK cannot be read (%s)." % e)


def _manifest_package(data):
    strings, at = [], struct.unpack_from("<H", data, 2)[0]
    while at + 8 <= len(data):
        kind, head, size = struct.unpack_from("<HHI", data, at)
        if size < 8:
            raise ValueError("a length is too small")
        if kind == 0x0001:  # string pool
            count, _styles, flags, start = struct.unpack_from("<IIII", data, at + 8)
            for n in range(min(count, 100000)):
                strings.append((at + start + struct.unpack_from("<I", data, at + head + 4 * n)[0], bool(flags & 0x100)))
        elif kind == 0x0102:  # first start tag, <manifest>
            first, each, count = struct.unpack_from("<HHH", data, at + head + 8)
            for n in range(count):
                space, name, value = struct.unpack_from("<iii", data, at + head + first + each * n)
                if space == -1 and value >= 0 and _text(data, *strings[name]) == "package":
                    return _text(data, *strings[value])
            break
        at += size
    raise ValueError("no package name")


def _text(data, at, utf8):
    if utf8:
        at += 2 if data[at] & 0x80 else 1  # the length in characters
        size = data[at]
        at += 1
        if size & 0x80:
            size, at = (size & 0x7F) << 8 | data[at], at + 1
        return data[at:at + size].decode("utf-8", "replace")
    size = struct.unpack_from("<H", data, at)[0]
    return data[at + 2:at + 2 + 2 * size].decode("utf-16-le", "replace")


def verify(entry, apk, confirmed=""):
    """Compares package name and certificate with the entry. Stops on a difference.

    confirmed is a fingerprint that the user has accepted before. The answer has the keys certificate, package, known and
    confirm. confirm is True when no fingerprint is known: show the fingerprint, ask once, and keep the answer.
    """
    name, got = package_name(apk), certificate(apk)
    if name != entry["package"]:
        raise OfficialError("The APK holds the package %s, not %s. It was not installed." % (name, entry["package"]))
    wanted = (entry.get("certificate") or confirmed or "").replace(":", "").lower()
    if wanted and got != wanted:
        raise OfficialError("The APK of %s is signed with another certificate than expected. It was not installed. Expected %s, found %s." % (entry["name"], wanted, got))
    return {"certificate": got, "package": name, "known": bool(wanted), "confirm": not wanted}


# ---------------------------------------------------------------- installation

READING = {
    "INSTALL_FAILED_ALREADY_EXISTS": "The app is installed already and the device did not replace it.",
    "INSTALL_FAILED_INSUFFICIENT_STORAGE": "The device has not enough free storage.",
    "INSTALL_FAILED_UPDATE_INCOMPATIBLE": "An app with this package name and another signature is installed. Uninstall it first. Its data is lost then.",
    "INSTALL_FAILED_VERSION_DOWNGRADE": "The device has a newer version of the app.",
    "INSTALL_FAILED_OLDER_SDK": "The app needs a newer Android version.",
    "INSTALL_FAILED_DEPRECATED_SDK_VERSION": "The app was made for an Android version that this device does not accept any more.",
    "INSTALL_FAILED_NO_MATCHING_ABIS": "The app does not support the processor of the device.",
    "INSTALL_FAILED_CPU_ABI_INCOMPATIBLE": "The app does not support the processor of the device.",
    "INSTALL_FAILED_USER_RESTRICTED": "The device refuses installations over USB. Unlock it, allow \"Install via USB\" in the developer options, and confirm the question on the screen.",
    "INSTALL_FAILED_ABORTED": "The installation was refused on the device, or nobody confirmed the question on the screen. Unlock the device and try again.",
    "INSTALL_FAILED_VERIFICATION_FAILURE": "The app check of the device refused the app. Look at the message on the screen.",
    "INSTALL_FAILED_VERIFICATION_TIMEOUT": "The app check of the device gave no answer. Connect the device to the internet and try again.",
    "INSTALL_FAILED_REJECTED_BY_BUILDTYPE": "The device refuses this kind of app.",
    "INSTALL_FAILED_MISSING_SHARED_LIBRARY": "The app needs a library that the device does not have.",
    "INSTALL_FAILED_MISSING_SPLIT": "The APK is only one part of the app.",
    "INSTALL_FAILED_DUPLICATE_PERMISSION": "Another installed app already defines a permission of this app.",
    "INSTALL_FAILED_CONFLICTING_PROVIDER": "Another installed app already uses a name of this app.",
    "INSTALL_PARSE_FAILED_NO_CERTIFICATES": "The signature of the APK is not valid. Do not use this file.",
    "INSTALL_PARSE_FAILED_INCONSISTENT_CERTIFICATES": "The signature of the APK is not valid. Do not use this file.",
    "INSTALL_FAILED_INVALID_APK": "The APK is damaged.",
    "INSTALL_FAILED_INTERNAL_ERROR": "The device had an internal error. Restart it and try again.",
}


def read_failure(text):
    """One clear sentence for the answer of "adb install", with the code of the device."""
    m = re.search(r"\b(INSTALL_[A-Z_]+)\b", text or "")
    if m:
        code = m.group(1)
        meaning = READING.get(code) or ("The device cannot read the APK." if code.startswith("INSTALL_PARSE_FAILED") else "The device refused the app.")
        return "%s (%s)" % (meaning, code)
    lines = [x.strip() for x in (text or "").splitlines() if x.strip()]
    return "The installation failed: %s" % (lines[-1][:300] if lines else "adb gave no reason.")


def install(device, apk):
    """Installs the APK for user 0 like "adb install -r" and reads the result back. Raises OfficialError when it failed."""
    package = package_name(apk)
    rc, out, err = device.run(["install", "-r", "--user", "0", apk], timeout=600)
    text = "%s\n%s" % (out, err)
    if rc != 0 or not re.search(r"^Success\s*$", text, re.M):
        raise OfficialError(read_failure(text))
    if "package:" not in device.shell("pm path --user 0 " + package):
        raise OfficialError("The device reports success, but %s is not installed." % package)
    return {"ok": True, "package": package}
