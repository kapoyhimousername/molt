import QtQuick

// A short message at the lower edge, on a clear pane of glass.
Item {
    id: t
    objectName: "floating"
    property real base: 0
    readonly property bool shown: Store.toast !== ""
    property string kept: ""
    Connections { target: Store; function onToastChanged() { if (Store.toast !== "") t.kept = Store.toast } }
    width: Math.min(parent.width - 24, row.implicitWidth + Theme.px(30)); height: Math.max(Theme.px(44), txt.implicitHeight + Theme.px(20))
    y: base - height + (shown ? 0 : 70)
    opacity: shown ? 1 : 0
    visible: opacity > 0.01
    Behavior on y { enabled: Motion.on; SpringAnimation { spring: 5; damping: 0.36; epsilon: 0.2 } }
    Behavior on opacity { NumberAnimation { duration: Motion.quick } }
    GlassPane { anchors.fill: parent; radius: 22; source: Store.under; origin: Qt.point(t.x, t.y); cover: 0.62; tint: Theme.up; frost: 18 }
    Row {
        id: row
        anchors.verticalCenter: parent.verticalCenter; x: Theme.px(12); spacing: Theme.px(10)
        Image { source: "../../../data/brand/square-simple.png"; height: Theme.px(24); width: height; mipmap: true; sourceSize.width: 96; anchors.verticalCenter: parent.verticalCenter; visible: !Store.toastBad }
        Glyph { name: "warn"; size: Theme.px(20); color: Theme.orange; anchors.verticalCenter: parent.verticalCenter; visible: Store.toastBad }
        T { id: txt; text: t.kept; w: 600; tone: Theme.tx; wrapMode: Text.Wrap; width: Math.min(implicitWidth, t.parent.width - 24 - Theme.px(70)); anchors.verticalCenter: parent.verticalCenter }
    }
    Accessible.role: Accessible.AlertMessage
    Accessible.name: Store.toast
}
