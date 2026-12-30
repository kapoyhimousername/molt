import QtQuick

// One setting: a switch or a choice, with its details below.
Item {
    id: r
    required property var modelData
    required property int index
    readonly property var t: modelData
    property bool open: false
    signal toggleOpen()
    readonly property var labels: t.kind === "choice" ? t.values.map(v => v.label) : []
    readonly property string now: t.now ? t.now.value : ""
    readonly property bool dead: t.needs === "app" || now === "unreadable"
    readonly property bool busy: !!Store.busy.tweak
    property var asked: null                // a change that waits for "Change anyway"
    implicitHeight: main.height + fold.height
    height: implicitHeight
    function change(v) { if (t.danger) { asked = v; if (!open) toggleOpen() } else Store.setTweak(t.id, v) }
    Rectangle { visible: r.index > 0; x: Theme.px(16); width: parent.width - 2 * x; height: 1; color: Theme.line; z: 1 }
    Item {
        id: main
        width: parent.width; height: Math.max(Theme.px(54), words.implicitHeight + Theme.px(16)) + (below ? pick.height + 8 : 0)
        readonly property bool below: r.t.kind === "choice" && r.width < Theme.px(390)
        Press { anchors.fill: parent; anchors.margins: 2; radius: 14; give: 0.995; over: Qt.alpha(Theme.tx, 0.045); label: "Details of " + r.t.name; activeFocusOnTab: false; onClicked: r.toggleOpen(); glass.spot: 0.06 }
        Column {
            id: words
            x: Theme.px(16); width: parent.width - x - (main.below ? 0 : tail.width) - Theme.px(26); y: main.below ? Theme.px(8) : (parent.height - implicitHeight) / 2
            T { width: parent.width; text: r.t.name; w: 600; wrapMode: Text.Wrap }
            T { width: parent.width; text: r.dead ? (r.t.needs === "app" ? "In Molt for Android" : "This ROM does not show the value") : r.t.text; size: 13; tone: Theme.tx2; elide: Text.ElideRight; maximumLineCount: 2; wrapMode: Text.Wrap }
        }
        Row {
            id: tail
            anchors { right: parent.right; rightMargin: Theme.px(14) } spacing: Theme.px(8); height: main.below ? pick.height : parent.height; y: main.below ? parent.height - height - 8 : 0
            Press { visible: !!r.t.mine; width: Theme.px(30); height: width; radius: 9; anchors.verticalCenter: parent.verticalCenter; label: "Undo " + r.t.name; tip: "Back to the value before Molt"; onClicked: Store.undoTweak(r.t.id); Glyph { anchors.centerIn: parent; name: "undo"; size: Theme.px(17); color: Theme.green } }
            Sw { visible: r.t.kind === "switch" && !r.dead; anchors.verticalCenter: parent.verticalCenter; on: r.now === "on"; tone: Theme.blue; label: r.t.name; onToggled: r.change(on ? "off" : "on") }
            Pick { id: pick; visible: r.t.kind === "choice" && !r.dead; anchors.verticalCenter: parent.verticalCenter; options: r.labels; index: r.labels.indexOf(r.now); none: r.now === "missing" ? "The ROM decides" : "Own value"; label: r.t.name; onPicked: i => r.change(r.labels[i]) }
        }
    }
    Fold {
        id: fold
        y: main.height; width: parent.width; open: r.open
        content: Column {
            leftPadding: Theme.px(16); rightPadding: Theme.px(16); bottomPadding: Theme.px(14); spacing: Theme.px(8)
            readonly property real room: width - Theme.px(32)
            P { visible: r.t.danger !== ""; width: parent.room; tone: Theme.orange; strong: Theme.orange; lines: [r.t.danger] }
            Row { visible: r.asked !== null; spacing: 8; Btn { tiny: true; kind: "main"; text: "Change anyway"; onClicked: { Store.setTweak(r.t.id, r.asked); r.asked = null } } Btn { tiny: true; text: "Keep it"; onClicked: r.asked = null } }
            Facts { width: parent.room; list: [["Effect", r.t.text], ["Note", r.t.note], ["Restart", r.t.restart ? "The change shows after a restart" : ""], ["Evidence", { documented: "In the documents of Android", reported: "Reported by users", unverified: "Not tested yet" }[r.t.confidence]], ["Key", r.t.how.map(h => h.key ? h.namespace + " " + h.key : h.read).join("\n"), "mono"]] }
        }
    }
}
