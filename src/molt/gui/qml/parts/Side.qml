import QtQuick
import QtQuick.Effects

// The side of the pages Apps, Review, Repair and Undo: the screen of the device, and the main button at one fixed place.
// In a narrow or low window it is a bar at the bottom.
Item {
    id: s
    objectName: wide ? "" : "floating"
    property bool wide: true
    readonly property real bottomHeight: bottom.implicitHeight + Theme.px(28)
    readonly property bool tablet: Store.kind === "tablet"
    readonly property bool going: Store.run === "going"
    readonly property string what: Store.page
    readonly property real share: Store.total ? (Store.at + (Store.phase === "check" ? 0.5 : 0)) / (Store.total + 1) : 0
    readonly property string step: Store.phase === "restart" ? "Restarting the " + Store.kind : Store.phase === "replug" ? "Unplug the cable and plug it in again" : Store.phase === "reconnect" ? "Waiting for the " + Store.kind + ". Unlock it" : Store.phase === "unlock" ? "Unlock the " + Store.kind + " now" : Store.phase === "check" || Store.phase === "measure" ? "Checking the result" : Store.at >= Store.total ? "Preparing the restart" : "Change " + Math.min(Store.at + 1, Store.total) + " of " + Store.total
    // In a narrow window the bar floats, and the page scrolls under it.
    property Item page: null
    GlassPane { id: floor; visible: !s.wide; anchors { fill: parent; leftMargin: Theme.px(10); rightMargin: Theme.px(10); bottomMargin: Theme.px(8) } radius: Theme.px(24); source: s.wide ? null : s.page; origin: Qt.point(s.x + x, s.y + y); cover: 0.74 }

    // ---- wide: the screen and the button below it
    Item {
        visible: s.wide
        anchors { fill: parent; leftMargin: Theme.px(6); rightMargin: Theme.px(24); topMargin: Theme.px(16); bottomMargin: Theme.px(18) }
        Item {
            id: place
            anchors { left: parent.left; right: parent.right; top: parent.top; bottom: act.top; bottomMargin: Theme.px(16) }
            visible: height > 150
            Item {
                id: scr
                readonly property real ratio: s.tablet ? 7 / 5 : 9 / 18.4
                height: Math.min(place.height, Theme.px(470), place.width / ratio); width: height * ratio
                anchors.centerIn: parent
                readonly property real r: s.tablet ? 20 : Math.min(32, height * 0.075)
                RectangularShadow { anchors.fill: parent; radius: scr.r; blur: 40; offset.y: 18; spread: -6; color: Theme.drop }
                Rectangle { anchors.fill: parent; radius: scr.r; color: "#07080A"; border.width: 1.5; border.color: Theme.mix(Theme.dev, "#7A828A", 0.45) }
                Rectangle {
                    id: wall
                    anchors.fill: parent; anchors.margins: 7; radius: Math.max(0, scr.r - 7); clip: true
                    gradient: Gradient { GradientStop { position: 0; color: Theme.mix(Theme.dev, "#FFFFFF", 0.80) } GradientStop { position: 0.45; color: Theme.mix(Theme.dev, "#28313C", 0.62) } GradientStop { position: 1; color: Theme.mix(Theme.dev, "#0B0E14", 0.50) } }
                    readonly property int cols: s.tablet ? 6 : 4
                    readonly property real cell: width / (cols + 0.35)
                    readonly property int rows: Math.max(1, Math.floor((height - 18) / (cell * 1.04)))
                    Grid {
                        id: grid
                        anchors.centerIn: parent; columns: wall.cols
                        Repeater {
                            model: cells.slice(0, wall.cols * wall.rows)
                            property var cells: s.cells
                            Item {
                                id: c
                                required property var modelData
                                required property int index
                                width: wall.cell; height: wall.cell * 1.04
                                readonly property bool more: index === wall.cols * wall.rows - 1 && s.cells.length > wall.cols * wall.rows
                                readonly property bool off: modelData.off === undefined ? (Store.rev, !!Store.sel[modelData.package]) : modelData.off
                                Rectangle { visible: c.more; anchors.centerIn: parent; width: wall.cell * 0.74; height: width; radius: width * 0.27; color: "#55000000"; T { anchors.centerIn: parent; text: "+" + (s.cells.length - wall.cols * wall.rows + 1); size: 13; w: 600; tone: "white" } }
                                Press {
                                    visible: !c.more
                                    anchors.centerIn: parent; width: wall.cell * 0.74; height: width; radius: width * 0.27; label: c.modelData.name; tip: c.modelData.name; over: "#14FFFFFF"; activeFocusOnTab: false
                                    onClicked: Store.showRow(c.modelData.package)
                                    AppIcon { id: ico; anchors.fill: parent; size: parent.width; file: c.modelData.icon || ""; glyph: Icons.groups[c.modelData.group] || "box"; pkg: c.modelData.package; peeled: c.off; gray: c.off; wait: Store.waitOf(c.modelData.package) }
                                }
                                Connections { target: Store; function onMoved(p) { if (p === c.modelData.package) ico.nudge() } }
                            }
                        }
                    }
                }
                Glass { radius: scr.r; idle: 0.5; reach: 80; spot: 0.09 }
            }
        }
        Loader { id: act; anchors { left: parent.left; right: parent.right; bottom: parent.bottom } sourceComponent: tall; active: s.wide }
    }
    Loader { id: bottom; visible: !s.wide; active: !s.wide; anchors { left: parent.left; right: parent.right; margins: Theme.px(26); rightMargin: Theme.px(18); verticalCenter: parent.verticalCenter; verticalCenterOffset: -Theme.px(4) } sourceComponent: flat }

    property var cells: []
    function lay() {
        if (what === "undo") { var u = []; Store.history.forEach(r => r.items.forEach(i => u.push({ package: i.package, name: i.name, icon: i.icon, group: "R", off: !Store.undoing[i.package] }))); cells = u; return }
        if (what === "repair") { cells = (Store.drift ? Store.drift.items : []).map(i => ({ package: i.package, name: i.name, icon: (Store.byPkg[i.package] || {}).icon, group: "R", off: false })); return }
        if (what === "review" && Store.review) { cells = Object.keys(Store.sel).map(p => Store.byPkg[p]).filter(x => x); return }
        var a = Store.apps.filter(x => x.options.length), one = a.filter(x => x.level > 0 && x.level <= 2), two = a.filter(x => !(x.level > 0 && x.level <= 2))
        cells = one.concat(two)
    }
    onWhatChanged: if (["apps", "undo", "repair", "review"].indexOf(what) >= 0) lay()
    Connections { target: Store; function onListed() { s.lay() } function onHistoryChanged() { s.lay() } function onDriftChanged() { s.lay() } function onReviewChanged() { s.lay() } }

    readonly property string mainText: what === "apps" ? "Review" : what === "review" ? (Store.run === "stopped" ? "Check and finish" : "Apply") : what === "repair" ? "Repair" : ""
    readonly property bool mainOn: what === "apps" ? Store.chosen > 0 && !Store.busy.check : what === "review" ? !!Store.review && Store.review.total > 0 : what === "repair" ? !!Store.drift && Store.drift.items.length > 0 : false
    readonly property bool mainShown: mainText !== "" && !going && (what !== "repair" || mainOn)
    function press() { if (what === "apps") Store.makeReview(); else if (what === "review") { if (Store.run === "stopped") Store.finish(); else Store.apply() } else if (what === "repair") Store.repair() }
    readonly property var help: what === "review" ? (Store.run === "stopped" ? ["The run stopped before its end.", "Every change that was made has an undo line."] : ["The " + Store.kind + " restarts once at the end.", "Unlock it when it is back.", "You can bring each app back on the page *Undo*."])
                              : what === "repair" && mainOn ? ["An update can undo your changes.", "Repair makes them again."] : what === "undo" ? ["Undo brings an app back as it was.", "Data of an uninstalled app is gone."] : []

    Component {
        id: tall
        Column {
            spacing: Theme.px(14)
            Row {
                visible: s.what === "apps"
                spacing: Theme.px(10); height: Theme.px(46)
                Roll { value: Store.chosen; anchors.verticalCenter: parent.verticalCenter }
                T { text: Store.chosen === 1 ? "change" : "changes"; size: 17; w: 600; anchors.verticalCenter: parent.verticalCenter }
            }
            Column {
                visible: s.what === "apps" && s.height > 460
                width: parent.width; spacing: Theme.px(8)
                Repeater {
                    model: [["Limit", ["bg_restrict", "restrict_overlay"], "blue"], ["Turn off", ["disable", "suspend"], "blue"], ["Silence", ["mute"], "green"], ["Uninstall", ["uninstall"], "orange"]]
                    Item {
                        id: m
                        required property var modelData
                        readonly property int n: { Store.rev; return Store.count(modelData[1]) }
                        width: parent.width; height: Theme.px(28)
                        T { text: m.modelData[0]; size: 13; w: 550; width: Theme.px(64); anchors.verticalCenter: parent.verticalCenter }
                        Track { x: Theme.px(74); width: parent.width - x - Theme.px(32); value: m.n / Math.max(12, Store.chosen); tone: Theme.tone(m.modelData[2]) }
                        T { text: m.n; w: 650; tone: Theme.tone(m.modelData[2]); anchors { right: parent.right; verticalCenter: parent.verticalCenter } }
                    }
                }
            }
            P { visible: s.help.length > 0 && !s.going; width: parent.width; lines: s.help }
            Progress1 { visible: s.going; width: parent.width }
            Btn { visible: s.mainShown; width: parent.width; big: true; kind: "main"; text: s.mainText; enabled: s.mainOn; objectName: "main"; onClicked: s.press() }
        }
    }
    Component {
        id: flat
        Item {
            implicitHeight: Math.max(s.mainShown ? Theme.px(48) : 0, words.visible ? words.implicitHeight : 0, s.going ? Theme.px(54) : 0, Theme.px(44))
            Row {
                visible: s.what === "apps"
                spacing: Theme.px(8); anchors.verticalCenter: parent.verticalCenter
                Roll { value: Store.chosen; size: 32; anchors.verticalCenter: parent.verticalCenter }
                T { text: Store.chosen === 1 ? "change" : "changes"; size: 15; w: 600; anchors.verticalCenter: parent.verticalCenter }
            }
            P { id: words; visible: s.help.length > 0 && !s.going; lines: s.help; size: 13; anchors.verticalCenter: parent.verticalCenter; width: parent.width - (go.visible ? go.width + 16 : 0) }
            Progress1 { visible: s.going; width: parent.width; anchors.verticalCenter: parent.verticalCenter }
            Btn { id: go; visible: s.mainShown; anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: Math.min(Theme.px(180), parent.width * 0.5); big: true; kind: "main"; text: s.mainText; enabled: s.mainOn; objectName: "main"; onClicked: s.press() }
        }
    }
    component Progress1: Column {
        spacing: Theme.px(8)
        Item { width: parent.width; height: Math.max(Theme.px(20), doing.implicitHeight)
            T { id: doing; text: s.step; w: 600; width: parent.width - pct.width - 8; wrapMode: Text.Wrap; tone: Store.phase === "unlock" || Store.phase === "replug" ? Theme.orange : Theme.tx }
            T { id: pct; anchors.right: parent.right; text: Math.round(100 * Math.min(1, s.share)) + "%"; w: 600 } }
        Track { width: parent.width; value: s.share; tone: Store.phase === "unlock" ? Theme.orange : Theme.blue; wait: Store.phase === "restart" }
    }
}
