"""Decides whether a preinstalled keyboard can be turned off without locking the user out.

Before the first unlock after a restart, Android starts only keyboards whose service says directBootAware=true. If no such
keyboard is left, a text password cannot be typed. So a preinstalled keyboard stays locked in Molt until a replacement
is selected and one restart has proven that Android offers it on the lock screen. docs/research/keyboards.md has the sources.
"""
from __future__ import annotations

import re

COMPONENT = re.compile(r"^([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)+)/([A-Za-z0-9_.$]+)$")


def parse_list(text):
    """Blocks of "ime list -a" as {component: directBootAware or None}. The value counts only inside its own block."""
    found, name = {}, None
    for line in (text or "").split("\n"):
        head = line.strip().rstrip(":")
        if line and not line[0].isspace() and line.rstrip().endswith(":") and COMPONENT.match(head):
            name = head
            found.setdefault(name, None)
        elif name:
            m = re.search(r"\bdirectBootAware=(true|false)\b", line)
            if m and found[name] is None:
                found[name] = m.group(1) == "true"
    return found


def parse_short(text):
    return [x.strip() for x in (text or "").split("\n") if COMPONENT.match(x.strip())]


def lock_type(text):
    """NONE, PATTERN, PIN or PASSWORD of the main user, or an empty text."""
    part = re.split(r"^\s*User \d+", text or "", flags=re.M)
    heads = re.findall(r"^\s*User (\d+)", text or "", re.M)
    for number, block in zip(heads, part[1:]):
        if number == "0":
            m = re.search(r"CredentialType:\s*(\w+)", block)
            return m.group(1).upper() if m else ""
    m = re.search(r"CredentialType:\s*(\w+)", text or "")
    return m.group(1).upper() if m else ""


def package(component):
    m = COMPONENT.match(component or "")
    return m.group(1) if m else ""


def read(shell, table):
    """The keyboards of the device. shell runs one command on the device. Reads only."""
    listed = parse_list(shell("ime list -a"))
    enabled = parse_short(shell("ime list -s"))
    selected = shell("settings get secure default_input_method").strip()
    known = {k["package"].lower(): k for k in table["keyboards"]}
    names = {k["package"].lower(): k["name"] for k in table["keyboards"] + table["replacements"]}
    good = {r["package"].lower() for r in table["replacements"]}
    rows = []
    for component, boot in sorted(listed.items()):
        pkg = package(component)
        entry = known.get(pkg.lower())
        rows.append({"component": component, "package": pkg, "name": names.get(pkg.lower(), pkg), "direct_boot": boot, "enabled": component in enabled,
                     "selected": component == selected, "kind": entry["kind"] if entry else ("replacement" if pkg.lower() in good else "other")})
    return {"keyboards": rows, "selected": selected, "lock": lock_type(shell("dumpsys lock_settings"))}


def replacements(state):
    """Keyboards that may replace the preinstalled one. Voice input also counts as a keyboard for Android, so only known names are accepted."""
    return [k for k in state["keyboards"] if k["kind"] == "replacement"]


def next_step(state, proof=None):
    """What is missing before a preinstalled keyboard can go: ("install" | "select" | "test" | "ready", text)."""
    found = replacements(state)
    if not found:
        return "install", "Install Gboard or SwiftKey first."
    fit = [k for k in found if k["direct_boot"]]
    if not fit:
        return "install", "%s cannot start before the first unlock after a restart. Install Gboard." % found[0]["name"]
    now = next((k for k in fit if k["selected"]), None)
    if not now:
        return "select", "Choose %s as the keyboard first." % " or ".join(sorted({k["name"] for k in fit}))
    if not proof or proof.get("component") != now["component"]:
        return "test", "Test %s on the lock screen first. The test restarts the device once." % now["name"]
    return "ready", "%s passed the test on the lock screen." % now["name"]


def lock_reason(pkg, state, proof, table):
    """Why this keyboard cannot be turned off now, or an empty text. None when the package is not a keyboard."""
    entry = next((k for k in table["keyboards"] if k["package"].lower() == pkg.lower()), None)
    here = [k for k in (state or {}).get("keyboards", []) if k["package"].lower() == pkg.lower()]
    if any(k["direct_boot"] and k["enabled"] for k in here) and not any(k["direct_boot"] and k["enabled"] and k not in here for k in state["keyboards"]):
        return "This is the only keyboard that works before the first unlock after a restart."
    if not entry:
        return None
    if entry["safe_to_turn_off"] == "no":
        return "Password fields and payment apps need this secure keyboard."
    if state is None:
        return "Read the device again to check the keyboards."
    if any(k["selected"] and k["package"].lower() == pkg.lower() for k in state["keyboards"]):
        return "This is the keyboard in use. Choose another one first."
    if entry["kind"] == "secure":
        return ""
    step, text = next_step(state, proof)
    return "" if step == "ready" else text


def check_locked(state, short_text, user_state, component):
    """The proof after a restart, read before the unlock. Returns (passed or None, text)."""
    if "RUNNING_LOCKED" not in user_state:
        return None, "The device was already unlocked, so this restart proves nothing. Run the test again and leave the device locked."
    if component in parse_short(short_text):
        return True, "Android offers this keyboard on the lock screen."
    return False, "Android does not offer this keyboard before the unlock. The old keyboard must stay."
