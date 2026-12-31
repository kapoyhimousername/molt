import QtQuick

// A choice of a few words. A drop of glass moves between them and bends the words that it passes. It can be dragged.
Item {
    id: s
    property var options: []                // texts
    property int index: 0                   // -1 shows no drop
    property bool low: false
    property color tone: Theme.blue
    property string label: ""
    property var tips: []                   // one text for each option
    readonly property int n: Math.max(1, options.length)
    readonly property real pad: 3
    readonly property real cell: (width - 2 * pad) / n
    signal picked(int i)
    implicitHeight: Theme.px(low ? 28 : 36)
    implicitWidth: { var m = 0; for (var i = 0; i < rep.count; i++) { var it = rep.itemAt(i); if (it) m = Math.max(m, it.need) } return m * n + 2 * pad }
    activeFocusOnTab: true
    Accessible.role: Accessible.PageTabList
    Accessible.name: label
    Keys.onLeftPressed: if (index > 0) picked(index - 1)
    Keys.onRightPressed: if (index < n - 1) picked(index + 1)
    Rectangle { anchors.fill: parent; radius: 12; color: Theme.well }
    property real home: pad + Math.max(0, index) * cell
    property real x0: home
    Behavior on x0 { enabled: Motion.on && !drag.active; SpringAnimation { spring: 5.2; damping: 0.40; epsilon: 0.1 } }
    readonly property real shownX: drag.active ? Math.max(pad, Math.min(width - pad - cell, drag.start + drag.activeTranslation.x)) : x0
    readonly property real away: Math.min(1, Math.abs(shownX - home) / Math.max(1, cell * 0.35))
    property real lift: drag.active || press.pressed || away > 0.06 ? 1 : 0
    Behavior on lift { NumberAnimation { duration: Motion.on ? (s.lift > 0.5 ? 140 : 380) : 0; easing.type: Easing.OutCubic } }
    Rectangle {
        visible: s.index >= 0
        x: s.shownX; y: s.pad; width: s.cell; height: s.height - 2 * s.pad; radius: 9
        color: Theme.up; opacity: 1 - s.lift
        Glass { radius: 9; idle: 0.4; reach: 20 }
    }
    Item {
        id: words
        anchors.fill: parent
        Repeater {
            id: rep
            model: s.options
            Item {
                required property int index
                required property string modelData
                readonly property real need: full.implicitWidth + Theme.px(s.low ? 20 : 26)
                T { id: full; visible: false; text: modelData; size: txt.size; w: 650 }
                x: s.pad + index * s.cell; width: s.cell; height: s.height
                T { id: txt; anchors.centerIn: parent; text: modelData; size: s.low ? 12.5 : 13.5; w: s.index === index ? 650 : 550; tone: s.index === index ? Theme.tx : Theme.tx2; width: s.cell - 8; horizontalAlignment: Text.AlignHCenter; fontSizeMode: Text.HorizontalFit; minimumPixelSize: 9
                    Behavior on color { ColorAnimation { duration: Motion.normal } } }
            }
        }
    }
    ShaderEffectSource { id: picture; sourceItem: words; live: s.lift > 0; visible: false; hideSource: false; textureSize: Qt.size(Math.ceil(words.width * Screen.devicePixelRatio), Math.ceil(words.height * Screen.devicePixelRatio)) }
    ShaderEffect {
        visible: s.lift > 0.01 && s.index >= 0 && Motion.rich
        opacity: s.lift
        readonly property real grow: 5 * s.lift
        x: s.shownX - grow; y: s.pad - grow; width: s.cell + 2 * grow; height: s.height - 2 * s.pad + 2 * grow
        property var source: picture
        property size size: Qt.size(width, height)
        property point at: Qt.point(x, y)
        property size full: Qt.size(words.width, words.height)
        property color fill: Theme.up
        property real radius: height / 2.6
        property real bend: s.lift
        property real zoom: 0.10
        property real dark: Theme.k
        fragmentShader: "../shaders/lens.frag.qsb"
    }
    HoverHandler { id: over; cursorShape: Qt.PointingHandCursor }
    Tip { shown: over.hovered && !drag.active; text: s.tips[Math.max(0, Math.min(s.n - 1, Math.floor((over.point.position.x - s.pad) / s.cell)))] || "" }
    TapHandler { id: press; gesturePolicy: TapHandler.ReleaseWithinBounds; onTapped: p => { var i = Math.max(0, Math.min(s.n - 1, Math.floor((p.position.x - s.pad) / s.cell))); if (i !== s.index) s.picked(i) } }
    DragHandler {
        id: drag
        property real start: 0
        target: null; yAxis.enabled: false; enabled: s.index >= 0
        onActiveChanged: {
            if (active) { start = s.home; return }
            var i = Math.max(0, Math.min(s.n - 1, Math.round((start + activeTranslation.x - s.pad) / s.cell)))
            if (i !== s.index) s.picked(i)
        }
    }
    Ring { target: s; radius: 14 }
}
