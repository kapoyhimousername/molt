import QtQuick
import QtQuick.Shapes

// A line drawing from Icons.qml.
Item {
    id: g
    property string name: ""
    property color color: Theme.tx
    property real stroke: 2
    property real size: 20
    implicitWidth: size; implicitHeight: size
    Shape {
        width: 24; height: 24
        scale: g.width / 24; transformOrigin: Item.TopLeft
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: g.color; strokeWidth: g.stroke; fillColor: g.name === "moon" ? g.color : "transparent"
            capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin
            PathSvg { path: Icons.d[g.name] || "" }
        }
    }
}
