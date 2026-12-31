import QtQuick
import QtQuick.Window
import QtQuick.Effects
import QtQuick.Shapes
import "parts"
import "pages"

// The window: the light behind the device, the navigation, one page at a time, the panel or bar with the main button, the log, and what floats over them.
// "rail" and "wide" decide the form. Everything is measured in Theme.px, which follows the text size of Windows.
Window {
    id: win
    objectName: "win"
    title: "Molt"
    width: 1280; height: 800
    minimumWidth: 460; minimumHeight: 380
    visible: false
    color: Theme.bg
    readonly property bool rail: width < Theme.px(1000) || width < 1000
    readonly property bool wide: width >= 1060 * Math.max(1, Theme.text * 0.95) && height >= 420
    readonly property bool side: ["apps", "review", "repair", "undo"].indexOf(Store.page) >= 0 && Store.run !== "done" && !(Store.page === "repair" && (!Store.drift || !Store.drift.items.length)) && !(Store.page === "undo" && !Store.history.length)
    readonly property var pages: ["home", "device", "apps", "review", "tweaks", "get", "repair", "undo", "setup", "help"]
    property int lastIndex: 0
    property int dir: 1
    onClosing: backend.closing(win.x, win.y, win.width, win.height, win.visibility === Window.Maximized)
    Connections {
        target: Store
        function onPageChanged() { var i = win.pages.indexOf(Store.page); win.dir = i >= win.lastIndex ? 1 : -1; win.lastIndex = i }
        function onRunChanged() { if (Store.run === "going") Store.sheet = "" }
    }
    property bool lookDark: true
    property bool lookMotion: true
    property real lookText: 1
    Binding { target: Theme; property: "dark"; value: win.lookDark }
    // Windows allows a text size of 225 %. In a window too small for it, the largest size that still fits applies: the pages need a room of 340 x 240 at normal size.
    Binding { target: Theme; property: "text"; value: Math.min(win.lookText, Math.max(1, Math.min(win.width / 340, win.height / 240))) }
    Binding { target: Motion; property: "on"; value: win.lookMotion }
    Connections {
        target: backend
        function onReplied(id, ok, text) { Store.replied(id, ok, JSON.parse(text)) }
        function onHappened(kind, text) { Store.event(kind, JSON.parse(text)) }
    }
    Binding { target: Theme; property: "dev"; value: Store.lightOf(Store.shown) }
    Binding { target: Motion; property: "rich"; value: Motion.on && GraphicsInfo.api !== GraphicsInfo.Software && !backend.saving }
    Connections { id: first; target: win; function onFrameSwapped() { first.enabled = false; Store.firstPicture() } }
    Component.onCompleted: { Store.backend = backend; Store.under = shell; Store.start() }
    Binding { target: Store; property: "below"; value: win.wide ? 0 : side.height * side.t }
    // Focus rings show only after the Tab key. A press with the pointer hides them.
    Shortcut { sequences: ["Ctrl+L"]; onActivated: Store.logOpen = !Store.logOpen }
    Shortcut { sequences: ["Escape"]; onActivated: { if (Store.sheet !== "") Store.sheet = ""; else if (Store.page === "review" && Store.run === "") Store.page = "apps" } }
    Shortcut { sequences: ["F1"]; onActivated: Store.go("help") }
    Shortcut { sequences: ["F5"]; onActivated: if (Store.page === "apps") Store.readApps(); else Store.look() }
    Shortcut { sequences: ["Ctrl+F"]; onActivated: if (Store.page === "apps" && apps.item) apps.item.find() }

    Item {
        id: shell
        anchors.fill: parent
        enabled: !Store.opening && Store.sheet === ""
        Rectangle { anchors.fill: parent; color: Theme.bg }
        // the light behind the device
        Shape {
            anchors { left: parent.left; right: parent.right; top: parent.top; bottom: log.top }
            opacity: Store.page === "home" || Store.page === "device" || Store.run === "done" || Store.opening ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: Motion.on ? 620 : 0 } }
            visible: opacity > 0
            ShapePath {
                strokeWidth: -1
                fillGradient: RadialGradient {
                    centerX: win.width * 0.75; centerY: win.height * 0.42; focalX: centerX; focalY: centerY; centerRadius: Math.max(win.width * 0.46, win.height * 0.62)
                    GradientStop { position: 0; color: Qt.alpha(Theme.dev, 0.40 + 0.14 * (1 - Theme.k)) }
                    GradientStop { position: 0.55; color: Qt.alpha(Theme.dev, 0.15) }
                    GradientStop { position: 1; color: Qt.alpha(Theme.dev, 0) }
                }
                PathRectangle { x: 0; y: 0; width: win.width; height: Math.max(1, log.y) }
            }
        }
        Sidebar { id: bar; x: 0; y: 0; width: win.rail ? Theme.px(68) : Theme.px(236); height: log.y; rail: win.rail; Behavior on width { enabled: Motion.on && !win.sizing; NumberAnimation { duration: 260; easing.type: Easing.OutCubic } } }

        Item {
            id: room
            clip: true
            x: bar.width; y: 0
            width: parent.width - bar.width; height: log.y
            readonly property real sideW: win.wide ? Theme.px(Store.kind === "tablet" ? Math.min(400, win.width * 0.31) : 308) : 0
            Item {
                id: pagesBox
                width: parent.width - (win.wide ? side.width * side.t : 0)
                height: parent.height
                clip: true
                Host { name: "home"; sourceComponent: HomePage { menu: bar } }
                Host { name: "device"; sourceComponent: DevicePage {} }
                Host { id: apps; name: "apps"; sourceComponent: AppsPage {} }
                Host { name: "review"; sourceComponent: ReviewPage {} }
                Host { name: "tweaks"; sourceComponent: TweaksPage {} }
                Host { name: "get"; sourceComponent: GetPage {} }
                Host { name: "repair"; sourceComponent: RepairPage {} }
                Host { name: "undo"; sourceComponent: UndoPage {} }
                Host { name: "setup"; sourceComponent: SetupPage {} }
                Host { name: "help"; sourceComponent: HelpPage {} }
            }
            Side {
                id: side
                wide: win.wide
                page: pagesBox
                property real t: win.side ? 1 : 0
                Behavior on t { enabled: Motion.on; NumberAnimation { duration: 420; easing.type: Easing.Bezier; easing.bezierCurve: Motion.out } }
                visible: t > 0.001
                opacity: t
                width: wide ? room.sideW : parent.width
                height: wide ? parent.height : bottomHeight
                x: wide ? parent.width - width * t : 0
                y: wide ? 0 : parent.height - height * t
            }
        }
        LogBar { id: log; anchors { left: parent.left; right: parent.right; bottom: parent.bottom } room: win.height }
    }
    component Host: Loader {
        id: host
        property string name
        readonly property bool here: Store.page === name
        property bool used: false
        onHereChanged: if (here) used = true
        Component.onCompleted: if (here) used = true
        active: used
        width: pagesBox.width; height: pagesBox.height
        enabled: here
        visible: opacity > 0.002
        opacity: here ? 1 : 0
        y: here || !Motion.on ? 0 : (win.pages.indexOf(name) > win.lastIndex ? 26 : -26)
        scale: here || !Motion.on ? 1 : 0.985
        transformOrigin: Item.Center
        Behavior on opacity { NumberAnimation { duration: Motion.on ? (host.here ? 320 : 130) : 0; easing.type: Easing.OutCubic } }
        Behavior on y { enabled: Motion.on; SpringAnimation { spring: 3.4; damping: 0.40; epsilon: 0.1 } }
        Behavior on scale { enabled: Motion.on; NumberAnimation { duration: 380; easing.type: Easing.OutCubic } }
    }
    property bool sizing: false
    onWidthChanged: { sizing = true; sizeEnd.restart() }
    Timer { id: sizeEnd; interval: 160; onTriggered: win.sizing = false }

    // ---- everything below lies over the window, and the window behind it is out of focus
    readonly property bool veiled: Store.opening || Store.sheet !== ""
    property real veil: veiled ? 1 : 0
    Behavior on veil { NumberAnimation { duration: Motion.on ? (win.veiled ? 260 : 420) : 0; easing.type: Easing.InOutQuad } }
    MultiEffect {
        anchors.fill: shell
        source: shell
        visible: win.veil > 0.01 && GraphicsInfo.api !== GraphicsInfo.Software
        opacity: Math.min(1, win.veil * 1.6)
        blurEnabled: true; blur: win.veil; blurMax: 40; autoPaddingEnabled: false
        saturation: 0.12 * win.veil
    }
    Rectangle { anchors.fill: parent; color: Theme.veil; opacity: win.veil; visible: opacity > 0 }
    Sheets { anchors.fill: parent }
    Opening { anchors.fill: parent }
    Toast { anchors.horizontalCenter: parent.horizontalCenter; base: win.height - log.height - 14 - Store.below }

    // ---- the ring that each press sends through the window
    Item {
        anchors.fill: parent
        PointHandler { acceptedButtons: Qt.LeftButton; onActiveChanged: if (active) { Store.keys = false; if (Motion.rich && !win.veiled) ripple.start(point.position) } }
        Item {
            id: ripple
            readonly property real side: 250
            property real t: 0
            width: side; height: side
            visible: t > 0 && t < 1
            function start(p) { x = Math.round(p.x - side / 2); y = Math.round(p.y - side / 2); run.restart() }
            NumberAnimation { id: run; target: ripple; property: "t"; from: 0.01; to: 1; duration: 640; easing.type: Easing.OutQuad }
            ShaderEffectSource { id: water; sourceItem: ripple.visible ? shell : null; sourceRect: Qt.rect(ripple.x, ripple.y, ripple.side, ripple.side); live: true; visible: false; textureSize: Qt.size(ripple.side * Screen.devicePixelRatio, ripple.side * Screen.devicePixelRatio) }
            ShaderEffect { anchors.fill: parent; property var source: water; property real side: ripple.side; property real t: ripple.t; property real dark: Theme.k; fragmentShader: "shaders/ripple.frag.qsb" }
        }
    }
    Item { focus: true; Keys.onPressed: e => { if (e.key === Qt.Key_Tab || e.key === Qt.Key_Backtab) Store.keys = true; e.accepted = false } }
    onActiveFocusItemChanged: {
        var i = activeFocusItem
        if (!i || !Store.keys) return
        for (var p = i.parent; p; p = p.parent)
            if (p.contentY !== undefined && p.contentHeight > p.height && p.height > 0) {
                var r = i.mapToItem(p.contentItem, 0, 0)
                if (r.y < p.contentY + 16) p.contentY = Math.max(p.originY || 0, r.y - 16)
                else if (r.y + i.height > p.contentY + p.height - 16) p.contentY = r.y + i.height - p.height + 16
                return
            }
    }
}
