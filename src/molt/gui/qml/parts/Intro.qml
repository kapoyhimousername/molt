import QtQuick

// The introduction in three steps: what Molt does, ADB, the device. It opens by itself until it was read or closed once (window.json, "onboarded").
// ADB is installed here only when the user presses the button beside the license (decision 11).
Column {
    id: i
    spacing: Theme.px(16)
    readonly property int at: Store.introStep
    readonly property bool adb: Store.adb !== "" && Store.conn.state !== "noadb"
    readonly property bool loading: !!Store.busy.adb_install
    readonly property var help: Store.guide.steps.find(x => x.id === "adb") || ({})
    readonly property bool two: width >= Theme.px(560)
    Row {
        width: parent.width; spacing: Theme.px(26)
        Image { visible: i.two; width: Theme.px(170); height: Theme.px(230); anchors.verticalCenter: parent.verticalCenter; source: "../../../data/brand/phone-detailed.png"; fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.width: 500 }
        Column {
            width: parent.width - (i.two ? Theme.px(196) : 0); spacing: Theme.px(12)
            // The same height for all steps, so that the buttons stay in their place.
            height: i.two ? Math.max(Theme.px(320), implicitHeight) : implicitHeight
            T { text: "Step " + (i.at + 1) + " of 3"; size: 13; w: 600; tone: Theme.blue }
            T { width: parent.width - Theme.px(20); wrapMode: Text.Wrap; size: 25; w: 640; text: i.at === 0 ? "Welcome to Molt" : i.at === 1 ? (i.adb ? "ADB is ready" : "Install ADB") : Store.ready ? "The " + Store.named + " is ready" : "Connect your device" }

            // 1: what Molt does
            P { visible: i.at === 0; width: parent.width; size: 15; lines: ["Molt manages the preinstalled apps of Android phones and tablets from this PC."] }
            Repeater {
                model: i.at === 0 ? [["apps", "orange", "Choose per app", "Silence, limit, turn off or uninstall. Molt says what each app does."], ["check", "blue", "See every change first", "Nothing changes on the device until you press *Apply*."], ["undo", "green", "Take changes back", "Molt saves how to undo a change before it makes the change."]] : []
                Item { id: pt; required property var modelData; width: parent.width; height: words.implicitHeight + Theme.px(4)
                    Glyph { name: pt.modelData[0]; size: Theme.px(22); color: Theme.tone(pt.modelData[1]); y: Theme.px(3) }
                    Column { id: words; x: Theme.px(38); width: parent.width - x
                        T { width: parent.width; text: pt.modelData[2]; w: 600; wrapMode: Text.Wrap }
                        P { width: parent.width; size: 13.5; lines: [pt.modelData[3]] } } }
            }

            // 2: ADB
            P { visible: i.at === 1 && i.adb; width: parent.width; size: 15; lines: ["ADB is Google's program that connects a PC with an Android device. Molt works through it.", "Version " + Store.adb + " is installed."].concat(Store.adbFrom ? [Store.adbFrom] : []) }
            P { visible: i.at === 1 && !i.adb; width: parent.width; size: 15; lines: ["ADB is Google's program that connects a PC with an Android device. Molt works through it."] }
            P { visible: i.at === 1 && !i.adb; width: parent.width; lines: ["Read the license first.", "When you press *Accept and install*, Molt downloads the newest version from dl.google.com and compares its checksum with Google's list.", "It goes into Molt's own folder. No terminal and no restart is needed."] }
            P { visible: i.at === 1 && Store.adbError !== "" && !i.loading; width: parent.width; tone: Theme.orange; lines: [Store.adbError] }
            Track { visible: i.at === 1 && i.loading; width: parent.width; wait: true }
            Flow { visible: i.at === 1 && !i.adb; width: parent.width; spacing: Theme.px(8)
                Btn { kind: "main"; text: i.loading ? "Loading" : Store.adbError !== "" ? "Accept and try again" : "Accept and install"; busy: i.loading; enabled: !i.loading; objectName: "intro-adb"; onClicked: Store.installAdb() }
                Btn { visible: !!i.help.link; kind: "quiet"; tone: Theme.blue; icon: "out"; text: i.help.link ? i.help.link.text : ""; onClicked: Store.backend.openUrl(i.help.link.url) } }

            // 3: the device
            P { visible: i.at === 2; width: parent.width; size: 15; lines: Store.ready ? ["It is connected and set up."] : ["Molt cannot do this part for you, because Android asks for it on the device itself.", "Page *Setup* shows each step with the names that your brand uses."] }
            Repeater { model: i.at === 2 && !Store.ready ? ["Open the hidden Developer options and turn on USB debugging.", "Connect the cable and allow this PC. Wi-Fi is possible too.", "Press *Check the device*. Then all pages of Molt open."] : []
                Item { id: st; required property string modelData; required property int index; width: parent.width; height: sp.implicitHeight; T { text: st.index + 1; w: 650; tone: Theme.tx3 } P { id: sp; x: Theme.px(22); width: parent.width - x; lines: [st.modelData] } } }
        }
    }
    Item {
        width: parent.width; height: Math.max(Theme.px(40), right.implicitHeight)
        Row { visible: parent.width > Theme.px(400); spacing: Theme.px(7); anchors.verticalCenter: parent.verticalCenter
            Repeater { model: 3; Rectangle { required property int index; width: Theme.px(index === i.at ? 24 : 8); height: Theme.px(8); radius: height / 2; color: index === i.at ? Theme.blue : Theme.tx3; opacity: index === i.at ? 1 : 0.5; Behavior on width { enabled: Motion.on; NumberAnimation { duration: 240; easing.type: Easing.OutCubic } } } } }
        Flow { id: right; layoutDirection: Qt.RightToLeft; spacing: Theme.px(8); anchors.right: parent.right; width: parent.width > Theme.px(400) ? parent.width - Theme.px(70) : parent.width
            Btn { kind: i.at === 1 && !i.adb ? "plain" : "main"; text: i.at === 0 ? "Next" : i.at === 1 ? (i.adb ? "Next" : "Later") : Store.ready ? "Open Molt" : "Start setup"; enabled: !i.loading; objectName: "intro-next"
                onClicked: { if (i.at < 2) Store.introStep++; else if (Store.ready) Store.sheet = ""; else Store.go("setup") } }
            Btn { visible: i.at === 2 && !Store.ready; text: "Look around first"; onClicked: Store.sheet = "" }
            Btn { visible: i.at > 0; kind: "quiet"; text: "Back"; enabled: !i.loading; onClicked: Store.introStep-- } }
    }
}
