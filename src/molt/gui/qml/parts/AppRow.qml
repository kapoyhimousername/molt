import QtQuick

// One app of the list: icon, name, what it does, its state, and the switch. The details open below.
Item {
    id: r
    property var a: ({ package: "", name: "", options: [], needs: "", careful: "", state: "on", group: "", action: "" })
    property bool first: false
    property bool last: false
    property bool open: false
    signal toggleOpen()
    readonly property string action: { Store.rev; return Store.sel[a.package] || "" }
    readonly property bool on: action !== ""
    readonly property bool done: a.group === "done"
    readonly property bool can: a.options.length > 0 && !a.needs
    readonly property bool roomy: width >= Theme.px(720)
    readonly property bool tight: width < Theme.px(340)     // a long word of a name needs each pixel in the smallest window
    readonly property color tone: Theme.tone(Store.tones[action || a.action] || "blue")
    readonly property int wait: Store.waitOf(a.package)
    implicitHeight: main.height + fold.height
    Rectangle {
        anchors.fill: parent
        color: Theme.pane
        topLeftRadius: r.first ? 16 : 0; topRightRadius: r.first ? 16 : 0; bottomLeftRadius: r.last ? 16 : 0; bottomRightRadius: r.last ? 16 : 0
        Rectangle { anchors.fill: parent; topLeftRadius: parent.topLeftRadius; topRightRadius: parent.topRightRadius; bottomLeftRadius: parent.bottomLeftRadius; bottomRightRadius: parent.bottomRightRadius
            color: r.tone; opacity: r.on ? 0.10 : 0; Behavior on opacity { SequentialAnimation { PauseAnimation { duration: r.wait } NumberAnimation { duration: Motion.normal } } } }
        Rectangle { visible: !r.first; x: Theme.px(58); width: parent.width - x - Theme.px(14); height: 1; color: Theme.line }
    }
    Connections { target: Store; function onMoved(p) { if (p === r.a.package) { icon.nudge(); if (Motion.on) sway.restart() } } }
    SequentialAnimation { id: sway; PauseAnimation { duration: r.wait } NumberAnimation { target: main; property: "x"; to: 5; duration: 90; easing.type: Easing.OutQuad } SpringAnimation { target: main; property: "x"; to: 0; spring: 6; damping: 0.28; epsilon: 0.05 } }
    Item {
        id: main
        width: parent.width; height: Math.max(Theme.px(r.roomy ? 46 : 54), words.implicitHeight + Theme.px(12))
        Press { anchors { fill: parent; margins: 2 } radius: 14; give: 0.995; label: "Details of " + r.a.name; over: Qt.alpha(Theme.tx, 0.045); activeFocusOnTab: false; onClicked: r.toggleOpen(); glass.spot: 0.06 }
        AppIcon { id: icon; x: Theme.px(r.tight ? 8 : 12); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(34); height: width; size: width; file: r.a.icon || ""; glyph: Icons.groups[r.a.group] || "box"; pkg: r.a.package; peeled: r.on || r.done && r.a.state !== "Not installed"; gray: r.on || r.done; wait: r.wait }
        Grid {
            id: words
            x: Theme.px(r.tight ? 50 : 58); anchors.verticalCenter: parent.verticalCenter
            width: parent.width - x - tail.width - Theme.px(r.tight ? 14 : 22)
            columns: r.roomy ? 2 : 1; columnSpacing: Theme.px(14); verticalItemAlignment: Grid.AlignVCenter
            T { id: nm; width: r.roomy ? Theme.px(200) : parent.width; text: r.a.name; w: 600; wrapMode: Text.Wrap }
            T { width: r.roomy ? parent.width - nm.width - parent.columnSpacing : parent.width; text: r.a.twin ? r.a.package : r.a.does || ""; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap; visible: text !== "" }
        }
        Row {
            id: tail
            anchors { right: parent.right; rightMargin: Theme.px(r.tight ? 8 : 14); verticalCenter: parent.verticalCenter }
            spacing: Theme.px(8)
            T { visible: text !== "" && r.width > Theme.px(430); anchors.verticalCenter: parent.verticalCenter; size: 13; w: 550; tone: r.on ? r.tone : Theme.tx3
                text: r.done ? r.a.state + (r.a.by ? ", by Molt" : "") : r.on ? Store.wills[r.action] : r.a.needs ? "Locked" : r.a.state === "limited" ? "Limited" : "" }
            Glyph { visible: (r.a.careful || "") !== "" && !r.done; anchors.verticalCenter: parent.verticalCenter; name: "warn"; size: Theme.px(17); color: Theme.orange }
            Glyph { visible: (r.a.needs || "") !== ""; anchors.verticalCenter: parent.verticalCenter; name: "lock"; size: Theme.px(16); color: Theme.tx3 }
            Press { visible: r.width > Theme.px(320); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(28); height: Theme.px(32); radius: 9; label: (r.open ? "Close" : "Open") + " the details of " + r.a.name; onClicked: r.toggleOpen()
                Glyph { anchors.centerIn: parent; name: "down"; size: Theme.px(16); width: size; height: size; color: Theme.tx2; stroke: 2.4; rotation: r.open ? 180 : 0; Behavior on rotation { enabled: Motion.on; SpringAnimation { spring: 5; damping: 0.36; epsilon: 0.3 } } } }
            Sw { visible: !r.done && r.a.options.length > 0; anchors.verticalCenter: parent.verticalCenter; on: r.on; enabled: r.can; tone: r.tone; wait: r.wait; label: Store.verbs[r.a.action] + " " + r.a.name; tip: r.can ? Store.how(r.action || r.a.action) : r.a.needs || ""; onToggled: Store.choose(r.a.package, r.on ? "" : r.a.action) }
            Btn { visible: r.done && !!r.a.by; tiny: true; kind: "quiet"; tone: Theme.green; text: "Undo"; busy: !!Store.undoing[r.a.package]; onClicked: Store.undo([r.a.package]) }
        }
    }
    Fold {
        id: fold
        y: main.height; width: parent.width; open: r.open
        content: Column {
            leftPadding: Theme.px(58); rightPadding: Theme.px(18); topPadding: Theme.px(2); bottomPadding: Theme.px(16); spacing: Theme.px(10)
            readonly property real room: width - leftPadding - rightPadding
            readonly property string act: r.action || r.a.action
            P { visible: (r.a.careful || "") !== ""; width: parent.room; tone: Theme.orange; strong: Theme.orange; lines: [r.a.careful || ""] }
            P { visible: (r.a.needs || "") !== ""; width: parent.room; tone: Theme.tx; lines: [r.a.needs || ""] }
            Btn { visible: r.a.group === "K"; tiny: true; icon: "keys"; text: "Replace the keyboard"; onClicked: { Store.sheet = "keyboard"; Store.loadBoards() } }
            Flow { visible: r.can && r.a.options.length > 1 && !segs.visible; width: parent.room; spacing: Theme.px(6)       // too narrow for the words beside each other
                Repeater { model: r.a.options; Btn { required property string modelData; readonly property bool on: parent.parent.act === modelData; tiny: true; text: Store.verbs[modelData]; fill: on ? Qt.alpha(Theme.blue, 0.24) : Theme.up; tone: on ? Theme.blue : Theme.tx; onClicked: Store.choose(r.a.package, modelData) } } }
            Seg { id: segs; visible: r.can && r.a.options.length > 1 && parent.room >= Theme.px(66) * r.a.options.length; width: Math.min(parent.room, Theme.px(96) * r.a.options.length); options: r.a.options.map(o => Store.verbs[o]); index: r.a.options.indexOf(parent.act); label: "What to do with " + r.a.name; onPicked: i => Store.choose(r.a.package, r.a.options[i]) }
            Facts {
                width: parent.room
                list: [["Now", r.done ? r.a.state + (r.a.by ? ", changed by Molt" : ", changed outside Molt") : r.a.state === "limited" ? "Limited" : "On"], ["What it does", r.a.does], ["You lose", r.a.lose], ["What changes", r.can ? Store.how(parent.act) : ""], ["On this ROM", r.a.refuse], ["Note", r.a.note], ["Evidence", r.a.evidence ? r.a.evidence.charAt(0).toUpperCase() + r.a.evidence.slice(1) : ""], ["Chinese name", r.a.local && r.a.local !== r.a.name ? r.a.local : ""], ["Package", r.a.package, "mono"]]
            }
            Flow { visible: !!r.a.free; width: parent.room; spacing: Theme.px(10)
                T { text: "Free replacement: " + (r.a.free || ""); size: 13.5; tone: Theme.tx2; width: Math.min(implicitWidth, parent.width); height: Math.max(Theme.px(32), implicitHeight); wrapMode: Text.Wrap }
                Btn { tiny: true; icon: "load"; text: Store.getting[r.a.free_id] || "Install"; busy: !!Store.getting[r.a.free_id]; onClicked: Store.getOfficial(r.a.free_id) } }
            P { visible: !!r.a.page; width: parent.room; lines: [r.a.page || ""] }
            Btn { visible: !!r.a.page; tiny: true; icon: "setup"; text: "Open the switch on the " + Store.kind; onClicked: Store.call("open_page", { package: r.a.package }, () => Store.say("Look at the screen of the " + Store.kind)) }
            Btn { visible: !!r.a.lift; tiny: true; icon: "lock"; text: "Allow this app"; onClicked: { Store.lifting = r.a; Store.sheet = "lift" } }
        }
    }
}
