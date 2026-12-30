import QtQuick
import "../parts"

// All runs with their changes, newest first.
Scroll {
    id: g
    pad: Theme.px(width < 560 ? 14 : 26)
    function day(iso) { var d = new Date(iso), n = new Date(); if (isNaN(d)) return iso; var t = d.toLocaleTimeString(Qt.locale("en_GB"), "HH:mm"); return (d.toDateString() === n.toDateString() ? "Today" : d.toLocaleDateString(Qt.locale("en_GB"), "d MMMM yyyy")) + ", " + t }
    Column {
        width: parent.width; spacing: Theme.px(18)
        T { text: "Undo"; size: 27; w: 640 }
        Track { visible: !Store.historyRead; width: Math.min(parent.width, Theme.px(340)); wait: true }
        P { visible: Store.historyRead && !Store.history.length; width: parent.width; lines: ["There is nothing to undo on this " + Store.kind + "."] }
        Repeater {
            model: Store.history
            Column {
                id: run
                required property var modelData
                width: parent.width; spacing: Theme.px(6)
                Item { width: parent.width; height: Theme.px(34)
                    T { x: Theme.px(12); anchors.verticalCenter: parent.verticalCenter; text: g.day(run.modelData.at); w: 600 }
                    Btn { visible: run.modelData.items.length > 1; anchors { right: parent.right; verticalCenter: parent.verticalCenter } tiny: true; text: "Undo all"; enabled: !Store.busy.undo; onClicked: Store.undo(run.modelData.items.map(i => i.package)) } }
                Panel {
                    width: parent.width
                    Repeater { model: run.modelData.items
                        Item { id: r; required property var modelData; required property int index; width: parent.width; height: Theme.px(54)
                            Rectangle { visible: r.index > 0; x: Theme.px(58); width: parent.width - x - 14; height: 1; color: Theme.line }
                            AppIcon { x: Theme.px(12); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; size: width; file: r.modelData.icon || ""; glyph: "box"; pkg: r.modelData.package; peeled: !Store.undoing[r.modelData.package]; gray: peeled }
                            Column { x: Theme.px(58); width: parent.width - x - back.width - Theme.px(20); anchors.verticalCenter: parent.verticalCenter
                                T { width: parent.width; text: r.modelData.name; w: 600; elide: Text.ElideRight }
                                T { width: parent.width; text: r.modelData.state; size: 13; tone: Theme.tx2; elide: Text.ElideRight } }
                            Btn { id: back; anchors { right: parent.right; rightMargin: Theme.px(8); verticalCenter: parent.verticalCenter } kind: "quiet"; tone: Theme.green; text: r.modelData.state === "Changed" ? "Undo" : "Bring back"; busy: !!Store.undoing[r.modelData.package]; enabled: !Store.busy.undo; onClicked: Store.undo([r.modelData.package]) } } }
                }
            }
        }
    }
}
