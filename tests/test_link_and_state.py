"""Connections, the log, and the reading of changes that are in place."""
import json
import re
from pathlib import Path

import pytest

from molt import core, link, present

DEVICES = """List of devices attached
R5CT1234ABC            device product:OPD2404 model:OPD2404 device:OP60 transport_id:1
192.168.1.24:37313     device product:OPD2404 model:OPD2404 device:OP60 transport_id:2
adb-R5CT1234ABC-aB3dEf._adb-tls-connect._tcp device product:x model:y device:z transport_id:3
adb-R5CT1234ABC-aB3dEf (2)._adb-tls-connect._tcp offline transport_id:4
0123456789ABCDEF       unauthorized usb:1-1 transport_id:5
"""


def test_devices_and_kind_of_connection():
    rows = link.parse_devices(DEVICES)
    assert [state for _n, state in rows] == ["device", "device", "device", "offline", "unauthorized"]
    assert [link.is_wireless(n) for n, _state in rows] == [False, True, True, True, False]
    assert not link.is_wireless(None)


def test_services_of_paired_devices():
    text = """List of discovered mdns services
adb-R5CT1234ABC-aB3dEf\t_adb-tls-connect._tcp\t192.168.1.24:37313
adb-R5CT1234ABC-aB3dEf\t_adb-tls-connect._tcp.\t192.168.1.24:37313
adb-R5CT1234ABC-aB3dEf\t_adb-tls-pairing._tcp\t192.168.1.24:41235
"""
    assert link.parse_services(text) == ["192.168.1.24:37313"]
    assert link.parse_services(text, link.PAIR_SERVICE) == ["192.168.1.24:41235"]


@pytest.mark.parametrize("bad", ["", "192.168.1.24", "192.168.1.24:0", "192.168.1.24:99999", "a b:5555", "1.2.3.4:5555; reboot"])
def test_wrong_address(bad):
    with pytest.raises(link.LinkError):
        link.check_address(bad)


def test_code():
    assert link.check_code(" 482 913 ") == "482913"
    for bad in ("", "12345", "1234567", "abcdef"):
        with pytest.raises(link.LinkError):
            link.check_code(bad)


def test_log_hides_private_values(tmp_path):
    log = link.Log(str(tmp_path / "logs" / "adb.log"))
    log.hide("R5CT1234ABC")
    log.command(["pair", "192.168.1.24:41235", "482913"])
    log.answer(["devices", "-l"], 0, DEVICES, "")
    log.answer(["shell", "pm list users"], 0, "Users:\n\tUserInfo{0:Maria Santos:c13} running", "")
    log.answer(["shell", "getprop x"], 0, "maria@example.com aa:bb:cc:dd:ee:ff", "")
    log.answer(["shell", "pm list packages"], 0, "\n".join("package:com.private.app%d" % n for n in range(50)), "")
    log.answer(["shell", "pm disable-user a.b"], 255, "", "Exception occurred while executing 'disable-user':\njava.lang.SecurityException: Shell cannot change")
    text = (tmp_path / "logs" / "adb.log").read_text(encoding="utf-8")
    for secret in ("R5CT", "192.168", "482913", "Maria", "maria@", "aa:bb", "com.private"):
        assert secret not in text
    assert "(50 lines)" in text
    assert re.search(r" E adb     : java\.lang\.SecurityException: Shell cannot change", text)
    assert all(re.match(r"^\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} +\d+ +\d+ [IWE] adb     : .", x) for x in text.strip().split("\n"))


def test_log_keeps_version_numbers():
    assert link.Log().mask("adb 37.0.3, build 16.0.2.400, 1.2.3.4") == "adb 37.0.3, build 16.0.2.400, 1.2.3.4"


def test_the_name_of_the_account_on_the_pc_stays_out_of_the_log():
    """adb push prints the whole path of the file, and the folder of the user holds the name of the account."""
    mask = link.Log().mask
    assert mask("C:\\Users\\Jane Doe\\AppData\\Local\\Molt\\sync\\transfer.zip: 1 file pushed") == "C:\\Users\\[name]\\AppData\\Local\\Molt\\sync\\transfer.zip: 1 file pushed"
    assert mask('"c:\\\\users\\\\jane\\\\x.json"') == '"c:\\\\users\\\\[name]\\\\x.json"' and mask("C:/Users/jane/x") == "C:/Users/[name]/x"
    assert mask("/home/jane/.local/share/Molt/a.zip and /home/jane/b") == "/home/[name]/.local/share/Molt/a.zip and /home/[name]/b"
    for same in ("https://example.com/home/news/1", "C:\\Program Files\\Molt\\Molt.exe", "/data/app/com.example/base.apk", "Home/Tools/Test"):
        assert mask(same) == same


def test_log_file_is_renewed(tmp_path, monkeypatch):
    monkeypatch.setattr(link, "KEEP_BYTES", 300)
    log = link.Log(str(tmp_path / "adb.log"))
    for n in range(30):
        log.write("I", "adb", "line %d" % n)
    assert (tmp_path / "adb.log").stat().st_size < 500
    assert (tmp_path / "adb.log.1").exists()


@pytest.mark.parametrize("text,size,density,hinge,expected", [
    ("tablet", "", "", False, "tablet"),
    ("nosdcard,tablet", "", "", False, "tablet"),
    ("default", "Physical size: 2120x3000", "Physical density: 320", False, "tablet"),
    ("default", "Physical size: 1440x3168\nOverride size: 1080x2376", "Physical density: 560", False, "phone"),
    ("default", "Physical size: 2200x2480", "Physical density: 420", True, "phone"),
    ("", "", "", False, "phone"),
])
def test_phone_or_tablet(text, size, density, hinge, expected):
    assert present.form_factor(text, size, density, hinge) == expected


QUIET = {"ops": {"RUN_ANY_IN_BACKGROUND": "ignore", "RUN_IN_BACKGROUND": "ignore", "POST_NOTIFICATION": "allow"}, "notifications": False, "suspended": False}


def test_what_counts_as_in_place():
    assert present.applied("a.b", "mute", "enabled", QUIET, 36, None) == {"package": "a.b", "word": "Silent", "by": ""}
    assert present.applied("a.b", "mute", "enabled", QUIET, 36, {"desired_action": "mute"})["by"] == "Molt"
    assert present.applied("a.b", "mute", "enabled", dict(QUIET, notifications=True), 36, None) is None
    assert present.applied("a.b", "mute", "enabled", None, 36, None) is None
    assert present.applied("a.b", "disable", "disabled", None, 36, None)["word"] == "Off"
    assert present.applied("a.b", "disable", "removed_for_user0", None, 36, {"desired_action": "disable"}) == {"package": "a.b", "word": "Not installed", "by": ""}


def test_an_unreadable_state_is_not_in_place():
    now = {"ops": {"RUN_ANY_IN_BACKGROUND": None, "RUN_IN_BACKGROUND": "ignore"}, "notifications": None}
    assert present.applied("a.b", "bg_restrict", "enabled", now, 36, None) is None


def test_a_refused_part_is_not_expected_again():
    """ColorOS can refuse the limits and still accept the end of the notifications."""
    now = {"ops": {"RUN_ANY_IN_BACKGROUND": "default", "RUN_IN_BACKGROUND": "default"}, "notifications": False}
    mine = {"desired_action": "mute", "achieved": ["POST_NOTIFICATIONS"]}
    assert present.applied("a.b", "mute", "enabled", now, 36, mine)["by"] == "Molt"
    assert present.applied("a.b", "mute", "enabled", now, 36, None) is None


def test_the_fallback_of_a_refused_action_counts():
    """OriginOS 7 refuses to turn its own apps off. The limit that Molt used instead is the final state."""
    mine = {"desired_action": "bg_restrict", "requested_action": "disable", "achieved": ["RUN_ANY_IN_BACKGROUND", "RUN_IN_BACKGROUND"]}
    assert present.applied("a.b", "disable", "enabled", QUIET, 37, mine) == {"package": "a.b", "word": "Limited", "by": "Molt"}
    lifted = {"ops": {"RUN_ANY_IN_BACKGROUND": "allow", "RUN_IN_BACKGROUND": "allow"}}
    assert present.applied("a.b", "disable", "enabled", lifted, 37, mine) is None
    chosen = dict(mine, requested_action="bg_restrict")
    assert present.applied("a.b", "disable", "enabled", QUIET, 37, chosen) is None


def test_pictures():
    table = json.loads(Path(core.DATA_DIR, "device_pictures.json").read_text(encoding="utf-8"))
    codes = [m for d in table["devices"] for m in d["models"]]
    assert len(codes) == len(set(codes)) and {"OPD2404", "V2547A", "23127PN0CC", "23117RK66C"} <= set(codes)
    assert all(c["url"].startswith("https://") for d in table["devices"] for c in d["colors"])
    assert all(Path(core.DATA_DIR, c["file"]).stat().st_size > 1000 for d in table["devices"] for c in d["colors"])
    assert present.picture_for(table, "opd2404", "tablet")["name"] == "OnePlus Pad Pro"
    for form in ("phone", "tablet"):
        assert Path(core.DATA_DIR, present.picture_for(table, "SM-X", form)["fallback"]).stat().st_size > 1000
