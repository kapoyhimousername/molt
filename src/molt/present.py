"""What is already changed on a device, by Molt or by someone else, and what kind of device it is. Pure functions."""
from __future__ import annotations

import re

OFF_STATES = ("disabled", "removed_for_user0")
WORDS = {"uninstall": "Not installed", "disable": "Off", "suspend": "Suspended", "mute": "Silent", "bg_restrict": "Limited", "restrict_overlay": "No windows over other apps"}
BLOCKED = ("ignore", "deny")


def reached(action, now, sdk, parts=None):
    """True when the device already is in the state that the action would create. Unknown values count as "not reached".
    parts names what an earlier run of Molt achieved. A ROM can refuse a part, and that part is not expected then."""
    if not now:
        return False
    ops = now.get("ops") or {}

    def blocked(op, since):
        return sdk < since or (parts is not None and op not in parts) or ops.get(op) in BLOCKED
    if action in ("disable", "suspend"):
        return bool(now.get("suspended"))  # an app that is off never gets here, its row already says so
    limited = blocked("RUN_ANY_IN_BACKGROUND", 28) and blocked("RUN_IN_BACKGROUND", 24)
    if action == "bg_restrict":
        return sdk >= 24 and limited and parts != []
    if action == "mute":
        quiet = now.get("notifications") is False or ops.get("POST_NOTIFICATION") in BLOCKED
        return (quiet or (parts is not None and "POST_NOTIFICATIONS" not in parts)) and limited and parts != []
    if action == "restrict_overlay":
        return ops.get("SYSTEM_ALERT_WINDOW") in BLOCKED
    return False


def applied(package, wanted, row_state, now, sdk, mine):
    """The state of a package that needs no change any more, as {"word", "by"}, or None.

    wanted is the action that Molt would suggest. mine is the entry of this package in the state file, or None.
    A device can refuse an action. The run then used another one, and that one counts while it holds. A limit that the user
    chose does not count as "off", so new research can still suggest more."""
    word = None
    done = (mine or {}).get("desired_action")
    if row_state == "removed_for_user0":
        word, mine = WORDS["uninstall"], mine if done == "uninstall" else None
    elif row_state == "disabled":
        word, mine = WORDS["disable"], mine if done == "disable" else None
    elif done == wanted and reached(wanted, now, sdk, mine.get("achieved")) or reached(wanted, now, sdk):
        word = WORDS["suspend" if wanted == "disable" else wanted]
        mine = mine if done == wanted or (wanted == "disable" and done == "suspend") else None
    elif done and done != wanted and mine.get("requested_action") == wanted and reached(done, now, sdk, mine.get("achieved")):
        word = WORDS[done]
    return {"package": package, "word": word, "by": "Molt" if mine else ""} if word else None


def form_factor(characteristics, size_text, density_text, hinge=False):
    """"tablet" or "phone". The build property decides when it names a tablet. Otherwise 600 dp decide, as in Android's own
    layouts, except on a device with a hinge: an open foldable is still a phone."""
    if "tablet" in (characteristics or "").lower().split(","):
        return "tablet"
    size = re.search(r"Physical size:\s*(\d+)x(\d+)", size_text or "")
    density = re.search(r"Physical density:\s*(\d+)", density_text or "")
    if size and density and int(density.group(1)) and not hinge:
        if min(int(size.group(1)), int(size.group(2))) * 160 / int(density.group(1)) >= 600:
            return "tablet"
    return "phone"


def picture_for(table, model, form):
    """The picture entry of a model, or the drawing for its form. Only the exact model code counts, because a global
    version can look different."""
    for d in table["devices"]:
        if model.upper() in (m.upper() for m in d["models"]):
            return d
    return {"name": "", "form": form, "fallback": table["fallback"][form]}
