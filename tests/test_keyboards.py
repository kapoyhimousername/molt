"""When a preinstalled keyboard may be turned off."""
from molt import core, keyboards

GBOARD = "com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME"
SWIFT = "com.touchtype.swiftkey.beta/com.touchtype.KeyboardService"
VIVO = "com.vivo.ai.ime.nex/com.vivo.ai.ime.main.IMEService"
LIST = """%s:
  mId=%s mSettingsActivityName=x mIsVrOnly=false
  Service:
    priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=false
    ServiceInfo:
      name=x
      enabled=true exported=true directBootAware=%s
      ApplicationInfo:
        flags=0x1 directBootAware=false
"""
TABLE = core.keyboard_table()


def device(*boards, lock="PASSWORD", selected=GBOARD):
    def shell(command):
        if command == "ime list -a":
            return "".join(LIST % (n, n, str(b).lower()) for n, b in boards)
        if command == "ime list -s":
            return "\n".join(n for n, _b in boards)
        if command.startswith("settings get"):
            return selected
        return "User State:\n  User 0\n    CredentialType: %s\n  User 999\n    CredentialType: NONE" % lock
    return keyboards.read(shell, TABLE)


def test_reading():
    state = device((GBOARD, True), (VIVO, True))
    assert state["lock"] == "PASSWORD" and state["selected"] == GBOARD
    assert {k["name"]: (k["direct_boot"], k["kind"], k["selected"]) for k in state["keyboards"]}["Gboard"] == (True, "replacement", True)


def test_no_replacement():
    state = device((VIVO, True), selected=VIVO)
    assert keyboards.next_step(state)[0] == "install"
    assert keyboards.lock_reason("com.vivo.ai.ime.nex", state, None, TABLE)


def test_replacement_that_does_not_start_before_the_unlock():
    state = device((VIVO, True), (SWIFT, False), selected=SWIFT)
    assert keyboards.next_step(state)[0] == "install"


def test_the_order_of_steps():
    state = device((VIVO, True), (GBOARD, True), selected=VIVO)
    assert keyboards.next_step(state)[0] == "select"
    state = device((VIVO, True), (GBOARD, True))
    assert keyboards.next_step(state)[0] == "test"
    assert "Test Gboard" in keyboards.lock_reason("com.vivo.ai.ime.nex", state, None, TABLE)
    proof = {"component": GBOARD}
    assert keyboards.lock_reason("com.vivo.ai.ime.nex", state, proof, TABLE) == ""
    assert keyboards.lock_reason("com.vivo.ai.ime.nex", state, {"component": SWIFT}, TABLE)


def test_the_last_keyboard_for_the_lock_screen_stays():
    """SwiftKey Beta is in use and does not start before the unlock. Then Gboard has to stay, although it is not in use."""
    state = device((SWIFT, False), (GBOARD, True), selected=SWIFT)
    assert "only keyboard" in keyboards.lock_reason("com.google.android.inputmethod.latin", state, None, TABLE)
    assert keyboards.lock_reason("com.example.app", state, None, TABLE) is None


def test_secure_keyboards():
    state = device((GBOARD, True))
    assert "secure keyboard" in keyboards.lock_reason("com.vivo.secime.service", state, {"component": GBOARD}, TABLE)
    assert keyboards.lock_reason("com.oplus.securitykeyboard", state, None, TABLE) == ""


def test_proof():
    assert keyboards.check_locked({}, GBOARD, "RUNNING_LOCKED", GBOARD)[0] is True
    assert keyboards.check_locked({}, VIVO, "RUNNING_LOCKED", GBOARD)[0] is False
    assert keyboards.check_locked({}, GBOARD, "RUNNING_UNLOCKED", GBOARD)[0] is None
