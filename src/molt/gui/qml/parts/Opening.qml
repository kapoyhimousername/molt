import QtQuick
import QtQuick.Effects

// The splash screen: first the logo, then the checks of the start. The window behind it is out of focus.
// It stays for at least 3 seconds (Store.splash), also when the start is faster.
Item {
    id: o
    visible: opacity > 0.01
    opacity: Store.opening ? 1 : 0
    Behavior on opacity { NumberAnimation { duration: Motion.on ? 380 : 0; easing.type: Easing.InQuad } }
    MouseArea { anchors.fill: parent; enabled: Store.opening; hoverEnabled: true }
    readonly property bool low: height < 520
    property bool checks: !Motion.on || Store.fatal !== ""
    Timer { interval: 900; running: Store.opening && !o.checks; onTriggered: o.checks = true }
    Item {
        anchors.centerIn: parent
        width: Math.min(Theme.px(400), o.width - 32); height: Math.min(o.height - 24, body.implicitHeight + Theme.px(o.low ? 32 : 52))
        scale: Store.opening ? 1 : 1.06
        Behavior on scale { enabled: Motion.on; NumberAnimation { duration: 380; easing.type: Easing.InQuad } }
        RectangularShadow { anchors.fill: parent; radius: 28; blur: 60; offset.y: 20; color: Theme.drop }
        Rectangle { anchors.fill: parent; radius: 28; color: Qt.alpha(Theme.pane, 0.93) }
        Glass { radius: 28; idle: 0.9; reach: 90; spot: 0.08 }
        Flickable {
            anchors.fill: parent; anchors.margins: Theme.px(o.low ? 16 : 26); contentHeight: body.implicitHeight; clip: contentHeight > height; interactive: clip
            Column {
                id: body
                width: parent.width; spacing: Theme.px(o.low ? 8 : 14)
                Image {
                    id: logo
                    anchors.horizontalCenter: parent.horizontalCenter
                    visible: o.height > 420
                    source: "../../../data/brand/phone-detailed.png"; height: Theme.px(o.low ? 84 : 132); width: height; fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.width: 400
                    SequentialAnimation on rotation { running: Store.opening && Motion.on; loops: Animation.Infinite; NumberAnimation { to: -5; duration: 900; easing.type: Easing.InOutSine } NumberAnimation { to: 5; duration: 1300; easing.type: Easing.InOutSine } NumberAnimation { to: 0; duration: 700; easing.type: Easing.InOutSine } }
                }
                T { anchors.horizontalCenter: parent.horizontalCenter; text: Store.fatal !== "" ? "Molt could not start" : "Molt"; size: 30; w: 640 }
                T { visible: Store.fatal === ""; anchors.horizontalCenter: parent.horizontalCenter; text: "by Vince Retutal"; size: 14; tone: Theme.tx2 }
                P { visible: Store.fatal !== ""; width: parent.width; lines: [Store.fatal, "Install Molt again. Your devices and undo files stay."]; horizontalAlignment: Text.AlignHCenter }
                Column {
                    visible: Store.fatal === ""
                    width: parent.width; spacing: Theme.px(4)
                    opacity: o.checks ? 1 : 0; Behavior on opacity { NumberAnimation { duration: Motion.on ? 360 : 0 } }       // the room is kept, so the panel does not jump
                    Repeater {
                        model: [["files", "Program files"], ["adb", "ADB"], ["device", "Device"]]
                        Item {
                            id: line
                            required property var modelData
                            readonly property var now: Store.boot[modelData[0]]
                            width: parent.width; height: Theme.px(32)
                            Item { id: sign; width: Theme.px(22); height: width; anchors.verticalCenter: parent.verticalCenter
                                Spin { anchors.centerIn: parent; size: Theme.px(18); color: Theme.blue; visible: line.now.state === "run"; running: visible }
                                Rectangle { anchors.centerIn: parent; width: 6; height: 6; radius: 3; color: Theme.tx3; visible: line.now.state === "wait"; opacity: 0.6 }
                                Glyph { anchors.centerIn: parent; size: Theme.px(20); width: size; height: size; stroke: 2.6; name: line.now.state === "ok" ? "check" : "warn"; color: line.now.state === "ok" ? Theme.green : Theme.orange
                                    readonly property bool on: line.now.state === "ok" || line.now.state === "warn"; scale: on ? 1 : 0; visible: scale > 0; Behavior on scale { enabled: Motion.on; SpringAnimation { spring: 6; damping: 0.3; epsilon: 0.01 } } } }
                            T { x: Theme.px(32); width: parent.width - x; anchors.verticalCenter: parent.verticalCenter; text: line.now.text || line.modelData[1]; tone: line.now.state === "wait" ? Theme.tx3 : Theme.tx; w: 500; elide: Text.ElideRight }
                        }
                    }
                }
            }
        }
    }
}
