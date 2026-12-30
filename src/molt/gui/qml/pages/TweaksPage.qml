import QtQuick
import "../parts"

// Settings of the device, sets of tweaks, and apps by other developers.
Scroll {
    id: g
    pad: Theme.px(width < 560 ? 14 : 28)
    readonly property bool two: room >= Theme.px(820)
    property string query: ""
    property var openRow: ({})
    readonly property var names: ["Display", "Games", "Look", "Controls", "Battery", "Privacy", "System"]
    readonly property var groups: names.map(n => ({ title: n, rows: Store.tweaks.filter(t => t.group === n && t.fits === true && (query === "" || (t.name + " " + t.text).toLowerCase().indexOf(query.toLowerCase()) >= 0)) })).filter(x => x.rows.length)
    readonly property var split: { var a = [], b = [], x = 0, y = 0; groups.forEach(o => { if (!two || x <= y) { a.push(o); x += o.rows.length + 1.4 } else { b.push(o); y += o.rows.length + 1.4 } }); return [a, b] }
    readonly property int hidden: Store.tweaks.filter(t => t.fits !== true).length
    Column {
        width: parent.width; spacing: Theme.px(14)
        Item { width: parent.width; height: Theme.px(36)
            T { text: "Tweaks"; size: 27; w: 640; anchors.verticalCenter: parent.verticalCenter }
            Field { anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: Math.min(Theme.px(230), parent.width - Theme.px(120)); icon: "find"; hint: "Search"; onEdited: t => g.query = t } }
        Track { visible: !Store.tweaks.length; width: Math.min(parent.width, Theme.px(340)); wait: true }
        Row {
            width: parent.width; spacing: Theme.px(18)
            Repeater {
                model: g.two ? 2 : 1
                Column {
                    id: half
                    required property int index
                    width: g.two ? (parent.width - parent.spacing) / 2 : parent.width; spacing: Theme.px(18)
                    Column {
                        visible: half.index === 0 && Store.tweakSets.length > 0 && Store.tweaks.length > 0 && g.query === ""
                        width: parent.width; spacing: Theme.px(6)
                        T { x: Theme.px(12); text: "Several at once"; w: 600 }
                        Panel { width: parent.width; Repeater { model: Store.tweakSets
                            Item { id: st; required property var modelData; required property int index; width: parent.width; height: Math.max(Theme.px(58), sc.implicitHeight + Theme.px(16))
                                Rectangle { visible: st.index > 0; x: Theme.px(16); width: parent.width - 2 * x; height: 1; color: Theme.line }
                                Column { id: sc; x: Theme.px(16); width: parent.width - x - sb.width - Theme.px(26); anchors.verticalCenter: parent.verticalCenter
                                    T { width: parent.width; text: st.modelData.name; w: 600; elide: Text.ElideRight }
                                    T { width: parent.width; wrapMode: Text.Wrap; size: 13; tone: Theme.tx2; text: st.modelData.text } }
                                Btn { id: sb; anchors { right: parent.right; rightMargin: Theme.px(12); verticalCenter: parent.verticalCenter } tiny: true; text: "Use"; busy: !!Store.busy["tweak_set"]; onClicked: Store.useSet(st.modelData) } } } }
                    }
                    Repeater { model: g.split[half.index]
                        Column { id: grp; required property var modelData; width: parent.width; spacing: Theme.px(6)
                            T { x: Theme.px(12); text: grp.modelData.title; w: 600 }
                            Panel { width: parent.width; Repeater { model: grp.modelData.rows; Tweak { width: parent.width; open: !!g.openRow[t.id]; onToggleOpen: { var o = Object.assign({}, g.openRow); o[t.id] = !o[t.id]; g.openRow = o } } } } } }
                    Column {
                        visible: half.index === (g.two ? 1 : 0) && Store.official.length > 0 && g.query === ""
                        width: parent.width; spacing: Theme.px(6)
                        T { x: Theme.px(12); text: "Apps by other developers"; w: 600 }
                        Panel { width: parent.width; Repeater { model: Store.official
                            Item { id: o; required property var modelData; required property int index; width: parent.width; height: Math.max(Theme.px(58), oc.implicitHeight + Theme.px(16)); opacity: modelData.fits ? 1 : 0.6
                                Rectangle { visible: o.index > 0; x: Theme.px(16); width: parent.width - 2 * x; height: 1; color: Theme.line }
                                Column { id: oc; x: Theme.px(16); width: parent.width - x - ob.width - Theme.px(26); anchors.verticalCenter: parent.verticalCenter
                                    T { width: parent.width; text: o.modelData.name; w: 600; elide: Text.ElideRight }
                                    T { width: parent.width; wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight; size: 13; tone: Theme.tx2; text: !o.modelData.fits ? "Only on vivo" : (o.modelData.installed ? "Version " + o.modelData.installed + ". " : "") + (o.modelData.text || o.modelData.does || "") } }
                                Btn { id: ob; anchors { right: parent.right; rightMargin: Theme.px(12); verticalCenter: parent.verticalCenter } tiny: true; text: Store.getting[o.modelData.id] || (o.modelData.installed ? "Update" : "Install"); busy: !!Store.getting[o.modelData.id]; enabled: o.modelData.fits && !busy; onClicked: Store.getOfficial(o.modelData.id) } } } }
                        P { x: Theme.px(12); width: parent.width - 2 * x; size: 13; lines: ["Molt downloads them from the page of the developer and checks the signature.", "They are not part of Molt."] }
                    }
                }
            }
        }
        T { visible: g.hidden > 0 && g.query === ""; width: parent.width; wrapMode: Text.Wrap; size: 13; tone: Theme.tx3; text: g.hidden + " tweaks are for other brands or Android versions and are not shown." }
    }
}
