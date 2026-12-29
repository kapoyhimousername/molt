import json
import sys

import pytest

from molt import core, planner

ASKED = ["com.a.one", "com.a.two", "com.a.three"]


def row(**kw):
    return dict({"path": "/system/app/X/X.apk", "uid": "10100", "shared_user": "", "persistent": ""}, **kw)


def answer(**kw):
    return dict({"package": "com.a.one", "name": "One", "does": "Shows offers.", "lose": "Offers.", "kind": "ads", "safe": "yes", "source": "https://example.com"}, **kw)


@pytest.mark.parametrize("kw", [{"shared_user": "android.uid.phone"}, {"uid": "1001"}, {"persistent": "yes"}, {"path": "/product/overlay/a.apk"}, {"path": "/apex/a/b.apk"}])
def test_locked(kw):
    assert planner.unknown_lock(row(**kw))


def test_an_ordinary_app_is_not_locked():
    assert planner.unknown_lock(row()) == ""


@pytest.mark.parametrize("text", ["%s", "Sure:\n```json\n%s\n```\nSources [1]", "Here you go %s bye"])
def test_an_answer_is_found_in_other_text(text):
    entries, notes, problems = planner.read_answer(text % json.dumps([answer()]), ASKED)
    assert [e["match"] for e in entries] == ["com.a.one"] and not notes and not problems
    assert planner.check_catalog({"schema": planner.SCHEMA, "entries": entries}) == [] and entries[0]["level"] == 0


@pytest.mark.parametrize("kw,keep", [({"safe": "unknown"}, False), ({"source": ""}, False), ({"kind": "whatever"}, False), ({"safe": "no"}, True), ({"kind": "system"}, True)])
def test_a_doubtful_answer_only_describes(kw, keep):
    entries, notes, _ = planner.read_answer(json.dumps([answer(**kw)]), ASKED)
    assert not entries and notes[0]["keep"] is keep


def test_only_the_asked_packages_count():
    entries, notes, problems = planner.read_answer(json.dumps([answer(package="com.android.systemui"), answer(), answer(), answer(package="com.a.two", does="unknown")]), ASKED)
    assert len(entries) == 1 and not notes and len(problems) == 3


@pytest.mark.parametrize("text", ["", "no idea", "[]", "[1, 2]", "{}", "[{]"])
def test_no_list(text):
    with pytest.raises(planner.PlannerError):
        planner.read_answer(text, ASKED)


def test_text_is_cleaned():
    e = planner.read_answer(json.dumps([answer(does="a\u202e\x00b " * 200)]), ASKED)[0][0]
    assert len(e["does"]) <= 200 and "\u202e" not in e["does"] and "\x00" not in e["does"]


def test_a_newer_answer_replaces_the_older_one():
    first = planner.read_answer(json.dumps([answer()]), ASKED)
    second = planner.read_answer(json.dumps([answer(safe="no")]), ASKED)
    lib = planner.merge_user_catalog(planner.merge_user_catalog({}, first[0], first[1], "x"), second[0], second[1], "x")
    assert not lib["entries"] and lib["notes"][0]["keep"] and not planner.check_notes(lib)


@pytest.mark.skipif(sys.platform != "win32", reason="the clipboard of Windows")
def test_clipboard_on_windows():
    text = "Molt \u4f60\u597d\nline two"
    assert core.set_clipboard_text(text)
    assert core.get_clipboard_text().replace("\r\n", "\n").strip("\ufeff\n") == text
