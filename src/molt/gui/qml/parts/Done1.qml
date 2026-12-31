import QtQuick

// The result of a run.
Item {
    id: g
    readonly property var r: Store.result
    readonly property bool two: width > Theme.px(860) && height > 380
    Scroll {
        id: page
        width: g.two ? g.width * 0.56 : g.width; height: g.height; middle: true; most: Theme.px(560); pad: Theme.px(g.width < Theme.px(520) ? 16 : 34)
        Column {
            width: parent.width; spacing: Theme.px(18)
            Column { width: parent.width; spacing: Theme.px(6)
                T { width: parent.width; text: g.r.good === 1 ? "1 change made" : g.r.good + " changes made"; size: 38; w: 640; wrapMode: Text.Wrap; font.letterSpacing: -0.8 }
                P { width: parent.width; size: 16; lines: g.r.bad.length === 0 ? ["Molt read the " + Store.kind + " again after the restart.", "Every change is in place."] : ["Molt read the " + Store.kind + " again after the restart.", g.r.bad.length === 1 ? "One change is not in place." : g.r.bad.length + " changes are not in place."] } }
            Panel {
                visible: g.r.bad.length > 0; width: parent.width; pad: Theme.px(14)
                Repeater { model: g.r.bad.slice(0, 12)
                    Column { required property var modelData; width: parent.width; bottomPadding: Theme.px(8)
                        T { text: modelData.name; w: 600; width: parent.width; wrapMode: Text.Wrap }
                        P { width: parent.width; size: 13; lines: [modelData.notes[0] || "The " + Store.kind + " kept the old state."] } } }
            }
            Panel {
                visible: (g.r.other || []).length > 0; width: parent.width; pad: Theme.px(14)
                T { text: "Done in another way"; w: 600; bottomPadding: 6; width: parent.width }
                Repeater { model: (g.r.other || []).slice(0, 12)
                    Column { required property var modelData; width: parent.width; bottomPadding: Theme.px(8)
                        T { text: modelData.name; w: 600; size: 13.5; width: parent.width; wrapMode: Text.Wrap }
                        P { width: parent.width; size: 13; lines: [modelData.text] } } }
                T { visible: (g.r.other || []).length > 12; text: (g.r.other || []).length - 12 + " more are in the report"; size: 13; tone: Theme.tx2 }
            }
            Panel {
                width: parent.width; pad: Theme.px(16)
                T { text: "Turn Developer options off"; size: 18; w: 600; bottomPadding: 6; width: parent.width; wrapMode: Text.Wrap }
                P { width: parent.width; lines: ["Some banking apps do not open while they are on.", "On the " + Store.kind + ", open *Settings* and search for *Developer options* (开发者选项).", "Turn off the switch at the top of that page.", "Turn it on again before you use Molt the next time."] }
            }
            Flow { width: parent.width; spacing: Theme.px(10)
                Btn { big: true; kind: "main"; text: "Done"; objectName: "done"; onClicked: Store.go("device") }
                Btn { big: true; text: "Something broke"; onClicked: Store.go("undo") }
                Btn { big: true; kind: "quiet"; tone: Theme.blue; text: "Open the report"; onClicked: Store.backend.openPath(g.r.report) } }
            Column { width: parent.width; spacing: 3
                T { text: "Try these once on the " + Store.kind; w: 600 }
                Repeater { model: g.r.checks; Item { id: ck; required property string modelData; property bool ok: false; width: parent.width; height: Math.max(Theme.px(30), ct.implicitHeight + 8)
                    Press { anchors.fill: parent; radius: 10; label: ck.modelData; give: 0.99; onClicked: ck.ok = !ck.ok
                        Rectangle { id: bx; x: Theme.px(6); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(20); height: width; radius: 6; color: ck.ok ? Theme.green : Theme.well; border.width: ck.ok ? 0 : 1; border.color: Theme.tx3; Behavior on color { ColorAnimation { duration: Motion.quick } } Glyph { anchors.centerIn: parent; name: "check"; size: Theme.px(16); width: size; height: size; stroke: 3; color: Theme.bg; scale: ck.ok ? 1 : 0; Behavior on scale { enabled: Motion.on; SpringAnimation { spring: 7; damping: 0.3; epsilon: 0.01 } } } }
                        T { id: ct; x: Theme.px(36); width: parent.width - x - 6; anchors.verticalCenter: parent.verticalCenter; text: ck.modelData; wrapMode: Text.Wrap; tone: ck.ok ? Theme.tx3 : Theme.tx2 } } } } }
        }
    }
    DevicePic { visible: g.two; anchors { left: page.right; right: parent.right; top: parent.top; bottom: parent.bottom; margins: Theme.px(40) } file: g.two ? Store.pictureOf(Store.shown) : "" }
}
