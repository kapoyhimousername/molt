import QtQuick
import QtQuick.Controls.Basic
import "../parts"

// The list of apps in groups, with search and levels. Rows are made on demand, because a device has more than 400 apps.
Item {
    id: g
    property var openRow: ({})
    property bool lockedOpen: false
    property bool only: false
    property bool showPrompt: false
    property bool showAnswer: false
    readonly property var groups: ["A1", "A2", "A3", "A4", "R", "C", "V", "K", "Y", "E", "U", "done"]
    readonly property bool low: height < 430
    function title(k) { return k === "done" ? "Already changed" : k === "A4" ? "App stores" : k === "E" ? "Only if you know why" : Store.titles[k] || k }
    function find() { field.input.forceActiveFocus(); field.input.selectAll() }
    ListModel { id: rows }
    function build() {
        var q = Store.query.trim().toLowerCase()
        var hit = a => (!only || Store.sel[a.package]) && (q === "" || (a.name + " " + a.package + " " + (a.local || "")).toLowerCase().indexOf(q) >= 0)
        var out = []
        groups.forEach(k => {
            var l = Store.apps.filter(a => a.group === k && hit(a))
            if (!l.length) return
            out.push({ type: "head", key: k, first: false, last: false, n: l.length })
            if (k === "U" && q === "" && !only) out.push({ type: "ask", key: "ask", first: true, last: false, n: 0 })
            l.forEach((a, i) => out.push({ type: "app", key: a.package, first: i === 0 && !(k === "U" && q === "" && !only), last: i === l.length - 1, n: 0 }))
        })
        var c = only ? [] : Store.locked.filter(a => q === "" || (a.name + " " + a.package).toLowerCase().indexOf(q) >= 0)
        if (c.length) {
            out.push({ type: "locked", key: "locked", first: true, last: true, n: c.length })
            if (lockedOpen || q !== "") c.forEach((a, i) => out.push({ type: "shut", key: a.package, first: i === 0, last: i === c.length - 1, n: 0 }))
        }
        rows.clear()
        rows.append(out)
    }
    Connections {
        target: Store
        function onListed() { g.openRow = ({}); g.build() }
        function onQueryChanged() { g.build(); view.contentY = view.originY - view.topMargin }
        function onRowWanted(pkg) { for (var i = 0; i < rows.count; i++) if (rows.get(i).key === pkg) { view.show(i); return } Store.query = ""; g.only = false; for (i = 0; i < rows.count; i++) if (rows.get(i).key === pkg) { view.show(i); return } }
    }
    onOnlyChanged: { build(); view.contentY = view.originY - view.topMargin }
    onLockedOpenChanged: { var y = view.contentY; build(); view.contentY = y }
    Component.onCompleted: build()
    readonly property var lockedBy: { var m = {}; Store.locked.forEach(a => m[a.package] = a); return m }
    readonly property bool reading: !!Store.busy.check || !!Store.busy.answer

    // The list scrolls under this header.
    GlassPane { z: 1; x: Theme.px(8); y: Theme.px(6); width: parent.width - 2 * x; height: head.y + head.height + Theme.px(8) - y; radius: Theme.px(20); source: view; origin: Qt.point(x - view.x, y - view.y); cover: 0.80; tint: Theme.bg; lifted: false; opacity: Math.max(0, Math.min(1, (view.contentY + view.topMargin - view.originY) / 24)); visible: opacity > 0.01 }
    Column {
        id: head
        objectName: "floating"
        x: Theme.px(g.width < Theme.px(560) ? 14 : 26); width: parent.width - x - Theme.px(g.width < Theme.px(560) ? 14 : 22); y: Theme.px(g.low ? 8 : 14); z: 2; spacing: Theme.px(g.low ? 8 : 12)
        Item {
            width: parent.width; height: Theme.px(36)
            T { id: h1; text: "Apps"; size: 27; w: 640; anchors.verticalCenter: parent.verticalCenter }
            Row {
                anchors { right: parent.right; verticalCenter: parent.verticalCenter } spacing: Theme.px(8)
                Btn { tiny: true; tip: "Shows only the apps that will change"; height: Theme.px(36); radius: 12; visible: head.width > Theme.px(500); text: "Selected"; fill: g.only ? Qt.alpha(Theme.blue, 0.24) : Theme.up; tone: g.only ? Theme.blue : Theme.tx; enabled: Store.apps.length > 0; onClicked: g.only = !g.only }
                Field { id: field; width: Math.min(Theme.px(230), head.width - h1.width - Theme.px(head.width > Theme.px(500) ? 160 : 60)); icon: "find"; hint: "Name or package"; brief: "Search"; onEdited: t => Store.query = t }
                Press { width: Theme.px(36); height: width; radius: 12; label: "Read the device again"; tip: "Read the device again (F5)"; fill: Theme.up; enabled: !g.reading; onClicked: Store.readApps(); Glyph { anchors.centerIn: parent; name: "repair"; size: Theme.px(18); color: Theme.tx2 } }
            }
        }
        Flow {  // the words stand beside the levels, or below them in a narrow window
            visible: g.height > Theme.px(170)
            width: parent.width; spacing: Theme.px(g.low ? 6 : 10)
            Seg { id: seg; width: Math.min(parent.width, Theme.px(492)); options: ["None", "Low", "Medium", "High"]; index: Store.level; label: "Level"; tips: ["Selects nothing", "Selects lock-screen feeds, ad services and silent app stores", "Selects also telemetry, test tools and leftovers", "Selects also features that most people do not miss"]; enabled: Store.apps.length > 0; onPicked: i => Store.setLevel(i) }
            T { readonly property bool beside: parent.width > seg.width + Theme.px(360); visible: Store.apps.length > 0 && (beside || !g.low); height: Math.max(Theme.px(beside ? 36 : 18), implicitHeight); wrapMode: Text.Wrap; verticalAlignment: Text.AlignVCenter; width: beside ? parent.width - seg.width - parent.spacing : parent.width; leftPadding: beside ? 0 : Theme.px(4); size: 13; tone: Theme.tx2
                text: ({ "-1": "Your own selection", 0: "Keeps the device as it is now", 1: "Selects lock screen ads, ad services and store offers", 2: "Selects also telemetry, leftovers and test tools", 3: "Selects also features that few people use" })[Store.level] }
        }
    }
    ListView {
        id: view
        x: head.x; width: parent.width - x - 4; anchors { top: parent.top; bottom: parent.bottom }
        model: rows; clip: true; cacheBuffer: 500; boundsBehavior: Flickable.StopAtBounds
        topMargin: head.y + head.height + Theme.px(16); bottomMargin: Theme.px(28) + Store.below
        // The rows change their height with the width and the text size. Without this, a row could keep its old place and cover the next one.
        onWidthChanged: placing.restart()
        Timer { id: placing; interval: 40; onTriggered: { view.forceLayout(); view.toStart() } }
        Connections { target: Theme; function onTextChanged() { placing.restart() } }
        // The header lies over the list, so the list starts at -topMargin. positionViewAtBeginning() goes to 0, where the header covers the first rows.
        function toStart() { if (!moving && !glide.running && contentY < originY + 1) contentY = originY - topMargin }
        onTopMarginChanged: toStart()
        onCountChanged: Qt.callLater(toStart)
        opacity: g.reading ? 0 : 1; Behavior on opacity { NumberAnimation { duration: Motion.normal } }
        ScrollBar.vertical: Bar1 {}
        populate: Transition { enabled: Motion.on; NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 260 } }
        NumberAnimation { id: glide; target: view; property: "contentY"; duration: Motion.on ? 420 : 0; easing.type: Easing.OutCubic }
        function show(i) { glide.stop(); var from = contentY; positionViewAtIndex(i, ListView.Center); var to = contentY; contentY = from; glide.from = from; glide.to = to; glide.start() }
        delegate: Loader {
            id: cell
            required property int index
            required property string type
            required property string key
            required property bool first
            required property bool last
            required property int n
            width: head.width
            sourceComponent: type === "app" ? app : type === "head" ? title : type === "ask" ? ask : type === "locked" ? lockHead : shut
            Component { id: app; AppRow { a: Store.byPkg[cell.key] || a; first: cell.first; last: cell.last; open: !!g.openRow[cell.key]; onToggleOpen: { var o = Object.assign({}, g.openRow); o[cell.key] = !o[cell.key]; g.openRow = o } } }
            Component {
                id: title
                Item {
                    height: Theme.px(cell.index === 0 ? 30 : 46)
                    T { id: tt; x: Theme.px(12); anchors { bottom: parent.bottom; bottomMargin: Theme.px(7) } text: g.title(cell.key); w: 600 }
                    T { anchors { left: tt.right; leftMargin: 8; baseline: tt.baseline } size: 13; tone: Theme.tx3; text: { Store.rev; var k = 0; Store.apps.forEach(a => { if (a.group === cell.key && Store.sel[a.package]) k++ }); return cell.key === "done" || g.only || Store.query.trim() !== "" ? cell.n : k + " of " + cell.n } }
                }
            }
            Component { id: ask; Ask { page: g } }
            Component {
                id: lockHead
                Item {
                    height: Theme.px(24) + lockText.parent.height
                    Press {
                        y: Theme.px(16); width: parent.width; height: Math.max(Theme.px(50), lockText.implicitHeight + Theme.px(16)); radius: 16; label: "Protected apps"; onClicked: g.lockedOpen = !g.lockedOpen
                        Glyph { x: Theme.px(18); anchors.verticalCenter: parent.verticalCenter; name: "lock"; size: Theme.px(18); color: Theme.tx2 }
                        T { id: lockText; x: Theme.px(58); width: parent.width - x - Theme.px(44); anchors.verticalCenter: parent.verticalCenter; text: cell.n + " protected apps. The " + Store.kind + " needs them, or their names look like it."; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap }
                        Glyph { anchors { right: parent.right; rightMargin: Theme.px(18); verticalCenter: parent.verticalCenter } name: "down"; size: Theme.px(16); color: Theme.tx2; stroke: 2.4; rotation: g.lockedOpen ? 180 : 0; Behavior on rotation { NumberAnimation { duration: Motion.normal } } }
                    }
                }
            }
            Component {
                id: shut
                Item {
                    readonly property var a: g.lockedBy[cell.key] || ({ name: "", why: "", package: "" })
                    height: Math.max(Theme.px(52), said.implicitHeight + Theme.px(14))
                    Rectangle { anchors.fill: parent; color: Theme.pane; opacity: 0.7; topLeftRadius: cell.first ? 16 : 0; topRightRadius: topLeftRadius; bottomLeftRadius: cell.last ? 16 : 0; bottomRightRadius: bottomLeftRadius; Rectangle { visible: !cell.first; x: Theme.px(58); width: parent.width - x - 14; height: 1; color: Theme.line } }
                    AppIcon { x: Theme.px(12); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; size: width; file: parent.a.icon || ""; glyph: "lock"; pkg: parent.a.package }
                    Btn { id: allow; visible: !!parent.a.lift; anchors { right: parent.right; rightMargin: Theme.px(12); verticalCenter: parent.verticalCenter } tiny: true; text: "Allow"; tip: "This lock is a guess. You can lift it"; onClicked: { Store.lifting = parent.a; Store.sheet = "lift" } }
                    Column { id: said; x: Theme.px(58); width: parent.width - x - (allow.visible ? allow.width + Theme.px(22) : 14); anchors.verticalCenter: parent.verticalCenter
                        T { width: parent.width; text: parent.parent.a.name; w: 600; wrapMode: Text.Wrap }
                        T { width: parent.width; text: parent.parent.a.why; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap } }
                }
            }
        }
    }
    Column {
        anchors.centerIn: view; spacing: Theme.px(14); width: Math.min(view.width - 40, Theme.px(340))
        visible: opacity > 0; opacity: g.reading ? 1 : 0; Behavior on opacity { NumberAnimation { duration: Motion.normal } }
        T { anchors.horizontalCenter: parent.horizontalCenter; size: 17; w: 600; horizontalAlignment: Text.AlignHCenter; width: parent.width; wrapMode: Text.Wrap
            text: ({ apps: "Reading the list of apps", details: "Reading each app", roles: "Reading the default apps", measure: "Reading battery and storage", present: "Reading what is off already", names: "Reading names and icons" })[Store.phase] || "Reading the " + Store.kind }
        Track { width: parent.width; wait: true }
        T { anchors.horizontalCenter: parent.horizontalCenter; visible: Store.phase === "names" && Store.phaseCount > 0; text: Store.phaseCount + " apps"; size: 13; tone: Theme.tx2 }
    }
    T { anchors.centerIn: view; visible: !g.reading && rows.count === 0 && Store.apps.length > 0; text: Store.query !== "" ? "No app has this name" : "Nothing is selected"; tone: Theme.tx2 }
    Column {
        anchors.centerIn: view; visible: !g.reading && Store.apps.length === 0; width: Math.min(view.width - 30, Theme.px(400)); spacing: Theme.px(14)
        P { width: parent.width; horizontalAlignment: Text.AlignHCenter; lines: ["Molt reads the apps of the " + Store.kind + " and suggests changes.", "Nothing changes until you press *Apply*."] }
        Btn { anchors.horizontalCenter: parent.horizontalCenter; text: "Read the " + Store.kind; kind: "main"; big: true; onClicked: Store.readApps() }
    }
}
