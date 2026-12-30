import QtQuick
import QtQuick.Controls.Basic

// The scroll bar.
ScrollBar {
    id: b
    policy: ScrollBar.AsNeeded
    minimumSize: 0.06
    padding: 2
    visible: size < 0.999
    contentItem: Rectangle { implicitWidth: b.hovered || b.pressed ? 8 : 5; radius: width / 2; color: Theme.tx3; opacity: b.pressed ? 0.8 : b.hovered ? 0.6 : b.active ? 0.4 : 0.16; Behavior on opacity { NumberAnimation { duration: Motion.normal } } Behavior on implicitWidth { NumberAnimation { duration: Motion.quick } } }
}
