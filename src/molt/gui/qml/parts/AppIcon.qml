import QtQuick

// The icon of an app, from the device or drawn. "peel" lifts its skin from the corner, "gray" takes its color.
Item {
    id: a
    property string file: ""
    property string glyph: "box"
    property string pkg: ""
    property bool peeled: false
    property bool gray: false
    property int wait: 0
    property real size: 34
    implicitWidth: size; implicitHeight: size
    property real p: peeled ? 1 : 0
    Behavior on p { enabled: Motion.on; SequentialAnimation { PauseAnimation { duration: a.wait } SpringAnimation { spring: 4.2; damping: 0.42; epsilon: 0.003 } } }
    property real g: gray ? 1 : 0
    Behavior on g { SequentialAnimation { PauseAnimation { duration: a.wait } NumberAnimation { duration: Motion.slow } } }
    function nudge() { if (Motion.on) hop.restart() }
    SequentialAnimation {
        id: hop
        PauseAnimation { duration: a.wait }
        ParallelAnimation { NumberAnimation { target: a; property: "rotation"; to: -9; duration: 120; easing.type: Easing.OutQuad } NumberAnimation { target: a; property: "scale"; to: 1.12; duration: 120; easing.type: Easing.OutQuad } }
        ParallelAnimation { SpringAnimation { target: a; property: "rotation"; to: 0; spring: 6; damping: 0.24; epsilon: 0.05 } SpringAnimation { target: a; property: "scale"; to: 1; spring: 6; damping: 0.26; epsilon: 0.002 } }
    }
    Item {
        id: face
        anchors.fill: parent
        visible: !skin.visible
        Image {
            id: real
            anchors.fill: parent
            source: a.file
            visible: status === Image.Ready
            asynchronous: true; smooth: true; mipmap: true
            sourceSize: Qt.size(96, 96)
        }
        Rectangle {
            visible: !real.visible
            anchors.fill: parent; radius: width * 0.27; antialiasing: true
            readonly property var paint: Icons.paint(a.pkg)
            gradient: Gradient { GradientStop { position: 0; color: Icons.paint(a.pkg)[0] } GradientStop { position: 1; color: Icons.paint(a.pkg)[1] } }
            Glyph { anchors.centerIn: parent; size: a.width * 0.62; width: size; height: size; name: a.glyph; color: "white"; stroke: 2.1 }
        }
    }
    ShaderEffectSource { id: tex; sourceItem: face; visible: false; live: true; mipmap: false; smooth: true; textureSize: Qt.size(Math.ceil(a.width * Screen.devicePixelRatio), Math.ceil(a.height * Screen.devicePixelRatio)) }
    ShaderEffect {
        id: skin
        anchors.fill: parent
        visible: a.p > 0.002 || a.g > 0.002
        property var source: tex
        property real peel: Math.max(0, a.p) * 0.30
        property real gray: a.g * 0.62
        fragmentShader: "../shaders/peel.frag.qsb"
    }
}
