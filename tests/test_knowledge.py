"""The export: what is in it, how it is labelled, and what never gets into it."""
import csv
import io
import json
import zipfile

import pytest

from molt import core, engine, knowledge
from molt.gui import demo


@pytest.fixture
def used(tmp_path, monkeypatch):
    """A tablet that was read, changed and restarted, with one answer of an LLM."""
    monkeypatch.setattr(core.LOG, "path", None)
    env = demo.workspace()
    env.patch(lambda s: (s["props"].update({"ro.serialno": "SECRET12345"}), s["settings"].setdefault("secure", {}).update(bluetooth_name="Vince's tablet", android_id="abcdef0123456789", clock_seconds="1", owner_note="call me at 12"),
                         s["packages"].update({"com.example.mystery": dict(next(iter(s["packages"].values())), enabled=0, installed=True)})))
    e = engine.Engine(lambda *_a: None, root=env.root, watch=False)
    e.do_doctor()
    listed = e.do_check()
    unknown = [a["package"] for a in listed["apps"] if a["group"] == "U"]
    e.do_answer(json.dumps({"apps": [{"package": unknown[0], "name": "A test", "does": "Tests.", "lose": "Nothing.", "verdict": "offer", "source": "https://example.com"}]}))
    run = e.do_review({"com.heytap.browser": "disable"})["run"]
    e.do_apply(run)
    path = str(tmp_path / "x.zip")
    summary = e.do_share(path)
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n).decode("utf-8") for n in z.namelist()}
    return e, summary, files, unknown


def table(text):
    return list(csv.DictReader(io.StringIO(text)))


def test_what_the_export_holds(used):
    e, summary, files, unknown = used
    base = "devices/%s/" % e.did
    assert {"START_HERE.md", "export.json", "library.json"} | {base + n for n in ("facts.json", "settings.csv", "apps_all.csv", "apps_new.csv", "apps_locked.csv", "runs.json")} <= set(files)
    new = {r["package"] for r in table(files[base + "apps_new.csv"])}
    assert unknown[0] in new and "com.heytap.browser" not in new and summary["new_apps"] == len(new)
    runs = json.loads(files[base + "runs.json"])
    assert runs[0]["items"][0]["package"] == "com.heytap.browser" and runs[0]["stamp"]["version"] == core.TOOL_VERSION
    assert all(r["why_locked"] or r["rule"] for r in table(files[base + "apps_locked.csv"]))
    said = [json.loads(t) for n, t in files.items() if n.startswith("answers/")]
    assert len(said) == 1 and unknown[0] in said[0]["answer"] and unknown[0] in said[0]["prompt"]


def test_every_part_names_the_version(used):
    _e, _summary, files, _unknown = used
    want = knowledge.stamp()
    assert set(want["base_files"]) == set(knowledge.BASE_FILES) and want["commit"]
    info = json.loads(files["export.json"])
    assert info["stamp"] == want and info["devices"][0]["read_by"] == want and core.TOOL_VERSION in files["START_HERE.md"]
    assert all(json.loads(t)["stamp"] == want for n, t in files.items() if n.startswith("answers/") or n.endswith("facts.json"))


def test_nothing_personal(used):
    whole = "\n".join(used[2].values())
    for secret in ("SECRET12345", "Vince's tablet", "abcdef0123456789", "call me", "MOCKSERIAL"):
        assert secret not in whole


def test_own_apps_can_stay_out(used, tmp_path):
    e, _s, files, _u = used
    own = [r["package"] for r in table(files["devices/%s/apps_all.csv" % e.did]) if r["own"]]
    path = str(tmp_path / "y.zip")
    e.do_share(path, own=False)
    with zipfile.ZipFile(path) as z:
        left = {n: z.read(n).decode() for n in z.namelist()}
    assert own and not [(n, p) for n, t in left.items() for p in own if p + "," in t or p + '"' in t or p + " " in t or p + "\n" in t]


def test_nothing_to_export(tmp_path):
    with pytest.raises(core.ToolError, match="nothing to export"):
        knowledge.export(core.Workspace(str(tmp_path)), str(tmp_path / "z.zip"))


def test_the_reader_of_the_repository(used, tmp_path):
    import subprocess
    import sys
    from pathlib import Path
    e, _s, _f, unknown = used
    path = str(tmp_path / "r.zip")
    e.do_share(path)
    p = subprocess.run([sys.executable, str(Path(__file__).parent.parent / "tools/read_export.py"), path, "--write", str(tmp_path / "work")], capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    assert unknown[0] in p.stdout and "changed since the export: none" in p.stdout and (tmp_path / "work/new_apps.csv").exists()
