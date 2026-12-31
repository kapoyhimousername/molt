import QtQuick

// The pages. A drop of glass moves between them and bends what it passes.
Item {
    id: n
    property bool rail: false
    readonly property var list: [["home", "Home", "green"], ["device", "Device", "blue"], ["apps", "Apps", "orange"], ["tweaks", "Tweaks", "blue"], ["get", "Get apps", "orange"], ["repair", "Repair", "green"], ["undo", "Undo", "green"], ["setup", "Setup", "orange"], ["help", "Help", "blue"]]
    readonly property int cur: { var p = Store.page === "review" ? "apps" : Store.page; for (var i = 0; i < list.length; i++) if (list[i][0] === p) return i; return 0 }
    readonly property real step: Theme.px(42)
    readonly property color tone: Theme.tone(list[cur][2])
    implicitHeight: list.length * step - 2
    property real ty: cur * step
    Behavior on ty { enabled: Motion.on; SpringAnimation { spring: 4.6; damping: 0.40; epsilon: 0.1 } }
    property real lift: Math.abs(ty - cur * step) > 3 ? 1 : 0
    Behavior on lift { NumberAnimation { duration: Motion.on ? (n.lift > 0.5 ? 120 : 420) : 0; easing.type: Easing.OutCubic } }
    Rectangle {
        y: n.ty; width: n.width; height: n.step - 2; radius: 12; opacity: 1 - n.lift
        gradient: Gradient { orientation: Gradient.Horizontal; GradientStop { position: 0; color: Theme.mix(n.tone, Theme.up, 0.26); Behavior on color { ColorAnimation { duration: Motion.normal } } } GradientStop { position: 1; color: Theme.up } }
        Glass { radius: 12; idle: 0.45; tint: Qt.alpha(n.tone, 0.5) }
    }
    Item {
        id: words
        anchors.fill: parent
        Repeater {
            model: n.list
            Item {
                id: it
                required property int index
                required property var modelData
                readonly property bool on: n.cur === index
                readonly property bool shut: Store.needy.indexOf(modelData[0]) >= 0 && !Store.ready
                y: index * n.step; width: n.width; height: n.step - 2
                Glyph { id: g; name: it.modelData[0]; size: Theme.px(20); color: Theme.tone(it.modelData[2]); x: n.rail ? (parent.width - width) / 2 : Theme.px(13); anchors.verticalCenter: parent.verticalCenter; opacity: it.shut ? 0.5 : 1
                    scale: it.on ? 1.14 : 1; Behavior on scale { enabled: Motion.on; SpringAnimation { spring: 6; damping: 0.3; epsilon: 0.004 } } Behavior on opacity { NumberAnimation { duration: Motion.normal } } }
                T { visible: !n.rail; x: Theme.px(46); anchors.verticalCenter: parent.verticalCenter; text: it.modelData[1]; w: it.on ? 650 : 500; tone: it.on ? Theme.tx : Theme.tx2; opacity: it.shut ? 0.55 : 1 }
                T { visible: !n.rail && it.modelData[0] === "setup" && !Store.ready && Store.stepsAll > 0; anchors { right: parent.right; rightMargin: Theme.px(12); verticalCenter: parent.verticalCenter } text: Store.stepsDone + " of " + Store.stepsAll; size: 12.5; tone: Theme.orange }
                Glyph { visible: !n.rail && it.shut; name: "lock"; size: Theme.px(14); color: Theme.tx3; anchors { right: parent.right; rightMargin: Theme.px(13); verticalCenter: parent.verticalCenter } }
            }
        }
    }
    Repeater {
        model: n.list
        Press { required property int index; required property var modelData; y: index * n.step; width: n.width; height: n.step - 2; radius: 12; label: modelData[1]; tip: n.rail ? modelData[1] : ""; tint: Qt.alpha(Theme.tone(modelData[2]), 0.5); onClicked: Store.go(modelData[0]); objectName: "nav-" + modelData[0] }
    }
    ShaderEffectSource { id: picture; sourceItem: words; live: n.lift > 0; visible: false; textureSize: Qt.size(Math.ceil(words.width * Screen.devicePixelRatio), Math.ceil(words.height * Screen.devicePixelRatio)) }
    ShaderEffect {
        visible: n.lift > 0.01 && Motion.rich
        opacity: n.lift
        readonly property real grow: 4 * n.lift
        x: -grow; y: n.ty - grow; width: n.width + 2 * grow; height: n.step - 2 + 2 * grow
        property var source: picture
        property size size: Qt.size(width, height)
        property point at: Qt.point(x, y)
        property size full: Qt.size(words.width, words.height)
        property color fill: Theme.up
        property real radius: 15
        property real bend: n.lift
        property real zoom: 0.07
        property real dark: Theme.k
        fragmentShader: "../shaders/lens.frag.qsb"
    }
}
