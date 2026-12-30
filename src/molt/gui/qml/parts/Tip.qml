import QtQuick
import QtQuick.Controls.Basic

// The text that appears when the pointer rests on a control.
ToolTip {
    id: tip
    property bool shown: false
    visible: shown && text !== ""
    delay: 650
    padding: 0
    y: parent ? parent.height + 6 : 0
    margins: 8
    contentItem: T { text: tip.text; size: 12.5; padding: 7; leftPadding: 11; rightPadding: 11; wrapMode: Text.Wrap }
    background: Rectangle { color: Theme.up; radius: 10; border.width: 1; border.color: Theme.line }
    enter: Transition { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: Motion.quick } }
    exit: Transition { NumberAnimation { property: "opacity"; to: 0; duration: Motion.quick } }
}
