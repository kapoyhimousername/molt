import QtQuick

// A control that can be pressed: the glass gives way under the finger and springs back. Children lie on it.
Item {
    id: b
    property real radius: 12
    property color fill: "transparent"
    property color over: Qt.alpha(Theme.tx, 0.07)
    property color tint: "transparent"
    property real idle: 0
    property real give: 0.965
    property string label: ""               // for screen readers
    property string tip: ""
    property alias glass: glass
    readonly property bool hovered: hover.hovered
    readonly property bool down: tap.pressed || keyDown
    property bool keyDown: false
    signal clicked()
    function click() { if (enabled) clicked() }
    activeFocusOnTab: enabled
    Accessible.role: Accessible.Button
    Accessible.name: label
    Accessible.onPressAction: click()
    scale: down ? give : 1
    Behavior on scale { SpringAnimation { spring: 9; damping: 0.36; epsilon: 0.0005; } enabled: Motion.on }
    Keys.onPressed: e => { if (e.key === Qt.Key_Space || e.key === Qt.Key_Return || e.key === Qt.Key_Enter) { if (!e.isAutoRepeat) { keyDown = true; glass.send(Qt.point(width / 2, height / 2)) } e.accepted = true } }
    Keys.onReleased: e => { if (keyDown && !e.isAutoRepeat && (e.key === Qt.Key_Space || e.key === Qt.Key_Return || e.key === Qt.Key_Enter)) { keyDown = false; click(); e.accepted = true } }
    onActiveFocusChanged: if (!activeFocus) keyDown = false
    Rectangle { anchors.fill: parent; radius: b.radius; color: b.fill; Behavior on color { ColorAnimation { duration: Motion.quick } } }
    Rectangle { anchors.fill: parent; radius: b.radius; color: b.over; opacity: hover.hovered && b.enabled ? 1 : 0; Behavior on opacity { NumberAnimation { duration: Motion.quick } } }
    Glass { id: glass; radius: b.radius; tint: b.tint; idle: b.idle; active: b.enabled }
    HoverHandler { id: hover; cursorShape: b.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor }
    TapHandler { id: tap; gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: b.click() }
    Ring { target: b; radius: b.radius }
    Tip { text: b.tip; shown: hover.hovered && !b.down }
}
