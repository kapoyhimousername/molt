import pytest

from molt import owners

DEVICE = """Current Device Policy Manager state:
  Device Owner: 
    admin=ComponentInfo{com.corp.mdm/com.corp.mdm.Admin}
    package=com.corp.mdm
    isOrganizationOwnedDevice=true
    User ID: 0

  Enabled Device Admins (User 0, provisioningState: 3):
"""
WORK = """  Profile Owner (User 10): 
    admin=ComponentInfo{com.x.island/com.x.Admin}
    package=com.x.island
    isOrganizationOwnedDevice=%s
"""


def judge(dump, listed="", confirmed=None):
    return owners.judge(owners.read(dump, listed), confirmed)


def test_no_owner():
    assert not judge("  Enabled Device Admins (User 0):\n", "no owners\n").blocked


def test_device_owner_is_named():
    v = judge(DEVICE)
    assert v.blocked and "com.corp.mdm" in v.message("molt")


def test_work_profile_does_not_stop():
    v = judge(WORK % "false")
    assert not v.blocked and "user 10" in v.notes[0]


def test_profile_owner_of_user_0_stops():
    assert judge("", "1 owner:\nUser  0: admin=com.o/.A,ProfileOwner\n").blocked


@pytest.mark.parametrize("line", ["Device Owner Type: 0", "Profile Owner: something new"])
def test_unknown_lines_need_the_second_source(line):
    assert judge("  %s\n" % line).blocked
    assert not judge("  %s\n" % line, "no owners\n").blocked


@pytest.mark.parametrize("line", ["Device Owner: null", "Profile Owner: null", "Device Owner Type: -1"])
def test_empty_values_are_no_owner(line):
    assert not judge("  %s\n" % line).blocked


USERS = "Users:\n  UserInfo{0:x:c13}\n    Has profile owner: %s\n  UserInfo{10:y:1030}\n    Has profile owner: true\nDevice properties:\n  Device managed: %s\n"


def test_user_record_settles_unknown_lines():
    """ColorOS 17 prints nothing for "dpm list-owners"."""
    assert not owners.judge(owners.read("  Device Owner Type: 0\n", "", USERS % ("false", "false"))).blocked
    assert owners.judge(owners.read("  Device Owner Type: 0\n", "", "")).blocked


def test_managed_without_a_name_stops():
    assert owners.judge(owners.read("", "", USERS % ("false", "true"))).blocked
    assert owners.judge(owners.read("", "", USERS % ("true", "false"))).blocked
    assert owners.judge(owners.read(DEVICE, "", USERS % ("false", "true")), "com.corp.mdm").blocked is False


def test_confirmation():
    found = owners.read(DEVICE)
    owners.confirm(found, "com.corp.mdm")
    assert not owners.judge(found, "com.corp.mdm").blocked
    assert owners.judge(found, "com.other").blocked
    with pytest.raises(owners.OwnerError):
        owners.confirm(found, "com.other")


@pytest.mark.parametrize("dump", [
    DEVICE.replace("com.corp.mdm", "com.airwatch.androidagent"),
    (WORK % "true").replace("User 10", "User 0"),
])
def test_company_owner_cannot_be_confirmed(dump):
    found = owners.read(dump)
    package = found.owners[0].package
    with pytest.raises(owners.OwnerError):
        owners.confirm(found, package)
    assert owners.judge(found, package).blocked


def test_real_output_of_an_unmanaged_oneplus_pad_pro():
    """OPD2404, ColorOS 17.0.0.101(CN01), 2026-12-30. The old check matched the words "Device Owner". "dumpsys user" had no owner line."""
    dump = """  Device Owner Type: -1
  Has PO:

PersonalAppsSuspensionHelper
  critical packages: 1 app
"""
    v = judge(dump)
    assert not v.blocked and not v.notes
