import QtQuick
import "../parts"

// The first page: picture, facts and the next useful action.
Item {
    id: g
    readonly property var d: Store.shown
    readonly property bool two: width >= Theme.px(700)
    readonly property bool dockOn: Store.known.length > 1 && height > 470
    readonly property var colors: Store.colorsOf(d)
    Words { id: words }
    Scroll {
        id: page
        width: g.two ? g.width * 0.5 : g.width; height: g.height - (g.dockOn ? dock.height : 0)
        pad: Theme.px(g.width < Theme.px(520) ? 16 : 34); most: Theme.px(500); middle: true
        Column {
            width: parent.width; spacing: Theme.px(g.height < 560 ? 14 : 22)
            Item {
                visible: !g.two && g.height > 520 && !!g.d
                width: parent.width; height: visible ? Math.min(240, g.height * 0.36) : 0
                DevicePic { anchors.fill: parent; file: g.two ? "" : Store.pictureOf(g.d); gray: !Store.isLive }
            }
            Column {
                width: parent.width; spacing: Theme.px(4)
                T { width: parent.width; text: g.d ? g.d.name : "Connect a device"; size: g.width < Theme.px(560) || g.height < Theme.px(480) ? 32 : 46; w: 640; wrapMode: Text.Wrap; font.letterSpacing: -1 }
                T { width: parent.width; visible: text !== ""; text: !g.d ? "Setup shows each step for your brand." : !g.d.android ? "" : (g.d.rom ? g.d.rom + " on " : "") + "Android " + g.d.android; size: 17; tone: Theme.tx2; wrapMode: Text.Wrap }
            }
            Facts {
                width: parent.width; size: 14; spacing: Theme.px(9); visible: !!g.d
                list: [["Connection", words.long, words.tone === "plain" ? "" : words.tone], ["Model", g.d ? g.d.model : ""],
                       ["Storage", Store.isLive && g.d.storage ? Math.round(g.d.storage.used / 1e6) + " of " + Math.round(g.d.storage.total / 1e6) + " GB used" : ""],
                       ["Battery", Store.isLive && g.d.battery && g.d.battery.level !== undefined ? g.d.battery.level + "%" + (g.d.battery.temp_c ? ", " + Math.round(g.d.battery.temp_c) + " °C" : "") : ""],
                       ["Last run", !Store.isLive ? "" : g.d.last ? new Date(g.d.last.at).toLocaleDateString(Qt.locale("en_GB"), "d MMMM") + ", " + (g.d.last.changes === 1 ? "1 change" : g.d.last.changes + " changes") : "Never"],
                       ["Update", Store.isLive && g.d.updated ? "The system was updated since the last run" : "", "orange"]]
            }
            Item {
                visible: Store.isLive && !!g.d && !!g.d.storage
                width: Math.min(parent.width, Theme.px(340)); height: 6
                Rectangle { anchors.fill: parent; radius: 3; color: Theme.well }
                Rectangle { height: 6; radius: 3; color: Theme.mix(Theme.dev, Theme.tx, 0.7); width: parent.width * (g.d && g.d.storage ? g.d.storage.used / g.d.storage.total : 0); Behavior on width { enabled: Motion.on; NumberAnimation { duration: 700; easing.type: Easing.OutCubic } } }
            }
            Column {
                visible: Store.isLive && Store.ready
                width: parent.width; spacing: Theme.px(14)
                Flow {
                    width: parent.width; spacing: Theme.px(10)
                    Btn { big: true; kind: "main"; text: Store.busy.check ? "Reading the device" : "Check for bloat"; busy: !!Store.busy.check; objectName: "find"; onClicked: Store.apps.length ? Store.go("apps") : Store.readApps() }
                    Btn { big: true; text: "Check after an update"; onClicked: Store.go("repair") }
                }
                P { width: parent.width; lines: ["The check only reads the " + Store.kind + ".", "Nothing changes until you press *Apply*."] }
            }
            Column {
                visible: !(Store.isLive && Store.ready)
                width: parent.width; spacing: Theme.px(12)
                P { width: parent.width; tone: Theme.tx; lines: Store.reading ? ["Molt reads the " + Store.kind + "."] : Store.isLive ? ["This " + Store.kind + " is not set up yet."] : words.help }
                Btn { big: true; kind: "main"; busy: Store.reading; enabled: !Store.reading; text: Store.reading ? "Reading" : Store.isLive || !g.d || Store.conn.state === "noadb" ? (Store.stepsDone ? "Continue setup" : "Start setup") : "Look again"
                    onClicked: Store.isLive || !g.d || Store.conn.state === "noadb" ? Store.go("setup") : (Store.look(), Store.live && Store.readDevice()) }
            }
        }
    }
    Item {
        visible: g.two
        anchors { left: page.right; right: parent.right; top: parent.top; bottom: dock.visible ? dock.top : parent.bottom; margins: Theme.px(22); rightMargin: Theme.px(34) }
        DevicePic { anchors { fill: parent; bottomMargin: Theme.px(46) } file: g.two ? Store.pictureOf(g.d) : ""; gray: !Store.isLive }
        Image { visible: !g.d; anchors.centerIn: parent; height: Math.min(parent.height * 0.8, 420); width: height; source: "../../../data/brand/phone-detailed.png"; fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.width: 900 }
        T { visible: !!g.d && g.colors.length === 0; anchors.centerIn: parent; text: g.d ? g.d.model : ""; size: 30; w: 640; tone: Theme.tx3 }
        Row {
            visible: g.colors.length > 1
            anchors { horizontalCenter: parent.horizontalCenter; bottom: parent.bottom }
            Repeater {
                model: g.colors
                Press {
                    required property int index; required property var modelData
                    readonly property bool on: !!g.d && (g.d.color || 0) === index
                    width: Theme.px(40); height: width; radius: width / 2; label: modelData.name; tip: modelData.name; onClicked: Store.setColor(index)
                    Rectangle { anchors.centerIn: parent; width: Theme.px(20); height: width; radius: width / 2; color: parent.modelData.swatch; border.width: 1; border.color: Qt.rgba(0.5, 0.5, 0.5, 0.5) }
                    Rectangle { anchors.centerIn: parent; width: Theme.px(29); height: width; radius: width / 2; color: "transparent"; border.width: 2; border.color: Theme.tx; scale: parent.on ? 1 : 0.6; opacity: parent.on ? 1 : 0; Behavior on scale { enabled: Motion.on; SpringAnimation { spring: 6; damping: 0.3; epsilon: 0.01 } } Behavior on opacity { NumberAnimation { duration: Motion.quick } } }
                }
            }
        }
    }
    ListView {
        id: dock
        visible: g.dockOn
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: Theme.px(12) }
        height: visible ? Theme.px(92) : 0
        orientation: ListView.Horizontal; spacing: 4; clip: true
        leftMargin: Math.max(0, (width - contentWidth) / 2)
        model: Store.known
        delegate: Press {
            required property var modelData
            readonly property bool on: !!g.d && g.d.id === modelData.id
            width: Theme.px(104); height: Theme.px(84); radius: 14; label: modelData.name; fill: on ? Theme.up : "transparent"
            onClicked: Store.viewed = modelData.id
            Image { y: Theme.px(8); anchors.horizontalCenter: parent.horizontalCenter; width: Theme.px(56); height: Theme.px(44); source: Store.pictureOf(parent.modelData); fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.height: 140 }
            T { anchors { bottom: parent.bottom; bottomMargin: Theme.px(7) } width: parent.width - 8; x: 4; horizontalAlignment: Text.AlignHCenter; text: parent.modelData.name; size: 12.5; w: parent.on ? 600 : 450; elide: Text.ElideRight }
        }
    }
}
