import QtQuick

// A button: main (blue), plain or quiet. "busy" shows a ring and takes no press.
Press {
    id: b
    property string text: ""
    property string kind: "plain"           // main, plain, quiet
    property string icon: ""
    property bool big: false
    property bool tiny: false
    property bool busy: false
    property color tone: Theme.tx
    label: text
    // A long text wraps when the button is as wide as its page. A Flow does not make its buttons narrower by itself.
    width: parent && parent.flow !== undefined ? Math.min(implicitWidth, parent.width) : implicitWidth
    implicitHeight: Math.max(Theme.px(big ? 48 : tiny ? 32 : 40), words.implicitHeight + Theme.px(12))
    implicitWidth: row.implicitWidth + Theme.px(big ? 52 : tiny ? 28 : kind === "quiet" ? 24 : 36)
    radius: Math.min(height / 2, Theme.px(24))
    fill: kind === "main" ? Theme.act : kind === "quiet" ? "transparent" : Theme.up
    over: kind === "main" ? "#1AFFFFFF" : Qt.alpha(Theme.tx, 0.06)
    tint: kind === "main" ? Qt.alpha("#9DBBFF", 0.6) : "transparent"
    idle: kind === "quiet" ? 0 : kind === "main" ? 0.55 : 0.32
    opacity: enabled || busy ? 1 : 0.45
    Behavior on opacity { NumberAnimation { duration: Motion.quick } }
    Rectangle { visible: b.kind === "plain"; anchors.fill: parent; radius: b.radius; color: "transparent"; border.width: 1; border.color: Theme.mix(Theme.tx3, Theme.line, 0.3); opacity: 1 - Theme.k }      // white on white has no edge without the light
    Row {
        id: row
        anchors.centerIn: parent
        spacing: Theme.px(8)
        Glyph { visible: b.icon !== "" && !b.busy; name: b.icon; size: Theme.px(b.tiny ? 15 : 18); anchors.verticalCenter: parent.verticalCenter; color: words.color; stroke: 2.2 }
        Spin { visible: b.busy; size: Theme.px(b.tiny ? 14 : 18); anchors.verticalCenter: parent.verticalCenter; color: words.color; running: b.busy && b.visible }
        T { id: words; text: b.text; size: b.big ? 16 : b.tiny ? 13 : 14; w: 600; color: b.kind === "main" ? "#FFFFFF" : b.tone; wrapMode: Text.Wrap; horizontalAlignment: Text.AlignHCenter
            width: Math.min(Math.ceil(implicitWidth) + 1, Math.max(20, b.width - Theme.px(b.big ? 40 : 22) - (b.icon !== "" || b.busy ? Theme.px(26) : 0))); anchors.verticalCenter: parent.verticalCenter }
    }
}
