import QtQuick

// The light on a glass control: it follows the pointer over the control and a little around it, and a press sends a
// ring through it. The control below draws its own color.
Item {
    id: g
    anchors.fill: parent
    property real radius: 12
    property color tint: "transparent"
    property real reach: 36                 // how far around the control the light starts
    property real spot: 0.10
    property real idle: 0                   // the light on the upper edge at rest
    property bool active: true
    property bool pressed: tap.active
    readonly property bool hovered: hover.hovered
    property point ringAt: Qt.point(width / 2, height / 2)
    property real ring: 0
    function send(p) { if (p) ringAt = p; if (Motion.on) go.restart() }
    HoverHandler { id: hover; enabled: g.active && g.enabled; margin: g.reach }
    PointHandler {
        id: tap
        enabled: g.active && g.enabled
        acceptedButtons: Qt.LeftButton
        onActiveChanged: if (active) g.send(point.position)
    }
    property real lit: hover.hovered ? 1 : 0
    Behavior on lit { NumberAnimation { duration: Motion.on ? (hover.hovered ? 180 : 420) : 0; easing.type: Easing.OutCubic } }
    property point at: Qt.point(width * 0.3, 0)
    Connections {
        target: hover
        function onPointChanged() { if (hover.hovered) g.at = hover.point.position }
    }
    NumberAnimation { id: go; target: g; property: "ring"; from: 0.02; to: 1; duration: 620; easing.type: Easing.OutCubic; onStopped: g.ring = 0 }
    ShaderEffect {
        anchors.fill: parent
        visible: g.lit > 0.004 || g.ring > 0 || g.idle > 0
        blending: true
        property size size: Qt.size(width, height)
        property point light: g.at
        property point ringAt: g.ringAt
        property color tint: g.tint
        property real radius: Math.min(g.radius, width / 2, height / 2)
        property real amount: g.lit
        property real ring: g.ring
        property real dark: Theme.k
        property real idle: g.idle
        property real spot: g.spot
        fragmentShader: "../shaders/glass.frag.qsb"
    }
}
