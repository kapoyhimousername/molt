import QtQuick

// The focus ring for the keyboard.
Rectangle {
    property Item target: parent
    anchors.fill: parent; anchors.margins: -3
    visible: target.activeFocus && Store.keys
    color: "transparent"; border.color: Theme.blue; border.width: 2
    radius: 12
    z: 9
}
