import QtQuick

// The dot of the connection. It pulses while a device is connected.
Item {
    id: d
    property color tone: Theme.tx2
    property bool live: false
    width: 8; height: 8
    Rectangle { id: ring; anchors.centerIn: parent; width: 8 + 13 * p; height: width; radius: width / 2; color: d.tone; opacity: 0.5 * (1 - p); property real p: 0; visible: d.live && Motion.on
        SequentialAnimation on p { running: d.live && Motion.on && d.visible; loops: Animation.Infinite; NumberAnimation { from: 0; to: 1; duration: 1300; easing.type: Easing.OutQuad } PauseAnimation { duration: 1300 } } }
    Rectangle { anchors.fill: parent; radius: 4; color: d.tone; Behavior on color { ColorAnimation { duration: Motion.normal } } }
}
