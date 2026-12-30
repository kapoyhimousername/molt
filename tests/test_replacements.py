import re

import pytest

from molt import core, engine

TABLE = core.read_json(core.os.path.join(core.DATA_DIR, "replacements.json"))


@pytest.mark.parametrize("package,name", [("com.coloros.gallery3d", "Fossify Gallery"), ("com.vivo.browser", "Fennec, the Firefox of F-Droid"), ("com.coloros.weather.service", None), ("com.android.providers.calendar", None),
                                          ("com.oplus.screenrecorder", None), ("com.vivo.compass", "Compass"), ("com.coloros.soundrecorder", "Fossify Voice Recorder"), ("com.heytap.market", "F-Droid"), ("com.google.android.gms", None)])
def test_the_replacement_of_an_app(package, name):
    assert (engine.replacement(package) or {}).get("name") == name


def test_the_table():
    assert all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+", a["id"]) and re.compile(a["for"]) for a in TABLE["apps"]) and TABLE["page"].startswith("https://f-droid.org/")
