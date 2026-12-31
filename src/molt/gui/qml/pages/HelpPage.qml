import QtQuick
import QtQuick.Dialogs
import "../parts"

// The manual (docs/guide.md) and the tools that belong to no other page.
Scroll {
    id: g
    property var opened: ({})
    property string query: ""
    property bool own: true
    property bool sync: true
    property var path: ({ on: false, fixed: false, other: "", folder: "" })
    property var phone: ({ shipped: false, installed: "" })
    readonly property var names: ({ all: "Molt", pc: "Windows and Linux", phone: "Android app", test: "Test a version" })
    pad: Theme.px(width < Theme.px(560) ? 14 : 26); most: Theme.px(880)
    function look() {
        Store.call("option", { key: "auto_sync" }, d => sync = d, e => {})
        Store.readSynced()
        if (Store.adb !== "") Store.call("adb_path", {}, d => path = d, e => {})
        if (Store.live && Store.device) Store.call("phone_app", {}, d => phone = d, e => {})
    }
    function show(id) { var o = {}; o[id] = true; opened = o; Store.helpPart = 0; later.id = id; later.restart() }
    Timer { id: later; property string id; interval: Motion.on ? 380 : 30; onTriggered: { if (Store.helpPart !== 0) return; for (var i = 0; i < rows.count; i++) { var r = rows.itemAt(i); if (r && r.modelData.id === id) { var y = r.mapToItem(g.contentItem, 0, 0).y; glide.to = Math.max(0, Math.min(y - Theme.px(12), g.contentHeight - g.height)); glide.restart() } } } }
    NumberAnimation { id: glide; target: g; property: "contentY"; duration: Motion.on ? 360 : 0; easing.type: Easing.OutCubic }
    Connections { target: Store; function onHelpPartChanged() { g.contentY = 0 } function onHelpAtChanged() { if (Store.helpAt !== "") { g.query = ""; field.text = ""; g.show(Store.helpAt); Store.helpAt = "" } } function onPageChanged() { if (Store.page === "help") g.look() } }
    Component.onCompleted: { look(); if (Store.helpAt !== "") { show(Store.helpAt); Store.helpAt = "" } }

    Column {
        width: parent.width; spacing: Theme.px(14)
        Item {
            width: parent.width; height: Theme.px(36)
            T { id: h; text: "Help"; size: 27; w: 640; anchors.verticalCenter: parent.verticalCenter }
            Field { id: field; visible: Store.helpPart === 0; anchors { right: parent.right; verticalCenter: parent.verticalCenter } width: Math.min(Theme.px(260), parent.width - h.width - 20); icon: "find"; hint: "Search the manual"; brief: "Search"; onEdited: t => g.query = t.trim().toLowerCase() }
        }
        Seg { width: Math.min(parent.width, Theme.px(300)); options: ["Manual", "Tools"]; index: Store.helpPart; label: "Part"; onPicked: i => Store.helpPart = i }

        // ---- the manual
        Column {
            visible: Store.helpPart === 0; width: parent.width; spacing: Theme.px(8)
            readonly property var found: Store.manual.chapters.filter(c => g.query === "" || c.words.indexOf(g.query) >= 0)
            T { visible: parent.found.length === 0 && g.query !== ""; text: "The manual does not contain this word"; tone: Theme.tx2 }
            Repeater {
                id: rows
                model: parent.found
                Column {
                    id: c
                    required property var modelData
                    required property int index
                    readonly property bool open: !!g.opened[modelData.id]
                    readonly property bool first: index === 0 || rows.model[index - 1].part !== modelData.part
                    width: parent.width
                    T { visible: c.first; text: g.names[c.modelData.part]; w: 600; topPadding: Theme.px(c.index ? 14 : 2); bottomPadding: Theme.px(7); leftPadding: Theme.px(12) }
                    Rectangle {
                        width: parent.width; height: line.height + fold.height; radius: 16; color: Theme.pane
                        Press { id: line; width: parent.width; height: Math.max(Theme.px(44), tt.implicitHeight + Theme.px(16)); radius: 16; give: 0.996; label: c.modelData.title; over: Qt.alpha(Theme.tx, 0.045); glass.spot: 0.06
                            onClicked: { var o = Object.assign({}, g.opened); o[c.modelData.id] = !c.open; g.opened = o }
                            T { id: tt; x: Theme.px(18); width: parent.width - x - Theme.px(48); anchors.verticalCenter: parent.verticalCenter; text: c.modelData.title; w: 600; wrapMode: Text.Wrap }
                            Glyph { anchors { right: parent.right; rightMargin: Theme.px(16); verticalCenter: parent.verticalCenter } name: "down"; size: Theme.px(16); width: size; height: size; color: Theme.tx2; stroke: 2.4; rotation: c.open ? 180 : 0; Behavior on rotation { enabled: Motion.on; SpringAnimation { spring: 5; damping: 0.36; epsilon: 0.3 } } } }
                        Fold { id: fold; y: line.height; width: parent.width; open: c.open; content: Column { leftPadding: Theme.px(18); rightPadding: Theme.px(18); topPadding: Theme.px(2); bottomPadding: Theme.px(18); Blocks { width: parent.width - 2 * Theme.px(18); blocks: c.modelData.blocks } } }
                    }
                }
            }
        }

        // ---- the tools
        Column {
            visible: Store.helpPart === 1; width: parent.width; spacing: Theme.px(14)
            Panel { width: parent.width
                Tool { title: "Export for an AI"; text: "Saves everything that Molt learned since it was installed in one ZIP file: devices, apps, runs, tests, answers and imported data. An AI can improve Molt with it. Serial numbers, accounts and network names are left out."
                    Btn { tiny: true; kind: "main"; text: "Export"; busy: !!Store.busy.share; onClicked: out.open() } }
                Tool { title: "Include the apps that I installed"; text: "They complete the library. Turn this off before you give the file to a stranger, because they show which apps you use."; under: true
                    Sw { label: "Include the apps that I installed"; on: g.own; onToggled: g.own = !g.own } }
                Tool { title: "Import"; text: "Takes over an export or a device test from another PC, a phone or a tablet. It changes no device."; under: true
                    Btn { tiny: true; text: "Choose a file"; busy: !!Store.busy.import_data; onClicked: data.open() } }
                Tool { title: "Synchronize with Molt for Android"; text: "When a device with the app is connected, both sides exchange what they learned. Nothing leaves the two devices." + (Store.synced ? " Last time: " + Qt.formatDateTime(new Date(Store.synced.at), "d MMMM, hh:mm") + (Store.synced.device ? ", " + Store.synced.device : "") + "." : ""); under: true
                    Sw { label: "Synchronize with Molt for Android"; on: g.sync; onToggled: Store.call("option", { key: "auto_sync", value: !on }, d => { g.sync = d; if (d && Store.ready) { Store.syncTell = true; Store.syncTries = 0; Store.syncSoon.interval = 1800; Store.syncSoon.restart() } }) } } }
            Panel { width: parent.width
                Tool { title: "Test this device"; text: "Tries what the ROM of this device allows. The result helps to improve Molt for it."
                    Btn { tiny: true; text: Store.testing ? "Show" : "Test"; enabled: Store.live; onClicked: { if (!Store.testing) { Store.testResult = null; Store.testError = "" } Store.sheet = "test" } } } }
            Panel { width: parent.width
                Tool { title: "Save the approved state"; text: "Writes your choices for this device to a file, for a second device or a later reset."
                    Btn { tiny: true; text: "Save"; enabled: !!Store.device; onClicked: saver.open() } }
                Tool { title: "Use a saved state"; text: "Selects the same apps on this device. You see a review before anything changes."; under: true
                    Btn { tiny: true; text: "Choose a file"; enabled: Store.ready; onClicked: opener.open() } } }
            Panel { width: parent.width
                Tool { title: "Install Molt on the device"; text: g.phone.installed ? "Version " + g.phone.installed + " is on the device. Molt for Android works without a PC." : "Molt for Android works without a PC and adds the Extras."
                    Btn { tiny: true; text: g.phone.shipped ? (g.phone.installed ? "Install again" : "Install") : "Choose the APK"; busy: !!Store.busy.phone_app; enabled: Store.live; onClicked: g.phone.shipped ? g.install("") : apk.open() } }
                Tool { title: "adb in every terminal"; under: true; text: g.path.fixed ? "Your terminals find this adb already." : g.path.other ? "Terminals use another adb now: " + g.path.other : Store.windows ? "Adds adb to the PATH of your Windows account. Molt itself does not need it." : "Adds a link in ~/.local/bin. Molt itself does not need it."
                    Sw { label: "adb in every terminal"; enabled: Store.adb !== "" && !g.path.fixed; on: g.path.on; onToggled: Store.call("adb_path", { on: !on }, d => { g.path = d; Store.say(d.on ? "Open a new terminal and type: adb version" : "adb is no longer in the PATH") }) } }
                Tool { title: "Remove Molt's helper from the device"; under: true; text: "The helper reads names and icons. Molt copies it again when it needs it."
                    Btn { tiny: true; text: "Remove"; enabled: Store.live; onClicked: Store.call("cleanup", {}, () => Store.say("The helper is removed")) } } }
            Panel { width: parent.width
                Tool { title: "Molt's folder"; text: "Holds the undo lines, the reports and the log."
                    Btn { tiny: true; text: "Open"; onClicked: Store.backend.openPath("") } }
                Tool { title: "Licenses of the parts it uses"; under: true; text: ""
                    Btn { tiny: true; text: "Open"; onClicked: Store.backend.openPath("licenses") } } }
        }
    }
    function install(file) { Store.call("phone_app", { path: file, install: true }, d => { phone = d; Store.say("Molt is on the device. Open it there and follow Setup") }) }

    component Tool: Item {
        id: t
        property string title: ""
        property string text: ""
        property bool under: false
        default property alias end: tail.data
        readonly property bool stacked: width < Theme.px(420) && tail.childrenRect.width > Theme.px(70)
        width: parent.width; height: Math.max(Theme.px(54), words.implicitHeight + Theme.px(22) + (stacked ? tail.childrenRect.height + Theme.px(8) : 0))
        Rectangle { visible: t.under; x: Theme.px(18); width: parent.width - 2 * x; height: 1; color: Theme.line }
        Column { id: words; x: Theme.px(18); y: t.stacked ? Theme.px(11) : (parent.height - implicitHeight) / 2; width: parent.width - 2 * x - (t.stacked ? 0 : tail.childrenRect.width + Theme.px(16)); spacing: 2
            T { width: parent.width; text: t.title; w: 600; wrapMode: Text.Wrap }
            T { visible: text !== ""; width: parent.width; text: t.text; size: 13; tone: Theme.tx2; wrapMode: Text.Wrap } }
        Item { id: tail; width: childrenRect.width; height: childrenRect.height; x: t.stacked ? Theme.px(18) : parent.width - width - Theme.px(16); y: t.stacked ? words.y + words.implicitHeight + Theme.px(8) : (parent.height - height) / 2 }
    }
    FileDialog { id: out; fileMode: FileDialog.SaveFile; nameFilters: ["ZIP file (*.zip)"]; defaultSuffix: "zip"; currentFile: "Molt export " + new Date().toISOString().slice(0, 10) + ".zip"; onAccepted: Store.call("share", { path: Store.backend.localPath(selectedFile), own: g.own }, d => Store.say("Saved: " + d.devices + (d.devices === 1 ? " device, " : " devices, ") + d.new_apps + " unknown apps")) }
    FileDialog { id: data; fileMode: FileDialog.OpenFile; nameFilters: ["ZIP file of Molt (*.zip)"]; onAccepted: Store.importData(Store.backend.localPath(selectedFile)) }
    FileDialog { id: saver; fileMode: FileDialog.SaveFile; nameFilters: ["Molt state (*.json)"]; defaultSuffix: "json"; onAccepted: Store.call("export", { path: Store.backend.localPath(selectedFile) }, () => Store.say("Saved")) }
    FileDialog { id: opener; fileMode: FileDialog.OpenFile; nameFilters: ["Molt state (*.json)"]; onAccepted: Store.useState(Store.backend.localPath(selectedFile)) }
    FileDialog { id: apk; fileMode: FileDialog.OpenFile; nameFilters: ["Android app (*.apk)"]; onAccepted: g.install(Store.backend.localPath(selectedFile)) }
}
