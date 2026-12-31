"""Moves what was learned between the Android app and the PC, whenever a device with the app is connected, by cable or over Wi-Fi.

The app offers three files through a content provider (SyncProvider.kt): state, export and import. Android gives access only to callers with
the permission DUMP, which the ADB shell has and normal apps do not get. The files have the form of knowledge.export, so the same import
checks them as a file that the user picks. Nothing leaves the two devices.

Marks (knowledge.fingerprint) say whether a side has something new, so a second connection copies nothing. An installation never gets back
what it sent, and an older file never replaces a newer one, so the exchange ends by itself.

The two directions do not depend on each other. On 2027-01-01 a new app had nothing to export yet, and its refusal kept the PC from sending.
"""
from __future__ import annotations

import json
import os
import re
import zipfile

from . import core, knowledge

URI = "content://%s.sync/" % core.PHONE_APP
REMOTE = "/data/local/tmp/molt-sync.zip"


def _state(adb, me):
    text = adb.shell("content read --uri %sstate/%s" % (URI, me), timeout=60)
    m = re.search(r"\{.*\}", text)
    try:
        got = json.loads(m.group(0)) if m else {}
    except ValueError:
        got = {}
    return got if re.fullmatch(r"[0-9a-f]{12}", str(got.get("origin", ""))) else None


def run(ws, adb, did):
    """Both directions once. Returns {"state": "none" (no app), "silent" (the app gives no answer, so ask again later), "same" or "done", "got", "sent"}."""
    if core.TRANSPORT or "package:" not in adb.shell("pm path --user 0 " + core.PHONE_APP):
        return {"state": "none"}
    me = knowledge.origin(ws)
    there = _state(adb, me)
    if not there:
        return {"state": "silent"}  # the device is still locked after a restart, the app is busy, or the ROM does not let it start in the background
    name, folder = there["origin"], os.path.join(ws.root, "sync")
    os.makedirs(folder, exist_ok=True)
    note = os.path.join(folder, name + ".json")
    old = core.read_json(note, default={})
    answer = {"state": "same", "got": None, "sent": False, "version": there.get("version", "")}
    refused = False
    file = os.path.join(folder, "transfer.zip")
    try:
        if there.get("mark") and there["mark"] != old.get("got"):
            data = adb.read_bytes("content read --uri %sexport/%s" % (URI, me))
            if data[:2] == b"PK":
                with open(file, "wb") as f:
                    f.write(data)
                answer.update(state="done", got=knowledge.import_zip(ws, file, direct=True))
                old["got"] = there["mark"]
            elif b"nothing to export" not in data:
                refused = True
                core.LOG.write("W", "molt", "The Android app sent no export.")
        mine = knowledge.fingerprint(ws, name)
        # "yours" is the time of the last file of this PC that the app took over. The app imports after the copy ended, so only this shows a failure.
        lost = bool(old.get("sent_at")) and "yours" in there and there["yours"] != old["sent_at"]
        if mine != old.get("sent") or lost:
            try:
                knowledge.export(ws, file, leave_out=(name,))
            except core.ToolError:
                pass  # nothing to send yet
            else:
                with zipfile.ZipFile(file) as z:
                    old["sent_at"] = json.loads(z.read("export.json"))["at"]
                code, out, err = adb.run(["push", file, REMOTE], timeout=300)
                if code:
                    raise core.ToolError("The export could not be copied to the device: %s" % (err or out).strip()[:200])
                said = adb.shell("content write --uri %simport/%s < %s; rm -f %s" % (URI, me, REMOTE, REMOTE), timeout=300)
                if re.search(r"error|exception", said, re.I):
                    raise core.ToolError("The Android app did not take the export: %s" % said.strip()[:200])
                answer.update(state="done", sent=True)
            old["sent"] = mine
        core.write_json(note, old if refused else dict(old, device=did, at=core.now_iso()))
    finally:
        if os.path.exists(file):
            os.remove(file)
    if refused and not answer["sent"]:
        answer["state"] = "silent"
    return answer


def last(ws):
    """When both sides last had the same data, and on which device, or None."""
    folder, notes = os.path.join(ws.root, "sync"), []
    for n in os.listdir(folder) if os.path.isdir(folder) else []:
        if n.endswith(".json"):
            notes.append(core.read_json(os.path.join(folder, n), default={}))
    note = max((n for n in notes if n.get("at")), key=lambda n: n["at"], default=None)
    return note and {"at": note["at"], "device": (ws.settings()["devices"].get(note.get("device")) or {}).get("label") or ""}
