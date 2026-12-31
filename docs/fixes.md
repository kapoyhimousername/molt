# Fixes that have to stay

Each row is a fault that happened. Read the row before you change the code it names. A change that removes the cause in column 3 brings the fault back, and in most rows a test then fails.

## On real devices

| Fault | Cause | Fix, and its place | Test |
| --- | --- | --- | --- |
| Changes of the last seconds were lost after the restart | `adb reboot` is hard. The package manager writes its files up to ten seconds later | `core.Adb.restart`: waits 11 s, then `svc power reboot` | `selftest`, emulator |
| A run or an undo failed about 20 s after the unlock | ColorOS 17 drops the USB connection once after the first unlock that follows a restart, and builds a new one. Seen on the OnePlus Pad Pro, 2026-12-30 | `core.Adb.run` and `wait_back`: wait up to 5 minutes and send a command again only when it never arrived. "error: closed" is not sent again, because that command may have run | `tests/test_reconnect.py` |
| After the restart the PC did not see the tablet at all | ColorOS 17 left USB debugging off until the cable was unplugged and plugged in again. The owner found this after the first test had ended | `core.Adb.replug`: starts the adb server again after 20 s, and tells the user after 30 s what to do. After a restart these times start 80 s later. `Adb.gaps` keeps what helped | `tests/test_reconnect.py` |
| A cable that joined a Wi-Fi connection caused no message and no synchronization | The window acted only when no device was connected before. Molt had found the tablet over Wi-Fi 90 s earlier, on the OnePlus Pad Pro, 2027-01-01. A cable of another device was ignored too | `Store.qml`: `connected()` acts on each change between Wi-Fi and cable | the click-through, `_synchronization` |
| On Android 12 and older, the apps for calls, messages and the web were not locked by their job, only by the library | `cmd role get-role-holders` is an unknown command there (run 53015980610). Android 8 and 9 have no roles at all | `core.collect_roles` reads `dumpsys role`, or the settings on Android 8 and 9 | `tests/test_roms.py`, the emulator run |
| The synchronization was lost when the app gave no answer, for example before the first unlock after a restart | One question without a second try, and a fault was not shown | `Store.qml`: `syncLater()` asks again after 15 s, 1 and 3 minutes. Help, Tools shows the last time | the click-through |
| The result of a run did not reach the app | The page with the result was still open, and the synchronization waited for no run at all | `Store.qml`: `syncSoon` stops only while a run is going | the click-through |
| A fresh app got nothing from the PC | The app had nothing to export yet, and its refusal ended the exchange before the PC sent | `sync.run`: the two directions do not depend on each other | `tests/test_sync.py` |
| Newer data could count as known and stay out | Exports were compared by the text of their time in whole seconds, which is wrong within one second, after a change of the time zone, and with a clock that was set back | `knowledge.import_zip`: `direct`, `_moment` | `tests/test_sync.py` |
| A file that the app did not take over was never sent again | The app imports after the copy ended, so the PC saw no fault | `sync.run` compares `yours`, the time of the last file that the app has | `tests/test_sync.py` |
| The keyboard test ended with "error: closed" 15 s after its restart | ColorOS 17 ended the USB connection while Molt read one app, and Molt repeats no command that may have run | `core.ONLY_READS`: a question that changes nothing is asked again once | `tests/test_reconnect.py` |
| The window waited 104 s for a device that adb listed | The connection was dead, and every question had 120 s | `core.Adb.device_key`: 25 s, then what to do. `connect` uses the other connection of the same device | `tests/test_reconnect.py` |
| Silence and limits were refused on ColorOS 17 | The switch "Disable system optimization" was off during the first test (confirmed by the owner). `cmd appops set` then ends with MANAGE_APP_OPS_MODES | `_restrict_then_maybe_suspend`: suspends when every limit fails. `pm suspend` works there | `selftest` |
| Uninstall and disable of system apps were refused | Android 17 refuses `pm uninstall`, and ColorOS 17 refuses `pm disable-user` for a few of its own apps | `data/roms.json` names the apps, and `planner.refusals` leaves the action out. The opt-in helper `onphone.uninstall17` works on the OnePlus Pad Pro | `selftest`, device test |
| The tablet was called managed by a company | The line `Device Owner Type: -1` was read as an owner | `owners._from_dumpsys` reads whole records from two commands | `tests/test_owners.py` |
| Checks after the restart found nothing | Before the first unlock, Android hides the state of many apps | `cmd_finish` waits for the unlock | `selftest` |

## Android app

| Fault | Cause | Fix, and its place | Test |
| --- | --- | --- | --- |
| Commands hung or lost their answer | The client of libadb-android waits without a limit when an answer arrives early | Own client in `Adb.kt`. The library does the pairing only | `AdbTest.kt`, emulator |
| The app did not start: a data file was missing | Chaquopy leaves files inside the archive | `extractPackages("molt")` in `build.gradle.kts` | emulator |
| The release build stopped at the first command, the debug build worked | R8 renamed `Shell$Result` and `Shell$Running`, which Python calls by name | Rules in `proguard.pro` | emulator, step "release build" |
| The extras stopped the app | Android forbids network traffic on the main thread, also inside the device | One writer thread in `HelperLink` | emulator |
| Android 12 did not find the port of Wireless debugging | It does not always announce the port | `Shell.used`: tries the ports in use from 30000 to 60999 | emulator, API 31 |
| After a restart the app said "Not connected" or waited without an end | The restart turns Wireless debugging off. Android ignores the switch until Wi-Fi is connected, which needs some seconds | `Store.look` turns it on again when Wi-Fi is there, up to four times with 25 s between, and `run == "wait"` explains it | emulator, API 31 |
| The first rows of the list were behind the header | The header gets its height after the first layout | The estimate and `scrollToItem(0)` in `AppsPage` | pictures |
| A control under the floating bar got no tap | The page scrolls under the bar | `LocalBelow` keeps free space after the last element | pictures, emulator |
| The keyboard covered the list | Missing inset | `imePadding` in `Window.kt` | emulator |
| A plain button had no edge in the light theme with animations off | White on white. The edge came only from the light effect | A thin border in `Btn`, `Kit.kt` and `Btn.qml` | pictures |
| The device test in the Android app restarted the device before it said what to do afterwards | `probe.restart_begin` restarted by itself, as it must on a PC | `restart_begin` only makes the changes. The button **Restart now** of the app restarts, and on a PC `restart_wait` does | `tests/test_probe.py`, emulator |
| Imported answers of a PC without a device never reached the Android app | `knowledge.export` refused an export without devices, and `sync.run` took that for "nothing to send" | Entries of the user's library count as content | `tests/test_sync.py`, emulator |
| A disconnection between a change and its undo left an app changed when the user declined the restart | Only the restart step and the next test undid open changes | `Probe.finish` undoes what is open | `tests/test_probe.py` |
| The package for Fedora 45 could not be installed on Fedora 44 | Files in `site-packages` tie a package to the Python of one release | The program lies in `/usr/share/molt`, and the build server installs the same file on both releases | job "Fedora 44" and "Fedora 45" |
| HyperOS offered "Turn off" for system apps, and every one of them was refused | The planner knew only guesses about ROMs | `data/roms.json` and `planner.refusals` | `tests/test_roms.py` |
| A refused "Turn off" ended in a limit, although the ROM accepts to suspend | The fallback tried the limit first | `Applier._strongest` | `tests/test_roms.py` |
| Silence was reported as "partial" and left the app-op POST_NOTIFICATION at "allow" | Since Android 13 the permission decides about it | `act_mute` leaves the app-op alone when the permission can be read | `tests/test_roms.py` |
| On HyperOS, Repair would report limited apps after every restart | The ROM lifts RUN_ANY_IN_BACKGROUND at the start | `cmd_finish` sets it once more, notes it and does not expect it again | `tests/test_roms.py` |
| The device test left out the uninstall when an earlier test had left its app suspended | The apps were read before the open changes were undone | `probe.test` undoes them first | `tests/test_probe.py` |
| **Start pairing** lay under the bar on a phone of 411 x 731 dp (run 52927137106, Android 12) | The panel **Devices that work** stood above the steps | `ui/Pages.kt`: the panel stands below the steps | the emulator run, `run.sh --check` |
| Sheets and the loading screen were laid out for a window of 400 x 800 | They read `LocalRoom` outside the place that sets it, and got its default | `ui/Window.kt`: `Sheets`, `Opening` and `Toast` provide their own `Room` | `run.sh --check` |
| With large letters, words broke in the middle and keys lay over text | Words and key shared a row in every width | `ui/Kit.kt`: `tight`, `Split`, `Searched`, `held` | `run.sh --check` |
| Circle to Search did not open on ColorOS 17, and the message blamed a missing Google app | The ROM leaves `voice_interaction_service` empty, and empties it again at each restart, although the Google app is the assistant. Android then runs no voice service and refuses ("No active implementation" in `dumpsys voiceinteraction`, OnePlus Pad Pro, 2027-01-01). [MiCTS](https://github.com/parallelcc/MiCTS/pull/192) found the same on a OnePlus Ace 5 | `Extras.kt`: `assistant()` sets the service, `circle()` repairs it and tries again. `Circle.why` names the true cause | `CircleTest.kt`, `circle_to_search` in `tools/android_test.py` |
| A gesture that failed said nothing in other apps | The message showed only inside Molt | `Extras.kt`: `fault()` shows a message of Android, and the page **Extras** keeps the reason | |
| Molt did not see a hold when a finger landed on the column of the finger before it. Found while a test of the emulator with Android 12 failed (run 53015980610) | Linux leaves out a value that equals the last one of the slot, and Molt had forgotten the old value | `Touch.kt`: `event` keeps the place, and a finger counts from the end of its packet on | `TouchTest.kt`, the emulator run |
| On Android 12 and older, the assistant from before was not remembered | `cmd role get-role-holders` is an unknown command there | `Extras.kt`: `assistant()` reads the setting `assistant` | the emulator run |

## Window

| Fault | Cause | Fix, and its place | Test |
| --- | --- | --- | --- |
| Dark edges in the panes of glass | Outside of the source there is no picture | `pane.frag` fills that part with the tint | pictures |
| A search showed "14 of 1" beside a group | The count of selected apps ignored the search | `AppsPage`: a filtered list shows only its own number | pictures |
| A remembered device showed "Android undefined" | The list of known devices holds no version | `DevicePage` leaves the line out | pictures |
| The type `Pane` was not found | Qt Quick Controls has a type with this name | The part is called `GlassPane` | every start |
| Text of private settings and the lock screen record were in the log | They were written as the device printed them | `link.mask`, `knowledge.SAFE` and `SECRET` | `tests/test_probe.py`, `tests/test_knowledge.py` |
| The name of the Windows account was in the log and in the export | `adb push` prints the whole path of the file | `link.mask` hides the name in `C:\Users\` and `/home/` | `tests/test_link_and_state.py` |
| At large text sizes, words were shortened or broken, and buttons were wider than the page | Fixed heights, one line for each text, and thresholds in pixels that ignored the text size | The rows measure their text. `Btn.qml` wraps in a `Flow`. `Main.qml` limits the text size to the window | `--layout-check` |
| The entries **Help** and **Dark theme** of the menu covered each other at 150% text in a low window | The height of the menu used 16 px for margins that grow with the text | `Sidebar.qml` | `--layout-check` |
| Rows of the app list could cover each other after a change of the window size | The list keeps the place of a row when only its height changes | `AppsPage.qml`: `forceLayout` after a change of width or text size | `--layout-check` |
| On Windows at 100 and 125%, lines of Home covered each other (run 52941524785) | Windows draws letters on whole pixels there, so a text is wider than on Linux, wrapped, and was higher than its entry in the menu | `HomePage.qml`: `measure` compares the text with the room, and the list is used without it | `--layout-check` on Windows |
| The layout check on Wayland reported parts at old places | Wayland does not draw a window that another one hides, and Qt places the parts when it draws | `build.yml`: one screen for each process. `windowtest.py` draws before it looks again | |
| Apps on the PC opened with its first rows under the header, since the first version with a glass header | `positionViewAtBeginning()` ignores `topMargin` and goes to `contentY` 0, and the header covers the first rows there | `AppsPage.qml`: `toStart()` runs after each change of the list and the header | `--layout-check`, `_start` |
| The layout check did not see faults below the edge of the window | It skipped everything outside the visible part | `windowtest.py`: `check` measures the whole page | |

The defects of the prototype, cndebloat 1.0.1, are in [tracker.md](tracker.md).

When you fix a new fault, add a row here, a comment at the place of the fix that names the cause, and a test.
