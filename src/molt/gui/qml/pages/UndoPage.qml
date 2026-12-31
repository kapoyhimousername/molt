import QtQuick
import "../parts"

// All runs with their changes, newest first.
Scroll {
    id: g
    pad: Theme.px(width < Theme.px(560) ? 14 : 26)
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
                Item { width: parent.width; height: Math.max(Theme.px(34), when.implicitHeight)
                    T { id: when; x: Theme.px(12); width: parent.width - x - (all.visible ? all.width + Theme.px(10) : 0); wrapMode: Text.Wrap; anchors.verticalCenter: parent.verticalCenter; text: g.day(run.modelData.at); w: 600 }
                    Btn { id: all; visible: run.modelData.items.length > 1; anchors { right: parent.right; verticalCenter: parent.verticalCenter } tiny: true; text: "Undo all"; enabled: !Store.busy.undo; onClicked: Store.undo(run.modelData.items.map(i => i.package)) } }
                Panel {
                    width: parent.width
                    Repeater { model: run.modelData.items
                        Item { id: r; required property var modelData; required property int index; readonly property bool slim: width < Theme.px(320); width: parent.width; height: Math.max(Theme.px(54), said.implicitHeight + Theme.px(14) + (slim ? back.height : 0))
                            Rectangle { visible: r.index > 0; x: Theme.px(58); width: parent.width - x - 14; height: 1; color: Theme.line }
                            AppIcon { x: Theme.px(12); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; size: width; file: r.modelData.icon || ""; glyph: "box"; pkg: r.modelData.package; peeled: !Store.undoing[r.modelData.package]; gray: peeled }
                            Column { id: said; x: Theme.px(58); width: parent.width - x - (r.slim ? Theme.px(14) : back.width + Theme.px(20)); y: r.slim ? Theme.px(8) : (parent.height - height) / 2
                                T { width: parent.width; text: r.modelData.name; w: 600; wrapMode: Text.Wrap }
                                T { width: parent.width; text: r.modelData.state; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap } }
                            Btn { id: back; y: r.slim ? parent.height - height - Theme.px(2) : (parent.height - height) / 2; anchors { right: parent.right; rightMargin: Theme.px(8) } kind: "quiet"; tone: Theme.green; text: r.modelData.state === "Changed" ? "Undo" : "Bring back"; busy: !!Store.undoing[r.modelData.package]; enabled: !Store.busy.undo; onClicked: Store.undo([r.modelData.package]) } } }
                }
            }
        }
    }
}
