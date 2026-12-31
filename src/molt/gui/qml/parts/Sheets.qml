import QtQuick
import QtQuick.Effects
import QtQuick.Dialogs
import QtCore

// Sheets in the middle of the window. The window behind them is out of focus.
Item {
    id: s
    objectName: "sheets"
    visible: Store.sheet !== "" || hold.running
    Timer { id: hold; interval: Motion.on ? 260 : 0 }
    property string last: ""
    Connections { target: Store; function onSheetChanged() { if (Store.sheet !== "") s.last = Store.sheet; else hold.restart() } }
    MouseArea { anchors.fill: parent; hoverEnabled: true; enabled: Store.sheet !== ""; onClicked: if (Store.sheet !== "intro") Store.sheet = ""; onWheel: e => e.accepted = true }     // a press beside the introduction must not end it
    Item {
        id: card
        anchors.centerIn: parent
        width: Math.min(Theme.px(s.last === "about" ? 420 : s.last === "intro" ? 760 : 520), s.width - 24); height: Math.min(s.height - 24, box.implicitHeight + Theme.px(48))
        opacity: Store.sheet !== "" ? 1 : 0; scale: Store.sheet !== "" ? 1 : 0.94
        Behavior on opacity { NumberAnimation { duration: Motion.on ? 200 : 0 } }
        Behavior on scale { enabled: Motion.on; SpringAnimation { spring: 6; damping: 0.42; epsilon: 0.001 } }
        Behavior on height { enabled: Motion.on; NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
        RectangularShadow { anchors.fill: parent; radius: 26; blur: 60; offset.y: 20; color: Theme.drop }
        Rectangle { anchors.fill: parent; radius: 26; color: Qt.alpha(Theme.pane, Motion.rich ? 0.84 : 1) }
        MouseArea { anchors.fill: parent; onWheel: e => e.accepted = true }
        Glass { radius: 26; idle: 0.8; reach: 90; spot: 0.06 }
        Scroll {
            id: scroll
            anchors.fill: parent; anchors.margins: 2; pad: Theme.px(24)
            contentHeight: box.implicitHeight + Theme.px(44); 
            Loader { id: box; width: parent.width; y: Theme.px(6); sourceComponent: s.last === "intro" ? intro : s.last === "about" ? about : s.last === "wifi" ? wifi : s.last === "keyboard" ? keyboard : s.last === "managed" ? managed : s.last === "trust" ? trust : s.last === "test" ? test : s.last === "lift" ? lift : null }
        }
        Press { anchors { right: parent.right; top: parent.top; margins: Theme.px(12) } width: Theme.px(34); height: width; radius: 11; label: "Close"; onClicked: Store.sheet = ""; Glyph { anchors.centerIn: parent; name: "close"; size: Theme.px(18); color: Theme.tx2; stroke: 2.2 } }
    }

    Component { id: intro; Intro {} }
    Component {
        id: about
        Column {
            spacing: Theme.px(14)
            Row { spacing: Theme.px(16)
                Image { source: "../../../data/brand/phone-detailed.png"; width: Theme.px(84); height: width; mipmap: true; sourceSize.width: 260; fillMode: Image.PreserveAspectFit }
                Column { anchors.verticalCenter: parent.verticalCenter
                    T { text: "Molt " + Store.version.replace(/\.0\.dev\d+$|\.dev\d+$/, ""); size: 24; w: 640 }
                    T { text: "by Vince Retutal"; size: 15; tone: Theme.tx2 } } }
            Column { width: parent.width; spacing: Theme.px(10)
                Line1 { text: "Motion"; Seg { low: true; width: Theme.px(200); options: ["System", "All", "Less"]; index: ["system", "full", "reduced"].indexOf(Store.backend.motion); onPicked: i => Store.backend.setMotion(["system", "full", "reduced"][i]) } }
                Line1 { text: "Colors"; Seg { low: true; width: Theme.px(200); options: ["System", "Light", "Dark"]; index: ["auto", "light", "dark"].indexOf(Store.backend.look); onPicked: i => Store.backend.setLook(["auto", "light", "dark"][i]) } } }
            Column { width: parent.width; spacing: Theme.px(4)
                Item { width: parent.width; height: Math.max(Theme.px(30), h17t.implicitHeight); T { id: h17t; text: "Uninstall helper for Android 17"; anchors.verticalCenter: parent.verticalCenter; w: 500; width: parent.width - Theme.px(60); wrapMode: Text.Wrap }
                    Sw { id: h17; anchors { right: parent.right; verticalCenter: parent.verticalCenter } tone: Theme.orange; label: "Uninstall helper for Android 17"; onToggled: Store.call("option", { key: "android17_uninstall", value: !on }, d => on = d); Component.onCompleted: Store.call("option", { key: "android17_uninstall" }, d => on = d) } }
                P { width: parent.width; size: 12.5; lines: ["Android 17 does not let a PC uninstall system apps. With this switch Molt asks the package service of the device directly.", "It is tested on a OnePlus Pad Pro with ColorOS 17 and on Google's Android. Undo works the same way."] } }
            Column { width: parent.width; spacing: 2
                Item1 { icon: "device"; text: "Introduction"; onClicked: Store.intro(0) }
                Item1 { icon: "help"; text: "Manual"; onClicked: { Store.go("help") } }
                Item1 { icon: "load"; text: "Tools: export, saved state, adb"; onClicked: { Store.go("help"); Store.helpAt = ""; Store.helpPart = 1 } } }
            T { width: parent.width; text: "GPL-3.0-or-later"; size: 11.5; tone: Theme.tx3 }
        }
    }
    component Line1: Item { id: l1; property string text; default property alias inner: r1.data; readonly property bool stacked: width < Theme.px(290); width: parent.width; height: stacked ? l1t.implicitHeight + Theme.px(34) : Theme.px(30)      // the word above its choice when there is no room beside it
        T { id: l1t; text: l1.text; y: l1.stacked ? 0 : (l1.height - height) / 2; w: 500 } Row { id: r1; anchors { right: l1.stacked ? undefined : l1.right; bottom: l1.bottom } } }
    component Item1: Press { property string icon; property string text; width: parent.width; height: Math.max(Theme.px(40), i1t.implicitHeight + Theme.px(12)); radius: 12; label: text; opacity: enabled ? 1 : 0.45
        Glyph { x: Theme.px(8); anchors.verticalCenter: parent.verticalCenter; name: parent.icon; size: Theme.px(18); color: Theme.tx2 } T { id: i1t; x: Theme.px(38); width: parent.width - x - 6; anchors.verticalCenter: parent.verticalCenter; text: parent.text; wrapMode: Text.Wrap } }

    Component {
        id: wifi
        Column {
            spacing: Theme.px(12)
            readonly property var step: Store.guide.steps.find(x => x.id === "wifi") || ({ lines: [], title: "Use Wi-Fi" })
            T { text: "Use Wi-Fi"; size: 22; w: 640 }
            Repeater { model: parent.step.lines; Item { id: li; required property string modelData; required property int index; width: parent.width; height: lp.implicitHeight; T { text: li.index + 1; w: 650; tone: Theme.tx3; size: 13.5 } P { id: lp; x: Theme.px(22); width: parent.width - x; lines: [li.modelData] } } }
            Wifi1 { width: parent.width }
        }
    }
    Component {
        id: managed
        Column {
            id: mg
            spacing: Theme.px(12)
            readonly property var o: (Store.managed || [])[0] || ({ package: "", company: "", yours: false })
            T { width: parent.width - Theme.px(30); wrapMode: Text.Wrap; text: "An app manages this device"; size: 22; w: 640 }
            Facts { width: parent.width; list: [["App", mg.o.company || mg.o.package || "Not readable"], ["Package", mg.o.package, "mono"]] }
            P { width: parent.width; lines: mg.o.yours ? ["On a work or school device, stop here and ask the IT department.", "On your own device, open this app and remove its device owner or work mode there.", "Then press *Check again*."] : ["This device belongs to a company or school.", "Molt does not change it. Ask the IT department."] }
            P { visible: mg.o.yours; width: parent.width; lines: ["You installed this app yourself and want to keep it? Then confirm that the device is yours."] }
            Flow { width: parent.width; spacing: Theme.px(8)
                Btn { kind: "main"; text: "Check again"; busy: !!Store.busy.doctor; onClicked: Store.doctor() }
                Btn { visible: mg.o.yours; text: "This is my own device"; busy: !!Store.busy.owner; onClicked: Store.call("owner", { package: mg.o.package }, Store.checked) } }
        }
    }
    Component { id: keyboard; Boards {} }
    Component {
        id: lift
        Column {
            spacing: Theme.px(12)
            readonly property var a: Store.lifting || ({ name: "", why: "", needs: "", package: "" })
            T { width: parent.width - Theme.px(30); wrapMode: Text.Wrap; text: "Allow " + parent.a.name + "?"; size: 22; w: 640 }
            Facts { width: parent.width; list: [["Reason", (parent.a.why || parent.a.needs || "").replace("hard denylist", "Rule")], ["Package", parent.a.package, "mono"]] }
            P { width: parent.width; lines: ["This lock comes from a rule or from the name of the app. Nobody has checked this app on your device.", "Molt offers only *Limit* and *Turn off* for it, and both can be undone.", "Change it alone, restart, and test calls, camera and lock screen."] }
            P { width: parent.width; tone: Theme.orange; strong: Theme.orange; lines: ["If the " + Store.kind + " does not start afterwards and does not answer ADB, only a factory reset helps. That deletes your data."] }
            Flow { width: parent.width; spacing: Theme.px(8)
                Btn { kind: "main"; text: "Allow this app"; busy: !!Store.busy.lift; onClicked: Store.lift(Store.lifting.package) }
                Btn { text: "Keep it locked"; onClicked: Store.sheet = "" } }
        }
    }
    Component {
        id: test
        Column {
            id: tt
            spacing: Theme.px(12)
            property bool restart: true
            readonly property bool over: !!Store.testResult || Store.testError !== ""
            readonly property bool fresh: !Store.testing && !over
            T { width: parent.width - Theme.px(30); wrapMode: Text.Wrap; size: 22; w: 640; text: Store.testing ? "Testing the " + Store.kind : Store.testResult ? "The test is done" : Store.testError !== "" ? "The test stopped" : "Test this " + Store.kind }
            P { visible: tt.fresh; width: parent.width; lines: ["The test reads the " + Store.kind + " and tries each kind of change on a few harmless apps. It undoes every change right away.", "It also turns system apps without an icon off and on again, to find out which ones the ROM protects.", "The result becomes part of the export. You can also save it as a file of its own."] }
            Item { visible: tt.fresh; width: parent.width; height: Math.max(Theme.px(40), rw.implicitHeight)
                Column { id: rw; width: parent.width - Theme.px(64); anchors.verticalCenter: parent.verticalCenter
                    T { width: parent.width; text: "Restart once"; w: 600 }
                    T { width: parent.width; wrapMode: Text.Wrap; size: 13; tone: Theme.tx2; text: "Shows which changes survive a restart. The whole test takes about 6 minutes, and 3 without it." } }
                Sw { anchors { right: parent.right; verticalCenter: parent.verticalCenter } label: "Restart once"; on: tt.restart; onToggled: tt.restart = !tt.restart } }
            P { visible: Store.testing; width: parent.width; tone: hint !== "" ? Theme.orange : Theme.tx2; strong: tone
                readonly property string hint: ({ unlock: "Unlock the " + Store.kind + " now.", replug: "Unplug the cable, wait 3 seconds, and plug it in again. Choose *File transfer* (\u4f20\u8f93\u6587\u4ef6) if the " + Store.kind + " asks. If that does not help, look whether *USB debugging* is still on in Developer options." })[Store.phase] || ""
                lines: hint !== "" ? hint.split(". ").map((x, i, l) => i < l.length - 1 ? x + "." : x) : ["Leave the cable connected and the screen on.", "Molt says when you have to do something."] }
            Column { visible: !tt.fresh; width: parent.width; spacing: Theme.px(6)
                Repeater { model: Store.testSteps
                    Item { id: st; required property var modelData; width: parent.width; height: sc.implicitHeight
                        Item { width: Theme.px(20); height: Theme.px(20)
                            Spin { visible: st.modelData.state === "run"; anchors.centerIn: parent }
                            Glyph { visible: st.modelData.state !== "run"; anchors.centerIn: parent; name: st.modelData.state === "ok" ? "check" : "warn"; size: Theme.px(17); color: st.modelData.state === "ok" ? Theme.green : Theme.orange; stroke: 2.4 } }
                        Column { id: sc; x: Theme.px(30); width: parent.width - x
                            T { width: parent.width; text: st.modelData.name; wrapMode: Text.Wrap }
                            T { visible: text !== ""; width: parent.width; text: st.modelData.note || ""; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap } } } } }
            T { visible: Store.testing && text !== ""; width: parent.width; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap; text: Store.testLines.length ? Store.testLines[Store.testLines.length - 1] : "" }
            P { visible: Store.testError !== ""; width: parent.width; tone: Theme.orange; lines: [Store.testError, "Run the test again. It undoes the changes that are still open before it does anything else."] }
            P { visible: !!Store.testResult; width: parent.width; lines: Store.testResult ? [Store.testResult.managed ? "An app manages this device, so the test changed nothing." : Store.testResult.failed.length ? "These parts failed, and the result says why: " + Store.testResult.failed.join(", ") + "." : "Every part worked, and every change is undone."] : [] }
            Flow { width: parent.width; spacing: Theme.px(8)
                Btn { visible: !Store.testing; kind: tt.over && !Store.testError ? "plain" : "main"; text: tt.fresh ? "Start the test" : "Test again"; enabled: Store.live; onClicked: Store.startTest(tt.restart) }
                Btn { visible: !!Store.testResult; kind: "main"; text: "Save the result"; onClicked: resultFile.open() }
                Btn { visible: Store.testing; text: "Hide"; tip: "The test goes on"; onClicked: Store.sheet = "" } }
            FileDialog { id: resultFile; fileMode: FileDialog.SaveFile; nameFilters: ["ZIP file (*.zip)"]; defaultSuffix: "zip"; currentFolder: StandardPaths.writableLocation(StandardPaths.DesktopLocation); currentFile: currentFolder + "/" + (Store.testResult ? Store.testResult.file : "test.zip"); onAccepted: Store.saveTest(Store.backend.localPath(selectedFile)) }
        }
    }
    Component {
        id: trust
        Column {
            id: tr
            spacing: Theme.px(12)
            readonly property var d: Store.trust || ({ release: { name: "", version: "", date: "", page: "", id: "" }, check: { certificate: "", package: "" } })
            T { width: parent.width - Theme.px(30); wrapMode: Text.Wrap; text: "Install " + tr.d.release.name; size: 22; w: 640 }
            P { width: parent.width; lines: ["Molt installs this app for the first time and does not know its signature yet.", "If the developer publishes the fingerprint, compare it. Molt remembers it and refuses an update with another one."] }
            Facts { width: parent.width; list: [["Version", tr.d.release.version + (tr.d.release.date ? " of " + tr.d.release.date : "")], ["Package", tr.d.check.package, "mono"], ["Fingerprint", (tr.d.check.certificate.match(/.{1,8}/g) || []).join(" "), "mono"]] }
            Flow { width: parent.width; spacing: Theme.px(8)
                Btn { kind: "main"; text: "Install"; onClicked: { var d = Store.trust; Store.sheet = ""; Store.putOfficial(d, d.check.certificate) } }
                Btn { text: "Open the project page"; onClicked: Store.backend.openUrl(tr.d.release.page) } }
        }
    }
}
