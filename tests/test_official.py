"""Release pages, downloads, certificates and the installation of apps from other developers. Without a network."""
import base64
import hashlib
import io
import json
import struct
import zipfile
import zlib

import pytest

from molt import official
from molt.official import OfficialError

# An empty app, signed by apksigner 37.0.0 with schemes v1, v2 and v3 and a throwaway key. apksigner printed the fingerprint.
REAL_APK = zlib.decompress(base64.b64decode(
    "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"))
REAL_PRINT = "5bbbe198414ab214c15b10b93c2d40b28bac1a509fa7e743d152c1757f58f0c9"

SOLCUBE = next(e for e in official.load()["apps"] if e["id"] == "solcube")
TOOLKIT = next(e for e in official.load()["apps"] if e["id"] == "originos-toolkit")


def answer(entry, **change):
    base = entry["project"] + "/releases/"
    a = {"tag_name": "v1.35.0", "html_url": base + "tag/v1.35.0", "published_at": "2026-12-19T01:56:19Z", "assets": [
        {"name": "originos-toolkit-1.35.0-debug.apk", "size": 17622885, "digest": "sha256:" + "d" * 64, "browser_download_url": base + "download/v1.35.0/originos-toolkit-1.35.0-debug.apk"},
        {"name": "originos-toolkit-1.35.0-release.apk", "size": 1713952, "digest": "sha256:" + "a" * 64, "browser_download_url": base + "download/v1.35.0/originos-toolkit-1.35.0-release.apk"}]}
    a.update(change)
    return lambda url: json.dumps(a).encode()


def test_shipped_list():
    data = official.load()
    assert [e["id"] for e in data["apps"]] == ["solcube", "otweak", "originos-toolkit", "shizuku", "shizuku-fork"]
    for e in data["apps"]:
        assert e["api"] == e["project"].replace("https://github.com/", "https://api.github.com/repos/") + "/releases/latest"
        assert e["does"].endswith(".") and e["does"].count(".") == 1
        assert e["brands"] and e["certificate_note"]
        assert len(e["certificate"]) == 64 and int(e["certificate"], 16)


def test_free_apps():
    apps = official.free()
    assert len(apps) == len({e["id"] for e in apps}) >= 30
    for e in apps:
        assert e["package"] == e["id"] and len(e["certificate"]) == 64 and e["does"].endswith(".") and e["project"].startswith("https://f-droid.org/packages/")
        assert set(e.get("code_ends", {"arm64-v8a": ""})) >= {"arm64-v8a"}


def test_the_file_for_the_processor():
    vlc = official.find("org.videolan.vlc")
    said = json.dumps({"packageName": "org.videolan.vlc", "suggestedVersionCode": 13070208, "packages": [{"versionName": "3.7.2", "versionCode": c} for c in (13070208, 13070207, 13070206, 13070205)] + [{"versionName": "3.8.0", "versionCode": 13080006}]}).encode()
    r = official.latest(vlc, lambda url: said, "arm64-v8a")
    assert r["apk"] == "https://f-droid.org/repo/org.videolan.vlc_13070206.apk" and r["version"] == "3.7.2" and r["size"] == 0
    with pytest.raises(OfficialError, match="processor"):
        official.latest(vlc, lambda url: said, "riscv64")
    gallery = official.latest(official.find("org.fossify.gallery"), lambda url: json.dumps({"suggestedVersionCode": 50, "packages": [{"versionName": "1.14.3", "versionCode": 50}]}).encode())
    assert gallery["apk"].endswith("/org.fossify.gallery_50.apk")
    with pytest.raises(OfficialError, match="unexpected answer"):
        official.latest(vlc, lambda url: b"[]")


def test_latest_takes_the_release_file_only():
    r = official.latest(TOOLKIT, answer(TOOLKIT))
    assert (r["version"], r["size"], r["sha256"], r["date"]) == ("1.35.0", 1713952, "a" * 64, "2026-12-19")
    assert r["apk"].endswith("-release.apk") and r["page"].endswith("/tag/v1.35.0")


@pytest.mark.parametrize("change, words", [
    ({"assets": []}, "0 matching"),
    ({"html_url": "https://example.com/x"}, "outside the project"),
    ({"assets": [{"name": "originos-toolkit-1.0-release.apk", "size": 5, "browser_download_url": "https://github.com/other/app/releases/download/v1/a.apk"}]}, "outside the project"),
    ({"assets": [{"name": "originos-toolkit-1.0-release.apk", "size": 10 ** 10, "browser_download_url": TOOLKIT["project"] + "/releases/download/v1/a.apk"}]}, "size"),
    ({"assets": None}, "unexpected form"),
])
def test_latest_refuses(change, words):
    with pytest.raises(OfficialError, match=words):
        official.latest(TOOLKIT, answer(TOOLKIT, **change))


def test_latest_without_a_checksum():
    a = {"name": "originos-toolkit-1.0-release.apk", "size": 5, "digest": None, "browser_download_url": TOOLKIT["project"] + "/releases/download/v1/a.apk"}
    assert official.latest(TOOLKIT, answer(TOOLKIT, assets=[a]))["sha256"] == ""
    with pytest.raises(OfficialError, match="unexpected form"):
        official.latest(TOOLKIT, lambda url: b"<html>")


def test_only_known_servers_are_opened():
    for good in ("https://f-droid.org/repo/a.apk", "https://github.com/a/b", "https://api.github.com/x", "https://release-assets.githubusercontent.com/x"):
        assert official._allowed(good)
    for bad in ("http://github.com/a", "https://github.com.example.com/a", "https://evilgithubusercontent.com/a", "file:///etc/passwd", "https://f-droid.org.example.com/a"):
        assert not official._allowed(bad)
        with pytest.raises(OfficialError):
            official._open(bad)
    with pytest.raises(OfficialError, match="does not know"):
        official._Redirects().redirect_request(None, None, 302, "", {}, "https://example.com/a.apk")


def release(data, **change):
    r = {"id": "solcube", "version": "6.2/6", "apk": "https://github.com/x", "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    return dict(r, **change)


def test_download(tmp_path):
    path = official.download(release(REAL_APK), str(tmp_path), lambda url: io.BytesIO(REAL_APK))
    assert path == str(tmp_path / "solcube-6.2_6.apk") and (tmp_path / "solcube-6.2_6.apk").read_bytes() == REAL_APK


@pytest.mark.parametrize("change, words", [({"size": 100}, "larger"), ({"size": len(REAL_APK) + 1}, "of %d bytes" % (len(REAL_APK) + 1)), ({"sha256": "0" * 64}, "checksum")])
def test_download_deletes_a_wrong_file(tmp_path, change, words):
    with pytest.raises(OfficialError, match=words):
        official.download(release(REAL_APK, **change), str(tmp_path), lambda url: io.BytesIO(REAL_APK))
    assert list(tmp_path.iterdir()) == []


def test_download_refuses_a_page(tmp_path):
    with pytest.raises(OfficialError, match="not an APK"):
        official.download(release(b"<html>"), str(tmp_path), lambda url: io.BytesIO(b"<html>"))

    class Broken(io.BytesIO):
        def read(self, *a):
            raise ConnectionResetError("reset")
    with pytest.raises(OfficialError, match="ended early"):
        official.download(release(REAL_APK), str(tmp_path), lambda url: Broken())
    assert list(tmp_path.iterdir()) == []


# ---------------------------------------------------------------- certificates

def part(data):
    return struct.pack("<I", len(data)) + data


def scheme(number, *certs):
    signers = b"".join(part(part(part(b"digests") + part(part(c) + part(b"second in the chain")) + part(b"")) + part(b"signatures") + part(b"key")) for c in certs)
    value = part(signers)
    return struct.pack("<QI", len(value) + 4, number) + value


def apk(tmp_path, *pairs, magic=official.BLOCK_MAGIC, comment=b""):
    """A ZIP file with a signature block before its central directory."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("a", "b")
        z.comment = comment
    data, end = out.getvalue(), 22 + len(comment)
    at = struct.unpack_from("<I", data, len(data) - end + 16)[0]
    body = b"".join(pairs)
    size = struct.pack("<Q", len(body) + 24)
    block = size + body + size + magic if pairs else b""
    tail = bytearray(data[at:])
    struct.pack_into("<I", tail, len(tail) - end + 16, at + len(block))
    path = tmp_path / "made.apk"
    path.write_bytes(data[:at] + block + bytes(tail))
    return str(path)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def test_certificate_of_a_real_apk(tmp_path):
    path = tmp_path / "real.apk"
    path.write_bytes(REAL_APK)
    assert official.certificates(str(path)) == [("v2", REAL_PRINT), ("v3", REAL_PRINT)]
    assert official.certificate(str(path)) == REAL_PRINT
    assert official.package_name(str(path)) == "org.example.moltprobe"


def test_certificate_of_all_schemes(tmp_path):
    padding = struct.pack("<QI", 4 + 5, 0x42726577) + b"\0" * 5
    path = apk(tmp_path, padding, scheme(0x7109871A, b"one"), scheme(0xF05368C0, b"one"), scheme(0x1B93AD61, b"one"), comment=b"a comment PK\x05\x06")
    assert official.certificates(path) == [("v2", sha(b"one")), ("v3", sha(b"one")), ("v3.1", sha(b"one"))]
    assert official.certificate(path) == sha(b"one")


def test_a_second_certificate_cannot_hide(tmp_path):
    # Android would use the v3 signer. A reader that stops at v2 would show the known certificate.
    for pairs in ([scheme(0x7109871A, b"known"), scheme(0xF05368C0, b"other")], [scheme(0x7109871A, b"known", b"other")], [scheme(0x7109871A, b"known"), scheme(0x7109871A, b"other")]):
        with pytest.raises(OfficialError, match="2 different certificates"):
            official.certificate(apk(tmp_path, *pairs))


def test_missing_and_damaged_signatures(tmp_path):
    for path in (apk(tmp_path), apk(tmp_path, scheme(0x7109871A, b"c"), magic=b"x" * 16), apk(tmp_path, scheme(0x12345678, b"c"))):
        with pytest.raises(OfficialError, match="no signature"):
            official.certificate(path)
    for bad in (struct.pack("<QI", 900, 0x7109871A), struct.pack("<QI", 8, 0x7109871A) + part(b"")[:4], struct.pack("<QI", 12, 0x7109871A) + part(b"\xff\0\0\0"), b"\1\2"):
        with pytest.raises(OfficialError, match="damaged|no signature"):
            official.certificate(apk(tmp_path, bad))
    path = tmp_path / "text.apk"
    path.write_bytes(b"no zip")
    with pytest.raises(OfficialError, match="not an APK"):
        official.certificate(str(path))
    with pytest.raises(OfficialError, match="manifest"):
        official.package_name(str(path))


def test_verify(tmp_path):
    path = tmp_path / "real.apk"
    path.write_bytes(REAL_APK)
    entry = {"name": "Probe", "package": "org.example.moltprobe", "certificate": None}
    first = official.verify(entry, str(path))
    assert first == {"certificate": REAL_PRINT, "package": "org.example.moltprobe", "known": False, "confirm": True}
    assert official.verify(entry, str(path), confirmed=REAL_PRINT)["confirm"] is False
    colons = ":".join(REAL_PRINT.upper()[i:i + 2] for i in range(0, 64, 2))
    assert official.verify(dict(entry, certificate=colons), str(path))["known"] is True
    with pytest.raises(OfficialError, match="another certificate"):
        official.verify(dict(entry, certificate="0" * 64), str(path), confirmed=REAL_PRINT)
    with pytest.raises(OfficialError, match="another certificate"):
        official.verify(entry, str(path), confirmed="0" * 64)
    with pytest.raises(OfficialError, match="holds the package"):
        official.verify(SOLCUBE, str(path))


# ---------------------------------------------------------------- installation

class Device:
    def __init__(self, rc=0, out="Performing Streamed Install\nSuccess\n", err="", path="package:/data/app/x/base.apk"):
        self.answer, self.path, self.calls = (rc, out, err), path, []

    def run(self, args, timeout=120):
        self.calls.append(args)
        return self.answer

    def shell(self, command, timeout=120):
        self.calls.append(command)
        return self.path


@pytest.fixture
def real(tmp_path):
    path = tmp_path / "real.apk"
    path.write_bytes(REAL_APK)
    return str(path)


def test_install_for_user_0_and_read_back(real):
    d = Device()
    assert official.install(d, real) == {"ok": True, "package": "org.example.moltprobe"}
    assert d.calls == [["install", "-r", "--user", "0", real], "pm path --user 0 org.example.moltprobe"]
    with pytest.raises(OfficialError, match="not installed"):
        official.install(Device(path=""), real)


@pytest.mark.parametrize("rc, out, err, words", [
    (1, "Performing Streamed Install\n", "adb: failed to install a.apk: Failure [INSTALL_FAILED_UPDATE_INCOMPATIBLE: Existing package dev.suite signatures do not match]", "another signature is installed"),
    (0, "Failure [INSTALL_FAILED_USER_RESTRICTED: Install canceled by user]\n", "", "Install via USB"),
    (1, "", "adb: failed to install a.apk: Failure [INSTALL_FAILED_VERSION_DOWNGRADE]", "newer version"),
    (1, "", "Failure [INSTALL_PARSE_FAILED_MANIFEST_MALFORMED: x]", "cannot read the APK"),
    (1, "", "Failure [INSTALL_FAILED_NEW_REASON]", r"refused the app. \(INSTALL_FAILED_NEW_REASON\)"),
    (1, "", "adb: device offline", "device offline"),
    (0, "", "", "no reason"),
])
def test_install_failures(real, rc, out, err, words):
    with pytest.raises(OfficialError, match=words):
        official.install(Device(rc, out, err), real)
