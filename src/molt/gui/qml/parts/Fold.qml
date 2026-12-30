import QtQuick

// Content that opens and closes. It is loaded when it opens for the first time.
Item {
    id: f
    property bool open: false
    property Component content
    implicitHeight: t * (box.item ? box.item.implicitHeight : 0)
    height: implicitHeight
    clip: t < 1
    visible: t > 0.001
    property real t: open ? 1 : 0
    Behavior on t { enabled: Motion.on; NumberAnimation { duration: 340; easing.type: Easing.Bezier; easing.bezierCurve: Motion.out } }
    Loader { id: box; width: f.width; active: f.open || f.t > 0; sourceComponent: f.content; opacity: f.t }
}
