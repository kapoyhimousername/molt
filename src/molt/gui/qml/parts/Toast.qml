import QtQuick
import QtQuick.Effects

Item {
    id: t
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
    RectangularShadow { anchors.fill: parent; radius: 22; blur: 32; offset.y: 10; color: Theme.drop }
    Rectangle { anchors.fill: parent; radius: 22; color: Theme.tx }
    Row {
        id: row
        anchors.verticalCenter: parent.verticalCenter; x: Theme.px(12); spacing: Theme.px(10)
        Image { source: "../../../data/brand/square-simple.png"; height: Theme.px(24); width: height; mipmap: true; sourceSize.width: 96; anchors.verticalCenter: parent.verticalCenter; visible: !Store.toastBad }
        Glyph { name: "warn"; size: Theme.px(20); color: Theme.two("#A8360B", "#FF9A6E"); anchors.verticalCenter: parent.verticalCenter; visible: Store.toastBad }
        T { id: txt; text: t.kept; w: 600; tone: Theme.bg; wrapMode: Text.Wrap; width: Math.min(implicitWidth, t.parent.width - 24 - Theme.px(70)); anchors.verticalCenter: parent.verticalCenter }
    }
    Accessible.role: Accessible.AlertMessage
    Accessible.name: Store.toast
}
