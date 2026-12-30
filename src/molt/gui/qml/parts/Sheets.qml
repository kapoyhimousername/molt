import QtQuick
import QtQuick.Effects
import QtQuick.Dialogs

// Sheets in the middle of the window. The window behind them is out of focus.
Item {
    id: s
    visible: Store.sheet !== "" || hold.running
    Timer { id: hold; interval: Motion.on ? 260 : 0 }
    property string last: ""
    Connections { target: Store; function onSheetChanged() { if (Store.sheet !== "") s.last = Store.sheet; else hold.restart() } }
    MouseArea { anchors.fill: parent; hoverEnabled: true; enabled: Store.sheet !== ""; onClicked: Store.sheet = ""; onWheel: e => e.accepted = true }
    Item {
        id: card
        anchors.centerIn: parent
        width: Math.min(Theme.px(s.last === "about" ? 420 : 520), s.width - 24); height: Math.min(s.height - 24, box.implicitHeight + Theme.px(48))
        opacity: Store.sheet !== "" ? 1 : 0; scale: Store.sheet !== "" ? 1 : 0.94
        Behavior on opacity { NumberAnimation { duration: Motion.on ? 200 : 0 } }
        Behavior on scale { enabled: Motion.on; SpringAnimation { spring: 6; damping: 0.42; epsilon: 0.001 } }
        Behavior on height { enabled: Motion.on; NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
        RectangularShadow { anchors.fill: parent; radius: 26; blur: 60; offset.y: 20; color: Theme.drop }
        Rectangle { anchors.fill: parent; radius: 26; color: Qt.alpha(Theme.pane, 0.95) }
        MouseArea { anchors.fill: parent; onWheel: e => e.accepted = true }
        Glass { radius: 26; idle: 0.8; reach: 90; spot: 0.06 }
        Scroll {
            id: scroll
            anchors.fill: parent; anchors.margins: 2; pad: Theme.px(24)
            contentHeight: box.implicitHeight + Theme.px(44); 
            Loader { id: box; width: parent.width; y: Theme.px(6); sourceComponent: s.last === "about" ? about : s.last === "wifi" ? wifi : s.last === "keyboard" ? keyboard : s.last === "managed" ? managed : s.last === "trust" ? trust : null }
        }
        Press { anchors { right: parent.right; top: parent.top; margins: Theme.px(12) } width: Theme.px(34); height: width; radius: 11; label: "Close"; onClicked: Store.sheet = ""; Glyph { anchors.centerIn: parent; name: "close"; size: Theme.px(18); color: Theme.tx2; stroke: 2.2 } }
    }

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
                Item { width: parent.width; height: Theme.px(30); T { text: "Uninstall helper for Android 17"; anchors.verticalCenter: parent.verticalCenter; w: 500; width: parent.width - Theme.px(60); elide: Text.ElideRight }
                    Sw { id: h17; anchors { right: parent.right; verticalCenter: parent.verticalCenter } tone: Theme.orange; label: "Uninstall helper for Android 17"; onToggled: Store.call("option", { key: "android17_uninstall", value: !on }, d => on = d); Component.onCompleted: Store.call("option", { key: "android17_uninstall" }, d => on = d) } }
                P { width: parent.width; size: 12.5; lines: ["Android 17 does not let a PC uninstall system apps. With this switch Molt asks the package service of the device directly.", "It is tested on Google's Android only. Undo works the same way."] } }
            Column { width: parent.width; spacing: 2
                Item1 { icon: "load"; text: "Save the approved state of this device"; enabled: !!Store.device; onClicked: saver.open() }
                Item1 { icon: "check"; text: "Use a saved state on this device"; enabled: Store.ready; onClicked: opener.open() }
                Item1 { icon: "box"; text: "Open Molt's folder"; onClicked: Store.backend.openPath("") }
                Item1 { icon: "page"; text: "Licenses of the parts it uses"; onClicked: Store.backend.openPath("licenses") }
                Item1 { icon: "close"; text: "Remove Molt's helper from the device"; enabled: Store.live; onClicked: Store.call("cleanup", {}, () => Store.say("The helper is removed")) } }
            T { width: parent.width; text: "GPL-3.0-or-later"; size: 11.5; tone: Theme.tx3 }
        }
    }
    component Line1: Item { property string text; default property alias inner: r1.data; width: parent.width; height: Theme.px(30); T { text: parent.text; anchors.verticalCenter: parent.verticalCenter; w: 500 } Row { id: r1; anchors { right: parent.right; verticalCenter: parent.verticalCenter } } }
    component Item1: Press { property string icon; property string text; width: parent.width; height: Theme.px(40); radius: 12; label: text; opacity: enabled ? 1 : 0.45
        Glyph { x: Theme.px(8); anchors.verticalCenter: parent.verticalCenter; name: parent.icon; size: Theme.px(18); color: Theme.tx2 } T { x: Theme.px(38); width: parent.width - x - 6; anchors.verticalCenter: parent.verticalCenter; text: parent.text; elide: Text.ElideRight } }
    FileDialog { id: saver; fileMode: FileDialog.SaveFile; nameFilters: ["Molt state (*.json)"]; defaultSuffix: "json"; onAccepted: Store.call("export", { path: Store.backend.localPath(selectedFile) }, p => Store.say("Saved")) }
    FileDialog { id: opener; fileMode: FileDialog.OpenFile; nameFilters: ["Molt state (*.json)"]; onAccepted: { var f = Store.backend.localPath(selectedFile); var go = () => Store.call("import", { path: f }, d => { Store.sel = d.choices; Store.level = -1; Store.rev++; Store.sheet = ""; Store.page = "apps"; Store.say(Object.keys(d.choices).length + " changes selected. " + d.skipped.length + " apps are not on this device or protected.") }); if (Store.apps.length) go(); else Store.call("check", {}, d => { Store.setApps(d); go() }) } }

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
