"""Settings that ADB can change without root: the catalog, reading, changing and undoing.

A device is any object with shell(command) -> text and shell_rc(command) -> (exit code, text). Both may raise an exception
when the connection is lost.

The old value of every key is in the undo file on the disk before the first key is changed. Each change is read back, and a
change that did not happen loses its line. Only values from the catalog are written, and undoing writes back what was read.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import shlex

from . import __version__

SCHEMA = "molt-tweaks/1"
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "tweaks.json")
GROUPS = ("Display", "Games", "Look", "Controls", "Battery", "Privacy", "System")
BRANDS = {"vivo": "vivo", "oplus": "OnePlus, OPPO and realme", "xiaomi": "Xiaomi", "samsung": "Samsung"}
ALIASES = {"iqoo": "vivo", "oneplus": "oplus", "oppo": "oplus", "realme": "oplus", "redmi": "xiaomi", "poco": "xiaomi"}
ANDROID = {29: "10", 30: "11", 31: "12", 32: "12L", 33: "13", 34: "14", 35: "15", 36: "16", 37: "17"}
NAMESPACES = ("system", "secure", "global")
CONFIDENCE = ("documented", "reported", "unverified")
DNS_HOSTS = ("dns.adguard-dns.com", "family.adguard-dns.com", "one.one.one.one", "security.cloudflare-dns.com", "dns.quad9.net", "dns.google")

DELETE, KEEP = "@delete", "@keep"  # remove the key, and leave the key alone
REQUIRED = ("id", "group", "name", "text", "note", "brands", "min_sdk", "max_sdk", "kind", "values", "how", "needs", "confidence", "source", "restart", "danger")
OPTIONAL = ("limit", "dev_options")
KEY = re.compile(r"[a-z][a-z0-9_]{2,63}")
VALUE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,63}%?")
# Keys that could lock the user out, cut ADB, weaken a check or keep Developer options on. No entry may name one of them.
FORBIDDEN = re.compile(r"adb_.*|.*_adb|development_settings.*|.*development_show|lockscreen_disabled|lock_pattern.*|lock_screen_lock_after.*|device_provisioned"
                       r"|user_setup_complete|.*verifier.*|install_non_market.*|hidden_api.*|enabled_accessibility.*|accessibility_enabled|.*input_method.*|trust_agents.*"
                       r"|usb_.*|.*fingerprint.*|.*biometric.*|.*_proxy.*|airplane.*|display_size_forced|display_density_forced|policy_control|assistant|.*_listeners?")
# The only commands besides "settings" and "content". A blank and a word are all that may follow.
COMMAND = re.compile(r"cmd (?:uimode night|window density|overlay (?:list|enable-exclusive|disable))(?: [A-Za-z0-9._{}-]+)*")
READS = ("cmd uimode night", "cmd window density", "cmd overlay list --user 0 android")
PARTS = {"read", "write", "undo", "pattern", "undo_missing", "base"}
# A record is a setting that holds JSON. Such a step changes a few fields of one object in it: "object" is the path, "set" the fields.
RECORDS = {"lock_screen_theme_id_os": re.compile(r"time_view(\.(main_color|sub_color|location|unfold_location))?")}
FIELD = re.compile(r"#?(\{value\}|[A-Za-z0-9-]{1,16})")


class TweakError(Exception):
    """An expected error with a text for the user."""


# ---------------------------------------------------------------------------
# The catalog
# ---------------------------------------------------------------------------

def load(path=FILE):
    """The checked catalog, as {"schema", "updated", "about", "tweaks"}."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise TweakError("The list of tweaks cannot be read: %s" % e)
    problems = check(data)
    if problems:
        raise TweakError("The list of tweaks has errors: " + "  ".join(problems[:5]))
    return data


def check(data):
    """The problems of a catalog as texts. An empty list means that it can be used."""
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or not isinstance(data.get("tweaks"), list):
        return ["The file does not have the schema %s." % SCHEMA]
    out, ids, keys = [], set(), {}
    for n, e in enumerate(data["tweaks"]):
        name = e.get("id") if isinstance(e, dict) and isinstance(e.get("id"), str) else "entry %d" % (n + 1)
        out += ["%s: %s" % (name, p) for p in _check_entry(e)]
        if name in ids:
            out.append("%s: the id is used twice." % name)
        ids.add(name)
        for step in e.get("how") or [] if isinstance(e, dict) else []:
            target = _target(step) if isinstance(step, dict) else ""
            if target and target in keys:
                out.append("%s: %s is changed by %s too." % (name, target, keys[target]))
            keys[target] = name
    entries = {e.get("id"): e for e in data["tweaks"] if isinstance(e, dict)}
    for s in data.get("sets", []):
        out += ["The set %s has a wrong value for %s." % (s.get("id"), i) for i, label in s.get("tweaks", {}).items() if i not in entries or entries[i].get("needs") or label not in dict(_labels(entries[i]))]
    return out


def _check_entry(e):
    """Checks one entry of tweaks.json. A wrong entry stops the program at the start and not in the middle of a change."""
    if not isinstance(e, dict):
        return ["not an object."]
    out = ["unknown field %s." % k for k in e if k not in REQUIRED + OPTIONAL] + ["missing field %s." % k for k in REQUIRED if k not in e]
    if out:
        return out
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(e["id"])):
        out.append("the id may have small letters, digits and hyphens only.")
    out += ["%s has to be a text." % k for k in ("name", "text", "note", "source", "danger") if not isinstance(e[k], str)]
    out += ["%s is empty." % k for k in ("name", "text", "source") if not e[k]]
    for key, allowed in (("group", GROUPS), ("kind", ("switch", "choice")), ("needs", ("", "app")), ("confidence", CONFIDENCE), ("restart", (True, False))):
        if e[key] not in allowed:
            out.append("%s has an unknown value." % key)
    if not isinstance(e["brands"], list) or not e["brands"] or (e["brands"] != ["any"] and set(e["brands"]) - set(BRANDS)):
        out.append("brands has an unknown value.")
    if not isinstance(e["min_sdk"], int) or not (e["max_sdk"] is None or isinstance(e["max_sdk"], int) and e["max_sdk"] >= e["min_sdk"]):
        out.append("the Android versions are wrong.")
    if not isinstance(e["how"], list) or not all(isinstance(s, dict) for s in e["how"]):
        return out + ["how has to be a list of steps."]
    if e["needs"] == "app":
        return out + (["an entry for the app has no steps and no values."] if e["how"] or e["values"] else [])
    if not e["how"]:
        out.append("there are no steps.")
    for step in e["how"]:
        out += _check_step(step)
    return out + ([] if out else _check_values(e))


def _check_step(step):
    """Used for the catalog and for the undo file, because both decide what reaches the shell."""
    if "object" in step:
        fits = RECORDS.get(step.get("key"))
        if set(step) != {"namespace", "key", "object", "set"} or step["namespace"] not in NAMESPACES or not fits or not isinstance(step["object"], str) or not fits.fullmatch(step["object"]):
            return ["this record or its object is not allowed."]
        fields = step["set"]
        if not isinstance(fields, dict) or not fields or not all(KEY.fullmatch(k) and (type(v) is int or isinstance(v, str) and FIELD.fullmatch(v)) for k, v in fields.items()):
            return ["the fields of the record are wrong."]
        return []
    if "key" in step or "namespace" in step:
        if set(step) != {"namespace", "key"}:
            return ["a step for a setting has a namespace and a key only."]
        if step["namespace"] not in NAMESPACES:
            return ["the namespace %s is not allowed." % step["namespace"]]
        if not isinstance(step["key"], str) or not KEY.fullmatch(step["key"]) or FORBIDDEN.fullmatch(step["key"]):
            return ["the key %s is not allowed." % step["key"]]
        return []
    if set(step) - PARTS or not all(isinstance(v, str) for v in step.values()):
        return ["a step for a command has an unknown field."]
    out = ["a command has no %s." % k for k in ("read", "write", "undo", "pattern") if not step.get(k)]
    if out:
        return out
    if step["read"] not in READS:
        out.append("the read command is not allowed.")
    for name, fields in (("write", {"value"}), ("undo", {"old"}), ("undo_missing", {"value"})):
        text = step.get(name)
        if text is not None and (not COMMAND.fullmatch(text) or set(re.findall(r"{(.*?)}", text)) - fields or re.search(r"[{}]", re.sub(r"{(value|old)}", "", text))):
            out.append("the %s command is not allowed." % name)
    if "{value}" not in step["write"] or "{old}" not in step["undo"]:
        out.append("the write or the undo command has no place for the value.")
    for name in ("pattern", "base"):
        try:
            if name in step and re.compile(step[name]).groups != 1:
                out.append("%s needs one group." % name)
        except re.error:
            out.append("%s is not a valid pattern." % name)
    return out


def _check_values(e):
    if e["kind"] == "switch":
        if not isinstance(e["values"], dict) or set(e["values"]) != {"on", "off"}:
            return ["a switch needs a value for on and for off."]
    elif not isinstance(e["values"], list) or len(e["values"]) < 2 or not all(isinstance(v, dict) and set(v) == {"label", "value"} and v["label"] and isinstance(v["label"], str) for v in e["values"]):
        return ["a choice needs a list of labels and values."]
    pairs, out = _labels(e), []
    if len(dict(pairs)) != len(pairs):
        out.append("a label is used twice.")
    limit = e.get("limit")
    if limit is not None and (not isinstance(limit, dict) or set(limit) != {"min", "max"} or not all(isinstance(v, (int, float)) for v in limit.values())):
        return out + ["limit needs min and max."]
    if limit is None and any(s.get("key") == "font_scale" or s.get("base") for s in e["how"]):
        out.append("the size of text and display needs a limit.")
    for label, value in pairs:
        row = value if isinstance(value, list) else [value]
        if len(row) != len(e["how"]):
            out.append("%s needs %d values." % (label, len(e["how"])))
            continue
        if all(v == KEEP for v in row):
            out.append("%s changes nothing." % label)
        for step, v in zip(e["how"], row):
            if v == KEEP:
                continue
            if v == DELETE:
                if "read" in step and not step.get("undo_missing"):
                    out.append("%s has no command that removes the value." % label)
            elif not isinstance(v, str) or not VALUE.fullmatch(v):
                out.append("%s has a value with characters that are not allowed." % label)
            elif v.endswith("%") != bool(step.get("base")):
                out.append("%s has a percent value in the wrong place." % label)
            elif step.get("key") == "private_dns_specifier" and v not in DNS_HOSTS:
                out.append("%s is not on the list of DNS services." % v)
            elif limit and not _in_limit(limit, v):
                out.append("%s is outside the limit." % label)
    return out


def _in_limit(limit, value):
    n = _number(value.rstrip("%"))
    return n is not None and limit["min"] <= n <= limit["max"]


def _labels(entry):
    """[(label, value)] of a switch or a choice."""
    if isinstance(entry["values"], dict):
        return list(entry["values"].items())
    return [(v["label"], v["value"]) for v in entry["values"]]


def _row(entry, label):
    """One value for each step."""
    value = dict(_labels(entry))[label]
    return value if isinstance(value, list) else [value]


def available(catalog, brand, sdk):
    """Every entry with "fits": True, or the reason why the device cannot use it."""
    brand = str(brand or "").lower()
    brand = ALIASES.get(brand, brand)
    out = []
    for e in catalog["tweaks"]:
        fits = True
        if e["brands"] != ["any"] and brand not in e["brands"]:
            names = [BRANDS[b] for b in e["brands"]]
            fits = "Only on " + (names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1])
        elif sdk < e["min_sdk"]:
            fits = "Needs Android " + ANDROID.get(e["min_sdk"], "with API level %d" % e["min_sdk"])
        elif e["max_sdk"] is not None and sdk > e["max_sdk"]:
            fits = "Only up to Android " + ANDROID.get(e["max_sdk"], "with API level %d" % e["max_sdk"])
        out.append(dict(e, fits=fits))
    return out


# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------

class _Unreadable(Exception):
    """The device answered with an error."""


class _Lost(Exception):
    """The device object raised an exception, so the connection is gone. Its text can hold a serial number and is not used."""


def _ask(device, command):
    try:
        rc, text = device.shell_rc(command)
    except Exception as e:
        raise _Lost from e
    return rc, (text or "").replace("\r", "")


def _failed(rc, text):
    return rc != 0 or bool(re.search(r"\bException\b|Exception:|^Error:|Permission denial|can't find service|not found$", text, re.I | re.M))


def _why(text):
    if re.search(r"SecurityException|Permission denial|requires? .*permission", text, re.I):
        return "The ROM refused the change."
    return "The ROM did not accept the change."


def _target(step):
    if "object" in step:
        return "%s/%s#%s %s" % (step.get("namespace"), step["key"], step["object"], ",".join(sorted(step["set"])))
    return "%s/%s" % (step.get("namespace"), step["key"]) if "key" in step else str(step.get("read", ""))


def _record(device, step):
    """The whole record, and the object in it that the step changes."""
    rc, text = _ask(device, "settings get %s %s" % (step["namespace"], step["key"]))
    try:
        whole = part = json.loads(text)
        for name in step["object"].split("."):
            part = part[name]
    except (ValueError, KeyError, TypeError):
        raise _Unreadable(text)
    if rc or not isinstance(part, dict):
        raise _Unreadable(text)
    return whole, part


def _plain(part):
    return json.dumps(part, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _get(device, step):
    """(value, base). The value is None when the key does not exist. base is the number that percent values refer to."""
    if "object" in step:
        part = _record(device, step)[1]
        return _plain({k: part.get(k) for k in step["set"]}), None
    if "key" in step:
        rc, text = _ask(device, "settings get %s %s" % (step["namespace"], step["key"]))
        text = text.strip("\n")
        if _failed(rc, text):
            raise _Unreadable(text)
        return (None if text == "null" else text), None
    rc, text = _ask(device, step["read"])
    if _failed(rc, text) or not text.strip():
        raise _Unreadable(text)
    found, base = re.search(step["pattern"], text, re.M), None
    if step.get("base"):
        m = re.search(step["base"], text, re.M)
        if not m:
            raise _Unreadable(text)
        base = int(m.group(1))
    if not found and not step.get("undo_missing"):
        raise _Unreadable(text)
    return (found.group(1) if found else None), base


def _number(text):
    return float(text) if isinstance(text, str) and re.fullmatch(r"\d+(\.\d+)?", text) else None


def _same(a, b):
    """144 and 144.0 are the same value."""
    if a == b:
        return True
    x, y = _number(a), _number(b)
    return x is not None and x == y


def _wanted(value, base, step=None, old=None):
    """The text that the device will hold. None means no key."""
    if step and "object" in step:
        part = json.loads(old)
        for k, v in step["set"].items():
            v = v.replace("{value}", value) if isinstance(v, str) else v
            part[k] = int(v) if isinstance(part.get(k), int) and isinstance(v, str) and v.isdigit() else v
        return _plain(part)
    if value == DELETE:
        return None
    return str(int(round(base * int(value[:-1]) / 100.0))) if value.endswith("%") else value


def read(device, entries):
    """{id: {"value", "raw", "missing"}}.

    value is "on", "off", a label, "other", "missing" (no key exists, so the default of the ROM applies) or "unreadable".
    raw has one value for each step, with None for a key that does not exist."""
    out = {}
    for e in entries:
        if e.get("needs"):
            continue
        try:
            got = [_get(device, s) for s in e["how"]]
        except _Unreadable:
            out[e["id"]] = {"value": "unreadable", "raw": [], "missing": False}
            continue
        except _Lost as gone:
            raise gone.__cause__  # the caller knows the errors of its own device object
        raw = [v for v, _base in got]
        value = "missing" if all(v is None for v in raw) else "other"
        for label, _v in _labels(e):
            if all(v == KEEP or _same(now, _wanted(v, base, s, now)) for s, v, (now, base) in zip(e["how"], _row(e, label), got)):
                value = label
                break
        out[e["id"]] = {"value": value, "raw": raw, "missing": all(v is None for v in raw)}
    return out


# ---------------------------------------------------------------------------
# The undo file: one JSON object per line
# ---------------------------------------------------------------------------

def _load_journal(path):
    """The records. A damaged line, for example after a power cut, stays in the file as {"damaged": text}."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().split("\n")
    except FileNotFoundError:
        return []
    out = []
    for line in lines:
        if not line.strip():
            continue
        try:
            r = json.loads(line)
            good = isinstance(r, dict) and isinstance(r["n"], int) and isinstance(r["id"], str) and isinstance(r["undone"], bool) and isinstance(r["steps"], list)
            good = good and all(isinstance(s, dict) and isinstance(s["how"], dict) and (s["old"] is None or isinstance(s["old"], str)) and "new" in s for s in r["steps"])
        except (ValueError, KeyError):
            good = False
        out.append(r if good else {"damaged": line})
    return out


def _save_journal(path, records):
    """Writes the whole file under another name first, so a crash never leaves half a file."""
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for r in records:
            f.write((r["damaged"] if "damaged" in r else json.dumps(r, ensure_ascii=False)) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def history(journal_path):
    """All changes, newest first: {"n", "id", "name", "at", "target", "undone", "steps"}."""
    try:
        return [r for r in reversed(_load_journal(journal_path)) if "damaged" not in r]
    except OSError as e:
        raise TweakError("The undo file cannot be read: %s" % e)


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Changing
# ---------------------------------------------------------------------------

def _set_setting(device, step, value):
    """Writes or removes a key, and reads it back. (reached, value now, notes)"""
    ns, key, notes, want = step["namespace"], step["key"], [], value
    if "object" in step:  # the other parts of the record keep what they hold now
        whole, part = _record(device, step)
        for k, v in json.loads(value).items():
            if v is None:
                part.pop(k, None)
            else:
                part[k] = v
        value = json.dumps(whole, ensure_ascii=False, separators=(",", ":"))
    if value is None:
        ways = ["settings delete %s %s" % (ns, key), 'content delete --uri content://settings/%s --where "name=\'%s\'"' % (ns, key)]
    else:
        # The content command uses the colon as a separator, so a colon in the value gets a backslash.
        bound = "value:s:" + value.replace("\\", "\\\\").replace(":", "\\:")
        ways = ["settings put %s %s %s" % (ns, key, shlex.quote(value)), "content insert --uri content://settings/%s --bind name:s:%s --bind %s" % (ns, key, shlex.quote(bound))]
    said = ""
    for n, command in enumerate(ways):
        rc, text = _ask(device, command)
        said = said or (text if _failed(rc, text) else "")
        now = _get(device, step)[0]
        if _same(now, want):
            return True, now, ["The usual command had no effect. The second way worked."] if n else []
    notes.append(_why(said) if said else "The ROM accepted the command and kept the old value.")
    return False, now, notes


def _set_command(device, step, old, value, undoing):
    """The command that writes a value. Both values pass a strict pattern before, so nothing can break out of the quotes."""
    if value is None:
        command = step["undo_missing"].replace("{value}", str(old))
    else:
        command = step["undo"].replace("{old}", value) if undoing else step["write"].replace("{value}", value)
    rc, text = _ask(device, command)
    now = _get(device, step)[0]
    if _same(now, value):
        return True, now, []
    return False, now, [_why(text) if _failed(rc, text) else "The ROM accepted the command and kept the old value."]


def _move(device, step, old, value, undoing=False):
    """Takes one step from old to value. (reached, value now, notes)"""
    return _set_setting(device, step, value) if "key" in step else _set_command(device, step, old, value, undoing)


def _other_user(device):
    """Molt changes user 0 only. These commands act on the user that is on the screen."""
    rc, text = _ask(device, "am get-current-user")
    return rc == 0 and text.strip().isdigit() and text.strip() != "0"


def _usable_old(step, old):
    """An old value has to fit into the command that restores it."""
    if old is None:
        return "key" in step or bool(step.get("undo_missing"))
    if "object" in step:
        return _is_object(old)
    return len(old) <= 4000 and "\0" not in old and ("key" in step or bool(VALUE.fullmatch(old)))


def _is_object(text):
    try:
        return isinstance(text, str) and len(text) <= 4000 and "\0" not in text and isinstance(json.loads(text), dict)
    except ValueError:
        return False


def apply(device, entry, target, journal_path):
    """Changes one entry to "on", "off" or a label. True and False work for a switch.

    {"id", "status", "notes", "lost"}. status is done, already, refused (nothing was changed) or partial (a part was changed
    and can be undone). lost is True when the connection broke. The undo line then stays, because the change may have happened."""
    def answer(status, *notes, lost=False):
        return {"id": entry.get("id"), "status": status, "notes": [n for n in notes if n], "lost": lost}

    target = {True: "on", False: "off"}.get(target, target) if isinstance(target, bool) else target
    if _check_entry({k: v for k, v in entry.items() if k in REQUIRED + OPTIONAL}):
        return answer("refused", "This entry has errors, so it is not used.")
    if entry["needs"]:
        return answer("refused", "This works with Molt for Android only.")
    if entry.get("fits", True) is not True:
        return answer("refused", "%s." % entry["fits"])
    if target not in dict(_labels(entry)):
        return answer("refused", "This value is not on the list.")
    begun = False
    try:
        if _other_user(device):
            return answer("refused", "Another user is active on the device. Switch to the main user first.")
        steps = []
        for how, value in zip(entry["how"], _row(entry, target)):
            if value == KEEP:
                continue
            old, base = _get(device, how)
            new = _wanted(value, base, how, old)
            if not _same(old, new):
                if not _usable_old(how, old):
                    return answer("refused", "The old value cannot be restored later, so nothing was changed.")
                steps.append({"how": how, "old": old, "new": new})
        if not steps:
            return answer("already")
        try:
            records = _load_journal(journal_path)
            record = {"n": 1 + max([r.get("n", 0) for r in records] or [0]), "id": entry["id"], "name": entry["name"], "at": _now(), "target": target, "undone": False, "steps": steps, "tool": __version__}
            _save_journal(journal_path, records + [record])
        except OSError as e:
            return answer("refused", "The undo file could not be written, so nothing was changed (%s)." % e)
        begun, kept, notes, ok = True, [], [], True
        for step in steps:
            ok, now, said = _move(device, step["how"], step["old"], step["new"])
            notes += [n for n in said if n not in notes]
            if ok or not _same(now, step["old"]):
                kept.append(step)
            if not ok:
                break  # the next step can depend on this one, as the mode of the private DNS depends on the host
    except _Unreadable:
        if begun:
            return answer("partial", "The device did not answer the check after the change. The change can be undone.")
        return answer("refused", "The device does not show the present value, so nothing was changed.")
    except _Lost:
        if begun:
            return answer("partial", "The connection was lost during the change. Connect the device again and check this entry. It can be undone.", lost=True)
        return answer("refused", "The connection was lost. Nothing was changed.", lost=True)
    if len(kept) != len(steps):
        try:
            _save_journal(journal_path, records + ([dict(record, steps=kept)] if kept else []))
        except OSError:
            notes.append("The undo file still lists a change that did not happen.")
    if ok:
        return answer("done", *notes, "Restart the device to see the change." if entry["restart"] else "")
    if kept:
        return answer("partial", *notes, "A part of the change happened. It can be undone.")
    return answer("refused", *notes)


# ---------------------------------------------------------------------------
# Undoing
# ---------------------------------------------------------------------------

def undo(device, tweak_id, journal_path):
    """Restores the state before the changes of one tweak, or of all tweaks with None. The newest change goes first.

    {"status", "undone", "failed", "notes", "lost"}. status is done, nothing, partial or refused. undone and failed are lists of
    ids. A change that could not be undone stays in the undo file."""
    try:
        records = _load_journal(journal_path)
    except OSError as e:
        raise TweakError("The undo file cannot be read: %s" % e)
    todo = [r for r in reversed(records) if "damaged" not in r and not r["undone"] and tweak_id in (None, r["id"])]
    done, failed, notes, stuck, saved, lost = [], [], [], set(), set(), False
    if not todo:
        return {"status": "nothing", "undone": [], "failed": [], "notes": [], "lost": False}

    def note(record, text):
        notes.append("%s: %s" % (record.get("name") or record["id"], text))
    try:
        blocked = _other_user(device)
        if blocked:
            notes.append("Another user is active on the device. Switch to the main user first.")
        for r in [] if blocked else todo:
            targets = {_target(s["how"]) for s in r["steps"]}
            if targets & stuck:
                # An older value on top of a newer change that is still there would be lost at the next try.
                note(r, "An earlier change waits until the newer one is undone.")
                failed.append(r["id"])
                stuck |= targets
                continue
            good = True
            for s in reversed(r["steps"]):
                text = _undo_step(device, s)
                if text:
                    good = False
                    note(r, text)
            if good:
                r["undone"], r["undone_at"] = True, _now()
                _save_journal(journal_path, records)
                done.append(r["id"])
                saved.add(r["n"])
            else:
                stuck |= targets
                failed.append(r["id"])
    except OSError as e:
        notes.append("The undo file could not be written (%s)." % e)
    except _Lost:
        lost = True
        notes.append("The connection was lost. Connect the device again and repeat the undo.")
    failed += [r["id"] for r in todo if r["n"] not in saved]
    status = "done" if not failed and len(done) == len(todo) else "partial" if done else "refused"
    return {"status": status, "undone": _once(done), "failed": _once(failed), "notes": notes, "lost": lost}


def _undo_step(device, s):
    """"" after the old value was read back, or what went wrong."""
    how, old, new = s["how"], s["old"], s["new"]
    if _check_step(how) or not _usable_old(how, old) or not (new is None or (_is_object(new) if "object" in how else isinstance(new, str) and bool(VALUE.fullmatch(new)))):
        return "The line in the undo file is damaged."
    try:
        if _same(_get(device, how)[0], old):
            return ""
        ok, _now_value, said = _move(device, how, new, old, undoing=True)
    except _Unreadable:
        return "The device does not show the present value."
    return "" if ok else " ".join(said) or "The old value did not come back."


def _once(items):
    return list(dict.fromkeys(items))
