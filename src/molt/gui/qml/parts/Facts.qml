import QtQuick

// Names and values below each other: [[name, value, "mono" or a tone], ...]
Column {
    id: f
    property var list: []
    property real size: 13.5
    property real gap: Theme.px(104)
    readonly property bool stacked: width < Theme.px(230)        // the name above its value
    spacing: Theme.px(6)
    Repeater {
        model: f.list.filter(x => x && x[1] !== "" && x[1] !== undefined && x[1] !== null)
        Item {
            id: r
            required property var modelData
            width: f.width; height: f.stacked ? a.implicitHeight + b.implicitHeight : Math.max(a.implicitHeight, b.implicitHeight)
            T { id: a; text: r.modelData[0]; size: f.size; tone: Theme.tx3; width: f.stacked ? f.width : f.gap - 12; wrapMode: Text.Wrap }
            TextEdit {
                id: b
                x: f.stacked ? 0 : f.gap; y: f.stacked ? a.implicitHeight : 0; width: parent.width - x
                text: r.modelData[1]; readOnly: true; selectByMouse: true; wrapMode: TextEdit.Wrap; activeFocusOnTab: false
                font.family: r.modelData[2] === "mono" ? "Google Sans Code" : "Google Sans Flex"; font.pixelSize: Theme.px(r.modelData[2] === "mono" ? f.size - 1 : f.size); font.variableAxes: ({ wght: r.modelData[2] && r.modelData[2] !== "mono" ? 600 : 400 })
                color: r.modelData[2] && r.modelData[2] !== "mono" ? Theme.tone(r.modelData[2]) : Theme.tx; selectionColor: Theme.act; selectedTextColor: "white"
            }
        }
    }
}
