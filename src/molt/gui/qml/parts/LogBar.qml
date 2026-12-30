import QtQuick
import QtQuick.Controls.Basic

// Every ADB command and its answer, and the log of the device. The pages above make room for it.
Rectangle {
    id: l
    property real room: 800
    readonly property bool open: Store.logOpen
    property real wanted: Theme.px(212)
    readonly property real body: Math.max(72, Math.min(wanted, room * 0.55, room - Theme.px(34) - 256))
    property var adb: []
    property var cat: []
    readonly property int keep: 3000
    property string filter: ""
    property bool bad: false
    property int pick: -1
    property string last: ""
    height: Theme.px(34) + (open ? body : 0) * t
    property real t: open ? 1 : 0
    Behavior on t { enabled: Motion.on; NumberAnimation { duration: 340; easing.type: Easing.Bezier; easing.bezierCurve: Motion.out } }
    color: Theme.well
    clip: true
    ListModel { id: lines }
    function fits(x) { return (!bad || /^\S+ \S+ +\d+ +\d+ [WEF] /.test(x)) && (filter === "" || x.toLowerCase().indexOf(filter.toLowerCase()) >= 0) }
    function rebuild() { lines.clear(); pick = -1; (Store.logSource === "adb" ? adb : cat).forEach(x => { if (fits(x)) lines.append({ line: x }) }); view.end() }
    Connections {
        target: Store
        function onLogged(source, text) {
            var fresh = text.split("\n"), all = source === "adb" ? l.adb : l.cat
            for (var i = 0; i < fresh.length; i++) all.push(fresh[i])
            if (all.length > l.keep + 500) all.splice(0, all.length - l.keep)
            if (source === "adb") l.last = fresh[fresh.length - 1]
            if (!l.open || (source === "adb") !== (Store.logSource === "adb")) return
            var stick = view.atYEnd || !view.moving && view.pinned
            fresh.forEach(x => { if (l.fits(x)) lines.append({ line: x }) })
            if (lines.count > l.keep + 500) { lines.remove(0, lines.count - l.keep); l.pick = -1 }
            if (stick) view.end()
        }
        function onLogOpenChanged() { if (Store.logOpen) l.rebuild(); else if (Store.logSource === "logcat") l.source("adb") }
    }
    function source(x) { if (x === "logcat" && !Store.live) { Store.say("Connect the device first"); return } Store.logSource = x; Store.call("logcat", { on: x === "logcat" }); rebuild() }
    MouseArea { width: parent.width; height: 5; z: 3; enabled: l.open; cursorShape: Qt.SizeVerCursor; property real y0; property real h0
        onPressed: e => { y0 = mapToItem(null, 0, e.y).y; h0 = l.body } onPositionChanged: e => { if (pressed) l.wanted = Math.max(72, h0 + y0 - mapToItem(null, 0, e.y).y) } }
    Item {
        id: head
        width: parent.width; height: Theme.px(34)
        readonly property bool roomy: width > Theme.px(860)
        Btn1 { id: toggle; x: 6; text: "Log"; tip: "Ctrl+L"; w1: 600; anchors.verticalCenter: parent.verticalCenter; pad: 26; onClicked: Store.logOpen = !Store.logOpen; objectName: "log"
            Glyph { x: Theme.px(8); anchors.verticalCenter: parent.verticalCenter; name: "up"; size: Theme.px(14); color: Theme.tx2; stroke: 2.6; rotation: l.t * 180 } }
        T { visible: !l.open; anchors { left: toggle.right; right: parent.right; leftMargin: 8; rightMargin: 12; verticalCenter: parent.verticalCenter } text: l.last; mono: true; size: 12; tone: Theme.tx2; elide: Text.ElideRight }
        Flickable {
            visible: l.open
            anchors { left: toggle.right; right: parent.right; leftMargin: 6; rightMargin: 8 } height: parent.height
            contentWidth: Math.max(width, tools.implicitWidth); clip: true; interactive: contentWidth > width; boundsBehavior: Flickable.StopAtBounds
            Item {
                width: Math.max(parent.parent.width, tools.implicitWidth); height: parent.height
                Row {
                    id: tools
                    spacing: 6; height: parent.height
                    Seg { width: Theme.px(150); low: true; options: ["adb", "logcat"]; index: Store.logSource === "adb" ? 0 : 1; anchors.verticalCenter: parent.verticalCenter; label: "Source"; onPicked: i => l.source(i ? "logcat" : "adb") }
                    Field { width: Theme.px(170); height: Theme.px(26); radius: 8; size: 13; hint: "Filter"; fill: Theme.bg; anchors.verticalCenter: parent.verticalCenter; onEdited: x => { l.filter = x; l.rebuild() } }
                    Btn1 { text: "Warnings and errors"; anchors.verticalCenter: parent.verticalCenter; fill: l.bad ? Qt.alpha(Theme.orange, 0.2) : "transparent"; tone1: l.bad ? Theme.orange : Theme.tx2; onClicked: { l.bad = !l.bad; l.rebuild() } }
                    Btn1 { text: l.pick >= 0 ? "Copy line" : "Copy"; anchors.verticalCenter: parent.verticalCenter; onClicked: { var a = []; if (l.pick >= 0) a = [lines.get(l.pick).line]; else for (var i = 0; i < lines.count; i++) a.push(lines.get(i).line); Store.copy(a.join("\n"), l.pick >= 0 ? "Line copied" : "Log copied") } }
                    Btn1 { text: "Clear"; anchors.verticalCenter: parent.verticalCenter; onClicked: { if (Store.logSource === "adb") l.adb = []; else l.cat = []; l.rebuild() } }
                    Btn1 { text: "Open file"; anchors.verticalCenter: parent.verticalCenter; onClicked: Store.backend.openPath("logs") }
                    Btn1 { visible: l.pick >= 0; text: "Search the web for this line"; tone1: Theme.blue; anchors.verticalCenter: parent.verticalCenter; onClicked: { var x = lines.get(l.pick).line.replace(/^\S+ \S+ +\d+ +\d+ [A-Z] /, ""); Store.backend.openUrl("https://www.google.com/search?q=" + encodeURIComponent("android " + x.slice(0, 220))) } }
                }
            }
        }
    }
    ListView {
        id: view
        anchors { left: parent.left; right: parent.right; top: head.bottom; bottom: parent.bottom; bottomMargin: 6 }
        visible: l.t > 0
        model: lines; clip: true; reuseItems: true; boundsBehavior: Flickable.StopAtBounds; cacheBuffer: 400
        property bool pinned: true
        onMovementEnded: pinned = atYEnd
        function end() { pinned = true; positionViewAtEnd(); Qt.callLater(positionViewAtEnd) }
        ScrollBar.vertical: Bar1 {}
        delegate: Rectangle {
            id: row
            required property int index
            required property string line
            readonly property var m: /^(\S+ \S+) +\d+ +\d+ ([A-Z]) (.*)$/.exec(line)
            readonly property string lv: m ? m[2] : "I"
            width: view.width; height: txt.implicitHeight + 1
            color: l.pick === index ? Qt.alpha(Theme.blue, 0.22) : over.hovered ? Qt.alpha(Theme.tx, 0.06) : "transparent"
            T { id: txt; x: Theme.px(14); width: parent.width - 2 * x; text: row.line; mono: true; size: 12; wrapMode: Text.WrapAnywhere
                tone: row.lv === "E" || row.lv === "F" ? Theme.red : row.lv === "W" ? Theme.orange : row.m && row.m[3].indexOf("adb     : adb ") < 0 && Store.logSource === "adb" ? Theme.tx : Theme.tx3 }
            HoverHandler { id: over }
            TapHandler { onTapped: l.pick = l.pick === row.index ? -1 : row.index }
        }
    }
    component Btn1: Press {
        property string text; property int w1: 500; property color tone1: Theme.tx2; property real pad: 10
        height: Theme.px(26); width: t1.implicitWidth + Theme.px(pad) + Theme.px(10); radius: 8; label: text; give: 0.94
        T { id: t1; x: Theme.px(parent.pad); anchors.verticalCenter: parent.verticalCenter; text: parent.text; size: 13; w: parent.w1; tone: parent.tone1 }
    }
}
