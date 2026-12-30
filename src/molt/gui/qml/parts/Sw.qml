import QtQuick

// A switch whose key stretches under the finger, slides like a drop and lights its track.
Item {
    id: s
    property bool on: false
    property color tone: Theme.blue
    property string label: ""
    property string tip: ""
    property int wait: 0                    // for a wave through several rows
    property bool down: tap.pressed
    signal toggled()
    implicitWidth: Theme.px(52); implicitHeight: Theme.px(28)
    activeFocusOnTab: enabled
    opacity: enabled ? 1 : 0.4
    Accessible.role: Accessible.CheckBox
    Accessible.name: label
    Accessible.checkable: true
    Accessible.checked: on
    Accessible.onToggleAction: if (enabled) toggled()
    Keys.onSpacePressed: { toggled(); glass.send(Qt.point(knob.x + knob.width / 2, height / 2)) }
    property real t: on ? 1 : 0
    Behavior on t {
        enabled: Motion.on
        SequentialAnimation { PauseAnimation { duration: s.wait } SpringAnimation { spring: 7; damping: 0.44; epsilon: 0.002 } }
    }
    Rectangle {
        anchors.fill: parent; radius: height / 2
        color: Theme.well
        Rectangle { anchors.fill: parent; radius: parent.radius; color: s.tone; opacity: 0.34 * Math.max(0, Math.min(1, s.t)) }
        Rectangle { anchors { left: parent.left; right: parent.right; top: parent.top } height: parent.height * 0.55; radius: parent.radius
            gradient: Gradient { GradientStop { position: 0; color: Qt.rgba(0, 0, 0, 0.26) } GradientStop { position: 1; color: "transparent" } } opacity: 0.7 }
    }
    Rectangle {
        id: knob
        readonly property real pad: Theme.px(3)
        property real grow: s.down ? Theme.px(6) : 0
        Behavior on grow { enabled: Motion.on; SpringAnimation { spring: 8; damping: 0.4; epsilon: 0.05 } }
        width: Theme.px(26) + grow; height: s.height - 2 * pad; radius: height / 2
        x: pad + s.t * (s.width - width - 2 * pad); y: pad
        color: s.on ? s.tone : Theme.tx3
        Behavior on color { SequentialAnimation { PauseAnimation { duration: s.wait } ColorAnimation { duration: Motion.normal } } }
        Row {
            anchors.centerIn: parent; spacing: Theme.px(2)
            Repeater { model: 3; Rectangle { width: Math.max(1, Theme.px(1.2)); height: Theme.px(10); radius: 1; color: Qt.rgba(0, 0, 0, 0.24) } }
        }
        Rectangle { x: parent.radius * 0.6; y: 1; width: parent.width - 1.2 * parent.radius; height: Math.max(1, Theme.px(1.5)); radius: 1; color: Qt.rgba(1, 1, 1, 0.45) }
    }
    Glass { id: glass; radius: height / 2; tint: Qt.alpha(s.tone, 0.7); spot: 0.2; active: s.enabled; reach: 24 }
    HoverHandler { id: over; cursorShape: s.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor }
    TapHandler { id: tap; gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: s.toggled() }
    Tip { text: s.tip; shown: over.hovered && !s.down }
    Ring { target: s; radius: height / 2 }
}
