import QtQuick

// The menu of the connection.
Float {
    id: m
    width: Math.min(Theme.px(308), Store.backend ? 4000 : 308)
    contentItem: Column {
        spacing: 2
        Column {
            width: parent.width; padding: Theme.px(6); leftPadding: Theme.px(10); spacing: 3; bottomPadding: Theme.px(10)
            T { text: words.long; w: 600; size: 13.5 }
            P { width: parent.width - Theme.px(20); lines: words.help; size: 13 }
        }
        Item1 { icon: "wifi"; text: Store.conn.state === "wifi" ? "Wi-Fi is in use" : "Use Wi-Fi"; on: Store.conn.state === "wifi"; onClicked: { m.close(); if (Store.conn.state !== "wifi") Store.sheet = "wifi" } }
        Item1 { visible: Store.conn.state === "wifi"; icon: "close"; text: "Disconnect Wi-Fi"; onClicked: { m.close(); Store.call("disconnect", {}, d => Store.connected(d)) } }
        Item1 { icon: "repair"; text: "Restart ADB"; visible: Store.conn.state !== "noadb"; onClicked: { m.close(); Store.call("restart_adb", {}, d => { Store.connected(d); Store.say("ADB was restarted") }) } }
        Item1 { icon: "setup"; text: "Open Setup"; onClicked: { m.close(); Store.go("setup") } }
        Repeater {
            model: Store.known.filter(k => !Store.device || k.id !== Store.device.id)
            Item1 { required property var modelData; icon: "device"; text: "Show " + modelData.name; onClicked: { m.close(); Store.viewed = modelData.id; Store.go("device") } }
        }
        Item1 { visible: !!Store.device && !!Store.shown && Store.shown.id !== Store.device.id; icon: "device"; text: Store.device ? "Show " + Store.device.name : ""; onClicked: { m.close(); Store.viewed = ""; Store.go("device") } }
    }
    readonly property var words: Words {}
    component Item1: Press {
        property string icon; property string text; property bool on: false
        width: parent.width; height: Math.max(Theme.px(38), said.implicitHeight + Theme.px(12)); radius: 11; label: text
        fill: on ? Qt.alpha(Theme.green, 0.16) : "transparent"
        Glyph { x: Theme.px(10); anchors.verticalCenter: parent.verticalCenter; name: parent.icon; size: Theme.px(18); color: Theme.tx2 }
        T { id: said; x: Theme.px(38); width: parent.width - x - 8; anchors.verticalCenter: parent.verticalCenter; text: parent.text; w: parent.on ? 600 : 450; wrapMode: Text.Wrap }
    }
}
