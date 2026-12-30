import QtQuick

// A slot with a key in it that shows a share, like the switch does.
Item {
    id: t
    property real value: 0
    property color tone: Theme.blue
    property bool wait: false               // no known end: the key swims to and fro
    implicitHeight: Theme.px(28)
    Rectangle {
        anchors.fill: parent; radius: height / 2; color: Theme.well
        Rectangle { width: parent.width; height: parent.height * 0.5; radius: parent.radius; opacity: 0.7; gradient: Gradient { GradientStop { position: 0; color: Qt.rgba(0, 0, 0, 0.26) } GradientStop { position: 1; color: "transparent" } } }
    }
    property real v: Math.max(0, Math.min(1, value))
    Behavior on v { enabled: Motion.on; SpringAnimation { spring: 3.6; damping: 0.42; epsilon: 0.002 } }
    property real swim: 0
    SequentialAnimation on swim { running: t.wait && t.visible && Motion.on; loops: Animation.Infinite; NumberAnimation { to: 1; duration: 1300; easing.type: Easing.InOutSine } NumberAnimation { to: 0; duration: 1300; easing.type: Easing.InOutSine } }
    Rectangle { x: 4; y: 4; height: parent.height - 8; radius: height / 2; width: key.x + key.width - 4; color: Qt.alpha(t.tone, 0.24); visible: !t.wait }
    Rectangle {
        id: key
        width: Theme.px(44); height: parent.height - 8; radius: height / 2
        x: 4 + (parent.width - width - 8) * (t.wait ? t.swim : t.v); y: 4
        color: t.tone
        Row { anchors.centerIn: parent; spacing: Theme.px(2.4); Repeater { model: 6; Rectangle { width: Math.max(1, Theme.px(1.4)); height: Theme.px(11); radius: 1; color: Qt.rgba(0, 0, 0, 0.22) } } }
        Rectangle { x: parent.radius * 0.6; y: 1; width: parent.width - 1.2 * parent.radius; height: Math.max(1, Theme.px(1.5)); radius: 1; color: Qt.rgba(1, 1, 1, 0.45) }
    }
    Glass { radius: height / 2; tint: Qt.alpha(t.tone, 0.6); reach: 20 }
}
