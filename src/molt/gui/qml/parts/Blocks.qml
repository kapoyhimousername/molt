import QtQuick

// The text of a chapter of the manual: paragraphs, steps, points and tables (see helptext.py).
Column {
    id: b
    property var blocks: []
    spacing: Theme.px(10)
    Repeater {
        model: b.blocks
        Loader {
            id: one
            required property var modelData
            width: b.width
            sourceComponent: modelData.kind === "text" ? words : modelData.kind === "table" ? table : list
            Component { id: words; P { lines: one.modelData.lines } }
            Component {
                id: list
                Column {
                    spacing: Theme.px(7)
                    Repeater { model: one.modelData.items
                        Item { id: li; required property var modelData; required property int index; width: parent.width; height: lp.implicitHeight
                            T { text: one.modelData.kind === "steps" ? li.index + 1 : "\u2022"; w: 650; tone: Theme.tx3 }
                            P { id: lp; x: Theme.px(24); width: parent.width - x; lines: li.modelData } } }
                }
            }
            // A table with room has columns. In a narrow window each row becomes a small block with the first cell as its title.
            Component {
                id: table
                Column {
                    id: tb
                    readonly property var head: one.modelData.head
                    readonly property bool roomy: width >= Theme.px(150) * head.length
                    readonly property real first: head[0] === "No." ? Theme.px(44) : Math.max(Theme.px(100), Math.min(Theme.px(210), width * 0.28))
                    Repeater { model: (tb.roomy ? [tb.head] : []).concat(one.modelData.rows)
                        Item {
                            id: row
                            required property var modelData
                            required property int index
                            readonly property bool title: tb.roomy && index === 0
                            width: tb.width; height: cells.implicitHeight + Theme.px(tb.roomy ? 12 : 16)
                            Rectangle { visible: row.index > 0; width: parent.width; height: 1; color: Theme.line }
                            Grid {
                                id: cells
                                y: Theme.px(tb.roomy ? 6 : 8); width: parent.width; columns: tb.roomy ? tb.head.length : 1; columnSpacing: Theme.px(14); rowSpacing: Theme.px(2)
                                Repeater { model: row.modelData
                                    P { required property string modelData; required property int index; size: 13.5; tone: index === 0 && !row.title ? Theme.tx : row.title ? Theme.tx3 : Theme.tx2; w: index === 0 && !row.title ? 600 : 400
                                        visible: modelData !== "" || tb.roomy
                                        width: !tb.roomy ? tb.width : index === 0 ? tb.first : (tb.width - tb.first - Theme.px(14) * (tb.head.length - 1)) / (tb.head.length - 1)
                                        lines: [!tb.roomy && index > 0 && tb.head[index] !== "" && tb.head.length > 2 ? "*" + tb.head[index] + "*  " + modelData : modelData] } }
                            }
                        } }
                }
            }
        }
    }
}
