import hashlib
import io
import os
import zipfile

import pytest

from molt import adbtools

PKG = """<remotePackage path="platform-tools"><revision><major>%s</major><minor>0</minor><micro>%s</micro></revision>
<channelRef ref="%s"/><archives><archive><complete><size>5</size><checksum type="sha1">ab</checksum>
<url>platform-tools_r%s-linux.zip</url></complete><host-os>linux</host-os></archive></archives></remotePackage>"""


def index(*packages):
    return ("<r>" + "".join(PKG % p for p in packages) + "</r>").encode()


def release(data):
    return {"version": "37.0.3", "url": "https://example.invalid/x.zip", "size": len(data), "sha1": hashlib.sha1(data).hexdigest()}


def archive(names):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n in names:
            z.writestr(n, "x")
    return buf.getvalue()


EXE = "adb.exe" if os.name == "nt" else "adb"


def test_preview_channel_is_skipped():
    xml = index(("37", "4", "channel-2", "37.0.4"), ("37", "3", "channel-0", "37.0.3"), ("36", "9", "channel-0", "36.0.9"))
    assert adbtools.parse_index(xml, "linux")["version"] == "37.0.3"


def test_no_release_for_this_system():
    with pytest.raises(adbtools.AdbSetupError):
        adbtools.parse_index(index(("37", "3", "channel-0", "37.0.3")), "windows")


def test_versions():
    assert adbtools.parse_version("Android Debug Bridge version 1.0.41\nVersion 37.0.3-14100000\n") == "37.0.3"
    assert adbtools.is_older("36.0.10", "37.0.3") and not adbtools.is_older("37.0.10", "37.0.3")


def test_install_replaces_the_old_copy(tmp_path, monkeypatch):
    data = archive(["platform-tools/" + EXE])
    monkeypatch.setattr(adbtools, "_get", lambda url: data)
    target = str(tmp_path / "platform-tools")
    for _ in range(2):
        assert os.path.isfile(adbtools.install(release(data), target))
    assert sorted(os.listdir(tmp_path)) == ["platform-tools"]


def test_wrong_checksum_is_refused(tmp_path, monkeypatch):
    data = archive(["platform-tools/" + EXE])
    monkeypatch.setattr(adbtools, "_get", lambda url: data)
    with pytest.raises(adbtools.AdbSetupError):
        adbtools.install(dict(release(data), sha1="0" * 40), str(tmp_path / "pt"))
    assert os.listdir(tmp_path) == []


def test_archive_cannot_write_outside(tmp_path, monkeypatch):
    data = archive(["../evil", "platform-tools/" + EXE])
    monkeypatch.setattr(adbtools, "_get", lambda url: data)
    with pytest.raises(adbtools.AdbSetupError):
        adbtools.install(release(data), str(tmp_path / "in" / "pt"))
    assert not (tmp_path / "in" / "evil").exists() and not (tmp_path / "evil").exists()
