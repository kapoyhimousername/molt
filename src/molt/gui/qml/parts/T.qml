import QtQuick

// All text of the window. The variable font takes its weight from the axis, so Windows adds no artificial bold.
Text {
    property real size: 14
    property int w: 400
    property bool mono: false
    property color tone: Theme.tx
    color: tone
    font.family: mono ? "Google Sans Code" : "Google Sans Flex"
    font.pixelSize: Theme.px(size)
    font.variableAxes: mono ? ({ wght: w }) : ({ wght: w, opsz: Math.max(6, Math.min(144, size)), ROND: size >= 17 ? 60 : 0 })
    lineHeight: mono ? 1.35 : size >= 30 ? 0.98 : 1.12
    verticalAlignment: Text.AlignVCenter
    renderType: Text.QtRendering
    textFormat: Text.PlainText
}
