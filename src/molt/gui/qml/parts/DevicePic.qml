import QtQuick
import QtQuick.Effects

// The device, standing in the light of its own color. It leans toward the pointer.
Item {
    id: d
    property string file: ""
    property bool gray: false
    property real lean: 0
    clip: false
    Image { id: probe; visible: false; source: d.file; sourceSize.height: Math.min(1400, Math.ceil(d.height * Screen.devicePixelRatio / 200) * 200); fillMode: Image.PreserveAspectFit; asynchronous: true; mipmap: true
        onStatusChanged: if (status === Image.Ready) swap() }
    property string shown: ""
    function swap() { if (shown === d.file) return; if (shown === "" || !Motion.on) { shown = d.file; return } leave.restart() }
    onFileChanged: if (file === "") shown = ""
    SequentialAnimation {
        id: leave
        ParallelAnimation { NumberAnimation { target: pic; property: "opacity"; to: 0; duration: 150 } NumberAnimation { target: pic; property: "slide"; to: -46; duration: 170; easing.type: Easing.InQuad } }
        ScriptAction { script: { d.shown = d.file; pic.slide = 60 } }
        ParallelAnimation { NumberAnimation { target: pic; property: "opacity"; to: 1; duration: 260 } SpringAnimation { target: pic; property: "slide"; to: 0; spring: 3.4; damping: 0.34; epsilon: 0.2 } }
    }
    Image {
        id: pic
        property real slide: 0
        anchors.fill: parent; anchors.leftMargin: slide; anchors.rightMargin: -slide
        source: d.shown; sourceSize.height: probe.sourceSize.height; fillMode: Image.PreserveAspectFit; mipmap: true; asynchronous: false
        layer.enabled: true
        layer.effect: MultiEffect {
            shadowEnabled: true; shadowColor: Theme.drop; shadowVerticalOffset: 22; shadowBlur: 1; blurMax: 48
            saturation: d.gray ? -1 : 0; opacity: d.gray ? 0.5 : 1
            Behavior on saturation { NumberAnimation { duration: Motion.slow } } Behavior on opacity { NumberAnimation { duration: Motion.slow } }
        }
        transform: [Rotation { origin.x: pic.width / 2; origin.y: pic.height / 2; axis: Qt.vector3d(0, 1, 0); angle: d.lean * 7 }, Rotation { origin.x: pic.width / 2; origin.y: pic.height / 2; axis: Qt.vector3d(1, 0, 0); angle: d.tilt * -4 }]
    }
    property real tilt: 0
    HoverHandler { id: over; margin: 120 }
    property real wantX: over.hovered && Motion.on ? Math.max(-1, Math.min(1, over.point.position.x / Math.max(1, width) * 2 - 1)) : 0
    property real wantY: over.hovered && Motion.on ? Math.max(-1, Math.min(1, over.point.position.y / Math.max(1, height) * 2 - 1)) : 0
    onWantXChanged: lean = wantX
    onWantYChanged: tilt = wantY
    Behavior on lean { enabled: Motion.on; SpringAnimation { spring: 1.6; damping: 0.34; epsilon: 0.002 } }
    Behavior on tilt { enabled: Motion.on; SpringAnimation { spring: 1.6; damping: 0.34; epsilon: 0.002 } }
}
