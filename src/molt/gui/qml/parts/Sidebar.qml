import QtQuick
import QtQuick.Effects

// The left side: the device with its connection, the pages, theme and About. In a narrow window it shows pictures only.
Item {
    id: b
    property bool rail: false
    readonly property var d: Store.shown
    // where the pages of the menu are, for the arrows of the page Home
    readonly property real navTop: top.y + tile.height + top.spacing
    readonly property real navStep: nav.step
    readonly property bool fits: col.height <= f.height + 1
    Flickable {
        id: f
        anchors.fill: parent
        contentHeight: col.height; clip: true; boundsBehavior: Flickable.StopAtBounds
        Item {
            id: col
            width: f.width; height: Math.max(f.height, top.implicitHeight + foot.height + Theme.px(24))
            Column {
                id: top
                x: Theme.px(10); y: Theme.px(10); width: parent.width - 2 * x; spacing: Theme.px(12)
                Press {
                    id: tile
                    width: parent.width; height: Theme.px(b.rail ? 58 : 68); radius: 16
                    label: "Connection of " + Store.named; tip: b.rail ? Store.named + ". " + words.long : ""
                    fill: menu.visible ? Theme.pane : "transparent"
                    onClicked: menu.visible ? menu.close() : menu.open()
                    Image {
                        id: thumb
                        x: b.rail ? (parent.width - width) / 2 : 4; anchors.verticalCenter: parent.verticalCenter
                        width: Theme.px(b.rail ? 44 : 54); height: Theme.px(46)
                        source: Store.pictureOf(b.d); fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.height: 160
                        layer.enabled: true
                        layer.effect: MultiEffect { saturation: Store.isLive ? 0 : -1; opacity: Store.isLive ? 1 : 0.6; shadowEnabled: true; shadowColor: Theme.drop; shadowVerticalOffset: 3; shadowBlur: 0.4 }
                    }
                    Glyph { visible: thumb.source.toString() === ""; name: "device"; size: Theme.px(30); width: size; height: size; anchors.centerIn: thumb; color: Theme.tx2 }
                    Dot { visible: b.rail; x: parent.width - width - 8; y: parent.height - height - 8; tone: Theme.tone(words.tone); live: Store.live }
                    Column {
                        visible: !b.rail
                        anchors { left: thumb.right; leftMargin: Theme.px(8); right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                        T { width: parent.width; text: Store.named; w: 600; elide: Text.ElideRight }
                        T { width: parent.width; text: b.d ? (b.d.rom || b.d.model || "") : "No device yet"; size: 12.5; tone: Theme.tx2; elide: Text.ElideRight; visible: text !== "" }
                        Row { spacing: 6; width: parent.width
                            Dot { anchors.verticalCenter: parent.verticalCenter; tone: Theme.tone(words.tone); live: Store.live }
                            T { width: parent.width - 14; text: words.short; size: 12.5; w: 550; tone: Theme.tone(words.tone); elide: Text.ElideRight } }
                    }
                }
                Nav { id: nav; width: parent.width; rail: b.rail }
            }
            Column {
                id: foot
                x: Theme.px(10); width: parent.width - 2 * x; anchors.bottom: parent.bottom; anchors.bottomMargin: Theme.px(8); spacing: 2
                Press {
                    width: parent.width; height: Theme.px(38); radius: 12; label: Theme.dark ? "Light theme" : "Dark theme"; tip: b.rail ? label : ""
                    onClicked: backend.setLook(Theme.dark ? "light" : "dark")
                    Item { x: b.rail ? (parent.width - width) / 2 : Theme.px(14); width: Theme.px(20); height: width; anchors.verticalCenter: parent.verticalCenter
                        Glyph { name: "sun"; size: parent.width; color: Theme.tx2; rotation: Theme.k * -90; scale: 1 - 0.6 * Theme.k; opacity: 1 - Theme.k; stroke: 2.2 }
                        Glyph { name: "moon"; size: parent.width; color: Theme.tx2; rotation: 90 - Theme.k * 90; scale: 0.4 + 0.6 * Theme.k; opacity: Theme.k; stroke: 1 } }
                    T { visible: !b.rail; x: Theme.px(46); anchors.verticalCenter: parent.verticalCenter; text: parent.label; size: 13; tone: Theme.tx2 }
                }
                Press {
                    width: parent.width; height: Theme.px(46); radius: 12; label: "About Molt"; tip: b.rail ? label : ""
                    onClicked: Store.sheet = "about"
                    Image { id: mark; x: b.rail ? (parent.width - width) / 2 : Theme.px(7); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; source: "../../../data/brand/phone-detailed.png"; mipmap: true; sourceSize.width: 128; fillMode: Image.PreserveAspectFit
                        rotation: parent.hovered ? -8 : 0; Behavior on rotation { enabled: Motion.on; SpringAnimation { spring: 5; damping: 0.25; epsilon: 0.05 } } }
                    T { visible: !b.rail; x: Theme.px(50); anchors.verticalCenter: parent.verticalCenter; text: "About Molt"; size: 13; tone: Theme.tx2 }
                }
            }
        }
    }
    readonly property var words: Words {}
    Conn { id: menu; x: Theme.px(10); y: tile.height + Theme.px(16); parent: b }
}
