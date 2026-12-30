import copy
import json
import os
import re
import shlex

import pytest

from molt import tweaks

CATALOG = tweaks.load()
BY_ID = {e["id"]: e for e in CATALOG["tweaks"]}
SECRET = "SERIAL123"


class Lost(Exception):
    """What the ADB object of Molt raises, with the serial number in its text."""


class Fake:
    """A device with settings, a night mode, a density and a navigation bar. ignore, refuse and fixed hold keys."""

    def __init__(self, **settings):
        self.s = {"system": {}, "secure": {}, "global": {}}
        for name, value in settings.items():
            ns, key = name.split("__")
            self.s[ns][key] = value
        self.night, self.physical, self.density, self.nav = "no", 480, None, "threebutton"
        self.ignore, self.refuse, self.fixed = set(), set(), set()  # put does nothing, put is refused, nothing works
        self.user, self.lose_at, self.on_write, self.log, self.writes = "0", None, None, [], []

    def shell(self, command):
        return self.shell_rc(command)[1]

    def shell_rc(self, command):
        self.log.append(command)
        a = shlex.split(command)
        writes = (a[0] == "settings" and a[1] != "get") or a[0] == "content" or (a[0] == "cmd" and command not in tweaks.READS)
        if writes:
            self.writes.append(command)
            if self.on_write:
                self.on_write(command)
        if self.lose_at is not None and len(self.writes) >= self.lose_at:
            raise Lost("error: device '%s' not found" % SECRET)
        return self.answer(a)

    def answer(self, a):
        if a[:2] == ["am", "get-current-user"]:
            return 0, self.user + "\n"
        if a[0] == "settings":
            return self.settings(*a[1:])
        if a[0] == "content":
            return self.content(a)
        if a[:3] == ["cmd", "uimode", "night"]:
            self.night = a[3] if len(a) > 3 else self.night
            return 0, "Night mode: " + self.night
        if a[:3] == ["cmd", "window", "density"]:
            if len(a) == 3:
                return 0, "Physical density: %d" % self.physical + ("\nOverride density: %s" % self.density if self.density else "")
            self.density = None if a[3] == "reset" else int(a[3])
            return 0, ""
        if a[:3] == ["cmd", "overlay", "list"]:
            return 0, "android\n" + "\n".join("[%s] com.android.internal.systemui.navbar.%s" % ("x" if n == self.nav else " ", n) for n in ("threebutton", "gestural", "gestural_wide_back"))
        if a[:3] == ["cmd", "overlay", "enable-exclusive"]:
            assert a[3:6] == ["--user", "0", "--category"]
            self.nav = a[6].rsplit(".", 1)[1]
            return 0, ""
        if a[:3] == ["cmd", "overlay", "disable"]:
            self.nav = None
            return 0, ""
        return 1, "unknown command"

    def settings(self, verb, ns, key, value=None):
        if verb == "get":
            return 0, self.s[ns].get(key, "null") + "\n"
        if key in self.refuse | self.fixed:
            return 255, "Exception occurred while executing '%s':\njava.lang.SecurityException: Permission denial" % verb
        if key in self.ignore:
            return 0, ""
        if verb == "delete":
            return 0, "Deleted %d rows" % (self.s[ns].pop(key, None) is not None)
        self.s[ns][key] = value
        return 0, ""

    def content(self, a):
        ns = a[a.index("--uri") + 1].rsplit("/", 1)[1]
        if a[1] == "delete":
            key = re.fullmatch(r"name='(\w+)'", a[a.index("--where") + 1]).group(1)
            if key not in self.fixed:
                self.s[ns].pop(key, None)
            return 0, ""
        key, value = [self.bound(a[i + 1]) for i, x in enumerate(a) if x == "--bind"]
        if key not in self.fixed:
            self.s[ns][key] = value
        return 0, ""

    @staticmethod
    def bound(text):
        """The parser of the content command: a colon separates, and a backslash protects the next character."""
        parts = [re.sub(r"\\(.)", r"\1", p) for p in re.findall(r"(?:\\.|[^:\\])+", text)]
        assert len(parts) == 3 and parts[1] == "s"
        return parts[2]


@pytest.fixture
def journal(tmp_path):
    return str(tmp_path / "device" / "tweaks.jsonl")


def lines(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f.read().splitlines() if x]


def value(dev, id):
    return tweaks.read(dev, [BY_ID[id]])[id]["value"]


# ---------------------------------------------------------------- catalog

def test_the_catalog_is_valid():
    assert tweaks.check(CATALOG) == []


@pytest.mark.parametrize("entry", CATALOG["tweaks"], ids=lambda e: e["id"])
def test_every_entry(entry):
    assert tweaks.check({"schema": tweaks.SCHEMA, "tweaks": [entry]}) == []
    for text in (entry["text"], entry["note"], entry["danger"]):
        assert not text or (text.endswith(".") and text.count(". ") == 0)
    for text in [entry["name"], entry["text"], entry["note"], entry["danger"]] + [label for label, _v in tweaks._labels(entry)]:
        assert not re.search("[;\u2013\u2014!]", text)


@pytest.mark.parametrize("id", ["frame-interpolation", "super-resolution", "frame-rate-counter", "lock-clock-color", "lock-clock-shape", "blur-effects", "glass-widgets", "clock-seconds", "circle-to-search",
                                "rotation-button", "refresh-rate-app", "wifi-scan-off", "bluetooth-scan-off", "animation-speed", "refresh-rate-max", "dark-mode", "font-size",
                                "display-density", "private-dns", "lock-screen-notifications", "stay-awake", "mobile-data-standby-off", "haptics", "touch-sounds", "gesture-navigation",
                                "battery-percentage"])
def test_the_approved_tweaks_exist(id):
    assert id in BY_ID


@pytest.mark.parametrize("id", ["circle-to-search", "refresh-rate-app", "frame-rate-counter"])
def test_what_needs_the_app_changes_nothing(id, journal):
    dev = Fake()
    assert BY_ID[id]["needs"] == "app" and tweaks.read(dev, [BY_ID[id]]) == {}
    assert tweaks.apply(dev, BY_ID[id], "on", journal)["status"] == "refused" and not dev.writes


def broken(id, **kw):
    e = copy.deepcopy(BY_ID[id])
    for k, v in kw.items():
        if v is None:
            e.pop(k)
        else:
            e[k] = v
    return tweaks.check({"schema": tweaks.SCHEMA, "tweaks": [e]})


@pytest.mark.parametrize("problems", [
    broken("haptics", extra=1), broken("haptics", source=None), broken("haptics", group="Other"), broken("haptics", brands=["nokia"]),
    broken("haptics", values={"on": "1; reboot", "off": "0"}), broken("haptics", values={"on": "$(id)", "off": "0"}), broken("haptics", values={"on": "--user", "off": "0"}),
    broken("haptics", values={"on": "1"}), broken("haptics", values={"on": 1, "off": "0"}), broken("haptics", values={"on": ["1", "1"], "off": "0"}),
    broken("haptics", how=[{"namespace": "config", "key": "abc"}]), broken("haptics", how=[{"namespace": "global", "key": "adb_enabled"}]),
    broken("haptics", how=[{"namespace": "global", "key": "development_settings_enabled"}]), broken("haptics", how=[{"namespace": "secure", "key": "enabled_accessibility_services"}]),
    broken("haptics", how=[{"namespace": "global", "key": "package_verifier_enable"}]), broken("haptics", how=[{"namespace": "global", "key": "a b"}]),
    broken("font-size", limit={"min": 0.85, "max": 1.2}), broken("font-size", limit=None), broken("display-density", limit={"min": 95, "max": 115}),
    broken("private-dns", values=[{"label": "a", "value": ["dns.example.com", "hostname"]}, {"label": "b", "value": ["@keep", "off"]}]),
    broken("dark-mode", how=[{k: v for k, v in BY_ID["dark-mode"]["how"][0].items() if k != "undo"}]),
    broken("dark-mode", how=[dict(BY_ID["dark-mode"]["how"][0], write="cmd package uninstall {value}")]),
    broken("dark-mode", how=[dict(BY_ID["dark-mode"]["how"][0], write="cmd uimode night {value}; reboot")]),
    broken("dark-mode", how=[dict(BY_ID["dark-mode"]["how"][0], read="cmd uimode car")]),
    tweaks.check({"schema": tweaks.SCHEMA, "tweaks": [BY_ID["haptics"], BY_ID["haptics"]]}), tweaks.check({"schema": "other", "tweaks": []}), tweaks.check([])])
def test_a_bad_catalog_is_found(problems):
    assert problems


def test_load_stops_on_problems(tmp_path):
    p = tmp_path / "t.json"
    for text in ("{", json.dumps({"schema": tweaks.SCHEMA, "tweaks": [{"id": "x"}]})):
        p.write_text(text)
        with pytest.raises(tweaks.TweakError):
            tweaks.load(str(p))


def test_available():
    def fits(brand, sdk):
        return {e["id"]: e["fits"] for e in tweaks.available(CATALOG, brand, sdk)}
    assert fits("oplus", 37)["super-resolution"] == "Only on vivo" and fits("oplus", 37)["haptics"] is True
    assert fits("iqoo", 37)["super-resolution"] is True and fits("OnePlus", 37)["battery-percentage-samsung"] == "Only on Samsung"
    assert fits("vivo", 29)["extra-dim"] == "Needs Android 12" and "fits" not in BY_ID["haptics"]
    old = dict(BY_ID["haptics"], max_sdk=33)
    assert tweaks.available({"tweaks": [old]}, "", 34)[0]["fits"] == "Only up to Android 13"
    two = dict(BY_ID["haptics"], brands=["vivo", "xiaomi"])
    assert tweaks.available({"tweaks": [two]}, "nokia", 34)[0]["fits"] == "Only on vivo and Xiaomi"


# ---------------------------------------------------------------- reading

def test_read():
    dev = Fake(system__peak_refresh_rate="144", system__min_refresh_rate="144.0", global__wifi_scan_always_enabled="0", system__font_scale="1.07", global__window_animation_scale="1")
    got = tweaks.read(dev, CATALOG["tweaks"])
    assert got["refresh-rate-max"] == {"value": "144 Hz", "raw": ["144", "144.0"], "missing": False}
    assert got["wifi-scan-off"]["value"] == "on" and got["font-size"]["value"] == "other"
    assert got["haptics"] == {"value": "missing", "raw": [None], "missing": True}
    assert got["frame-interpolation"]["value"] == "Off" and got["frame-interpolation"]["missing"]
    assert got["animation-speed"]["value"] == "other" and got["dark-mode"]["value"] == "Light"
    assert got["display-density"]["value"] == "Normal" and got["gesture-navigation"]["value"] == "Three buttons"
    assert not dev.writes


def test_read_errors():
    dev = Fake()
    dev.answer = lambda a: (255, "cmd: Can't find service: settings")
    assert tweaks.read(dev, [BY_ID["haptics"]])["haptics"]["value"] == "unreadable"
    dev = Fake()
    dev.lose_at = 0
    with pytest.raises(Lost):
        tweaks.read(dev, [BY_ID["haptics"]])


# ---------------------------------------------------------------- changing and undoing

@pytest.mark.parametrize("entry", [e for e in CATALOG["tweaks"] if not e["needs"]], ids=lambda e: e["id"])
@pytest.mark.parametrize("mode", ["", "ignore"])
def test_every_value_goes_there_and_back(entry, mode, journal):
    for label, _v in tweaks._labels(entry):
        dev = Fake()
        for n, how in enumerate(entry["how"]):
            if "key" in how and n % 2:
                dev.s[how["namespace"]][how["key"]] = "old value: 'x' \\ $(id) \"q\""
            if "object" in how:
                dev.s[how["namespace"]][how["key"]] = json.dumps(RECORD, separators=(",", ":"))
            if "key" in how and mode:
                dev.ignore.add(how["key"])
        before = copy.deepcopy((dev.s, dev.night, dev.density, dev.nav))
        got = tweaks.apply(dev, entry, label, journal)
        assert got["status"] in ("done", "already"), got
        assert value(dev, entry["id"]) == label
        undone = tweaks.undo(dev, entry["id"], journal)
        assert undone["status"] == ("done" if got["status"] == "done" else "nothing")
        assert (dev.s, dev.night, dev.density, dev.nav) == before


def test_undo_of_a_missing_key_deletes_it(journal):
    dev = Fake()
    assert tweaks.apply(dev, BY_ID["clock-seconds"], True, journal)["status"] == "done"
    assert dev.s["secure"] == {"clock_seconds": "1"}
    assert tweaks.undo(dev, "clock-seconds", journal)["undone"] == ["clock-seconds"]
    assert dev.s["secure"] == {} and dev.writes[-1] == "settings delete secure clock_seconds"
    assert tweaks.undo(dev, None, journal)["status"] == "nothing"


def test_the_undo_line_is_on_the_disk_before_the_change(journal):
    dev, seen = Fake(global__private_dns_mode="opportunistic"), []

    def look(_command):
        r = lines(journal)[-1]
        seen.append((r["id"], r["undone"], [(s["how"]["key"], s["old"]) for s in r["steps"]]))
    dev.on_write = look
    assert tweaks.apply(dev, BY_ID["private-dns"], "Quad9, blocks malware", journal)["status"] == "done"
    assert seen == [("private-dns", False, [("private_dns_specifier", None), ("private_dns_mode", "opportunistic")])] * 2
    assert dev.s["global"] == {"private_dns_mode": "hostname", "private_dns_specifier": "dns.quad9.net"}
    dev.on_write = None
    tweaks.undo(dev, None, journal)
    assert dev.writes[-2:] == ["settings put global private_dns_mode opportunistic", "settings delete global private_dns_specifier"]


def test_no_change_without_an_undo_file(tmp_path):
    (tmp_path / "file").write_text("x")
    dev = Fake()
    got = tweaks.apply(dev, BY_ID["haptics"], "on", str(tmp_path / "file" / "tweaks.jsonl"))
    assert got["status"] == "refused" and "undo file" in got["notes"][0] and not dev.writes


def test_undo_goes_from_the_newest_to_the_oldest(journal):
    dev = Fake(system__font_scale="1.0")
    for id, target in (("font-size", "Large"), ("haptics", "off"), ("font-size", "Small")):
        assert tweaks.apply(dev, BY_ID[id], target, journal)["status"] == "done"
    assert [(h["n"], h["id"], h["target"]) for h in tweaks.history(journal)] == [(3, "font-size", "Small"), (2, "haptics", "off"), (1, "font-size", "Large")]
    dev.writes.clear()
    assert tweaks.undo(dev, None, journal) == {"status": "done", "undone": ["font-size", "haptics"], "failed": [], "notes": [], "lost": False}
    assert dev.writes == ["settings put system font_scale 1.15", "settings delete system haptic_feedback_enabled", "settings put system font_scale 1.0"]
    assert all(h["undone"] for h in tweaks.history(journal))


def test_undo_of_one_tweak_leaves_the_others(journal):
    dev = Fake()
    tweaks.apply(dev, BY_ID["haptics"], "off", journal)
    tweaks.apply(dev, BY_ID["touch-sounds"], "off", journal)
    tweaks.undo(dev, "haptics", journal)
    assert dev.s["system"] == {"sound_effects_enabled": "0"} and {h["id"]: h["undone"] for h in tweaks.history(journal)} == {"haptics": True, "touch-sounds": False}


def test_already(journal):
    dev = Fake(system__haptic_feedback_enabled="1")
    assert tweaks.apply(dev, BY_ID["haptics"], "on", journal)["status"] == "already"
    assert not dev.writes and not os.path.exists(journal)


def test_the_second_way_works_when_put_does_nothing(journal):
    dev = Fake()
    dev.ignore = {"gamecube_frame_interpolation_for_sr"}
    got = tweaks.apply(dev, BY_ID["frame-interpolation"], "72 to 144", journal)
    assert got["status"] == "done" and "second way" in got["notes"][0]
    assert dev.s["system"]["gamecube_frame_interpolation_for_sr"] == "1:1:1:72:144"
    assert dev.writes[1].startswith("content insert --uri content://settings/system ")
    assert tweaks.undo(dev, None, journal)["status"] == "done" and dev.s["system"] == {}


def test_a_refused_change_loses_its_undo_line(journal):
    dev = Fake()
    tweaks.apply(dev, BY_ID["haptics"], "off", journal)
    dev.fixed = {"clock_seconds"}
    got = tweaks.apply(dev, BY_ID["clock-seconds"], "on", journal)
    assert got["status"] == "refused" and got["notes"] == ["The ROM refused the change."]
    assert [r["id"] for r in lines(journal)] == ["haptics"]


def test_a_change_that_does_not_stick_is_refused(journal):
    dev = Fake()
    dev.settings = lambda verb, ns, key, value=None: (0, "null" if verb == "get" else "")
    dev.fixed = {"clock_seconds"}
    got = tweaks.apply(dev, BY_ID["clock-seconds"], "on", journal)
    assert got["status"] == "refused" and "kept the old value" in got["notes"][0] and lines(journal) == []


def test_partial_keeps_the_part_that_happened(journal):
    dev = Fake(system__vivo_sr_status="0")
    dev.fixed = {"vsr_value_from_gamecube"}
    got = tweaks.apply(dev, BY_ID["super-resolution"], "on", journal)
    assert got["status"] == "partial" and dev.s["system"]["vivo_sr_status"] == "2"
    assert [(s["how"]["key"], s["old"]) for s in lines(journal)[0]["steps"]] == [("vivo_sr_status", "0")]
    assert tweaks.undo(dev, None, journal)["status"] == "done" and dev.s["system"]["vivo_sr_status"] == "0"


def test_the_dns_mode_is_not_changed_without_its_host(journal):
    dev = Fake()
    dev.fixed = {"private_dns_specifier"}
    assert tweaks.apply(dev, BY_ID["private-dns"], "Google", journal)["status"] == "refused"
    assert dev.s["global"] == {} and lines(journal) == []


def test_a_failed_undo_stays_and_holds_back_the_older_one(journal):
    dev = Fake(system__font_scale="1.0")
    tweaks.apply(dev, BY_ID["font-size"], "Large", journal)
    tweaks.apply(dev, BY_ID["haptics"], "off", journal)
    tweaks.apply(dev, BY_ID["font-size"], "Small", journal)
    dev.fixed = {"font_scale"}
    got = tweaks.undo(dev, None, journal)
    assert got["status"] == "partial" and got["undone"] == ["haptics"] and got["failed"] == ["font-size"] and "refused" in got["notes"][0]
    assert dev.s["system"] == {"font_scale": "0.85"} and [h["undone"] for h in tweaks.history(journal)] == [False, True, False]
    dev.fixed = set()
    assert tweaks.undo(dev, None, journal)["status"] == "done" and dev.s["system"] == {"font_scale": "1.0"}


@pytest.mark.parametrize("at", [1, 2, 3])
def test_a_lost_connection_keeps_the_undo_line(at, journal):
    dev = Fake()
    dev.lose_at = at
    got = tweaks.apply(dev, BY_ID["animation-speed"], "Fast", journal)
    assert got["status"] == "partial" and got["lost"] and SECRET not in str(got)
    with open(journal, encoding="utf-8") as f:
        assert SECRET not in f.read()
    assert len(lines(journal)[0]["steps"]) == 3
    dev.lose_at = 0
    lost = tweaks.undo(dev, None, journal)
    assert lost["status"] == "refused" and lost["lost"] and lost["failed"] == ["animation-speed"] and SECRET not in str(lost)
    dev.lose_at = None
    assert tweaks.undo(dev, None, journal)["status"] == "done" and dev.s["global"] == {}


def test_a_lost_connection_before_the_change(journal):
    dev = Fake()
    dev.lose_at = 0
    got = tweaks.apply(dev, BY_ID["haptics"], "on", journal)
    assert got["status"] == "refused" and got["lost"] and not os.path.exists(journal)


def test_a_damaged_line_does_no_harm(journal):
    dev = Fake()
    tweaks.apply(dev, BY_ID["haptics"], "off", journal)
    with open(journal, "a", encoding="utf-8") as f:
        f.write('{"n": 2, "id": "font-si')
    assert len(tweaks.history(journal)) == 1
    assert tweaks.apply(dev, BY_ID["touch-sounds"], "off", journal)["status"] == "done"
    assert [h["n"] for h in tweaks.history(journal)] == [2, 1]
    assert tweaks.undo(dev, None, journal)["status"] == "done" and dev.s["system"] == {}


def test_a_changed_undo_line_reaches_no_shell(journal):
    dev = Fake()
    tweaks.apply(dev, BY_ID["dark-mode"], "Dark", journal)
    for how, old in (({"undo": "cmd uimode night {old}; reboot"}, "no"), ({}, "no; reboot")):
        r = lines(journal)[0]
        r["steps"][0]["how"].update(how)
        r["steps"][0]["old"] = old
        with open(journal, "w", encoding="utf-8") as f:
            f.write(json.dumps(r) + "\n")
        dev.writes.clear()
        assert tweaks.undo(dev, None, journal)["status"] == "refused" and not dev.writes


def test_only_values_from_the_catalog(journal):
    dev = Fake()
    for id, target in (("font-size", "1.2"), ("private-dns", "dns.example.com"), ("haptics", "1"), ("haptics", None)):
        assert tweaks.apply(dev, BY_ID[id], target, journal)["status"] == "refused"
    bad = dict(BY_ID["haptics"], how=[{"namespace": "global", "key": "adb_enabled"}])
    assert tweaks.apply(dev, bad, "off", journal)["status"] == "refused"
    row = tweaks.available(CATALOG, "oplus", 37)[[e["id"] for e in CATALOG["tweaks"]].index("super-resolution")]
    assert tweaks.apply(dev, row, "on", journal)["notes"] == ["Only on vivo."] and not dev.log


def test_only_the_main_user(journal):
    dev = Fake()
    dev.user = "10"
    assert tweaks.apply(dev, BY_ID["haptics"], "off", journal)["status"] == "refused" and not dev.writes
    dev.user = "0"
    tweaks.apply(dev, BY_ID["haptics"], "off", journal)
    dev.user = "10"
    assert tweaks.undo(dev, None, journal)["failed"] == ["haptics"] and len(dev.writes) == 1


def test_density_is_a_part_of_the_real_one(journal):
    dev = Fake()
    dev.density = 500
    assert value(dev, "display-density") == "other"
    tweaks.apply(dev, BY_ID["display-density"], "90 %", journal)
    assert dev.density == 432 and value(dev, "display-density") == "90 %"
    tweaks.undo(dev, None, journal)
    assert dev.density == 500


RECORD = {"info_widget": {"slogan": "it's: mine"}, "time_view": {"style_id": "s1", "main_color": {"progress": 3, "type_id": -1}, "sub_color": {"type_id": -1}, "location": {"align": 1, "col_count": 4, "row_count": 2}}, "version": 3}


@pytest.mark.parametrize("stubborn", [False, True])
def test_a_record_changes_only_the_named_fields(journal, stubborn):
    key = "lock_screen_theme_id_os"
    dev = Fake(**{"secure__" + key: json.dumps(RECORD)})
    if stubborn:
        dev.ignore.add(key)  # as reported for OriginOS 7
    now = lambda: json.loads(dev.s["secure"][key])  # noqa: E731
    assert tweaks.apply(dev, BY_ID["lock-clock-color"], "Red", journal)["status"] == "done"
    assert tweaks.read(dev, [BY_ID["lock-clock-color"]])["lock-clock-color"]["value"] == "Red"
    want = copy.deepcopy(RECORD)
    want["time_view"]["main_color"].update(type_id=-4, fixed_color="#ffff3b30")
    assert now() == want
    assert tweaks.apply(dev, BY_ID["lock-clock-shape"], "Tall, first style", journal)["status"] == "done"
    want["time_view"]["style_id"] = "s8-2x5"
    want["time_view"]["location"] = {"align": 0, "col_count": 2, "row_count": 5}
    assert now() == want and tweaks.read(dev, [BY_ID["lock-clock-shape"]])["lock-clock-shape"]["value"] == "Tall, first style"
    assert tweaks.undo(dev, "lock-clock-color", journal)["status"] == "done"
    want["time_view"]["main_color"] = RECORD["time_view"]["main_color"]
    assert now() == want
    assert tweaks.undo(dev, None, journal)["status"] == "done" and now() == RECORD


def test_a_missing_record_stays_missing(journal):
    dev = Fake()
    assert tweaks.read(dev, [BY_ID["lock-clock-color"]])["lock-clock-color"]["value"] == "unreadable"
    assert tweaks.apply(dev, BY_ID["lock-clock-color"], "Red", journal)["status"] == "refused" and not dev.writes


def test_the_sets_name_real_values():
    assert [s["id"] for s in CATALOG["sets"]] == ["smooth", "battery", "private"]
    assert tweaks.check(dict(CATALOG, sets=[{"id": "x", "tweaks": {"haptics": "loud"}}])) == ["The set x has a wrong value for haptics."]
