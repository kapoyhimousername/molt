import QtQuick
import "../parts"

// What an update brought back, and new apps.
Scroll {
    id: g
    readonly property var d: Store.drift
    pad: Theme.px(width < Theme.px(560) ? 14 : 26)
    Column {
        width: parent.width; spacing: Theme.px(14)
        Item { width: parent.width; height: Math.max(Theme.px(36), h.implicitHeight)
            T { id: h; width: parent.width - Theme.px(44); size: 27; w: 640; wrapMode: Text.Wrap; text: !g.d ? "Comparing" : g.d.items.length ? (g.d.change === "none" ? "" : "The update brought ") + (g.d.items.length === 1 ? "1 app" : g.d.items.length + " apps") + (g.d.change === "none" ? " came back" : " back") : "Nothing to repair" }
            Press { anchors.right: parent.right; width: Theme.px(36); height: width; radius: 12; label: "Compare again"; tip: label; fill: Theme.up; enabled: !!g.d; onClicked: Store.checkRepair(); Glyph { anchors.centerIn: parent; name: "repair"; size: Theme.px(18); color: Theme.tx2 } } }
        Track { visible: !g.d; width: Math.min(parent.width, Theme.px(340)); wait: true }
        P { visible: !!g.d && !g.d.items.length; width: parent.width; lines: g.d && g.d.error ? [g.d.error] : g.d && g.d.never ? ["Molt has not changed anything on this " + Store.kind + " yet."] : ["Every app is as you left it."] }
        Panel {
            visible: !!g.d && g.d.items.length > 0; width: parent.width
            Repeater { model: g.d ? g.d.items : []
                Item { id: r; required property var modelData; required property int index; width: parent.width; height: Math.max(Theme.px(54), said.implicitHeight + Theme.px(14))
                    Rectangle { visible: r.index > 0; x: Theme.px(58); width: parent.width - x - 14; height: 1; color: Theme.line }
                    AppIcon { x: Theme.px(12); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; size: width; file: (Store.byPkg[r.modelData.package] || {}).icon || ""; glyph: "box"; pkg: r.modelData.package }
                    Column { id: said; x: Theme.px(58); width: parent.width - x - 14; anchors.verticalCenter: parent.verticalCenter
                        T { width: parent.width; text: r.modelData.name; w: 600; wrapMode: Text.Wrap }
                        T { width: parent.width; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap; text: r.modelData.action === "mute" ? "Can send notifications again" : r.modelData.action === "setting" ? "Has another value again" : "On again" } } } }
        }
        Column {
            visible: !!g.d && g.d.new.length > 0; width: parent.width; spacing: Theme.px(8); topPadding: Theme.px(8)
            T { text: g.d ? (g.d.new.length === 1 ? "1 app is new since the last run" : g.d.new.length + " apps are new since the last run") : ""; size: 18; w: 600; width: parent.width; wrapMode: Text.Wrap }
            T { width: parent.width; wrapMode: Text.Wrap; tone: Theme.tx2; size: 13; text: g.d ? g.d.new.slice(0, 30).map(x => x.name).join(", ") : "" }
            Btn { tiny: true; text: "Look at them in Apps"; onClicked: Store.readApps() }
        }
    }
}
