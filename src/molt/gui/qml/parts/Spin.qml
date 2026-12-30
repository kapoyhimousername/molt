import QtQuick
import QtQuick.Shapes

// A short arc that runs around while something is read.
Item {
    id: s
    property real size: 18
    property color color: Theme.tx
    property bool running: true
    implicitWidth: size; implicitHeight: size
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: s.color; strokeWidth: Math.max(1.6, s.size / 9); fillColor: "transparent"; capStyle: ShapePath.RoundCap
            PathAngleArc { centerX: s.size / 2; centerY: s.size / 2; radiusX: s.size * 0.4; radiusY: s.size * 0.4; startAngle: 0; sweepAngle: 250 }
        }
        RotationAnimation on rotation { running: s.running && Motion.on; from: 0; to: 360; duration: 900; loops: Animation.Infinite }
    }
}
