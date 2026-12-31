import QtQuick
import "../parts"

// The setup steps for the brand (data/setup.json). The other pages stay locked until the last one is done.
Item {
    id: g
    property var opened: ({})                // steps that the user opened or closed
    Connections { target: Store; function onCurrentChanged() { g.opened = ({}) } }
    // Above the steps while no device is known. Then it goes below them, because it would push the button of the open step out of a window of 1280 x 760.
    component Works: Panel {
        readonly property bool wanted: !Store.ready && Store.guide.works.length > 0
        width: parent.width; pad: Theme.px(16)
        T { text: "Devices that work"; w: 600; size: 15; bottomPadding: 6 }
        P { width: parent.width; lines: Store.guide.works }
    }
    readonly property bool two: width > Theme.px(980) && height > 440
    Scroll {
        id: page
        width: g.two ? Math.min(g.width * 0.68, Theme.px(760)) : g.width; height: g.height; pad: Theme.px(g.width < Theme.px(560) ? 14 : 30)
        Column {
            width: parent.width; spacing: Theme.px(14)
            Column { width: parent.width; spacing: 2
                T { width: parent.width; size: 27; w: 640; wrapMode: Text.Wrap; text: Store.ready ? Store.device.name + " is set up" : Store.device ? "Set up the " + Store.device.name : "Set up a device" }
                P { width: parent.width; lines: Store.ready ? ["Molt remembers this for each device."] : ["Each device needs this once.", "The other pages open after the last step."] } }
            Works { visible: wanted && !Store.device }
            Column {
                visible: !Store.device; width: parent.width; spacing: Theme.px(6)
                T { text: "Brand of the device"; w: 600 }
                Flow { width: parent.width; spacing: Theme.px(6)
                    Repeater { model: Store.guide.brands
                        Btn { required property var modelData; tiny: true; text: modelData[1]; readonly property bool on: Store.brand === modelData[0]; fill: on ? Qt.alpha(Theme.blue, 0.24) : Theme.up; tone: on ? Theme.blue : Theme.tx; onClicked: { Store.brand = modelData[0]; Store.backend.save("brand", modelData[0]); Store.loadGuide() } } } }
            }
            Panel {
                width: parent.width
                Repeater { model: Store.guide.steps
                    Item {
                        id: s
                        required property var modelData
                        required property int index
                        readonly property string state1: { Store.conn; Store.marked; Store.adb; Store.device; Store.limitsState; return Store.stepState(modelData.id) }
                        readonly property bool now: Store.current === modelData.id
                        readonly property bool ok: state1 === "done"
                        readonly property bool open: g.opened[modelData.id] !== undefined ? g.opened[modelData.id] : now
                        width: parent.width; height: line.height + fold.height
                        Rectangle { visible: s.index > 0; x: Theme.px(58); width: parent.width - x - 14; height: 1; color: Theme.line }
                        Press {
                            id: line
                            width: parent.width; height: Math.max(Theme.px(50), tt.implicitHeight + Theme.px(18)); radius: 14; give: 0.995; label: s.modelData.title; over: Qt.alpha(Theme.tx, 0.04)
                            onClicked: { var o = Object.assign({}, g.opened); o[s.modelData.id] = !s.open; g.opened = o }
                            Rectangle { id: num; x: Theme.px(14); anchors.verticalCenter: parent.verticalCenter; width: Theme.px(30); height: width; radius: width / 2; color: s.ok ? Qt.alpha(Theme.green, 0.24) : s.state1 === "bad" ? Qt.alpha(Theme.orange, 0.26) : s.now ? Theme.act : Theme.well; Behavior on color { ColorAnimation { duration: Motion.normal } }
                                scale: 1; onColorChanged: if (Motion.on && s.ok) pop.restart()
                                SequentialAnimation { id: pop; NumberAnimation { target: num; property: "scale"; to: 1.25; duration: 130; easing.type: Easing.OutQuad } SpringAnimation { target: num; property: "scale"; to: 1; spring: 6; damping: 0.25; epsilon: 0.004 } }
                                T { visible: !s.ok && s.state1 !== "bad"; anchors.centerIn: parent; text: s.index + 1; w: 650; tone: s.now ? "white" : Theme.tx2 }
                                Glyph { visible: s.ok || s.state1 === "bad"; anchors.centerIn: parent; name: s.ok ? "check" : "warn"; size: Theme.px(18); width: size; height: size; color: s.ok ? Theme.green : Theme.orange; stroke: 2.6 } }
                            T { id: tt; x: Theme.px(58); width: parent.width - x - side.width - Theme.px(24); anchors.verticalCenter: parent.verticalCenter; text: s.modelData.title; size: 15; w: 600; wrapMode: Text.Wrap }
                            T { id: side; anchors { right: parent.right; rightMargin: Theme.px(16); verticalCenter: parent.verticalCenter } size: 13; w: 600; tone: s.state1 === "bad" ? Theme.orange : Theme.green; text: line.width < Theme.px(300) ? "" : s.modelData.id === "adb" && s.ok ? "Version " + Store.adb : s.ok ? "Done" : s.state1 === "bad" ? "Refused" : "" }
                        }
                        Fold {
                            id: fold
                            y: line.height; width: parent.width; open: s.open
                            content: Column {
                                leftPadding: Theme.px(g.width < Theme.px(520) ? 18 : 58); rightPadding: Theme.px(16); bottomPadding: Theme.px(16); spacing: Theme.px(10)
                                readonly property real room: width - leftPadding - rightPadding
                                P { visible: s.state1 === "bad"; width: parent.room; tone: Theme.orange; strong: Theme.orange; lines: ["The last test shows that the device still refuses limits."] }
                                P { visible: s.modelData.id === "adb" && s.ok && Store.adbFrom !== ""; width: parent.room; tone: Theme.tx; lines: [Store.adbFrom] }
                                Repeater { model: s.modelData.lines
                                    Item { id: li; required property string modelData; required property int index; width: parent.room; height: Math.max(lp.implicitHeight, Theme.px(20))
                                        T { text: s.modelData.lines.length > 1 ? String.fromCharCode(97 + li.index) : ""; w: 650; tone: Theme.tx3; width: Theme.px(16); size: 13.5 }
                                        P { id: lp; x: s.modelData.lines.length > 1 ? Theme.px(22) : 0; width: parent.width - x; lines: [li.modelData] } } }
                                Wifi1 { visible: s.modelData.id === "wifi"; width: parent.room }
                                Row { width: parent.room; spacing: Theme.px(8); Glyph { name: "check"; size: Theme.px(16); width: size; height: size; color: Theme.green; stroke: 2.6; y: 2 } P { width: parent.width - Theme.px(24); size: 13; lines: [s.modelData.check] } }
                                Flow {
                                    width: parent.room; spacing: Theme.px(8)
                                    Btn { visible: s.modelData.action === "adb"; tiny: true; kind: "main"; text: Store.busy.adb_install ? "Loading" : s.ok ? "Install the newest version" : "Accept and install"; busy: !!Store.busy.adb_install; enabled: !busy; onClicked: Store.installAdb() }
                                    Btn { visible: s.modelData.action === "doctor"; tiny: true; kind: "main"; text: Store.busy.doctor ? "Checking" : s.ok ? "Check again" : "Check the device"; busy: !!Store.busy.doctor; enabled: !busy && Store.live; onClicked: Store.doctor() }
                                    Btn { visible: s.modelData.id === "limits" && Store.live; tiny: true; kind: "main"; text: Store.busy.doctor ? "Testing" : "Test it now"; busy: !!Store.busy.doctor; enabled: !busy; onClicked: Store.doctor() }
                                    Btn { visible: !s.ok && !s.modelData.action && s.modelData.id !== "allow" && !Store.live; tiny: true; kind: "main"; text: "Next step"; onClicked: Store.mark(s.modelData.id) }
                                    Btn { visible: s.modelData.id === "allow" && !s.ok; tiny: true; text: "Restart ADB"; busy: !!Store.busy.restart_adb; onClicked: Store.call("restart_adb", {}, d => { Store.connected(d); Store.say("ADB was restarted") }) }
                                    Btn { visible: !!s.modelData.link; tiny: true; kind: "quiet"; tone: Theme.blue; icon: "out"; text: s.modelData.link ? s.modelData.link.text : ""; onClicked: Store.backend.openUrl(s.modelData.link.url) }
                                }
                            }
                        }
                    }
                }
            }
            Works { visible: wanted && !!Store.device }
            Panel { width: parent.width; pad: Theme.px(16)
                T { text: "After you are done"; w: 600; size: 15; bottomPadding: 6 }
                P { width: parent.width; lines: Store.guide.after } }
        }
    }
    Image { visible: g.two; anchors { left: page.right; right: parent.right; verticalCenter: parent.verticalCenter; margins: Theme.px(20) } height: Math.min(parent.height * 0.6, 360); source: "../../../data/brand/phone-detailed.png"; fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.width: 800 }
}
