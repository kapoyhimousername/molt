import QtQuick
import "../parts"

// The page that opens at every start: a greeting, the next useful step, and a line for each page of the menu.
// When the window has the room, each line stands at the height of its entry in the menu, and its arrow points there. Otherwise the lines are a list.
Item {
    id: g
    property Item menu: null                 // the side navigation
    readonly property var d: Store.shown
    readonly property bool any: Store.known.some(k => k.ready)
    readonly property bool rail: !!menu && menu.rail
    readonly property bool beside: !!menu && menu.fits && width >= Theme.px(740) && height >= menu.navTop + 9 * menu.navStep + 12 && fitting
    // A line beside the menu is as high as its entry: with a rail the name and one line of text, else two lines of text. Windows draws letters wider at 100 %, so the room is measured.
    readonly property real part: Math.min(Theme.px(560), width * 0.54)
    readonly property real place: part - Theme.px(6 + 8 + 46 + 12 + 10)
    readonly property bool fitting: measure.implicitWidth <= (rail ? 1 : 1.8) * place && measure.lines <= (menu ? menu.navStep : 0) - 2
    Column {
        id: measure
        visible: false
        readonly property real lines: g.rail ? called.implicitHeight + told.implicitHeight : 2 * told.implicitHeight
        T { id: called; text: "Apps"; size: 13.5; w: 600 }
        T { id: told; text: "Apps"; size: 13 }
        Repeater { model: g.list; T { required property var modelData; text: modelData[3] + (Store.needy.indexOf(modelData[0]) >= 0 && !Store.ready ? ". Opens after Setup" : ""); size: 13; w: 550 } }
    }
    readonly property string next: Store.ready ? "apps" : !Store.live && any ? "device" : "setup"
    readonly property var list: [
        ["device", "Device", "blue", "Connection, storage and last run of the " + Store.kind],
        ["apps", "Apps", "orange", "Silence, limit, turn off or uninstall preinstalled apps"],
        ["tweaks", "Tweaks", "blue", "Change settings, one by one or as a set"],
        ["get", "Get apps", "orange", "Install free apps from their developers"],
        ["repair", "Repair", "green", "Find what a system update brought back"],
        ["undo", "Undo", "green", "Bring back what Molt changed"],
        ["setup", "Setup", "orange", "Connect and prepare a device, step by step"],
        ["help", "Help", "blue", "Manual, export and device test"]]
    // What to do next, in words and as a button.
    readonly property var step: Store.reading ? ["Molt reads the " + Store.kind, [], "", null]
        : Store.conn.state === "noadb" ? ["Install ADB first", ["ADB is Google's program that connects a PC with an Android device.", "Molt downloads and sets it up when you press the button."], "Install ADB", () => Store.intro(1)]
        : Store.ready ? ["Check the " + Store.named, ["Molt reads the preinstalled apps and shows which ones you can do without.", "Nothing changes until you press *Apply*."], "Check for bloat", () => Store.apps.length ? Store.go("apps") : Store.readApps()]
        : Store.live ? ["Set up the " + Store.named, ["It is connected. Setup has the remaining steps."], "Continue setup", () => Store.go("setup")]
        : any ? ["Connect the " + Store.named, words.help, "Look again", () => { Store.look(); say.restart() }]
        : ["Set up your device", ["Setup shows the exact steps for your brand.", "Each device needs them once."], "Start setup", () => Store.go("setup")]
    Words { id: words }
    Timer { id: say; interval: 900; onTriggered: if (!Store.live) Store.say(words.long, true) }

    component Head: Column {
        property real size: 32
        spacing: Theme.px(2)
        T { width: parent.width; text: g.any ? "Welcome back" : "Welcome to Molt"; size: parent.size; w: 640; wrapMode: Text.Wrap; font.letterSpacing: -0.6 }
        T { width: parent.width; text: g.rail ? "The pictures at the left are the menu. Click one, or click a line here." : "The menu is at the left. Click a name there, or click a line here."; size: 14; tone: Theme.tx2; wrapMode: Text.Wrap }
    }
    component Line2: Press {
        id: l
        readonly property real tall: said.implicitHeight + Theme.px(12)
        required property var modelData
        readonly property bool now: g.next === modelData[0]
        readonly property bool shut: Store.needy.indexOf(modelData[0]) >= 0 && !Store.ready
        radius: 12; label: modelData[1] + ". " + modelData[3]; objectName: "home-" + modelData[0]
        fill: now ? Qt.alpha(Theme.tone(modelData[2]), 0.16) : "transparent"; tint: Qt.alpha(Theme.tone(modelData[2]), 0.5)
        onClicked: Store.go(modelData[0])
        Arrow { id: ar; x: Theme.px(8); width: Theme.px(g.width < Theme.px(480) ? 28 : 46); anchors.verticalCenter: parent.verticalCenter; color: Theme.tone(l.modelData[2]); lively: l.now }
        Glyph { id: gl; visible: !g.beside; name: l.modelData[0]; size: Theme.px(20); anchors { left: ar.right; leftMargin: Theme.px(10); verticalCenter: parent.verticalCenter } color: Theme.tone(l.modelData[2]) }
        Column { id: said; anchors { left: ar.right; leftMargin: Theme.px(g.beside ? 12 : 40); right: parent.right; rightMargin: Theme.px(10); verticalCenter: parent.verticalCenter }
            T { visible: !g.beside || g.rail; width: parent.width; text: l.modelData[1]; size: 13.5; w: 600; wrapMode: Text.Wrap }
            T { width: parent.width; text: l.modelData[3] + (l.shut ? ". Opens after Setup" : ""); size: 13; w: l.now ? 550 : 400; tone: l.now ? Theme.tx : Theme.tx2; wrapMode: Text.Wrap } }
    }
    component Next: Panel {
        pad: Theme.px(20)
        Column { width: parent.width; spacing: Theme.px(12)
            T { width: parent.width; text: "Next step"; size: 13; w: 600; tone: Theme.blue }
            T { width: parent.width; text: g.step[0]; size: 21; w: 640; wrapMode: Text.Wrap }
            P { visible: g.step[1].length > 0; width: parent.width; lines: g.step[1] }
            Track { visible: Store.reading; width: parent.width; wait: true }
            Flow { width: parent.width; spacing: Theme.px(8)
                Btn { visible: g.step[2] !== ""; kind: "main"; big: true; text: g.step[2]; busy: !!Store.busy.look || !!Store.busy.check; objectName: "next"; onClicked: g.step[3]() }
                Btn { visible: Store.isLive && Store.ready && !!g.d && !!g.d.updated; big: true; text: "Check after an update"; onClicked: Store.go("repair") } }
        }
    }
    component More: Flow {
        spacing: Theme.px(6)
        Btn { tiny: true; kind: "quiet"; tone: Theme.blue; text: "Show the introduction"; onClicked: Store.intro(0) }
        Btn { tiny: true; kind: "quiet"; tone: Theme.blue; text: "About Molt"; onClicked: Store.sheet = "about" }
    }

    // ---- wide: the lines beside the menu, the next step at the right
    Item {
        visible: g.beside; anchors.fill: parent
        id: wide
        Head { x: Theme.px(20); width: g.part - x; y: Math.max(Theme.px(8), (g.menu ? g.menu.navTop : 0) - height - Theme.px(4)) + Theme.px(8) }
        Repeater { model: g.beside ? g.list : []
            Line2 { required property int index; x: Theme.px(6); y: g.menu.navTop + (index + 1) * g.menu.navStep; width: g.part - x; height: g.menu.navStep - 2 } }
        Item {
            anchors { left: parent.left; leftMargin: g.part + Theme.px(26); right: parent.right; rightMargin: Theme.px(28); top: parent.top; bottom: parent.bottom; topMargin: Theme.px(18); bottomMargin: Theme.px(18) }
            Item { id: pic; anchors { left: parent.left; right: parent.right; top: parent.top; bottom: card.top; bottomMargin: Theme.px(16) }
                visible: height > 90
                readonly property string file: g.beside ? Store.pictureOf(g.d) : ""
                DevicePic { anchors.fill: parent; file: pic.file; gray: !Store.isLive }
                Image { visible: pic.file === ""; anchors.centerIn: parent; height: Math.min(parent.height * 0.9, 380); width: Math.min(height, parent.width); source: "../../../data/brand/phone-detailed.png"; fillMode: Image.PreserveAspectFit; mipmap: true; sourceSize.width: 800 } }
            Next { id: card; anchors { left: parent.left; right: parent.right; bottom: more.top; bottomMargin: Theme.px(6) } }
            More { id: more; anchors { left: parent.left; right: parent.right; bottom: parent.bottom } }
        }
    }
    // ---- narrow or low: one column
    Loader {
        active: !g.beside; anchors.fill: parent
        sourceComponent: Scroll {
            most: Theme.px(640)
            Column { width: parent.width; spacing: Theme.px(14)
                Head { width: parent.width; size: g.height < 480 ? 25 : 30 }
                Next { width: parent.width }
                Panel { width: parent.width; pad: Theme.px(6)
                    Repeater { model: g.list; Line2 { width: parent.width; height: Math.max(Theme.px(50), tall) } } }
                More { width: parent.width } }
        }
    }
}
