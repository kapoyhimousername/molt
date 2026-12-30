"""Device owners and profile owners: which app manages the device, and whether Molt may work on it.

Android registers at most one device owner and at most one profile owner per user. AOSP prints such a record in
"dumpsys device_policy" only when an app is registered (OwnersData.dump). A CA certificate, a VPN app or a plain
device admin creates no record. "dpm list-owners" prints the same records in one line each. "dumpsys user" holds
"Device managed" and "Has profile owner" for each user, without the name of the app (UserManagerService). A ROM can
leave one source out: ColorOS 17 on OPD2404 printed nothing for "dpm list-owners" on 2026-12-30.
"""
from __future__ import annotations

import re

# Common management apps of companies and schools (not every one). A device with one of these as owner is never overridden.
ORGANIZATION_APPS = {
    "com.google.android.apps.work.clouddpc": "Android Device Policy (Google)",
    "com.google.android.apps.enterprise.dmagent": "Google Apps Device Policy",
    "com.microsoft.windowsintune.companyportal": "Intune Company Portal (Microsoft)",
    "com.microsoft.intune": "Microsoft Intune",
    "com.airwatch.androidagent": "Workspace ONE Intelligent Hub (Omnissa)",
    "com.mobileiron": "Ivanti Mobile@Work",
    "com.sds.emm.cloud.knox.samsung": "Knox Manage (Samsung)",
    "com.manageengine.mdm.android": "ManageEngine MDM",
    "com.hexnode.hexnodemdm": "Hexnode UEM",
    "net.soti.mobicontrol.androidwork": "SOTI MobiControl",
}


class OwnerError(Exception):
    """An expected, user-facing error."""


class Owner:
    def __init__(self, kind, user, package="", admin="", organization_owned=False):
        self.kind, self.user, self.package, self.admin = kind, user, package, admin
        self.organization_owned = organization_owned

    def text(self):
        kind = "Device owner" if self.kind == "device" else "Profile owner"
        return "%s, user %s: %s" % (kind, "?" if self.user is None else self.user, self.admin or self.package or "unnamed app")


class Found:
    """owners: the records. unclear: lines that look like a record but have an unknown shape."""

    def __init__(self, owners, unclear):
        self.owners, self.unclear = owners, unclear


def _from_dumpsys(text):
    """Owner records from "dumpsys device_policy". Only whole records count. A line such as "Device Owner Type: -1" is no owner, and reading it
    as one was the defect that called the tablet of the owner managed."""
    owners, unclear, current, depth = [], [], None, 0
    for line in (text or "").split("\n"):
        indent = len(line) - len(line.lstrip())
        body = line.strip()
        head = re.match(r"^(Device|Profile) Owner(?: \(User (\d+)\))?\s*:\s*$", body)
        if head:
            current = Owner(head.group(1).lower(), int(head.group(2)) if head.group(2) else None)
            owners.append(current)
            depth = indent
            continue
        if current is not None and (not body or indent <= depth):
            current = None
        if current is not None:
            m = re.match(r"^admin=(?:ComponentInfo\{)?([\w.]+/[\w.$]+)", body)
            if m:
                current.admin, current.package = m.group(1), m.group(1).split("/")[0]
            m = re.match(r"^package=([\w.]+)$", body)
            if m:
                current.package = m.group(1)
            m = re.match(r"^User ID:\s*(\d+)$", body)
            if m:
                current.user = int(m.group(1))
            if body == "isOrganizationOwnedDevice=true":
                current.organization_owned = True
            continue
        m = re.match(r"^(?:Device|Profile) Owner\b(.*)$", body)
        if m and not re.search(r"[:=]\s*(null|none|false|-1|\{\}|\[\])\s*$", m.group(1), re.I):
            unclear.append(body[:160])
    return owners, unclear


def _from_list(text):
    """Records of "dpm list-owners", or None when the ROM gives no usable answer."""
    if re.search(r"^\s*no owners\s*$", text or "", re.M):
        return []
    owners = []
    for m in re.finditer(r"^User\s+(\d+): admin=([\w.]+/[\w.$]+)(.*)$", text or "", re.M):
        user, admin, flags = int(m.group(1)), m.group(2), m.group(3)
        kinds = [k for k, flag in (("device", ",DeviceOwner"), ("profile", "ProfileOwner")) if flag in flags]
        for kind in kinds:
            owners.append(Owner(kind, user, admin.split("/")[0], admin))
    return owners or None


def _from_users(text):
    """(device managed, user 0 has a profile owner). None means that the ROM does not say."""
    device = re.search(r"^\s*Device managed:\s*(true|false)\s*$", text or "", re.M)
    main = re.search(r"UserInfo\{0:.*?(?=UserInfo\{|\Z)", text or "", re.S)
    profile = re.search(r"^\s*Has profile owner:\s*(true|false)\s*$", main.group(0), re.M) if main else None
    return tuple(None if m is None else m.group(1) == "true" for m in (device, profile))


def read(dumpsys_text, list_text="", users_text=""):
    """Owner records from both commands, because each of them misses some."""
    owners, unclear = _from_dumpsys(dumpsys_text)
    listed = _from_list(list_text)
    if listed is not None:
        # Both commands read the same records. The list settles lines of an unknown shape.
        unclear = []
        for o in listed:
            same = [x for x in owners if x.kind == o.kind and (x.user == o.user or x.user is None)]
            if same:
                same[0].user = o.user
                same[0].package = same[0].package or o.package
                same[0].admin = same[0].admin or o.admin
            else:
                owners.append(o)
    managed, profile = _from_users(users_text)
    named = {o.kind for o in owners if o.kind == "device" or o.user in (0, None)}
    if managed is False and profile is False:
        unclear = []
    if managed and "device" not in named:
        unclear.append("Device managed: true, but no app is named")
    if profile and "profile" not in named:
        unclear.append("Has profile owner: true for user 0, but no app is named")
    return Found(owners, unclear)


class Verdict:
    """Whether Molt may work on the device, and why not."""
    def __init__(self, blocked, notes, unclear):
        self.blocked, self.notes, self.unclear = blocked, notes, unclear

    def message(self, command):
        """The verdict as sentences with the next step."""
        if self.unclear and not self.blocked_owners:
            return ("Android printed an owner entry that Molt cannot read: %s. Nothing was changed. "
                    "Run '%s owners' and report its output." % (" | ".join(self.unclear[:3]), command))
        o = self.blocked_owners[0]
        lines = ["An app is registered as the owner of this device: %s. Nothing was changed." % o.text()]
        name = ORGANIZATION_APPS.get(o.package)
        if name or (o.kind == "profile" and o.organization_owned):
            lines.append("%s belongs to a company or school. Ask its IT department." % (name or o.package))
        else:
            lines.append("On a work or school device, stop here and ask the IT department.")
            lines.append("On your own device, open %s and remove its device owner or work mode there, then run this again. "
                         "Certificates and VPN apps do not cause this." % (o.package or "that app"))
            if o.package:
                lines.append("If you installed that app yourself and want to keep it, run: %s owners --confirm-own-device %s" % (command, o.package))
        return "\n".join(lines)


def judge(found, confirmed_package=None):
    """Owners of user 0 stop Molt. Owners of other users do not, because Molt only changes user 0."""
    blocking, notes = [], []
    for o in found.owners:
        if o.kind == "profile" and o.user not in (0, None):
            notes.append("%s manages only user %s (a work profile or cloned space). Molt changes user 0 only and leaves it alone." % (o.package or "An app", o.user))
        elif o.package and o.package == confirmed_package and may_confirm(o):
            notes.append("%s is the owner of this device. You confirmed that this is your own device." % o.package)
        else:
            blocking.append(o)
    v = Verdict(bool(blocking or found.unclear), notes, found.unclear)
    v.blocked_owners = blocking
    return v


def may_confirm(owner):
    return owner.package not in ORGANIZATION_APPS and not (owner.kind == "profile" and owner.organization_owned)


def confirm(found, package):
    match = [o for o in found.owners if o.package == package]
    if not match:
        raise OwnerError("%s is not registered as an owner on this device. Nothing was recorded." % package)
    if not all(may_confirm(o) for o in match):
        raise OwnerError("%s manages this device for a company or school. This cannot be confirmed as your own device." % package)


def describe(found):
    lines = [o.text() for o in found.owners] + ["Unreadable entry: " + u for u in found.unclear]
    return lines or ["No device owner and no profile owner."]
