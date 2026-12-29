"""Checks of the repository itself: the archive is unchanged, the old name is gone, the data files are complete."""
import hashlib
import json
import re
from pathlib import Path

from molt import core

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).parent / "fixtures"


def test_archive_is_byte_exact():
    folder = ROOT / "archive" / "cndebloat-1.0.1"
    lines = (ROOT / "archive" / "cndebloat-1.0.1.sha256").read_text(encoding="utf-8").split("\n")
    listed = {l[66:]: l[:64] for l in lines if l}
    assert len(listed) == len([p for p in folder.rglob("*") if p.is_file()])
    for name, digest in listed.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


def test_old_name_is_gone_from_the_program():
    for p in (ROOT / "src").rglob("*"):
        if p.suffix in (".py", ".md", ".json") and p.name != "selftest.py":
            assert not re.search(r"cndebloat|AndroidDebloat", p.read_text(encoding="utf-8")), p


def test_rules():
    rules = core.load_rules(core.Workspace(str(ROOT / "build" / "none")))
    assert set(rules["allow_exact"]) == set(rules["allow_reasons"])
    protect = core.Protector(rules, {"com.sohu.inputmethod.sogou.oem": "current keyboard"})
    assert protect.reason("com.heytap.appplatform") and protect.reason("com.coloros.lockassistant")
    assert protect.reason("com.baidu.map.location") and not protect.reason("com.oplus.powermonitor")
    assert protect.reason("com.sohu.inputmethod.sogou.oem").startswith("protected role")


def test_planner_prompt_has_the_template():
    text = Path(core.DATA_DIR, "assistant", "PLANNER_PROMPT.md").read_text(encoding="utf-8")
    assert "DATA START" in text and "DATA END" in text and "fonts.googleapis" not in text


def test_real_tablet_properties():
    props = dict(l.split("=", 1) for l in (FIXTURES / "opd2404_coloros17_props.txt").read_text(encoding="utf-8").split("\n") if l)
    dev = core.Device(None, props)
    assert dev.sdk == 37 and dev.skin == "ColorOS 17.0" and dev.label == "OnePlus 一加平板 Pro"
    assert any("ColorOS" in n for n in core.platform_notes(dev, True))


def test_state_schema_names():
    assert core.PLAN_SCHEMA == "molt-plan/1" and json.dumps(core.DEFAULT_SETTINGS).count("molt-settings/1") == 1
