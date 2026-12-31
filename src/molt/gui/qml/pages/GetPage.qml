import QtQuick
import "../parts"

// Apps by other developers and free replacements. Molt loads them itself, checks the signature and installs them over ADB.
Scroll {
    id: g
    pad: Theme.px(width < Theme.px(560) ? 14 : 28)
    readonly property bool two: room >= Theme.px(820)
    property string query: ""
    readonly property var hits: Store.official.filter(o => query === "" || (o.name + " " + o.does).toLowerCase().indexOf(query.toLowerCase()) >= 0)
    readonly property var brand: hits.filter(o => o.kind === "official" && o.fits)
    readonly property var free: hits.filter(o => o.kind === "free")
    readonly property var split: two ? [free.filter((o, i) => i % 2 === 0), free.filter((o, i) => i % 2 === 1)] : [free, []]
    Column {
        width: parent.width; spacing: Theme.px(16)
        Item { width: parent.width; height: Theme.px(36)
            T { id: h; text: "Get apps"; size: 27; w: 640; anchors.verticalCenter: parent.verticalCenter }
            Field { anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: Math.min(Theme.px(230), parent.width - h.width - 20); icon: "find"; hint: "Search"; onEdited: t => g.query = t.trim() } }
        Track { visible: !Store.official.length; width: Math.min(parent.width, Theme.px(340)); wait: true }
        Column { visible: g.brand.length > 0; width: parent.width; spacing: Theme.px(6)
            T { x: Theme.px(12); text: "For this " + Store.kind; w: 600 }
            Panel { width: parent.width; Repeater { model: g.brand; Offer { width: parent.width } } } }
        Column { visible: g.free.length > 0; width: parent.width; spacing: Theme.px(6)
            T { x: Theme.px(12); text: "Free apps without ads"; w: 600 }
            Row { width: parent.width; spacing: Theme.px(18)
                Repeater { model: g.two ? 2 : 1
                    Panel { required property int index; width: g.two ? (parent.width - parent.spacing) / 2 : parent.width; Repeater { model: g.split[index]; Offer { width: parent.width } } } } } }
        T { visible: Store.official.length > 0 && !g.hits.length; text: "No app has this name"; tone: Theme.tx2 }
        P { visible: Store.official.length > 0; x: Theme.px(12); width: parent.width - 2 * x; size: 13; lines: ["Molt loads these apps from GitHub and F-Droid, compares their signature and installs them.", "They are not part of Molt. Each app belongs to its developer."] }
    }
    component Offer: Item {
        id: o
        required property var modelData
        required property int index
        readonly property var a: modelData
        readonly property bool slim: width < Theme.px(330)       // the buttons stand below the words
        height: Math.max(Theme.px(60), oc.implicitHeight + Theme.px(18) + (slim ? keys.height + Theme.px(6) : 0))
        Rectangle { visible: o.index > 0; x: Theme.px(16); width: parent.width - 2 * x; height: 1; color: Theme.line }
        Column { id: oc; x: Theme.px(16); width: parent.width - x - (o.slim ? Theme.px(14) : keys.width + Theme.px(26)); y: o.slim ? Theme.px(9) : (parent.height - height) / 2
            T { width: parent.width; text: o.a.name; w: 600; wrapMode: Text.Wrap }
            T { width: parent.width; wrapMode: Text.Wrap; size: 13; tone: Theme.tx2; text: o.a.does + (o.a.needs ? " " + o.a.needs : "") }
            T { width: parent.width; wrapMode: Text.Wrap; size: 12.5; tone: o.a.installed ? Theme.green : Theme.tx3; text: o.a.installed ? "Version " + o.a.installed + " is installed" : Math.max(1, Math.round(o.a.size / 1e6)) + " MB" } }
        Row { id: keys; y: o.slim ? parent.height - height - Theme.px(9) : (parent.height - height) / 2; anchors { right: parent.right; rightMargin: Theme.px(12) } spacing: Theme.px(6)
            Btn { visible: !!o.a.starts && o.a.installed !== ""; tiny: true; text: "Start"; busy: !!Store.busy.official_start; onClicked: Store.startOfficial(o.a.id) }
            Btn { tiny: true; text: Store.getting[o.a.id] || (o.a.installed ? "Update" : "Install"); busy: !!Store.getting[o.a.id]; onClicked: Store.getOfficial(o.a.id) } }
    }
}
