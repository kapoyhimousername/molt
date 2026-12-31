import QtQuick

// Pairing over Wi-Fi: the address and the code that the device shows.
Column {
    id: w
    spacing: Theme.px(10)
    property string error: ""
    Flow {
        width: parent.width; spacing: Theme.px(10)
        Column { spacing: 4; T { text: "Address with the code"; size: 13; tone: Theme.tx2 } Field { id: addr; width: Math.min(Theme.px(210), w.width); mono: true; hint: "192.168.1.24:41235" } }
        Column { spacing: 4; T { text: "Pairing code"; size: 13; tone: Theme.tx2 } Field { id: code; width: Theme.px(120); mono: true; hint: "482913"; input.maximumLength: 6; onAccepted: pair.click() } }
    }
    T { visible: w.error !== ""; width: parent.width; wrapMode: Text.Wrap; text: w.error; size: 13; tone: Theme.orange }
    Flow {
        width: parent.width; spacing: Theme.px(8)
        Btn { id: pair; tiny: true; kind: "main"; text: Store.busy.pair ? "Pairing" : Store.busy.connect ? "Connecting" : "Pair"; busy: !!Store.busy.pair || !!Store.busy.connect; enabled: !busy && /^\d+\.\d+\.\d+\.\d+:\d+$/.test(addr.text.trim()) && /^\d{6}$/.test(code.text.trim())
            onClicked: { w.error = ""; Store.call("pair", { address: addr.text.trim(), code: code.text.trim() }, () => { Store.say("Paired"); w.connect("") }, e => { w.error = e }) } }
        Btn { tiny: true; text: "Find the paired device"; enabled: !pair.busy; onClicked: w.connect("") }
    }
    Flow { width: parent.width; spacing: Theme.px(8); visible: w.error !== ""
        Field { id: main; width: Math.min(Theme.px(210), w.width); mono: true; hint: "Address of the main page" }
        Btn { tiny: true; height: Theme.px(36); text: "Connect"; enabled: main.text.trim() !== "" && !pair.busy; onClicked: w.connect(main.text.trim()) } }
    function connect(a) { error = ""; Store.call("connect", { address: a }, d => { Store.setDevice(d); Store.look(); Store.say("Connected by Wi-Fi"); if (Store.sheet === "wifi") Store.sheet = "" }, e => { error = e }) }
}
