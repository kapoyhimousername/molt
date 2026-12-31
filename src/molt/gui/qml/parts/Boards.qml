import QtQuick

// The way from the preinstalled keyboard to Gboard or SwiftKey. The old one can go only after the new one worked on the lock screen.
Column {
    id: k
    spacing: Theme.px(14)
    readonly property var b: Store.boards
    readonly property string step: b ? b.step : ""
    property string said: ""
    readonly property var fit: b ? b.keyboards.filter(x => x.kind === "replacement") : []
    T { width: parent.width - Theme.px(30); wrapMode: Text.Wrap; text: "Replace the keyboard"; size: 22; w: 640 }
    P { width: parent.width; lines: ["Android needs a keyboard that works before the first unlock after a restart.", "Without one, a password on the lock screen cannot be typed.", "Molt tests the new keyboard first and only then lets you turn the old one off."] }
    Track { visible: !k.b; width: parent.width; wait: true }
    Panel {
        visible: !!k.b; width: parent.width; color: Theme.well
        Repeater { model: k.b ? k.b.keyboards : []
            Item { id: r; required property var modelData; required property int index; width: parent.width; height: Math.max(Theme.px(52), said.implicitHeight + Theme.px(14))
                Rectangle { visible: r.index > 0; x: Theme.px(16); width: parent.width - 2 * x; height: 1; color: Theme.line }
                Column { id: said; x: Theme.px(16); width: parent.width - x - tl.width - Theme.px(24); anchors.verticalCenter: parent.verticalCenter
                    T { width: parent.width; text: r.modelData.name; w: 600; wrapMode: Text.Wrap }
                    T { width: parent.width; size: 13; tone: r.modelData.direct_boot ? Theme.tx2 : Theme.orange; wrapMode: Text.Wrap; text: r.modelData.direct_boot ? "Can start before the first unlock" : "Starts only after the first unlock" } }
                Row { id: tl; anchors { right: parent.right; rightMargin: Theme.px(14); verticalCenter: parent.verticalCenter }
                    T { visible: r.modelData.selected; text: "In use"; w: 600; size: 13; tone: Theme.green }
                    Btn { visible: !r.modelData.selected && r.modelData.kind === "replacement" && r.modelData.direct_boot; tiny: true; text: "Use"; busy: !!Store.busy.keyboard_use; onClicked: Store.call("keyboard_use", { package: r.modelData.package }, d => Store.boards = d) } } } }
    }
    P { visible: !!k.b && k.step === "install"; width: parent.width; tone: Theme.tx; lines: k.b ? [k.b.text, "Open the app store on the " + Store.kind + ", install *Gboard*, open it once and follow its steps.", "Then press *Look again*."] : [] }
    P { visible: k.step === "test"; width: parent.width; tone: Theme.tx; lines: k.b && k.b.lock === "password" ? ["Press *Start the test*. The " + Store.kind + " restarts once.", "Type your password on the lock screen with the new keyboard."] : ["Press *Start the test*. The " + Store.kind + " restarts once.", "Leave it locked until Molt says that the test is done.", "Your PIN or pattern does not use a keyboard, so Molt asks Android which keyboards run."] }
    P { visible: k.said !== ""; width: parent.width; lines: [k.said] }
    Column { visible: k.step === "ready"; width: parent.width; spacing: Theme.px(6)
        P { width: parent.width; tone: Theme.green; strong: Theme.green; lines: k.b ? [k.b.text] : [] }
        P { width: parent.width; lines: ["Now try three fields on the " + Store.kind + " yourself:", "a. In the phone or calculator app, open a field for numbers and type 123.", "b. In a browser, open a page with a password field and type a few letters. Do not send them.", "c. In your bank app, look whether the PIN pad opens. Banks bring their own.", "If all three work, turn the old keyboard off on the page *Apps*."] } }
    Flow { width: parent.width; spacing: Theme.px(8)
        Btn { visible: k.step === "test"; kind: "main"; text: Store.busy.keyboard_test ? (Store.phase === "unlock" ? "Unlock now" : "Testing") : "Start the test"; busy: !!Store.busy.keyboard_test; enabled: !busy; onClicked: { k.said = ""; Store.call("keyboard_test", {}, d => { Store.boards = d; if (d.step !== "ready") k.said = d.said.split("\n").filter(x => x.trim()).slice(-1)[0] || "" }, e => k.said = e) } }
        Btn { visible: k.step === "ready"; kind: "main"; text: "Back to Apps"; onClicked: { Store.sheet = ""; Store.readApps() } }
        Btn { text: "Look again"; enabled: !Store.busy.keyboards; onClicked: Store.loadBoards() } }
}
