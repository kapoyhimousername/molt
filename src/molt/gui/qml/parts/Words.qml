import QtQuick

// The connection in words.
QtObject {
    readonly property string kind: Store.kind
    readonly property var all: ({
        usb: ["Connected", "Connected by cable", "green", ["Switch to Wi-Fi if you want to unplug it."]],
        wifi: ["Connected, Wi-Fi", "Connected by Wi-Fi", "green", ["The PC and the " + kind + " must stay on the same network."]],
        unauthorized: ["Not authorized", "Not authorized", "orange", ["Unlock the " + kind + " and tap *Allow* (允许).", "No question? Unplug the cable and plug it in again."]],
        offline: ["Offline", "Offline", "orange", ["Unplug the cable and plug it in again.", "If it stays offline, press *Restart ADB*."]],
        norights: ["No access", "No access to the USB port", "orange", ["Linux does not let Molt use this device yet.", "Unplug the cable, wait 3 seconds, and plug it in again.", "On Ubuntu and Debian, type *sudo apt install android-sdk-platform-tools-common* in a terminal first."]],
        noadb: ["ADB is missing", "ADB is not installed", "orange", ["The first step of Setup installs it."]],
        none: ["Not connected", "Not connected", "plain", ["Plug in the cable, or use Wi-Fi."]]
    })
    readonly property var now: Store.device && Store.shown && Store.shown.id !== Store.device.id && Store.live ? all.none : (all[Store.conn.state] || all.none)
    readonly property string short: now[0]
    readonly property string long: now[1]
    readonly property string tone: now[2]
    readonly property var help: now[3]
}
