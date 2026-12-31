import QtQuick
import QtQuick.Shapes

// An arrow that points to the menu at the left. "lively" lets it move a little, for the one entry that is useful next.
Item {
    id: a
    property color color: Theme.tx2
    property bool lively: false
    implicitWidth: 46; implicitHeight: 16
    property real push: 0
    SequentialAnimation on push { running: a.lively && Motion.on && a.visible; loops: 4; NumberAnimation { to: 1; duration: 420; easing.type: Easing.InOutSine } NumberAnimation { to: 0; duration: 520; easing.type: Easing.InOutSine } }
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        transform: Translate { x: -6 * a.push }
        ShapePath {
            strokeColor: a.color; strokeWidth: a.lively ? 2.8 : 2; fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin
            startX: a.width - 2; startY: a.height / 2
            PathLine { x: 3; y: a.height / 2 }
            PathMove { x: 9; y: a.height / 2 - 6 }
            PathLine { x: 3; y: a.height / 2 }
            PathLine { x: 9; y: a.height / 2 + 6 }
        }
    }
}
